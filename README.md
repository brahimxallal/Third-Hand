<p align="center">
  <picture>
    <source media="(prefers-reduced-motion: reduce) and (max-width: 600px)" srcset="docs/top-phone.png" />
    <source media="(prefers-reduced-motion: reduce)" srcset="docs/top.png" />
    <source media="(max-width: 600px)" srcset="docs/top-phone.gif" />
    <img src="docs/top.gif" alt="Third Hand. You play. It films you and edits the video. Two hands play chords on a keyboard. One phone shows the sounds and the chord, and a second phone in a mechanical hand films from above. Then the finished video plays." width="100%" />
  </picture>
</p>

<p align="center">
  Tap Record once on your phone. Ableton Live plays your song and a second phone films your hands. When you stop, Third Hand edits the video by itself, with Live's sound, ready to post.
</p>

<p align="center">
  <a href="https://github.com/brahimxallal/Third-Hand/releases/latest/download/ThirdHand-Setup.exe"><img src="docs/download.svg" alt="Download for Windows" height="60" /></a>
</p>

<p align="center">
  <sub>Free and open source. You need a Windows PC with Ableton Live 11 or newer, and any iPhone or Android phone.<br />This page shows version 3.0, which is in testing. Until it is out, the button gives you 2.1.</sub>
</p>

## Try it without Ableton

The demo has a made-up rig, made-up songs and a camera that films drawn hands. Tap **Camera** and turn it on, then tap **Record**, and **Stop** after a few bars. About 15 seconds later you watch the edited video. It saves nothing.

It runs on Windows, Mac and Linux and needs only [Python](https://www.python.org/downloads/) 3.9 or newer:

```sh
git clone https://github.com/brahimxallal/Third-Hand.git
cd Third-Hand
python3 stagerig_app.py --demo
```

On Windows, type `python` instead of `python3`. If you have installed Third Hand, open **Third Hand demo** in the Start menu. In version 2.1 it has no camera yet.

## On your phone

### Switch sounds

<p align="center">
  <picture>
    <source media="(max-width: 600px)" srcset="docs/stage-phone.png" />
    <img src="docs/stage.png" alt="Eight large pads for the sounds of two keyboards. Suitcase and Finger Bass are on. Above them a small keyboard shows the pressed keys, the chord C minor 7 and the key E flat major, beside Layer, Transpose and Panic." width="100%" />
  </picture>
</p>

Every instrument in your Live set gets a pad. Tap one, and that is what your keys play. The small keyboard shows your notes, the chord and the key you are in. Each of your keyboards has its own octave, and Transpose moves them all together.

### Learn a song

<p align="center">
  <picture>
    <source media="(prefers-reduced-motion: reduce) and (max-width: 600px)" srcset="docs/song-phone.png" />
    <source media="(prefers-reduced-motion: reduce)" srcset="docs/song.png" />
    <source media="(max-width: 600px)" srcset="docs/song-phone.gif" />
    <img src="docs/song.gif" alt="The chart of a song while it plays. The chord of this bar stands there in large letters with the next one beside it, and a frame moves from bar to bar." width="100%" />
  </picture>
</p>

Type a title. Third Hand gets the recording, puts it into your Live set and writes down its chords, and they follow while it plays. Loop the part you keep getting wrong, slow it down, or mute the recording's keys and play them yourself.

### Mix

<p align="center">
  <picture>
    <source media="(prefers-reduced-motion: reduce) and (max-width: 600px)" srcset="docs/mixer-phone.png" />
    <source media="(prefers-reduced-motion: reduce)" srcset="docs/mixer.png" />
    <source media="(max-width: 600px)" srcset="docs/mixer-phone.gif" />
    <img src="docs/mixer.gif" alt="The Mixer while the song plays. Every channel has a coloured fader, a moving dB meter and knobs for Reverb and Delay." width="100%" />
  </picture>
</p>

Every channel has a fader, a dB meter, Reverb and Delay. Hold a name, tap another one, and their faders move together. A change in Live shows on the phone at once, and **Undo** is Live's own.

### And more

- **Three edits of every video.** Normal never moves. Downbeats comes closer on the first beat of some bars. Studied follows the phrases of the song.
- **Keep or Redo.** A take plays back as soon as you stop. You keep it or play it again.
- **Only a few bars.** Hold a part of the song, and Record takes just that part.
- **A page for your band** with the section, the chords and the beat.
- **No Wi-Fi where you play?** The PC opens one for your phones. A hotspot, USB and Bluetooth work too.
- **No account and no cloud service.** Phones and PC talk to each other directly.

The [guide](docs/guide.md) explains each part.

## Set it up with Ableton Live

1. **Download [ThirdHand-Setup.exe](https://github.com/brahimxallal/Third-Hand/releases/latest/download/ThirdHand-Setup.exe) and open it.** Windows asks once whether phones may connect. Click **Yes**, and Third Hand starts. It never asks for administrator rights again.
2. **Tell Live about it, once.** In Live, open **Settings > Tempo & MIDI** and choose **AbletonOSC** in an empty row under Control Surface.
3. **Scan the code** in Third Hand's window with your phone. Your pads appear.

<p align="center">
  <img src="docs/setup.png" alt="Third Hand's window on the PC. On the left is the code for the phone, on the right it says Ready to play: Live, AbletonOSC and the phone link are connected." width="720" />
</p>

From then on Third Hand opens by itself when you open Live. It keeps itself up to date and never updates while you play. If you'd rather not install anything, `ThirdHand.exe` on the [release page](https://github.com/brahimxallal/Third-Hand/releases) runs from any folder or USB drive.

> **"Windows protected your PC"?** Windows shows this because I haven't paid for a signing certificate. Choose **More info**, then **Run anyway**. You can [check the file](SECURITY.md#check-a-download) first.

<details>
<summary><b>Something doesn't work?</b></summary>

| Problem | What helps |
| :--- | :--- |
| AbletonOSC isn't in Live's list | Close Live and open it again. If it is still missing, choose **Repair AbletonOSC** in Third Hand's window, under **Other ways to connect, and repairs**. |
| The phone can't open the page | Phone and PC must be in the same network. Choose **Allow phone connections** if the window shows it. Guest Wi-Fi often keeps devices apart. Then click **Page doesn't open?** below the code. |
| There is no Wi-Fi | There is nothing to set up. Open Live and scan the two codes that Third Hand's window shows. [More about it](docs/guide.md#no-wi-fi-where-you-play) |
| No pads on the phone | Put an instrument on a MIDI track in Live. |
| The small keyboard on the phone stays dark | In Live, open **Settings > Tempo & MIDI** and choose your keyboard as **Input** beside AbletonOSC. [More about it](docs/guide.md#the-small-keyboard-on-stage) |
| The phone can't scan the code | Open **Can't scan? Connect manually** in the window, and type the address and the PIN. |

Still stuck? [Open an issue](https://github.com/brahimxallal/Third-Hand/issues) and write what you see.

</details>

## Good to know

- Chords, key and sections are estimates. Check them before a gig.
- I tested songs, recording and filming with automatic checks, a stand-in for Live and an iPhone, and not yet on a stage. Try them at home first.
- Searching for a song goes to YouTube. Only use recordings you have permission to download.
- The connection to your phone isn't encrypted, so use a network you trust. [SECURITY.md](SECURITY.md) has the details.
- There is no Mac installer. The server starts on macOS and Linux [from source](docs/development.md), but nobody has tried it there with Live.
- Until version 2.0 this was called StageRig. If you have it, run the new Setup once. It keeps your rig, songs and paired phones, and folders that are already named StageRig stay where they are.

## Credits and license

Built by [Brahim Allal](https://github.com/brahimxallal) on top of [AbletonOSC](https://github.com/ideoforms/AbletonOSC) (MIT License). Released under the [MIT License](LICENSE).
