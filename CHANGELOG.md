# Changelog

## Not released yet

### 3.0 beta 4
- Drag from anywhere on the Balance, Click and Mixer sliders. A stray tap leaves the level unchanged.
- The PC saves the take before editing. Start Normal, Downbeats or Studied from either phone, or close the bar and decide later.
- Closing the bar keeps progress running. Cancel edit keeps the originals. Trash deletes only the finished video after four seconds, with Undo on either phone.
- Installer approval applies to local phone connections. An installed app no longer asks automatically on launch.

### New
- Third Hand opens by itself when you open Live, in the background. If there is no network and no phone finds the PC, the window
  with the code comes by itself too. One click in the window turns this off.
- Another program has the connection that Third Hand uses? Third Hand takes the next free one by itself, and its window and
  its icon find it there. So does the camera.
- No Wi-Fi where you play? The window shows the code for your phone all the same, as soon as you open Third Hand. The PC makes
  its own Wi-Fi for it, without internet or router. The first code brings the phone into it, and the second one opens Third
  Hand. If Wi-Fi is off on the PC, one click turns it on. **Get ready for a stage** lets the phone join it once at home.
- The PC goes into another network, for example to get a new song? The page on your phone finds it there by itself, with the
  same tab and without another scan. The PC's own Wi-Fi stays for a phone that has no other way in.
- Only a new song needs the internet, and only the search says so when there is none. Tap **Get** all the same: the song
  comes by itself once the PC is online, also after a restart. Saved songs play and show their chords without it.
- A new song plays as soon as it is downloaded. Its beats, chords and parts follow while you already hear it, and a song that
  hangs never holds up the next one.
- New networks hear the chords. Where nobody plays there is a long dash, never a question mark.
- Third Hand looks once at what the PC can do and uses it for new songs and for videos. While Live plays or records, heavy
  work waits.
- Every channel of the Mixer has its own dB meter, left and right, on the same scale as its fader. It is green, yellow from
  -6 dB and red from 0 dB.
- **Reverb** and **Delay**, the first two sends of your set, are knobs in every channel of the Mixer.
- Tap any **Play** button twice, and the song starts from the beginning. The Mixer has Play too.
- Hold a sound on **Stage** to move or rename it. The same goes for a channel's name in the Mixer, a saved sound and a song. Your
  order stays on the PC and changes nothing in Live.
- A small keyboard on **Stage** shows the notes you press, the name of the chord and the key, while you play. With the new MIDI
  service of Windows 11 the PC hears your keyboard beside Live, and Live keeps it. On an older Windows, choose your keyboard
  once as **Input** beside AbletonOSC in Live's settings.
- **Stage** has a full screen of its own: only your sounds with their octaves, Transpose, Layer and Panic. It is apart from the
  full screen of the whole app, so each of them stays until you end it.
- **Reset** in the Mixer brings every channel back to normal. It asks first, and one **Undo** brings the levels back. Tap a fader
  twice for 0 dB, or three times for its whole channel.
- Hold **Solo**, **Mute** or **Layer**, and it counts only until you let go.
- On a chart, hold a part to repeat it, and tap a part or a bar twice to play from there.
- **Settings** has a list of all taps and holds.
- Hold a channel's name in the Mixer, let go and tap others. Then one fader moves them all, and the balance between them stays.
- **Undo** and **Redo** in the Mixer are Live's own, for every change in your set.
- **Auto Write** in the Mixer lets Live write your moves while it records. It is off at first, so a fader only changes the
  level. **Re-enable automation** stands beside it, and each channel has pan.
- **Delete track** in the Mixer and **Delete song** under **This song** on a chart. Both ask first. Hold a song to delete it from
  the list only, and **Undo** brings it back.
- Takes work in Live's Session view too. Redo deletes the last take of every armed track and starts with the count-in again.
- The finished video comes with two sounds. **Auto-Master** is as loud as other videos and puts you in front, **Raw** is what
  Live played, and one tap changes between them. **Re-capture audio** records the sound again if you changed the take.
- The camera phone shows in big letters where the take is, from READY and COUNT-IN to SAVED & READY, so you can read it from
  your instrument.
- The camera phone sends its picture live when the network is good enough, and the video is there right after the take.
  Otherwise it sends it in pieces as before. Third Hand picks the way by itself.
- An iPhone that films gets Third Hand's own certificate in three steps, and Safari warns no more. Android phones see their own
  words there.
- The camera's button always says what the next take gets: **Camera ready**, **No camera**, **Check camera** or **Sound only**. If no
  phone can film when you tap Record, a sheet asks first: connect a phone, film with this phone, or record sound only.
- While a take is filmed, a small live picture of the camera stands beside **Stop**. A tap makes it big, and Stop stays in reach.
- Third Hand checks a phone by itself as soon as it connects: whether the PC can read its video and save it, how fast the Wi-Fi is, and
  how closely the clocks agree. The camera test and its button are gone. If you tap Record while the phone still gets ready, the take
  begins by itself once it can film.
- See on your own phone what the camera phone sees, and switch between its front and back camera. Tap the camera's button.
- The camera phone stays on its stand. After a call, another app, a changed setting or another phone that filmed for a while, it is the
  camera again by itself, without a tap there.
- A finished video needs much less time on a PC without a graphics card that can help: 15 seconds instead of 52 for 30 seconds of 4K.
- **Takes** in the settings of Record lists every take of the song. Play or watch one again, change its edit, give it a name, or
  delete it and undo that. The videos stay with their takes. Takes from before this version stay in your Live set, but not
  in this list.
- Play, Record and the camera are on **Stage** too. There they take the whole song. The camera's button says Ready, or Check
  when something is wrong.
- **Practice** on a chart slows a song down with one tap, also a song that isn't open yet. Quick taps add up.
- Record works while a part loops. Stop is on every tab while something plays.
- One line says what stands in the way of the next take, and how far its video is.

### Changed
- The camera of the demo films sharp hands that play the chords you see, in place of a small blurry picture. On a PC, a Mac or
  Linux the demo needs nothing but Python, and the README shows how to start it.
- Windows asks for administrator rights once, at the end of the first install, for everything that a phone needs. Whoever comes
  from an older version gets that one question when Third Hand opens. It no longer comes when you turn on the camera.
- An installed Third Hand opens faster, because it no longer unpacks itself at every start.
- On **Stage** the sounds have the room. Layer, Queue, your saved sounds, Play, Record and the camera share one line below them.
  Transpose is in the top bar of every tab, and each octave above its sounds.
- **Songs** shows a list with one button per song. A chart has its parts, its chords and one line with Loop, Click, Balance, Play,
  Record and the camera. Everything else is in one menu with five names: My view, Practice, Correct the chords, Recording and
  This song.
- Every channel of the Mixer has its fader, Solo and Mute. **Pan / FX** opens the rest inside that channel, with further
  sends and the parameters of a sound, and nothing else on the page moves away.
- There is one mixer, the **Mixer** tab. **Balance** takes the place of Levels in the song chart: the level of the song's own
  track in a small box beside its button, while the chord stays in sight. **Open Mixer** leads to everything else.
- The parts of a song stand above its chords. Tap one to go there. While a part repeats, its bars show above the chords: drag
  its two ends, or take one bar more or less. Play repeats them, and Record takes only them.
- Panic is one small button on every screen. It takes a second tap, or holding it for a moment, so a slip never stops the
  music.
- Main in the Mixer locks again after a minute without a touch.
- While a song plays, another song asks "Switch?", a bar "Jump?" and Back to start "Restart?", so a stray tap can't cut it off.
  Two quick taps on another song's Play mean yes.
- A solo shows on the Mixer tab from everywhere, and a tap there takes you to it. The Mixer says which sounds are on, and a chart
  says when a part loops or an instrument of the recording is off.
- Before a song plays, its chart shows the chord it starts with.
- Song titles are short and stay in one line. What uploaders add to them, like "(Official Music Video)" or "[Lyrics]", is left
  out, and a live or acoustic recording says so in the line below. **This song** on its chart shows the whole title, and files keep it.
- Whatever deletes something asks in its own place: "Delete?", and a second tap does it. No box and no bar of the browser comes
  up any more, so Panic and Stop always work.
- An empty list can be renamed and deleted.
- Chords have real signs, B♭, F♯, C° and Bø, drawn by a small font of Third Hand, so they look the same on every phone.
- The Mixer writes long names on two lines, so sounds with similar names can be told apart.
- A saved set of sounds with a long name takes two lines and hides nothing behind it.
- Messages use everyday words, and say what to do.
- Third Hand removes its own track of the song before, once the new one is on. A track you changed stays, and so does every
  song that an older version put into your set.

### Fixed
- On a PC where Third Hand or its Setup once ran as administrator, Windows could close the AbletonOSC folder to everyone else, so
  Live never saw the script. New folders stay open to Live. For a closed one the window says so, and **Repair** opens it again.
- When Live is open and Third Hand hears nothing from it, the window says what to do: choose AbletonOSC in Live, close Live and
  open it again, or close another program that is in the way. Before, it only said that it waits for Live.
- The button that opens Live opens the one you used last, and goes away while Live is open.
- **Close and reopen Live** does what an update or a first install needs, with one click. Live asks about your set first.
- **Open Live's settings** brings you to the place where AbletonOSC is chosen, and the window shows how the row has to look.
- Third Hand finds Live in any folder, and also one that you install or open for the first time while Third Hand runs. Before, it
  looked only in the usual folders, and only once at its own start.
- If Third Hand's part in Live can't start, AbletonOSC still answers and the window can say why.
- The code for a phone is there at every start, also with Live closed and after Third Hand was ended in the Task Manager. In the
  PC's own Wi-Fi every further phone gets the first code too.
- Solo, Mute and **Pan / FX** in the Mixer have the same size, and **Unlock** of Main no longer lies over another button.
- An icon on the taskbar, or a window that comes back after a restart, showed an error about 127.0.0.1 when Third Hand wasn't
  running. Now that window opens Third Hand and goes on by itself. The browser asks once whether it may.
- "No Wi-Fi" shows only when there is none. The way to the phones and the way to the internet are looked at separately.
- After an update, Third Hand finishes as soon as you close Live, so you can open it again at once. The window on the PC says
  clearly when it waits for that.
- The key you moved stays when Third Hand starts beside an open Live set.
- Setup brings along the rig and the paired phones of a portable copy next to it, on the Desktop or in Downloads.
- The band page loads itself again after an update.
- Muting drums or vocals works on a PC with little free memory. It needs about 1 GB instead of 4.7 GB then and takes
  longer. What is done is kept if it stops.
- With a phone's larger text, Balance and the menu of a chart stay in reach while the song plays, and what they open comes into
  sight.
- A double tap on Stop starts nothing and changes no sound.
- Let go of a fader, a knob, Pan or the bars of a part while your finger still moves, and tap Mute or anything else right after:
  that tap counts.
- Muting an instrument or changing the pitch closes nothing, and keeps the chosen part and the capo, on the band page too.
- While a part repeats, "Up next" shows the chord it goes back to, on the band page too. Before, it named the chord
  behind the part.
- On slow Wi-Fi Stop works at once, and without a connection it says that it did not arrive.
- Panic no longer says that all sounds are off when Live doesn't answer.
- A song title you typed stays in the field when it didn't reach the PC.
- The chart keeps its place when you close its menu, Balance or a chord you corrected.
- A mute that is cancelled or fails is no longer shown as done.
- Reading another chart while a song plays can no longer stop that song with Record.
- A tap beside a dialog keeps the notes you typed, and Panic works there too.
- With large text on the phone the current chord and the count-in stay on the screen, also when you hold the phone sideways.
- The current chord no longer jumps on a phone when you tap Play or when the connection drops.
- On a small phone every button of the video is in reach.
- In the list of songs, Record takes the whole song. It took the part that was chosen on a chart before, without saying so.
- Eight sounds fit a small phone that is held sideways.
- A question mark no longer stands for a chord. A bar without one shows a long dash, and N.C. in the exported sheets.
- The count-in names the first chord and section of the part you record.
- Without a connection the Mixer says so, and Panic says when it did not reach the PC.
- While you hold a fader, a tap with another finger works: Mute, Stop and Panic too.
- Settings opens at once. It waited for Live's answer before, and could open late over what you did next.
- On a phone a button no longer looks pressed after you let it go.
- Pulling down on the pads or the chords no longer loads the page again.
- The phone's keyboard no longer corrects the chords and keys you type.
- In the light colours Play and Get in the list and the song's track in the Mixer are easier to read.
- Panic, or opening another tab, also takes back a Record or Play that still waits for its song to open.
- A tap that can't do anything yet says why: a sound that is already on, a bar of a song that isn't playing, and the
  practice tempo while a take waits.
- Where a part repeats, the chart goes back with the music and no longer shows the bar behind it for a moment.
- Stop works right after the count-in.
- Every control has its own name for a screen reader, with the channel it belongs to. It also says when a song is ready
  and when the connection is lost or back.
- Messages stay long enough to read and no longer cover Stop.
- With a keyboard or a screen reader you stay at the control you used. The chart is one stop, and the arrow keys walk
  through its bars.
- Takes that were split, copied or renamed in Live keep their place, and so do their videos.
- After Redo only one take is heard, also if the new one is shorter, on another instrument or empty.
- A song with more than 60 takes shows the latest ones, and no song loses its takes to another one.
- A take keeps its video when the PC's disk is full, and Undo never lays an old video over a new one. A video you deleted
  by hand is no trouble.
- Songs load again with more than 230 prepared songs in one Live set.
- The list of takes says "In the song" only for a take you can hear. If a take can't be opened, every tap says why.
- A cancelled Redo brings the earlier video back, and a late upload never replaces a newer one.
- The dB values below 0 dB were wrong.

## v2.1.0

StageRig is now called Third Hand. The app does the same as 2.0.

- If you have 2.0, download ThirdHand-Setup.exe and run it once. 2.0 can't install this version by itself, because the
  name of the file changed. Later versions install themselves again.
- Setup replaces the old program and its shortcuts. Your rig, songs, lists, recordings, videos and paired phones stay.
- A shortcut you pinned or made yourself has to be made again. If you allowed StageRig.exe in Windows Security, allow
  ThirdHand.exe there too.
- Folders that are named StageRig keep that name and stay in use. A new PC gets folders named Third Hand.
- Tracks and Pitch effects that 2.0 made in your Live sets are still recognised.

## v2.0.0

### New
- Windows installer. It upgrades version 1, keeps your rig and needs no administrator rights.
- The window on the PC shows the three steps in Live until it is connected. They are needed once.
- **StageRig demo** in the Start menu, to try everything without Live.
- Jump between Live's locators from the phone, with your own order and chord notes.
- Read-only band view with its own QR code.
- Pairing with an address and a 6-digit PIN, for phones that can't scan.
- One-tap recording. A take starts at the beginning of the song unless you choose the playhead, stops at the end of
  the song or when you press Stop, and plays back with Keep or Redo. Redo keeps the earlier take. After Keep, Play
  starts with the take. An optional sync flash and click help line up video.
- Film your takes with a second phone. One tap on Record starts its camera and then Live. The video comes to the PC
  while you play, and Live's own sound of the take is saved next to it. A break in the Wi-Fi loses nothing. Nothing to
  install on the phone. The StageRig window on the PC has a camera test.
- The camera films in 4K at 30 pictures a second. A phone that can't films in Full HD and says so. In a slow Wi-Fi the
  picture gets less sharp, and no picture is left out.
- Watch the take on your phone right after Stop, with Live's sound, and choose one of three edits: Normal with only a
  short fade, Downbeats with a gentle zoom on some first beats, or Studied, which follows the phrases of the song.
  The PC makes a finished 1080 x 1920 video of it to save on your phone.
- Record only a part of a song: tap a section, or the first and the last bar. The take stops there by itself.
- Turn on, test and turn off the camera from the phone you play with. It shows the code for the camera phone too.
- The phone follows Live: levels, sends, mute, solo and rack controls changed in Live show at once.
- Metronome switch and Back to start, under Options on the Songs tab.
- Send sliders show the names of your return tracks.
- Transpose for all keyboards together, from the top bar. It carries over when you change sounds.
- Octave control for each keyboard.
- Patch queue, with Space or pedal trigger.
- Snapshots also save sends and rack macros.
- Rig export and import, and a demo mode that needs no Ableton.
- Songs tab: type a title, also with typing mistakes, or paste a link. The recording downloads by itself with a live
  status, joins your open Live set while it plays, and shows its chords. Play starts it with its own tempo and bars.
- Mute instruments, change key or tempo and correct chords by hand. The band view shows the chart.
- Saved songs open without internet. A list travels on a USB drive and opens with the portable version.
- One list of songs, newest on top. Make more lists on the phone, and move or take out songs. Undo takes changes back.
- The PC gets its download tools by itself, about 150 MB, plus 136 MB for muting instruments. Searches go to YouTube.
- StageRig installed with Setup updates itself when Live is closed and no phone is connected, or when you quit. It
  looks once a day, never while you play, and you can turn it off in its window on the PC. The portable copy shows
  a link.
- Uninstalling removes downloads, caches and pairing keys. Your recordings, songs, chords, lists and rig stay.

### Changed
- Phones must scan a pairing code. Version 1 let any device on the network take control.
- Faders move only after your finger crosses the current value.
- Rack parameters open only from their button in the Mixer, and have a Close button.
- The full-screen button is always visible, also while the phone reconnects.
- Pads show only the sound's name and state. Layer and Queue moved to the bottom of Stage.
- The firewall rule covers the local network only.

### Fixed
- StageRig could crash on Windows while checking which system it runs on. Version 1 has this bug too.
- A saved rig that was locked or damaged at startup could be overwritten by an empty one. Version 1 has this bug too.
- Failed saves now show a message.
- Phone screens stay on over a normal `http` connection.
- Phones notice a network that goes silent, and reconnect.
- Snapshots restore rack macros after transpose adds a Pitch effect.
- Updating AbletonOSC while Live is open no longer fails with "Access denied". StageRig asks you to close Live, then finishes.
- Mixer strips fit on phones held sideways.
- Parameters show the instrument when a MIDI effect comes before it.
- Setup quits a running StageRig before replacing it.
- The band view shows four bars in a row again instead of one.

### If you used beta 3
- Cover Studio is now part of the Songs tab. Its tools download once more by themselves, and your rig and pairing stay.
- Recordings that Cover Studio made stay in `Music\StageRig`. They don't appear in the song list.

### If you used beta 1 or 2
- Those versions could leave a Pitch effect that isn't at 0 on your tracks. StageRig now treats it as yours. Set it to 0 or delete it, or that sound will be shifted twice.
- Close Live before you update, because the script inside Live has changed.

## v1.0.0 — Initial Stage-Ready Release
- **Standalone Windows Build (`StageRig.exe`):** Bundles Python 3.13, offline Space Grotesk + IBM Plex Mono fonts, and offline `AbletonOSC` auto-installer into one 8.14 MB executable.
- **Zero-Hardcode Auto-Mapping:** Dynamically groups Ableton Live MIDI tracks by controller input and channel splits; auto-remaps within ~3 seconds on `.als` project switches.
- **Push-First Low Latency:** Dedicated UDP OSC reader thread + Server-Sent Events (`/api/events`) with sustain-safe arming and zero HTTP polling pileups.
- **Zero-Wi-Fi Transports:** Offline ISO 18004 SVG QR pairing hub (`/connect`) with **Bluetooth PAN** default, Mobile Hotspot, USB Tethering/ADB, and Wi-Fi LAN.
- **Universal Phone PWA:** Strict ES2017 client with iOS Safari wake recovery, Dark Console & Daylight Aluminum polarity themes (8/8 WCAG AA/AAA verified), vertical touch faders, device macros, and Setlist stepping.
