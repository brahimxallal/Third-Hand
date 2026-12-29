# Development

## Run from source

Python 3.9 or newer. Only two parts need more: `pip install cryptography` for the camera phone, and on Windows with Python 3.12 `pip install -r scripts/wifi-packages.txt` for the Wi-Fi of the PC.

```bash
git clone https://github.com/brahimxallal/Third-Hand.git
cd Third-Hand
python setup.py --install
python stagerig_app.py
```

`python setup.py --doctor` checks the ports, AbletonOSC and the Windows firewall rule. On macOS and Linux the server and tests run, but nobody has tested them with Live.

## Tests and build

```bash
python -m unittest discover -s tests
python tests/audit_ui.py
python tests/ui_check.py        # needs playwright and Chrome
python tests/camera_check.py    # the same, and cryptography, numpy and imageio-ffmpeg
```

With the path of [MediaMTX](https://github.com/bluenviron/mediamtx/releases/tag/v1.22.1) for your computer in `STAGERIG_MEDIAMTX`, `tests/test_ingest.py` and `tests/camera_check.py` film with the real program instead of a stand-in.

```powershell
# Builds dist\ThirdHand.exe and dist\ThirdHand-Setup.exe. Needs Python 3.12 and Inno Setup 7.
powershell -ExecutionPolicy Bypass -File scripts/build-exe.ps1
```

`ThirdHand.exe` is one file for a USB drive, and unpacks itself at every start. Setup installs the same program already unpacked, so it opens sooner. Its files are in a folder `files-` with a new name for every build. An update puts the new folder beside the old one, replaces `ThirdHand.exe` last, and then removes the old folder.

GitHub Actions runs these on every change. On Windows it also builds the two files, runs the download tools with them, installs, updates and uninstalls, and pulls a virtual USB drive from under the portable version.

### Two-phone release check

Before publishing a recording change, test the built Windows app with the matching bridge in Ableton Live. Use an iPhone in Safari and an Android phone in Chrome. Swap which phone controls Live and which films. Record the PC model, adapter, Windows and Live versions, phone models and browsers with the results. Leave pairing details out of the report.

1. Prepare a song and install the editing tools. Disconnect the internet. Check the song, chords, controls and camera on a local router, then repeat on the PC’s own Wi-Fi with the router off.
2. Lock the camera phone. Check **Record audio only** and **Wait for camera** separately. Unlocking must never start a recording on its own.
3. Record a short take and a five-minute take with visible key strikes and a sharp sound at the start, middle and end. Measure each strike against the exported audio waveform. Require an absolute difference of at most one frame at 30 fps (33.3 ms). A clock estimate alone cannot pass this check.
4. Check silent Stop, time to preview and time to the final 1080 × 1920 video. Use Mixer focus and start another take during editing. Check **Keep working**, **Cancel edit**, restart and **Resume edit**. Verify that the originals remain playable.
5. Interrupt Wi-Fi briefly during a separate take. Check that audio survives, transfer resumes when possible and any missing footage is reported. An unverified edit must never appear as a finished video.
6. On disposable test takes only, check Undo, cancellation of permanent deletion and confirmed removal of one deleted take. Verify the other take, Live clips and separately saved copies are intact.

To release a version, write what is new into `docs/release-notes.md`. Once all checks of the newest commit are green, start **Draft a release** on the Actions page. It puts that text and the two files that those checks tested into a draft. Publish it on the release page. After that nobody can change its files or its tag.

| File | Purpose |
| :--- | :--- |
| `server.py` | Rig state, AbletonOSC link and web server |
| `api.py`, `openapi.json` | The one shape of every answer, taps that count once, and the description of the API |
| `connectivity.py` | The way to the phones and the way to the internet, looked at separately |
| `own_wifi.py` | The Wi-Fi that the PC opens itself where there is none |
| `performance.py` | Locators, recording, transpose and demo timeline |
| `stagerig_bridge.py`, `stagerig_take.py`, `stagerig_takes.py`, `stagerig_sound.py`, `stagerig_follow.py`, `stagerig_keys.py`, `stagerig_live.py` | Run inside Live next to AbletonOSC: the bridge, recording, the book of takes, Live's sound for a video, following the set, the keys that somebody presses, and what belongs to the song and to Automation Arm |
| `played.py`, `midi_in.py` | What somebody plays: the chord and the key it makes, and the keyboards of a Windows that shares them with Live |
| `set_songs.py`, `live_picture.py`, `demo_take.py` | Song starts and ends, the set as the phones see it, and recording in the demo |
| `new_version.py`, `self_update.py` | Look for a newer Third Hand, and download, check and install it when nobody needs Third Hand |
| `ableton_setup.py`, `osc_bundle.py` | Find Live and install a verified AbletonOSC |
| `song.py`, `jobs.py`, `library.py`, `setlist_folder.py`, `live_songs.py`, `stagerig_songs.py` | Songs: the work, its list, what is saved, lists on a drive, and loading into Live |
| `studio.py`, `studio_device.py`, `hardware.py`, `scripts/studio_*.py`, `scripts/song_*.py`, `chords.py` | The download tools, what the PC can do, and finding beats and chords |
| `ui.html`, `song.js`, `song.css`, `band.html`, `connect.html`, `pair.html` | Controller, band view, pairing window and PIN page |
| `awake.js` | Keeps phone screens on |
| `sortable.js` | Lets a held song or sound be dragged to another place. SortableJS 1.15.7, unchanged |
| `ways.js` | Finds the PC again when it or the phone is in another network, without another scan |
| `away.js`, `away.html` | Stay in the browser of the PC. While Third Hand isn't running, its window shows a button that opens it, and no error of the browser |
| `camera.py`, `camera_ingest.py`, `camera.html`, `camera.js` | The camera phone: its videos on the PC, how they come here, and its page |
| `certificates.py`, `camera_setup.html` | The certificates of the camera's page, and the steps with which an iPhone trusts them |
| `cover.py`, `scripts/cover_*.py`, `scripts/mastering.py` | Get Live's sound of a filmed take, line it up with the video, choose where the picture moves in, make the sound as loud as other videos, and make the finished video |
| `scripts/ThirdHand.iss` | Windows installer |
| `scripts/pictures/` | Makes the pictures of the README and of the demo's film from the real pages. `python scripts/pictures/make.py` makes them again after a page has changed |
