import argparse
import http.client
import importlib
import json
import os
import socket
import subprocess
import sys
import threading
import time
import webbrowser

import server


class AnotherThirdHand(RuntimeError):
    """It is in the way, and its own window has the button that ends it."""


def unused(port: int, alone: bool = True) -> bool:
    """Whether nobody at all has this port. That takes no time, while Windows may try a refused connection again before it says so.
    alone=False: whether our server can listen there. A phone that has not quite hung up since the last time doesn't keep it out."""
    with socket.socket() as probe:
        if sys.platform != "win32":
            probe.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, not alone)
        elif alone:  # Without this, somebody who listens for this PC alone goes unnoticed.
            probe.setsockopt(socket.SOL_SOCKET, socket.SO_EXCLUSIVEADDRUSE, 1)
        try:
            probe.bind(("", port))
        except OSError:
            return False
    return True


def matching_server(port: int, demo: bool) -> bool:
    """Only reuse our own server in the requested mode, never an arbitrary HTTP 200."""
    for wait in (.2, .5, 1, 0):
        if unused(port):
            return False
        health, conn = None, http.client.HTTPConnection("127.0.0.1", port, timeout=8)
        try:
            try:
                conn.connect()
            except ConnectionRefusedError:
                return False
            conn.request("GET", "/api/health")
            response = conn.getresponse()
            health = json.loads(response.read(256 * 1024)) if response.status == 200 else None
            break
        except ConnectionError:  # Third Hand looks like this in the moment when it quits. Then nobody is here right after.
            time.sleep(wait)
        except (OSError, ValueError, http.client.HTTPException):
            break
        finally:
            conn.close()

    if isinstance(health, dict):
        if health.get("app") == "StageRig":
            if health.get("release") == server.RELEASE and health.get("demo") is demo:
                return True
            raise AnotherThirdHand("The demo mode or another version of Third Hand is running. Click OK to see its window, and choose "
                                   "Quit Third Hand there. Then open Third Hand again.")
        if {"osc_install", "osc_connected", "frozen_exe", "sse_clients"} <= health.keys():
            raise AnotherThirdHand("StageRig 1 is still running. Click OK to see its window, and choose Quit server there. "
                                   "Then open Third Hand again.")
    raise RuntimeError(server.TAKEN)


def look(ports, demo: bool):
    """Where Third Hand runs on this PC, or where it can: (port, whether it runs there already)."""
    free = []
    for port in ports:
        try:
            if matching_server(port, demo):
                return port, True
        except AnotherThirdHand as other:
            other.port = port
            raise
        except RuntimeError:  # Another program has it.
            continue
        if unused(port, alone=False):
            free.append(port)
    if not free:
        raise RuntimeError(server.TAKEN)
    return free[0], False


def say(text: str) -> None:
    """On the screen, because a program without a console has no other place for it."""
    if sys.platform == "win32":
        import ctypes
        ctypes.windll.user32.MessageBoxW(None, text, "Third Hand", 0x30)


def open_desktop_window(url: str) -> None:
    if sys.platform == "win32":
        candidates = [
            os.path.expandvars(r"%ProgramFiles%\Google\Chrome\Application\chrome.exe"),
            os.path.expandvars(r"%ProgramFiles(x86)%\Google\Chrome\Application\chrome.exe"),
            os.path.expandvars(r"%ProgramFiles(x86)%\Microsoft\Edge\Application\msedge.exe"),
            os.path.expandvars(r"%ProgramFiles%\Microsoft\Edge\Application\msedge.exe"),
        ]
        for exe in candidates:
            if os.path.isfile(exe):
                try:
                    subprocess.Popen(
                        [exe, f"--app={url}", "--window-size=980,760"],
                        creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
                    )
                    return
                except OSError:  # The next one, or whatever Windows opens pages with.
                    pass
    webbrowser.open(url)


def preload():
    """Read every Python module out of ThirdHand.exe now.

    A module is otherwise read from the EXE when something first needs it, which fails once a portable
    Third Hand's USB drive is unplugged. Extension modules and pages are already unpacked on the PC.
    """
    try:
        from pyimod02_importers import pyz_archive  # exists only inside the EXE
    except ImportError:
        return
    for name in list(pyz_archive.toc):
        try:
            importlib.import_module(name)
        except Exception:
            pass  # meant for another system


def close_songs():
    """End the Studio worker, so it doesn't keep working or writing after Third Hand is gone."""
    songs = getattr(server.rig, "songs", None)
    if songs:
        try:
            songs.close()
        except Exception as exc:
            server.obs.record_error("songs-close", exc)


def serve(port: int):
    leave = os._exit

    def close_and_leave(code):
        close_songs()
        server.obs.flush()
        leave(code)

    os._exit = close_and_leave  # Quit ends the process this way, which skips "finally".
    try:
        server.run_server(port)
    finally:
        os._exit = leave
        close_songs()
        server.obs.flush()


def main():
    # ThirdHand.exe notes here for its own parts where its files are. Whatever it opens gets that too and can open Third Hand again, the
    # browser with the button of away.html for example. That one would take itself for a part of this one, and look for files that are gone.
    for name in [name for name in os.environ if name.startswith("_PYI_")]:
        del os.environ[name]
    p = argparse.ArgumentParser(description="Third Hand")
    p.add_argument("--port", type=int)
    p.add_argument("--demo", action="store_true", help="Try the stage controls without Ableton Live")
    p.add_argument("--background", action="store_true", help="Run silently without opening the pairing window")
    # thirdhand: opens it this way, see away.html and stagerig_bridge.py. That window goes on by itself, and Live needs none.
    p.add_argument("--window-waits", action="store_true", help=argparse.SUPPRESS)
    p.add_argument("--no-uac", action="store_true", help=argparse.SUPPRESS)  # Setup and older versions send it. Only the window asks now.
    # For Setup, when it brings Third Hand up to date.
    p.add_argument("--self-test", action="store_true", help=argparse.SUPPRESS)
    p.add_argument("--install-bridge", action="store_true", help=argparse.SUPPRESS)
    p.add_argument("--let-phones-in", action="store_true", help=argparse.SUPPRESS)  # In a first install, so that it is the only question.
    args = p.parse_args()
    if args.self_test or args.install_bridge or args.let_phones_in:
        try:
            if args.self_test:
                preload()
                server.page_key()
            elif args.install_bridge:
                server.ensure_ableton_osc_installed()
            else:
                server.ensure_firewall()
                server.obs.flush()
        except Exception as exc:  # Without a message on the screen, because nobody started this.
            raise SystemExit(1) from exc
        return

    port = args.port if args.port is not None else (8766 if args.demo else server.HTTP_PORT)
    if not 1 <= port <= 65535:
        p.error("Port must be between 1 and 65535.")
    server.DEMO = args.demo
    ports = [port] if args.port is not None else server.places(port)

    def leave(text, cause):
        if not args.background:
            say(text)
            if isinstance(cause, AnotherThirdHand):
                open_desktop_window(f"http://127.0.0.1:{cause.port}/connect")
        raise SystemExit(text) from cause

    try:
        port, running = look(ports, args.demo)
    except RuntimeError as exc:
        leave(str(exc), exc)
    url = f"http://127.0.0.1:{port}/{'' if args.demo else 'connect'}"
    opens = not args.background and not args.window_waits
    if running:
        if opens:
            open_desktop_window(url)
        return

    if opens:
        def _open_when_ready():
            while server.http_srv is None:
                time.sleep(.02)
            open_desktop_window(url)
        threading.Thread(target=_open_when_ready, daemon=True).start()

    server.show_window = lambda: open_desktop_window(url)
    try:
        preload()
        serve(port)
    except SystemExit as exc:  # Something keeps it from listening, see run_server().
        for _ in range(12):  # After two clicks on the icon it is the first one, which listens in a moment and then opens the window.
            try:
                if look(ports, args.demo)[1]:
                    return
            except RuntimeError:
                break
            time.sleep(.25)
        leave(str(exc), exc)
    except Exception as exc:
        if not server.IS_FROZEN:  # Who works on Third Hand wants to see where.
            raise
        server.obs.record_error("start", exc)
        server.obs.flush()
        leave("Third Hand could not start. Restart the PC and open it again. If that doesn't help, install Third Hand again. "
              "Your saved rig stays.", exc)


if __name__ == "__main__":
    main()
