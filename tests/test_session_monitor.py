"""Checks for the separate local monitor. No Live, phone or real video is required."""
import json
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch

from scripts import session_monitor as monitor


class MonitorTests(unittest.TestCase):
    def test_only_known_fields_and_values_are_reported(self):
        private = "PRIVATE-EXAMPLE"
        record = monitor.filtered_event(dict(event="camera-save", how=private, error=private,
                                             message=private, flowId=private, seconds=private))
        self.assertEqual(record, dict(event="camera-save", how="other", error="other"))
        self.assertFalse(monitor.filtered_event(dict(event=private)))
        health = dict(status="healthy", phone_link=dict(phones=1, ways=[private]), active_jobs=[])
        state = dict(connected=True, tracks=[dict(name=private, arm=True)], take="recording",
                     camera=dict(format=private, ready=True, state="filming", cover=dict(key=private, text=private)))
        view = monitor.summary(health, state)
        self.assertEqual((view["armed"], view["take"], view["video"]), (1, "recording", "filming"))
        self.assertNotIn(private, json.dumps(view))

    def test_activity_is_aggregated_and_resets(self):
        activity = monitor.Activity()
        activity.add("levels", 1)
        activity.add("keys", {"on": [1], "chord": "private"})
        activity.add("levels", {"12": [-50, -8], "15": [-20, -11]})
        self.assertEqual(activity.sample(), dict(meters=False, keys=False, midi_activity=True, peak_db=-8))
        self.assertIsNone(activity.sample()["peak_db"])
        self.assertFalse(activity.sample()["midi_activity"])

    def test_uncertainty_is_not_a_measured_sync_offset(self):
        data = dict(unsure=.015, sound={"file": "private", "unsure": .019})
        self.assertTrue(monitor.facts(data)["check_sync"])
        data["unsure"] = .010
        self.assertFalse(monitor.facts(data)["check_sync"])
        self.assertTrue(monitor.facts({})["check_sync"])
        self.assertNotIn("private", str(monitor.facts(data)))

    def test_meter_gap_is_not_mistaken_for_silence_or_previous_signal(self):
        take, notes = monitor.Take(), []
        def write(kind, **fields):
            notes.append((kind, fields))
        rec = dict(app="healthy", live=True, take="recording")
        stop = dict(rec, take="review")
        quiet = dict(meters=True, midi_activity=False, peak_db=None)
        loud = dict(quiet, midi_activity=True, peak_db=-15)
        take.observe(0, rec, loud, write)
        take.observe(1, rec, quiet, write)
        take.observe(2, stop, quiet, write)
        self.assertEqual(notes[-1][1]["signal"], "not-observed")
        take.observe(3, rec, quiet, write)
        take.observe(4, {"app": "unreachable"}, quiet, write)
        self.assertIsNotNone(take.start)
        take.observe(5, stop, quiet, write)
        self.assertEqual(notes[-1][1]["signal"], "unknown")
        take.observe(6, rec, quiet, write)
        take.observe(7, rec, loud, write)
        take.observe(8, stop, quiet, write)
        self.assertEqual(notes[-1][1]["signal"], "observed")
        self.assertEqual(notes[-1][1]["peak_db"], -15)
        self.assertEqual(notes[-1][1]["attempt"], 3)

    def test_tail_starts_now_not_at_the_previous_take(self):
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "events.jsonl"
            p.write_bytes(b"previous\n")
            tail = monitor.Tail(p)
            with p.open("ab") as f:
                f.write(b"new")
            self.assertEqual(list(tail.lines()), [])
            with p.open("ab") as f:
                f.write(b"\n")
            self.assertEqual(list(tail.lines()), [b"new\n"])
            p.rename(p.with_suffix(".old"))
            p.write_bytes(b"rotated\n")
            self.assertEqual(list(tail.lines()), [b"rotated\n"])

    def test_new_final_export_is_checked_only_after_it_is_stable(self):
        with tempfile.TemporaryDirectory() as td, patch.object(monitor, "VIDEOS", [Path(td)]):
            home = Path(td)
            data = dict(take=1, key="private", frames=90)
            (home / "earlier.json").write_text(json.dumps(data))
            files = monitor.Files()
            files.started = 0
            notes = []
            def write(label, **fields):
                notes.append((label, fields))
            (home / "private.json").write_text(json.dumps(data))
            (home / "private cover.mp4").write_bytes(b"example")
            with patch.object(monitor.time, "time", return_value=4_000_000_000), \
                    patch.object(monitor, "probe", return_value={"audio": "signal"}) as probe:
                files.scan(write, False)
                files.scan(write, True)
                probe.assert_not_called()
                files.scan(write, True)
                files.scan(write, True)
                probe.assert_called_once()
            self.assertEqual([n[0] for n in notes], ["capture", "export"])
            self.assertNotIn("private", str(notes))

    def test_audio_signal_silence_and_missing_stream(self):
        try:
            import imageio_ffmpeg
        except ImportError:
            self.skipTest("needs imageio-ffmpeg")
        with tempfile.TemporaryDirectory() as td:
            for expected, audio in (("signal", "sine=frequency=750:d=1"), ("silent", "anullsrc=d=1"), ("missing-stream", None)):
                p = Path(td) / (expected + ".mp4")
                audio_in = ["-f", "lavfi", "-i", audio] if audio else []
                subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(), "-nostdin", "-f", "lavfi", "-i",
                                "color=black:s=64x64:d=1", *audio_in, "-c:v", "libx264", str(p)],
                               capture_output=True, check=True, creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
                result = monitor.probe(p)
                self.assertEqual(result["audio"], expected)
                if audio:
                    self.assertFalse(result["short_audio"])


if __name__ == "__main__":
    unittest.main()
