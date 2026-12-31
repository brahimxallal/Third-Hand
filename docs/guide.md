# Third Hand guide

To install Third Hand, see the [README](../README.md).

- [On stage](#on-stage)
- [Songs](#songs)
- [Filming with a second phone](#filming-with-a-second-phone)
- [Connecting a phone](#connecting-a-phone)
- [Your saved rig](#your-saved-rig)
- [Updates](#updates)
- [Uninstall](#uninstall)
- [AbletonOSC and older versions](#abletonosc-and-older-versions)

## On stage

- **Stage:** pads are grouped by the keyboard that plays them. Tap a sound to play it. A new sound is armed before the old one is disarmed. Everything else shares one line at the bottom: **Layer**, **Queue**, **Saved**, **Play**, **Record** and **Camera**. With Layer each tap adds a sound or turns it off. Hold Layer, and it counts only until you let go. Queue holds a sound until you tap Go, press Space or use a pedal on CC 66.
- **What you hear** appears on the small keyboard. Play a C chord with Transpose at +2 and the notes light up as D, F♯ and A. The chord reads D. Release the notes and the chord stays in grey. The key shows the current song’s key or, without a song, an estimate from the notes you play. [Where the notes come from](#the-small-keyboard-on-stage)
- Tap **Focus** in the upper left on Stage, Mixer or Songs. Tap **Exit** in the same spot or press Escape to bring the tabs back. Panic stays in the upper right. Refreshing the page restores the focused tab on that controller.
- On **Stage**, Focus keeps the pads, octaves, mini piano, Transpose and Layer within reach. You can still start or cancel a queued sound.
- **Full screen** uses the diagonal arrows to expand the whole app in your browser. Exiting Focus leaves browser full screen unchanged. On an iPhone, tap Share, then Add to Home Screen, and open Third Hand from there.
- **Move or rename a sound** by holding its pad. Drag inside a keyboard to reorder the pads and mixer channels. Drag onto another keyboard to give the sound that pad’s MIDI input and channel in Live. For separate keyboards, select a specific input on each destination in Live. **All Ins** listens to every input. Release without dragging to rename the pad.
- **Saved** opens your saved sounds. **Save these sounds** keeps the sounds that are on, with their levels, sends and rack macros. Tracks are matched by name, so reordering them in Live is fine. Hold a saved sound to move, rename or delete it.
- **Mixer** shows the active backing track, instruments, audio tracks, groups, returns and Main. Scroll sideways for more channels. Each channel has its fader with Live's own dB values, a dB meter beside it, Solo and Mute. **Reverb** and **Delay** above it are the first two sends of your set, with the names they have there. Slide a finger up or down on one to turn it. **Pan / FX** opens pan, Arm, more sends, the instrument's own controls, **Reset channel** and **Delete track** inside that channel, and **Close** puts them away. Delete track asks first and rests while Live plays. While something is on Solo, the **Mixer** tab says so, and a tap on it takes you to that channel. A channel whose sound is on says **On**. Tap **Unlock** before changing the level of Main. It locks again after a minute without a touch. A fader moves only after your finger crosses its current position, so levels don't jump. What you change in Live shows on the phone at once.
- **Back to normal:** tap a fader twice for 0 dB, pan twice for the middle, and Reverb or Delay twice to turn it off. Three taps on one of them bring back the whole channel. **Reset** below the channels does that for all of them and asks first. **Undo** brings the levels back. Main and the sounds that are on stay as they are.
- **Solo and Mute** switch with a tap. Hold one of them, and it counts only until you let go.
- **The dB meter** shows how loud a channel is, left and right: green, yellow from -6 dB, red from 0 dB. A line keeps the highest level for a moment.
- **Move faders together:** hold a channel's name and let go, then tap the other names. Now one of their faders moves them all, and the balance between them stays. **Done** below the channels ends it.
- **Move or rename a channel:** hold its name and drag it to another place. Tap the name twice to rename it.
- **Undo** and **Redo** below the channels are Live's own, for every change in your set, a deleted track too. They wait while Live records or a finger holds a fader.
- **Auto Write**, beside them, is off at first. Then a fader only changes the level, also while you record. Turn it on, and Live writes your moves into the song while it records. If a move has stopped automation that was there before, **Re-enable automation** brings it back.
- **Transpose:** one key for every keyboard, up to 11 semitones up or down, with **−** and **+** in the top bar of every tab.
- **Octave:** each keyboard has its own **−** and **+** above its sounds, up to 4 octaves up or down. Third Hand finds the keyboards from your Live set.
- **Play:** one tap goes on where the song stopped. Any Play button tapped twice starts it from the beginning. Three quick taps on **Stop** always stop it.
- **Play, Record and the camera** are at the bottom of **Stage** and **Songs**. On Stage they take the whole song, and on a chart the part that repeats. The **Mixer** has Play too.
- **Record:** one tap. The take starts at the beginning of the song, or at the playhead if you choose, and stops at the end of the song or when you press Stop. Stop saves the take without starting playback. For audio, use **Listen**, **Keep take** or **Redo**. For video, tap a style to start editing or **×** to return to the controls. After Redo you hear only the new take. The last four takes you replaced or deleted can come back. Their copies are on muted tracks named **Third Hand kept**, and older copies go by themselves. If Live has no room for a copy, Third Hand says so before it records. If you look at the Session view in Live, the take goes into free slots of your armed tracks while the song plays along.
- **Record settings:** hold **Record**, or open them from **Settings**. They have the start of a take, the count-in, the metronome and your takes. The sync mark, a screen flash and a click, helps you line up a video from your own camera.
- **Takes:** hold **Record** and tap **Takes** for every take of the song. Takes from version 2.1.0 or before stay in your Live set, but not in this list. **Play** or **Watch** brings one back into the song, and you choose Keep take or Redo again. Under **More** you change its name or delete it. A deleted take is only muted in Live, and **Undo** brings it back.
- **Delete files** appears for the most recently deleted take when Third Hand can identify the files it just moved. Check the name and choose **Cancel** or **Delete permanently**. This removes that take’s camera recording, copied audio, mastered audio, finished video and edit metadata from Third Hand on this PC. It leaves Live clips and files saved elsewhere alone. Afterwards **Undo** can bring back the Live clips only.
- **Band view:** a second QR code gives your band a read-only page with the current section, chords and beat.
- **Songs:** type a title. The recording downloads by itself, joins your open Live set and shows its chords.
- **Sections:** jump between the locators in your Live set, change their order and add chords or notes. Open them from the menu next to the search field on **Songs**, under **Sections of this Live set**. **Saved parts** keeps the sounds for each part of a song, so one tap brings the next part.
- **Panic:** tap it twice, or hold it for a moment. It stops playback, disarms MIDI tracks and sends sustain off and all notes off to the MIDI output chosen for AbletonOSC.
- **Taps and holds:** **Settings** has the whole list.

### Mixer focus

Tap **Focus** in the upper left to give the channels the full width of the screen. The top bar keeps Play, mix controls and Panic within reach. Tap **Exit** or press Escape to bring back the tabs.

### The small keyboard on Stage

On Windows 11 with Microsoft's new MIDI service, the PC hears the keyboards that your tracks use, and Live goes on playing them. There is nothing to set up. Microsoft has brought this service to Windows 11 step by step since February 2026. If the buttons of another controller show up as notes, turn off its **Track** switch in Live's MIDI settings.

Without it a keyboard belongs to one program at a time, and Third Hand never takes yours away from Live. Then the notes come from Live. In Live, open **Settings > Tempo & MIDI** and choose your keyboard as **Input** beside AbletonOSC, once. Your tracks play as before. One keyboard can be chosen there, so with two you see the notes of that one.

Third Hand doesn't keep or send what you play. It only shows it on your phone.

### How transpose works

Third Hand puts one of Live's Pitch effects, named **Third Hand Pitch**, at the start of each sound you arm. It sets the pitch before it arms the next sound. Your own Pitch effects stay as they are, and Drum Racks are never shifted. The key and octaves are saved in your Live set, and for each song on this PC.

- Tap the value twice to reset it.
- Third Hand adds the effect by itself in Live 12.3 or newer. In older versions, put a Pitch effect at the start of each track first.
- MIDI clips on those tracks go through the same effect, so changing the key also changes how they play back.

The phone screen stays on while Third Hand is open. On a normal `http` connection this starts with your first tap. If the network drops, the phone says so within about 10 seconds and reconnects by itself.

## Songs

Open **Songs**, type a title and tap **Get**. Typing mistakes are fine, and a link works too. Third Hand finds the recording, downloads it and puts it into your open Live set. You can play it right away. Its beats and chords follow while Live stands still, and the chart fills by itself. The row shows how far a song is, and a thin line on the **Songs** tab shows a download from everywhere else.

- **Your set keeps playing.** A new song joins on Third Hand's own track, muted, with one silent bar in front. When you tap **Play**, Live takes the song's tempo and bars and starts it. Once the new song is on, Third Hand removes its own track of the song before. It keeps the track if you changed something on it, if you recorded takes to it, if the song is on your open list, or if version 2.1.0 or older put it there.
- **Newest on top.** Every song you type is in one list. Tap a title to read its chords, also while another song plays.
- **Move or delete a song:** hold it. Drag it to another place, or let go for **Other versions** and **Delete from the list**. **Undo** brings it back, and the file stays on this PC.
- **Delete a song everywhere:** open its chart, then the menu at the top, **This song**, and tap **Delete song** twice. It leaves every list, Live and this PC. If you recorded takes to it, Third Hand asks once more, and the takes stay in Live, muted.
- **Short titles.** What uploaders add to a title is left out, and a live or acoustic recording says so below its name. **This song** shows the whole title.
- **Wrong recording?** Hold the song and tap **Other versions** to choose another one. **This song** on its chart has them too.
- Tap **Focus** in the upper left to expand the list or chart. The mini piano and Transpose stay visible, including the notes you hear after transposition. Use **Exit** or Escape to return to the tabs.
- **On a chart** tap **Click** to switch the metronome on or off. Hold **Click** or **Metronome** in Record settings for the same horizontal fader used by Balance. Slide from the handle and tap **Done** to close it. Live shares this level with headphone cues and browser previews. With a computer keyboard, focus Click and press ↑.
- The chart also has **Loop**, **Balance**, **Play**, **Record** and **Camera**. Open the top menu for **My view**, **Practice**, **Correct the chords**, **Recording** and **This song**.
- **Tap a part** to go there. Tap a part or a bar twice, and the song plays from there.
- **Repeat a part:** hold it, and slide over the next ones to take them too. **Loop** does the same for the part you are in. Its bars show above the chords. Drag their two ends, or tap **−** and **+** for one bar less or more. Play repeats them, and Record takes only them. Tap **Loop** again for the whole song.
- **Balance** makes the song louder or quieter while its chart stays open. **Open Mixer** in it leads to all other levels.
- **Practice** changes the tempo and the pitch, and mutes instruments of the recording. Stop the song for a new tempo. A few quick taps add up, and a song that isn't open yet opens first. **Original** brings the tempo back.
- **My view** writes the chords for your instrument or for a capo. It changes nothing in Live.
- **Wrong chord?** Stop the song, hold its bar and choose the right one. **Correct the chords** has the key, the tempo and bar 1 too.
- **If a new song takes a while**, watch the progress label. When its chords are there, **This song** shows how long each step took.
- Chords, key, tempo and sections are estimates, so check them before a gig.
- A saved song opens again without internet, with its chords. Only a new song needs it. When you search and there is none, the page says **No internet**. Tap **Get** all the same: the song waits, and it comes by itself once the PC is online, even if you close Third Hand in between.
- Songs can be up to 12 minutes long, 15 minutes from a link.

The menu next to the search field has the rest: edit the list, make more lists, put all songs into Live at once, and copy a list to a USB drive. Open that drive on another PC with the portable `ThirdHand.exe`. Once a song is copied you can pull the drive out.

### What gets downloaded

New songs need a Windows x64 PC. The first time a phone opens **Songs**, Third Hand gets its download tools by itself, about 170 MB. Muting instruments needs one more file of 136 MB. The first time you turn on the camera, it gets MediaMTX, 29 MB, which takes the live picture of the camera phone. `THIRD-PARTY-NOTICES.txt` lists each part and its license.

Searches go to YouTube, and so does what you type in the song field, for suggestions. You can turn that off on the PC: open **Songs**, the menu, **This PC**, then **Online search**. The audio itself is processed on your PC. Only use audio you have permission to download, because YouTube's terms restrict downloading.

## Filming with a second phone

1. On the phone you play with, tap **Camera** at the bottom of **Stage** and then **Turn on the camera**. The Third Hand window on the PC has the same under **Camera**.
2. Scan the code with the phone that will film. It has to be in the same network as the PC. Over Bluetooth a video needs a long time, so a Wi-Fi or a hotspot is better.
3. An iPhone asks once whether to trust your PC, because the camera page comes from there and not from the internet. The setup page has three steps for that: get a profile, install it, and turn it on in the settings. Without the profile, Safari warns you. Tap **Show Details**, then **visit this website**. Then allow the camera.

From then on, Record films the take as well. The camera's button beside **Record** always says what the next take gets: **Camera ready** once the phone can film, **No camera** while there is none, and **Check camera** when something is wrong. Tap it to see what. If you tap **Record** while no phone can film, Third Hand asks first: **Connect a phone**, **Film with this phone** or **Record sound only**. Sound only stays until a camera is ready or you connect one. If the camera is asleep, choose **Wait for camera**, and tap **Record** again once it is back. If the phone has just connected and is still getting ready, one tap is enough: the take begins by itself once the camera can film. The camera starts first, so the video covers the whole take.

While it records, a small live picture of the camera stands beside **Stop**. Tap it to see it big, and **Close** to go back to the pads. An iPhone needs iOS 16.4 or newer, and the page has to be open in Safari itself. From the Home Screen, some versions of iOS take the camera away.

The camera phone shows in big letters where the take is, so you can read it from your instrument: **READY** with the size it films in, **COUNT-IN**, **REC** with the time, **UPLOADING**, **SAVING TAKE**, **TAKE SAVED**, **EDITING** with the step, **SAVED & READY**, and **RECONNECTING…** while the PC does not answer. With the back camera these letters look away from you. Then the phone you play with says the same.

Open the camera page and wait for **READY**. Third Hand tests a short recording with the selected lens. It aims for smooth video at 30 frames per second and tries smaller sizes when the phone struggles. A steady 720p picture can work better than a jerky 1080p one. The camera page shows the selected resolution. Open **Camera** on the controller or PC for the dimensions and frame rate.

The camera needs a browser that can record compatible MP4 video. Try a current Safari on iPhone or Chrome on Android. Changing between the front and back cameras checks the other lens. The original stays at the selected resolution. The finished portrait video is 1080 × 1920, so a smaller source may look softer.

The video gets to the PC in one of two ways, and Third Hand picks the better one by itself:

- **Live.** The PC writes the video down while the phone films, so all of it is there when the take is over. Third Hand counts on that only after the whole picture has arrived for a few seconds. If the network is gone for more than eight seconds in a take, the video ends there, and Third Hand says so. After a video with a gap, the next one comes in pieces.
- **In pieces.** The phone films by itself and sends the video while it films and afterwards. If the Wi-Fi drops, it films on and sends the rest later, so keep its page open until it says SAVED & READY. In a slow Wi-Fi the picture gets less sharp but none is left out. While the Wi-Fi is gone, the phone's memory holds at least a minute of 4K. After that the video ends early, and Third Hand says so.

The original stays on the PC. Use **Save video** to keep a copy of the finished edit on a phone.

When the recording ends, Third Hand saves the original video and Live audio. Choose one style on either phone to start the edit. To decide later, tap **×** and reopen **Last video**. You can preview the edit before the finished file is ready.

- **Normal** never moves. There is only a short fade at both ends.
- **Downbeats** comes a little closer on the first beat of some bars. Tap it again for other bars.
- **Studied** moves from the first picture on, arrives on a downbeat after about three seconds, follows the phrases of the song and short bursts of notes you play, is closest on the strongest downbeat, and ends as wide as it began.

All moves are slow and go to the middle of the picture, never closer than 1.2 times. The sound, the notes and the bars of this take decide when. Studied follows research on music videos, on zooms that make people feel sick, and on what Instagram says about its ranking. Nobody has measured whether it brings more viewers.

Meanwhile the PC makes the finished video, 1080 x 1920 for a phone screen. A phone that can't show 4K opens that one instead. **Save video** loads it onto the phone you play with, and the phone that filmed gets it by itself: keep its page open, tap **Save video** there, and choose Save Video or the app you post with. If you hear the sound too early or too late, tap **Sound not in time?** and move it. Third Hand remembers that for the next takes.

A progress bar follows the video across tabs. **Cancel edit** stops processing. The original audio and video stay on the PC. **Resume edit** starts processing again. **Auto-Master** makes the sound louder and puts you in front, **Raw** is what Live played. If you change the take in Live afterwards, **Re-capture audio** lets Live play it once more for the new sound.

**×** hides the video bar on that device. Work continues and a message tells you when the video is ready. Reopen **Last video** on the camera phone, above the pads on Stage or in Settings.

The trash icon on either phone starts a four-second countdown for the current finished video. **Undo** on either phone stops it. Keep the initiating page open and connected until the ring fills. Third Hand then permanently deletes only its finished MP4 on the PC. Original footage, recorded sound, Live clips and copies saved elsewhere stay intact. To make another export, open the take in **Takes** and choose **Make video**.

Open `Videos\Third Hand` for the camera recording and the copy of Live's sound. The mastered audio has `master` in its name and the finished video has `cover`. **Delete take** moves the files to **Deleted takes**. **Delete permanently** removes the selected take’s files after you confirm. The Third Hand window shows how much space the folder uses. Filming needs 5 GB free.

Before an offline show, prepare the songs and finish installing the Windows download tools. Test a complete take with the internet disconnected. The final edit waits while Live plays or records and continues after a restart unless you cancelled it.

If the connection slows down, leave the camera page open so the phone can finish sending the video and check timing again. If Third Hand cannot establish timing within one frame, it keeps the originals and skips the finished edit. The phone offers **Save video** only for a finished edit. The PC checks that the audio decodes, contains a signal and runs the length of the edit.

Third Hand records Live's output on a temporary track named Third Hand sound. Separate Third Hand part tracks capture instruments, the song and effects. If Windows locks the recording, Third Hand saves the timing first, releases its temporary tracks when Live stops and retries the copy. If **Live audio unavailable** appears, check the take on the PC. Keep the set open, stop playback and reopen Third Hand to retry a pending copy. The silent camera original stays on the PC.

There is nothing to test by hand. As soon as a phone connects, Third Hand films a second or two with it and checks that the PC can read that film, that Windows lets it save videos, that the disk has room, how fast the Wi-Fi is, and how closely the clocks of phone and PC agree. If something is wrong, the camera's button says **Check camera**, and a tap on it says what to do. It keeps looking, so the warning goes by itself.

We tested filming with Chrome's test picture and a stand-in for Live. An earlier version filmed five minutes in 4K with a real iPhone, with 2 of 9019 pictures missing. This one films in another way, so record one short take before you count on it. Nobody has tried it with a real Live yet.

The camera page uses an encrypted connection with a certificate that your PC makes for itself. It can film, send its videos and load the finished ones, and nothing else. The profile makes an iPhone trust such certificates for addresses in home networks and for the name of your PC, never for a website, and the key for them stays on the PC. To take it back, delete the profile on the iPhone in **Settings**, **General**, **VPN & Device Management**.

If your PC and the phone use Tailscale, turn on MagicDNS and HTTPS Certificates under DNS on its website. Then the camera page needs no profile.

## Connecting a phone

| Connection | Setup |
| :--- | :--- |
| Wi-Fi | Phone and PC are in the same private network. |
| Wi-Fi of the PC | For places without one. It comes by itself, and the Third Hand window shows its code. |
| Hotspot of a phone | Turn it on and connect the PC to it. |
| USB | Turn on USB tethering, on an iPhone Personal Hotspot. |
| Bluetooth | The slowest way. Turn on Bluetooth tethering, on an iPhone Personal Hotspot, and pair the phone with the PC. In Windows 11, open the phone in the Bluetooth settings, click **Join** next to Personal Area Network and choose **Access point**. In Windows 10, click the phone with the right mouse button under Devices and Printers and choose **Connect using**, then **Access point**. |

### Third Hand opens with Live

It runs in the background, so you see no window, and a phone that was here before only needs its page. After you quit Third Hand it stays closed until you open Live again. To turn this off, open **Other ways to connect, and repairs** in the window and choose **Don't open with Live**. A `ThirdHand.exe` that you run without installing doesn't open with Live.

### No Wi-Fi where you play

Then the PC opens a small Wi-Fi of its own as soon as Third Hand starts. It needs no internet, no router and no phone plan, and several phones can be in it.

1. Open Live. Third Hand opens with it, and its window with code 1 of 2 comes by itself if no phone is there yet. If you don't see it, open Third Hand.
2. Scan it with your phone and tap Join. The Wi-Fi is called Third Hand and two more characters.
3. As soon as the phone is in, the window shows code 2 of 2. Scan it too, and Third Hand opens.

**Do it once at home, and you save the time on the stage.** With a phone connected, the window has the button **Get ready for a stage**. It opens the same Wi-Fi beside the one at home. Scan the two codes and keep that page open on the phone, or put it on the home screen. In a place without Wi-Fi the phone can then join by itself, and the page is at the same address.

The Wi-Fi has no internet. If the phone asks about that, stay connected. If the page doesn't open, turn off mobile data on the phone, because some phones prefer it to a Wi-Fi without internet. Your saved songs work, and a new one needs internet on the PC.

A mixer or an audio interface on a cable doesn't stop it. If a network with a router or a phone was there and is gone, Third Hand waits 10 seconds for it to come back. In another network the Wi-Fi goes by itself once phones come in there and nobody has played in it for ten minutes. **Turn off this Wi-Fi** in the window keeps it away in this place, and **Show the code** brings it back. If the PC has another network and the page doesn't open on the phone, click **Page doesn't open?** below the code, or **Use a Wi-Fi of this PC** under **Other ways to connect, and repairs**. **Forget paired devices** gives it a new name and password.

If Wi-Fi is off on the PC, the window has a button that turns it on. The PC also needs a Wi-Fi card that can do this, and not every card can. The window says so then, and the hotspot of your phone is the other way. The hotspot of Windows can't be on at the same time.

### The PC goes into another network

Leave the page open on your phone. If the PC joins another Wi-Fi, for example to download a song, there is nothing to scan again:

- The phone is in the Wi-Fi of the PC, and the PC gets internet from somewhere else. The phone stays where it is.
- The phone is in the new network too, or joins it. The page finds the PC there within a few seconds and goes on with the same tab.
- Your Wi-Fi card can't do both at once, and the phone doesn't know the new network. The PC then tries to bring its own Wi-Fi back for ten minutes.

One scan is needed if the phone has closed the page, in the hotspot of an Android phone the first time, and for the phone that films.

**No QR scanner?** In the Third Hand window on the PC, open **Can't scan? Connect manually**. Type the address in the phone's browser and enter the PIN. The PIN changes each time Third Hand starts, and works while that window is open and for 5 minutes after.

**"No internet connection" bar on Android:** Chrome shows this bar when the phone has no internet, and Third Hand can't hide it. Turning on mobile data should remove it, but in the Wi-Fi of the PC some phones then lose the page.

The controller QR code and PIN give full control, so keep them private. **Forget paired devices** in the pairing window disconnects every phone and makes new codes. The connection is not encrypted by Third Hand. In the Wi-Fi of the PC and in a private Wi-Fi with a password, the Wi-Fi itself encrypts it.

## Your saved rig

Your saved sounds, songs and settings are in `rig_data.json` next to Third Hand. A copy of the last good version is kept as `rig_data.json.bak`. **Export rig** and **Import rig** are in **Settings**, under **More settings**.

## Updates

Third Hand installed with **ThirdHand-Setup.exe** keeps itself up to date:

- **It looks** once a day while it runs, but not while something plays. The first look is a day after you first open its window on the PC. It asks GitHub for the public list of Third Hand releases. Without an answer it tries again an hour later.
- **It downloads** a newer Setup from this project's releases on GitHub. It waits until nothing plays, records or is being prepared and no phone was touched for a minute, and it stops when Live starts to play.
- **It installs** when you quit Third Hand with **Quit** while Live is closed, or when Live has been closed and no phone connected for five minutes. In that second case Third Hand comes back by itself. While Live is open, nothing is installed. With Live closed, **Update now** in the window does it at once.

Before Setup runs, Third Hand compares its size, its SHA-256 and the version inside it with what GitHub lists for that release. Setup then starts the new version once as a test, and replaces the old one only if that works. If an update fails, the version you have stays in use. Third Hand tries the same file once more on another day, and after that its window tells you how to install it yourself. Your rig, songs, lists, recordings and paired phones stay as they are.

This protects you from a damaged or exchanged download. Third Hand trusts this project's GitHub account, so it can't protect you if somebody takes over that account.

If you run a final version, you get only final versions. If you run a beta, you get newer betas until the final version is out.

The portable **ThirdHand.exe** doesn't replace itself. It looks in the same way and shows a link when a newer version is out.

The requests name Third Hand and have no version number, and nothing about you, your PC or your Live set. The download address has the version that is fetched. GitHub sees your internet address, like any website you open.

To turn all of this off, open **Updates itself** in the window on the PC and choose **Turn off**. In a portable copy it is called **Looks for new versions once a day**. Turning it on again looks at once.

Apart from this, Third Hand goes online only for songs: for the download tools, for suggestions while you type, for the songs you get, and to see now and then whether YouTube can be reached. **Online search** on the PC turns that off. Demo mode never goes online.

## Uninstall

Uninstalling removes Third Hand, the download tools, the cache and the phones' pairing keys. Your work stays:

| What | Where |
| :--- | :--- |
| Recordings | `Music\Third Hand` |
| Videos | `Videos\Third Hand` |
| Song list, your chords and lists | `%LOCALAPPDATA%\StageRig\library` |
| Saved rig | `rig_data.json` in the Third Hand folder |
| Lists you took along | `Third Hand Setlists` on the drive or in Documents |

If you used version 2.0 or older, the first two and the last one can still be called StageRig, and so can the folder of an installed copy. Third Hand goes on using them.

Delete those folders yourself if you want everything gone. With the portable version, delete `ThirdHand.exe` and the folders above.

## AbletonOSC and older versions

Third Hand installs its AbletonOSC script in your User Library. If you have changed that script yourself, Third Hand leaves it alone until you choose Repair, and then it keeps a backup. If Ableton Live is open during an update, Third Hand asks you to close it and then finishes the update.

**Coming from 2.0, when this was called StageRig:** 2.0 can't install this version by itself, because the name of the file changed. Run ThirdHand-Setup.exe once. It replaces the old program and its shortcuts, and keeps your rig, songs, recordings, pairing and settings. With the portable version, put `ThirdHand.exe` into the folder of `StageRig.exe` and delete the old file. Third Hand still recognises the tracks and effects that 2.0 made in your Live sets. If you pinned StageRig to the taskbar or made your own shortcut, make it again. If you once allowed `StageRig.exe` in Windows Security, allow `ThirdHand.exe` there too.

**From the portable version to Setup:** the first install looks beside Setup, on your Desktop and in Downloads, and starts with the rig and the paired phones of the portable copy. That copy stays as it is. If it is somewhere else, use **Export rig** there and **Import rig** in the installed one.

**Coming from version 1:** run Setup. It quits the old copy, looks for it beside Setup, on your Desktop and in Downloads, and brings your saved rig along. The old EXE is renamed to `StageRig.exe.bak`. If you kept version 1 in another folder, move Setup into that folder first.
