"""Local, temporary Third Hand test observer. Only GET requests to loopback.

Run python scripts/session_monitor.py [--minutes 120]. Run again with --stop to
end the session early. Read runtime/diagnostics/<timestamp>/timeline.txt.
No names, MIDI notes, request bodies, addresses, media or unfiltered messages
are written. A phone share result cannot confirm playback in its gallery.
"""

import argparse
import datetime as dt
import http.client
import json
import os
from pathlib import Path
import re
import subprocess
import threading
import time

OUTPUT = Path(__file__).resolve().parents[1] / "runtime" / "diagnostics"
APP = Path(os.environ.get("LOCALAPPDATA", ".")) / "Programs" / "StageRig"
VIDEOS = [Path.home() / "Videos" / p for p in ("StageRig", "Third Hand")]
VIDEOS += [Path.home() / p for p in ("StageRig Videos", "Third Hand Videos")]
EVENTS = set("""camera-on camera-off camera-phone camera-away camera-film camera-save camera-hole
camera-facts camera-write camera-folder camera-stranger camera-live camera-live-film camera-live-program
camera-name take-sound take-sound-copy take-sound-place take-sound-note take-sound-release
take-sound-recovered take-sound-parts cover cover-work cover-pedals job-preempted job-expired
audio-guard-deferred command-done command-repeated error ableton-osc-error jobs-not-saved""".split())


def word(value, allowed):
    return value if isinstance(value, str) and value in allowed.split() else "other" if value else "-"


def num(n, lo=0, hi=1_000_000):
    if type(n) in (float, int) and lo <= n <= hi:
        return round(n, 3)
    return None


def stamp():
    return dt.datetime.now().astimezone().isoformat(timespec="milliseconds")


def read_api(endpoint, timeout=2):
    conn = http.client.HTTPConnection("127.0.0.1", 8765, timeout=timeout)
    try:
        conn.request("GET", "/api/" + endpoint)
        response = conn.getresponse()
        if response.status != 200:
            raise OSError()
        return json.loads(response.read(8_000_000))
    finally:
        conn.close()


def summary(h, s):
    c = s.get("camera") or {}
    edit = c.get("cover") or {}
    phone = h.get("phone_link") or {}
    fmt = c.get("format") or ""
    progress = num(edit.get("percent"), 0, 100)
    return {
        "app": word(h.get("status"), "healthy degraded down"),
        "live": bool(s.get("connected")),
        "controllers": num(phone.get("phones"), hi=500),
        "armed": sum(bool(t.get("arm")) for t in s.get("tracks", [])),
        "transport": bool(s.get("is_playing")),
        "can_record": bool(s.get("can_record")),
        "camera": word((h.get("camera_link") or {}).get("status"), "off ready waiting filming saving checking blocked missing problem"),
        "present": bool(c.get("here")), "ready": bool(c.get("ready")),
        "quality": fmt if re.fullmatch(r"(?:4K|Full HD|HD|\d{3,4}p) \d{1,3}(?:\.\d{1,2})?", fmt) else "-",
        "take": word(s.get("take"), "idle countIn recording stopping review playing saving preparing noFilm error waiting"),
        "recording": bool(s.get("recording")), "film_error": bool(s.get("film_failed")),
        "video": word(c.get("state"), "asked filming sending done failed error lost ready saving"),
        "edit": word(edit.get("state"), "choose making wait ready failed cancelled"),
        "stage": word(edit.get("step"), "audio levels frame export"),
        "progress_10pct": int(progress // 10 * 10) if progress is not None else None,
        "preview": bool(edit.get("preview")), "deleted": bool(edit.get("deleted")),
        "warning": bool(c.get("warn") or str(edit.get("text", "")).lower().startswith("check ")),
        "jobs": len(h.get("active_jobs") or []),
        "errors": num((h.get("metrics") or {}).get("errors")),
        "bridge_errors": num((h.get("metrics") or {}).get("live_errors")),
    }


def filtered_event(entry):
    event = entry.get("event")
    if event not in EVENTS:
        return {}
    choices = {
        "do": "recordTake stopTake retake keepTake replayTake recapture startEdit cancelEdit resumeEdit coverAudio coverStyle coverSeen on off",
        "how": "shared download closed AbortError NotAllowedError TypeError",
        "state": "made failed filming asked sending done lost cancelled",
        "piece": "look film sound preview master levels frame export",
        "error": "OSError PermissionError FileNotFoundError TimeoutError ValueError Failed RuntimeError",
        "why": "space clock audio failed empty short broke lost studio tools missing cancelled",
        "level": "warn error info",
    }
    data = {k: word(entry[k], allowed) for k, allowed in choices.items() if entry.get(k)}
    if event == "command-done" and data.get("do") in (None, "other"):
        return {}
    for k, maximum in (("winerror", 65535), ("seconds", 86400), ("size", 10**12), ("parts", 500)):
        if num(entry.get(k), hi=maximum) is not None:
            data[k] = entry[k]
    return dict(event=event, **data)


class Tail:
    """Follow complete lines, including the first line after a log rotation."""
    def __init__(self, path):
        self.path = path
        self.source = None
        self.offset = 0
        if path and path.is_file():
            stat = path.stat()
            self.source, self.offset = stat.st_ino, stat.st_size

    def lines(self):
        if not self.path or not self.path.is_file():
            return
        with self.path.open("rb") as f:
            stat = os.fstat(f.fileno())
            if self.source != stat.st_ino or self.offset > stat.st_size:
                self.source, self.offset = stat.st_ino, 0
            f.seek(self.offset)
            for line in f:
                if not line.endswith(b"\n"):
                    break
                self.offset += len(line)
                yield line


def facts(d):
    a = d.get("sound") or {}
    uncertainty = [num(o.get("unsure"), hi=600) for o in (d, a)]
    ms = None if None in uncertainty else round(sum(uncertainty) * 1000, 2)
    return dict(width=num(d.get("width")), height=num(d.get("height")), fps=num(d.get("fps")),
                missing_frames=num(d.get("missing")), frames=num(d.get("frames")), pause_s=num(d.get("pause")),
                video_s=num(d.get("seconds")), sound_s=num(a.get("seconds")),
                source_audio=bool(a.get("file")), audio_error=bool(a.get("why")),
                uncertainty_ms=ms, clock_unsteady=d.get("steady") is False,
                check_sync=d.get("steady") is False or ms is None or ms > 1000 / 30)


def probe(path):
    """Decode the new export locally to a null sink. Return aggregate measurements only."""
    try:
        import imageio_ffmpeg
        ffmpeg = imageio_ffmpeg.get_ffmpeg_exe()
    except (ImportError, RuntimeError, OSError):
        return {"audio": "analyzer-unavailable"}
    args = [ffmpeg, "-nostdin", "-hide_banner", "-nostats", "-xerror", "-threads", "1",
            "-protocol_whitelist", "file,pipe", "-f", "mov", "-i", str(path),
            "-map", "0:a:0", "-vn", "-af", "volumedetect", "-progress", "pipe:1", "-f", "null", "-"]
    result = subprocess.run(args, stdin=subprocess.DEVNULL, capture_output=True, timeout=120,
                            creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0) |
                            getattr(subprocess, "BELOW_NORMAL_PRIORITY_CLASS", 0))
    if result.returncode:
        absent = b"matches no streams" in result.stderr
        return {"audio": "missing-stream" if absent else "decode-failed"}
    def db(k):
        m = re.search(k + rb":\s*(-?\d+(?:\.\d+)?) dB", result.stderr)
        return float(m[1]) if m else None
    peak = db(b"max_volume")
    state = ("unknown" if peak is None else "silent" if peak <= -90 else
             "very-quiet" if peak < -50 else "signal")
    data = dict(audio=state, peak_dbfs=peak, mean_dbfs=db(b"mean_volume"))
    durations = re.findall(rb"out_time_us=(\d+)", result.stdout)
    duration = re.search(rb"Duration: (\d+):(\d+):([\d.]+)", result.stderr)
    if duration and durations:
        seconds = int(duration[1])*3600 + int(duration[2])*60 + float(duration[3])
        length = int(durations[-1]) / 1e6
        data.update(file_s=round(seconds, 3), decoded_s=round(length, 3), short_audio=seconds-length > .25)
    return data


class Activity:
    """Aggregate a meter peak and a MIDI activity flag. Never retain notes or track names."""
    def __init__(self):
        self.lock = threading.Lock()
        self.online = set()
        self.peak = None
        self.notes = False

    def add(self, kind, packet):
        if not isinstance(packet, dict):  # Stream heartbeat.
            return
        with self.lock:
            if kind == "keys":
                self.notes |= bool(packet.get("on"))
            else:
                for pair in packet.values():
                    if isinstance(pair, list):
                        for n in pair:
                            if num(n, -180, 36) is not None:
                                self.peak = n if self.peak is None else max(n, self.peak)

    def stream(self, kind, stop):
        while not stop.is_set():
            conn = http.client.HTTPConnection("127.0.0.1", 8765, timeout=12)
            try:
                conn.request("GET", "/api/" + kind)
                with conn.getresponse() as response:
                    if response.status == 200:
                        with self.lock:
                            self.online.add(kind)
                        while not stop.is_set():
                            line = response.readline(65536)
                            if not line:
                                break
                            if line.startswith(b"data:"):
                                self.add(kind, json.loads(line[5:]))
            except (OSError, http.client.HTTPException, ValueError):
                pass
            finally:
                conn.close()
                with self.lock:
                    self.online.discard(kind)
            stop.wait(3)

    def sample(self):
        with self.lock:
            result = dict(meters="levels" in self.online, keys="keys" in self.online,
                          midi_activity=self.notes, peak_db=None if self.peak is None else round(self.peak, 1))
            self.peak, self.notes = None, False
            return result


class Take:
    """Report signal separately from the availability of Live's meters."""
    def __init__(self):
        self.start = None
        self.number = 0

    def observe(self, now, state, sample, write):
        running = state.get("take") == "recording" or state.get("recording")
        if running and self.start is None:
            self.number += 1
            self.start = now
            self.midi, self.gap, self.peak = False, False, None
            write("record-start", attempt=self.number)
            return  # The first sample can include activity from before Record.
        if self.start is None:
            return
        self.gap |= not sample["meters"] or not state.get("live")
        self.midi |= sample["midi_activity"]
        if sample["peak_db"] is not None:
            self.peak = max(-180 if self.peak is None else self.peak, sample["peak_db"])
        if not running and state["app"] != "unreachable":
            self.finish(now, write)

    def finish(self, now, write, incomplete=False):
        if self.start is not None:
            write("record-summary", attempt=self.number, observed_s=round(now - self.start, 1),
                  peak_db=self.peak, midi_activity=self.midi, meter_gap=self.gap,
                  signal="observed" if self.peak is not None else "unknown" if self.gap else "not-observed",
                  incomplete=incomplete)
            self.start = None


class Files:
    """Only new Third Hand metadata and finalized videos produced since startup."""
    def __init__(self):
        self.baseline = {p for folder in VIDEOS for p in folder.glob("*.json")}
        self.last, self.number, self.done, self.pending = {}, {}, {}, {}
        self.retries = {}
        self.started = time.time_ns()

    def scan(self, write, idle):
        for folder in VIDEOS:
            if not folder.is_dir() or folder.is_symlink():
                continue
            for p in folder.glob("*.json"):
                if p in self.baseline or p.name.endswith(".part.json") or p.is_symlink():
                    continue
                try:
                    stat = p.stat()
                    if stat.st_mtime_ns < self.started or stat.st_size > 4_000_000:
                        continue
                    if self.last.get(p) != stat.st_mtime_ns:
                        meta = json.loads(p.read_bytes())
                        if not isinstance(meta, dict) or not all(k in meta for k in ("key", "take", "frames")):
                            continue
                        index = self.number.setdefault(p, len(self.number) + 1)
                        write("capture", clip=index, **facts(meta))
                        self.last[p] = stat.st_mtime_ns
                    # Derive the local filename, never follow a path provided in metadata.
                    movie = p.with_name(p.stem + " cover.mp4")
                    if not movie.is_file() or movie.is_symlink():
                        continue
                    current = movie.stat()
                    version = current.st_size, current.st_mtime_ns
                    if (not idle or current.st_mtime_ns < self.started or version == self.done.get(p)
                            or time.time() - current.st_mtime < 2):
                        continue
                    if self.pending.get(p) != version:
                        self.pending[p] = version
                        continue
                    try:
                        data = probe(movie)
                    except (OSError, subprocess.SubprocessError):
                        data = {"audio": "probe-interrupted"}
                    if data["audio"] in {"probe-interrupted", "decode-failed"}:
                        self.retries[p] = self.retries.get(p, 0) + 1
                        if self.retries[p] < 3:
                            continue
                    write("export", clip=self.number[p], **data)
                    self.done[p] = version
                except (OSError, ValueError, AttributeError, TypeError):
                    continue


def live_warning(line):
    text = line.lower()
    if b"audio" in text and b"disabled" in text and b"output" in text:
        return "output-disabled"
    if b"failed to open" in text and b"audio" in text:
        return "device-open-failed"
    if b"audio" in text and (b"dropout" in text or b"underrun" in text):
        return "possible-dropout"


def monitor(folder, minutes):
    deadline = time.monotonic() + 60*minutes
    stop, activity = threading.Event(), Activity()
    log = folder / "timeline.txt"
    def write(label, **fields):
        with log.open("a", encoding="utf-8") as out:
            print(stamp(), label, *(f"{k}={v}" for k, v in fields.items()), file=out)

    files = Files()
    take = Take()
    events = Tail(APP / "runtime" / "events.jsonl")
    logs = (Path(os.environ.get("APPDATA", ".")) / "Ableton").glob("Live */Preferences/Log.txt")
    live = Tail(max(logs, key=lambda p: p.stat().st_mtime, default=None))
    write("started", minutes=minutes, event_log=bool(events.source), live_log=bool(live.source))
    if live.path:
        try:
            with live.path.open("rb") as f:
                f.seek(max(0, live.offset - 64000))
                if any(live_warning(line) == "output-disabled" for line in f):
                    write("earlier-warning", output_disabled_seen=True, current_output="unverified")
        except OSError:
            pass
    previous = None
    heartbeat = signals = scan = 0
    signal_before = None
    worker = None
    started = False
    try:
        while time.monotonic() < deadline and not (folder / "stop").exists():
            now = time.monotonic()
            try:
                health = read_api("health")
                if health.get("app") != "StageRig" or health.get("demo") is not False:
                    write("unexpected-server")
                    break
                state = summary(health, read_api("state"))
                if not started:
                    for kind in ("keys", "levels"):
                        threading.Thread(target=activity.stream, args=(kind, stop), daemon=True).start()
                    started = True
            except (OSError, http.client.HTTPException, ValueError, TypeError, AttributeError):
                state = {"app": "unreachable"}
            if state != previous or now >= heartbeat:
                write("state" if previous != state else "heartbeat", **state)
                heartbeat = now + 30
                previous = state
            if now >= signals or take.start is not None or state.get("take") == "recording" or state.get("recording"):
                sample = activity.sample()
                take.observe(now, state, sample, write)
                if sample != signal_before or sample["midi_activity"] or sample["peak_db"] is not None:
                    write("signal", **sample)
                signals, signal_before = now + 2, sample
            try:
                for line in events.lines():
                    try:
                        row = filtered_event(json.loads(line))
                    except (ValueError, AttributeError, TypeError):
                        continue
                    if row:
                        write("app-event", **row)
                for line in live.lines():
                    warning = live_warning(line)
                    if warning:
                        write("live-warning", reason=warning)
            except OSError:
                write("log-unavailable")
            if now >= scan and (not worker or not worker.is_alive()):
                idle = state.get("take") in ("idle", "review") and not state.get("transport") and not state.get("recording")
                worker = threading.Thread(target=files.scan, args=(write, idle), daemon=True)
                worker.start()
                scan = now + 3
            stop.wait(.55 if state.get("take") not in ("idle", None) or state.get("edit") == "making" else 1.2)
    finally:
        stop.set()
        take.finish(time.monotonic(), write, incomplete=True)
        if worker:
            worker.join(timeout=3)
        write("stopped")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--minutes", type=int, default=120)
    parser.add_argument("--stop", action="store_true")
    args = parser.parse_args()
    if not 1 <= args.minutes <= 480:
        parser.error("Choose 1 to 480 minutes")
    OUTPUT.mkdir(parents=True, exist_ok=True)
    active = OUTPUT / "active.txt"
    if args.stop:
        if active.is_file():
            name = active.read_text("ascii")
            if re.fullmatch(r"\d{8}-\d{6}-\d+", name):
                (OUTPUT / name / "stop").touch()
        return
    name = dt.datetime.now().strftime("%Y%m%d-%H%M%S-") + str(os.getpid())
    with active.open("x", encoding="ascii") as marker:
        marker.write(name)
    try:
        folder = OUTPUT / name
        folder.mkdir()
        monitor(folder, args.minutes)
    finally:
        active.unlink(missing_ok=True)


if __name__ == "__main__":
    main()
