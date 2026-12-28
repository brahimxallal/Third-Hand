"""Makes the pictures of the README (docs/) and of the demo's film (demo/) from the real pages and the drawing beside this file.

    python scripts/pictures/make.py              all of them, about two minutes
    python scripts/pictures/make.py top mixer    only these: film, top, stage, song, mixer, window

Third Hand's demo runs for it, so it needs no Ableton Live. It takes playwright, pillow and numpy, which the app itself never needs.
"""
import base64
import io
import os
import socket
import sys
import threading
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path[:0] = [str(ROOT), str(HERE)]
os.chdir(ROOT)

import gif  # noqa: E402
from PIL import Image, ImageDraw  # noqa: E402
from playwright.sync_api import sync_playwright  # noqa: E402

import demo_take  # noqa: E402
import server  # noqa: E402
from qr_svg import qr_svg  # noqa: E402

LYING, UPRIGHT = (844, 390), (390, 844)
CHORDS = [[48, 60, 64, 67], [47, 55, 59, 62], [45, 55, 60, 64], [41, 57, 60, 64]]  # C, G/B, Am7, Fmaj7, as in scene.js
STEPS = ("audio", "levels", "frame", "export")
STILL = "*,*::before,*::after{transition:none!important;animation:none!important}video{visibility:hidden!important}#toast{display:none!important}"


def opened(size, style="#toast{display:none!important}"):
    """The demo as a phone shows it, without the hints that only stand there for a moment."""
    page = browser.new_context(viewport={"width": size[0], "height": size[1]}, device_scale_factor=2, has_touch=True, is_mobile=True).new_page()
    page.goto(base + "/")
    page.wait_for_selector(".pad")
    page.add_style_tag(content=style)
    page.evaluate("document.fonts.ready")
    return page


def drawing(size, scale=1):
    """The page that draws hands and keys."""
    page = browser.new_page(viewport={"width": size[0], "height": size[1]}, device_scale_factor=scale)
    page.route("**/pictures/*", lambda route: route.fulfill(path=HERE / route.request.url.rsplit("/", 1)[1]))
    page.goto(base + "/pictures/top.html")
    page.evaluate("Hands.load('pictures/hand.glb')")
    return page


def picture_of(png):
    return Image.open(io.BytesIO(png)).convert("RGB")


def rounded(size, box, corner):
    """White inside a box with round corners, black outside."""
    big = Image.new("L", (size[0] * 4, size[1] * 4))
    ImageDraw.Draw(big).rounded_rectangle([box[0] * 4, box[1] * 4, box[2] * 4 - 1, box[3] * 4 - 1], corner * 4, fill=255)
    return big.resize(size, Image.Resampling.LANCZOS)


def save(name, images, times, colors=160, mask=None):
    """docs/name.gif, and its first picture as docs/name.png for everybody whose system stops moving pictures."""
    gif.write(ROOT / "docs" / (name + ".png"), images[:1], [], colors, mask)
    if len(images) > 1:
        gif.write(ROOT / "docs" / (name + ".gif"), images, times, colors, mask)


def film():
    """Eight pictures for the camera of the demo: every chord held, and the hands on their way to the next one."""
    page = drawing((720, 1280))
    page.add_style_tag(content='b{position:absolute;left:44px;top:40px;font:700 44px "Space Grotesk";color:#A6ACB5;letter-spacing:-.02em}')
    for n in range(8):
        page.evaluate("""n => { box.style.cssText = 'width:720px;height:1280px'; box.innerHTML = picture(720, 1280, fingers(TURN[n >> 1], 1 - n % 2), {...FILM, line: 4}) + '<b>Demo</b>'; return drawn(); }""", n)
        page.evaluate("document.fonts.ready")
        picture_of(page.screenshot()).save(ROOT / "demo" / f"{n // 2 + 1}-{'up' if n % 2 else 'held'}.webp", quality=60, method=6)
    page.close()


def a_take():
    """The phone that controls, from the first chord of a take to its finished video."""
    rig, pictures = server.rig, {}
    page = opened(LYING, STILL)

    def snap(name):
        pictures[name] = page.screenshot()
    held, demo_take.DemoLive.HELD = demo_take.DemoLive.HELD, -1  # The demo would play along. Here each bar has the drawing's chord.
    rig.camera = server.DemoCamera(rig)
    vars(rig.camera).update(comes=0, SENDS=.4, STEP=.8)
    rig._schedule_broadcast()
    page.wait_for_function("app.state.camera && app.state.camera.ready")
    page.evaluate("Object.assign(takePrefs, {film: true, bars: 0, from: 'start', clapper: false}); updateTake()")
    page.wait_for_timeout(500)
    page.click("#record")
    for bar, chord in enumerate(CHORDS, 1):
        page.wait_for_function("n => document.body.innerText.includes('Bar ' + n + ' of 32')", arg=bar)
        rig.played.hold("drawing", {(0, key) for key in chord})
        page.wait_for_timeout(300)
        snap(f"bar{bar}")
        page.wait_for_timeout(800)
        rig.played.gone("drawing")
        page.wait_for_timeout(200)
        snap(f"bar{bar}-up")
    page.click("#takeStop")
    for step in STEPS:
        page.wait_for_function("s => app.state.camera.cover && app.state.camera.cover.step === s", arg=step)
        page.wait_for_timeout(150)
        snap("edit-" + step)
    page.wait_for_function("app.state.camera.cover.state === 'ready'")
    page.wait_for_selector("#cover", state="visible")
    page.wait_for_timeout(500)
    page.evaluate("Cover.play()")
    page.wait_for_function("!$('coverVideo').paused")
    for n in range(8):
        snap(f"play{n}")
        page.wait_for_timeout(180)
    page.context.close()
    rig.camera, demo_take.DemoLive.HELD = None, held
    rig._schedule_broadcast()
    return pictures


def the_camera():
    """The phone that films, in each of its states. Its page gets a door for that, and nobody answers it."""
    source, end = (ROOT / "camera.js").read_text(encoding="utf-8").rstrip(), "load();\nopenCamera();\n})();"
    assert source.endswith(end)
    door = """window.scene = function(now, seconds, step) {
        state = 'ready'; link = 'on'; hello = false; camera = {width: 2160, height: 3840, fps: 30, limit: ''}; phase = now;
        rolling = now === 'recording' ? {sharp: 1, live: true} : null; since = performance.now() - seconds * 1000 - 20;
        made.making = step ? {step: step} : false; clip = now === 'saved' ? {file: new Blob(['x']), version: 'x', size: 1} : null; render(); };\n})();"""
    context = browser.new_context(viewport={"width": UPRIGHT[0], "height": UPRIGHT[1]}, device_scale_factor=2, has_touch=True, is_mobile=True)
    page = context.new_page()
    page.route("**/api/**", lambda route: None)
    page.route("**/camera.js*", lambda route: route.fulfill(body=source[:-len(end)] + door, content_type="text/javascript; charset=utf-8"))
    page.route("**/film-page", lambda route: route.fulfill(path=ROOT / "camera.html"))
    page.goto(base + "/film-page")
    page.add_style_tag(content=STILL)
    page.evaluate("document.fonts.ready")
    pictures = {}
    for name, now in [(f"cam-rec{n}", ("recording", n, "")) for n in range(9)] + [("cam-edit-" + s, ("editing", 0, s)) for s in STEPS] + [
            ("cam-saved", ("saved", 0, ""))]:
        page.evaluate("now => scene(...now)", list(now))
        assert now[0] in page.evaluate("document.body.className"), name
        pictures[name] = page.screenshot()
    page.unroute_all(behavior="ignoreErrors")
    context.close()
    return pictures


def top():
    """You play, the third hand films, and the video is ready: the first picture of the README."""
    pictures = {name: "data:image/png;base64," + base64.b64encode(png).decode() for name, png in {**a_take(), **the_camera()}.items()}
    for name, layout, corner in (("top", "WIDE", 24), ("top-phone", "SMALL", 26)):
        page = drawing((10, 10))
        size = tuple(page.evaluate(f"[{layout}.w, {layout}.h]"))
        page.set_viewport_size({"width": size[0], "height": size[1]})
        page.evaluate("all => { Object.assign(PICTURES, all); }", pictures)
        page.evaluate(f"scene({layout}, 0)")
        page.evaluate("document.fonts.ready")
        times, images = page.evaluate("times()"), []
        for t in times:
            page.evaluate(f"t => {{ scene({layout}, t); return drawn(); }}", t)
            images.append(picture_of(page.screenshot()))
        save(name, images, times + [page.evaluate("END")], 192, rounded(size, (0, 0) + size, corner))
        page.close()


def in_a_phone(name, shots, end, gap=0.):
    """What was filmed on a page, in the frame of a phone. gap: the shortest time between two pictures."""
    first = picture_of(shots[0][1])
    lying = first.width > first.height
    wide, room, edge, corner = (1692, 0, 17, 50) if lying else (560, 110, 18, 56)  # room: left empty at both sides
    inner = (wide - 2 * edge, round((wide - 2 * edge) * first.height / first.width))
    size = (wide + 2 * room, inner[1] + 2 * edge)
    body, glass = (room, 0, room + wide, size[1]), (room + edge, edge, room + edge + inner[0], edge + inner[1])
    phone = Image.new("RGB", size, "#5A616C")
    phone.paste("#0B0C0E", (0, 0) + size, rounded(size, (body[0] + 4, 4, body[2] - 4, body[3] - 4), corner - 4))
    window, images, times = rounded(size, glass, corner - edge), [], []
    for t, png in shots:
        if times and t - times[-1] < gap:
            continue
        page = Image.new("RGB", size)
        page.paste(picture_of(png).resize(inner, Image.Resampling.LANCZOS), glass[:2])
        image = phone.copy()
        image.paste(page, (0, 0), window)
        if not images or image.tobytes() != images[-1].tobytes():
            images.append(image)
            times.append(t)
    save(name + ("" if lying else "-phone"), images, [t - times[0] for t in times] + [end], mask=rounded(size, body, corner))


def filmed(page, beats):
    """Pictures of a page while the demo plays, as many as come."""
    end, begun, shots = 60 / server.rig.tempo * beats, time.monotonic(), []
    while time.monotonic() - begun < end:
        shots.append((time.monotonic() - begun, page.screenshot()))
    return shots, end


def a_mix():
    """Five sounds that are on, with some Reverb and Delay."""
    for row, (reverb, delay, volume) in zip(server.rig.raw_tracks.values(), ((.55, .2, .85), (.35, 0, .72), (0, 0, .75), (.7, .45, .62), (.1, 0, .8))):
        row.update(arm=True, send_a=reverb, send_b=delay, volume=volume)
    server.rig._broadcast_now()


def stage():
    rig = server.rig
    rig.song_key = (3, "major")
    rig.played.hold("drawing", {(0, key) for key in (60, 63, 67, 70)})
    for size in (LYING, UPRIGHT):
        page = opened(size)
        page.evaluate("setAlone(true)")
        page.wait_for_timeout(800)
        in_a_phone("stage", [(0, page.screenshot())], 1)
        page.context.close()
    rig.played.gone("drawing")


def song():
    a_mix()
    for size in (LYING, UPRIGHT):
        page = opened(size)
        page.click("#tabSong")
        page.locator("#lists .pick").first.click()
        page.wait_for_selector("#map .bar")
        page.wait_for_timeout(500)
        page.click("#play")
        page.wait_for_function("document.body.innerText.includes('Bar 6')", polling="raf")
        in_a_phone("song", *filmed(page, 16), gap=.06)
        server.rig.perform({"type": "stop"})
        server.rig.songs._seek(0)
        page.context.close()


def mixer():
    a_mix()
    for size in (LYING, UPRIGHT):
        page = opened(size)
        page.click("#tabMix")
        page.wait_for_selector(".ch-strip")
        server.rig.perform({"type": "play"})
        page.wait_for_function("app.state.is_playing")
        page.wait_for_timeout(1500)
        in_a_phone("mixer", *filmed(page, 16), gap=.09)
        server.rig.perform({"type": "stop"})
        page.context.close()


def window():
    """The window on the PC as soon as Live is connected. Its address is made up, and its code only opens the project's page."""
    page = browser.new_page(viewport={"width": 1000, "height": 682}, device_scale_factor=2)

    def health(route):
        told = route.fetch().json()
        told.update(demo=False, osc_connected=True, tracks=8, buses=2, live_version="12.3", bridge=True, firewall_ok=True, platform="Windows", sse_clients=0)
        told["osc_install"].update(ok=True, status="ok", configured=False, error="")
        told["phone_link"].update(firewall="ok", status="up")
        route.fulfill(json=told)

    def network(route):
        told = route.fetch().json()
        told["endpoints"] = [{"kind": "wifi", "label": "Wi-Fi", "interface": "Wi-Fi", "ip": "192.168.1.20", "url": "http://192.168.1.20:8765", "priority": 0}]
        route.fulfill(json=told)
    page.route("**/api/health", health)
    page.route("**/api/network", network)
    page.route("**/api/qr.svg*", lambda route: route.fulfill(body=qr_svg("https://github.com/brahimxallal/Third-Hand"), content_type="image/svg+xml"))
    page.goto(base + "/connect")
    page.wait_for_function("document.body.innerText.includes('Ready to play')")
    page.evaluate("document.fonts.ready")
    page.wait_for_timeout(500)
    size = (2000, 1340)
    framed = Image.new("RGB", size, "#5A616C")
    framed.paste(picture_of(page.screenshot(clip={"x": 0, "y": 0, "width": 1000, "height": 670})), (0, 0), rounded(size, (4, 4, 1996, 1336), 26))
    save("setup", [framed], [], 255, rounded(size, (0, 0) + size, 30))
    page.close()


if __name__ == "__main__":
    with socket.socket() as probe:
        probe.bind(("127.0.0.1", 0))
        port = probe.getsockname()[1]
    server.DEMO = True
    threading.Thread(target=server.run_server, args=(port,), daemon=True).start()
    while not server.http_srv:
        time.sleep(.05)
    base, chosen = f"http://127.0.0.1:{port}", os.environ.get("STAGERIG_BROWSER", "chrome")
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(args=["--no-proxy-server", "--enable-unsafe-swiftshader"], **({"executable_path": chosen} if os.path.isfile(chosen) else {"channel": chosen}))
        for part in sys.argv[1:] or ("film", "top", "stage", "song", "mixer", "window"):
            begun = time.monotonic()
            globals()[part]()
            print(f"{part}: {time.monotonic() - begun:.0f} s", flush=True)
        browser.close()
