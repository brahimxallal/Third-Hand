"""A small Wi-Fi that this PC opens itself, for places without one. It has no internet and needs none.

Windows lets a program do that with Wi-Fi Direct: the PC owns the group, and with its "legacy settings" ordinary phones join it by name and
password, like any other Wi-Fi. Windows gives them their addresses. It lasts as long as this program holds it.
https://learn.microsoft.com/samples/microsoft/windows-classic-samples/wifi-direct-legacy/"""

import contextlib
import functools
import json
import math
import os
import re
import secrets
import threading
import time

from connectivity import has_wifi_card

LETTERS = "abcdefghjkmnpqrstuvwxyz23456789"  # Nobody mixes up a 1 with an l, or a 0 with an O.
# What the player reads if it doesn't work.
WHY = {
    "none": "This PC has no Wi-Fi of its own. Use the hotspot of your phone instead.",
    "off": "Wi-Fi is turned off on this PC.",
    "locked": "Third Hand can't turn on the Wi-Fi of this PC. Turn it on in the settings of Windows.",
    "busy": "Something else is using the Wi-Fi card, usually the hotspot of Windows. Turn that off, then try again.",
    "failed": "This PC can't open a Wi-Fi. Use the hotspot of your phone instead.",
    "missing": "A part of Third Hand is missing. Install Third Hand again. Your saved rig stays.",
}


def _word(length):
    return "".join(secrets.choice(LETTERS) for _ in range(length))


def turn_on():
    """Turns on the Wi-Fi card of this PC, as the button in the taskbar does. False: Windows doesn't let us, or there is none.
    https://learn.microsoft.com/uwp/api/windows.devices.radios.radio"""
    import winrt.windows.devices.radios as radios

    yes, cards = radios.RadioAccessStatus.ALLOWED, [card for card in radios.Radio.get_radios_async().get() if card.kind == radios.RadioKind.WI_FI]
    return (bool(cards) and radios.Radio.request_access_async().get() == yes
            and any([card.set_state_async(radios.RadioState.ON).get() == yes for card in cards]))


class WindowsWifi:
    """The Wi-Fi as Windows opens it. told gets "on", a word of WHY, "joined" or "left", from threads of Windows."""

    def __init__(self, name, password, told):
        import winrt.windows.devices.wifidirect as direct  # Only Windows has it.
        from winrt.windows.security.credentials import PasswordCredential

        self._direct, self._told, self._phones, self._lock = direct, told, {}, threading.Lock()
        self._over, self._deaf = False, []  # What makes Windows forget who listens here. Otherwise the two hold each other for ever.
        door, self._sign = direct.WiFiDirectConnectionListener(), direct.WiFiDirectAdvertisementPublisher()
        try:
            self._deaf.append(functools.partial(door.remove_connection_requested, door.add_connection_requested(self._asked)))
            self._deaf.append(functools.partial(self._sign.remove_status_changed, self._sign.add_status_changed(self._changed)))
            what, key = self._sign.advertisement, PasswordCredential()
            what.is_autonomous_group_owner_enabled = True  # The Wi-Fi is there before the first phone is.
            phones, key.password = what.legacy_settings, password
            phones.is_enabled, phones.ssid, phones.passphrase = True, name, key
            self._sign.start()
        except BaseException:
            self.close()
            raise

    def _changed(self, _, news):
        status, error = self._direct.WiFiDirectAdvertisementPublisherStatus, self._direct.WiFiDirectError
        if news.status == status.STARTED:
            self._told("on")
        elif news.status in (status.ABORTED, status.STOPPED):
            self._told({error.RADIO_NOT_AVAILABLE: "off", error.RESOURCE_IN_USE: "busy"}.get(news.error, "failed"))

    def _asked(self, _, news):
        threading.Thread(target=self._let_in, args=(news.get_connection_request(),), name="own-wifi-phone", daemon=True).start()

    def _let_in(self, request):
        """The phone knew the password. Windows still throws it out after a while if nobody asks for it here and holds it."""
        try:
            who = request.device_information.id
            phone = self._direct.WiFiDirectDevice.from_id_async(who).get()
        except OSError:
            phone = None
        if phone is None:
            with contextlib.suppress(OSError):
                request.close()  # That is a no, and the phone may ask again.
            return
        deaf = functools.partial(phone.remove_connection_status_changed,
                                 phone.add_connection_status_changed(functools.partial(self._left, who, phone)))
        with self._lock:
            over, before = self._over, self._phones.get(who)
            if not over:
                self._phones[who] = phone, deaf
        if over:  # The Wi-Fi ended while the phone came in.
            self._end(deaf, phone.close)
            return
        if before:  # Only its old listener goes. Closing the phone would throw it out again.
            self._end(before[1])
        else:
            self._told("joined")
        self._left(who, phone)  # It could have gone meanwhile.

    def _left(self, who, phone, *_):
        if phone.connection_status == self._direct.WiFiDirectConnectionStatus.CONNECTED:
            return
        with self._lock:
            held, deaf = self._phones.get(who, (None, None))
            if held is not phone:  # It is back already, or this was said before.
                return
            del self._phones[who]
        self._end(deaf)
        self._told("left")

    def close(self):
        with self._lock:
            self._over, phones, self._phones = True, list(self._phones.values()), {}
        self._end(*self._deaf, *(end for phone, deaf in phones for end in (deaf, phone.close)), self._sign.stop)

    @staticmethod
    def _end(*parts):
        """Everything is let go, also if one part of it complains."""
        for end in parts:
            with contextlib.suppress(OSError):
                end()


class OwnWifi:
    """Opens it by itself in a place where phones have no other way to this PC, and anywhere on a click."""

    PATIENCE = 20  # Seconds for Windows to say whether it works.
    PAUSE = 2  # Seconds between two looks at the other ways.
    # Seconds without any way until it opens by itself. When Third Hand starts it takes none: nobody on a stage wants to wait.
    ALONE = 10  # After another way was there. That one often comes back.
    WAKE = 5  # After the PC has slept. This can be another place, or its usual Wi-Fi takes a moment.
    SLEPT = 60  # Seconds between two looks that mean the PC has slept.
    AGAIN, SOON = 30, 5  # Seconds until it is tried again by itself, and when only the Wi-Fi card is off.
    FRESH = 15  # Seconds after the start. If somebody ended Third Hand in the Task Manager, Windows may still hold the Wi-Fi of that one.
    TRIES, MOMENT = 8, 1  # How often, and after how many seconds, a card is tried that was just turned on.
    GLANCE = 10  # Seconds since the window asked. Then somebody has it open and wants the code.
    COMES = 20  # Seconds in which a phone that knows it is back by itself.
    REST = 600  # Seconds that one in which somebody played stays beside another network. Between two songs a phone sleeps.
    LAST = 3  # Seconds that Third Hand waits at its end. What a card doesn't let go until then ends with the program.

    def __init__(self, path, log, ways, plays, elsewhere, make=WindowsWifi, card=has_wifi_card, clock=time.monotonic, radio=turn_on):
        """path: where name and password are kept, so that phones know it again. ways: ConnectivityMonitor.likely. plays: whether
        somebody plays in it now. elsewhere: ConnectivityMonitor.knows_way."""
        self._path, self._log, self._ways, self._plays, self._elsewhere = path, log, ways, plays, elsewhere
        self._make, self._card, self.clock, self._radio = make, card, clock, radio
        self.name = self.password = self.why = ""
        self.state, self.phones, self.known = "off", 0, False  # Or "starting", or "on". known: a phone was in it, so it knows the password.
        self._no = False  # He turned it off. That counts until another way was there: at home it says nothing about the next stage.
        self._wifi, self._turn, self._by_itself, self._alone, self._again, self._kept = None, 0, False, None, 0.0, ""
        self._wait, self._looked = 0, clock()  # Seconds that it waits for another way, and the last look.
        self._began = self._looked
        self._played = self._shown = -math.inf  # When somebody last played in it, and when the window last asked.
        self._guest, self._ended = False, -math.inf  # Whether a phone was in it since it was opened, and when Windows ended it.
        self._new = True  # Nobody was here with a phone or the window since Third Hand started or the PC woke up.
        self._one, self._count = threading.Lock(), threading.RLock()  # One change at a time, and what Windows says meanwhile.
        self._said, self._closed, self._wake, self._noted = threading.Event(), threading.Event(), threading.Event(), set()

    def start(self):
        try:
            kept = json.loads(self._path.read_text(encoding="ascii"))
            if re.fullmatch(r"Third Hand [A-Z2-9]{2}", kept["name"]) and re.fullmatch(r"[a-z2-9]{12}", kept["password"]):
                self.name, self.password, self.known = kept["name"], kept["password"], kept.get("known") is True
                self._kept = self.name
            else:
                self._log("own-wifi-renewed", level="warn", reason="the saved file is damaged")
        except FileNotFoundError:
            pass  # Nobody has used it yet.
        except (OSError, ValueError, TypeError, KeyError) as error:
            self._log("own-wifi-renewed", level="warn", reason=type(error).__name__)  # Its message could name the password.
        threading.Thread(target=self._watch, name="own-wifi", daemon=True).start()

    def close(self):
        for event in (self._closed, self._wake, self._said):  # Nobody waits for Windows any more.
            event.set()
        last = threading.Thread(target=self._end, name="own-wifi-end", daemon=True)
        last.start()
        last.join(self.LAST)

    def _end(self):
        with self._one:
            self._drop()

    def page(self):
        """What the window on this PC shows. Nobody else may see it, because the password is in it. None: there is no Wi-Fi card."""
        before, self._shown, state, self._new = self._shown, self.clock(), self.state, False
        if state == "off" and not self._card():
            return None
        if self._shown - before > self.GLANCE:
            self._wake.set()  # Somebody has just opened the window.
        on = state == "on"
        return {"on": on, "starting": state == "starting" and not self.why, "soon": state == "off" and not self._no and not self.why,
                "known": self.known,
                "name": self.name if on else "", "password": self.password if on else "",
                "phones": self.phones, "reason": self.why, "why": WHY.get(self.why, "")}

    def calls(self):
        """Whether the window with the code should come by itself: once in a new place, if phones have no other way there."""
        waits = self.COMES if self.known else self.ALONE
        if not self._new or self._alone is None or self.clock() - self._alone < waits or not self._card():
            return False
        self._new = False
        return True

    def settle(self):
        """Somebody is here already, with a phone or without one."""
        self._new = False

    def code(self):
        """What a phone's camera has to read to join. Nothing in name and password needs a backslash."""
        return f"WIFI:T:WPA;S:{self.name};P:{self.password};;"

    def open(self, by_itself=False):
        """Returns "" as soon as phones can join, or what is in the way, a word of WHY."""
        with self._one:
            if self.state == "on":
                self._by_itself = self._by_itself and by_itself
                return ""
            if not self.name:
                self._new_key()
            if not by_itself:
                self.why = ""  # Until then the window goes on showing why it didn't work by itself.
            self._try()
            if self.why == "off" and not by_itself:  # What somebody turned off is turned on by a click, and never by itself.
                self._turn_on()
            if self.state != "on":
                return self.why or "failed"
            # A click makes it stay only beside a network through which no phone comes in.
            ready = self._elsewhere()
            self._by_itself, self._no = by_itself or ready or self._alone is not None, False
            if ready:  # For a stage. Now somebody goes and gets the phone.
                self._played = self.clock()
            if self._kept != self.name:
                self._remember()
            return ""

    def _try(self):
        self._drop()  # One that Windows has ended.
        self.state = "starting"
        self._said.clear()
        told = functools.partial(self._told, self._turn)
        try:
            self._wifi = self._make(self.name, self.password, told)
            if not self._said.wait(self.PATIENCE):
                told("failed")
        except Exception as error:  # Windows has many of them, and for the player each one means the same.
            self._note("own-wifi-error", f"{type(error).__name__}: {error}")
            told("missing" if isinstance(error, ImportError) else "failed")
        if self.state != "on":
            self._drop()

    def _turn_on(self):
        try:
            on = self._radio()
        except Exception as error:
            on = False
            self._note("own-wifi-error", f"{type(error).__name__}: {error}")
        for _ in range(self.TRIES if on else 0):
            self.state, self.why = "starting", ""
            self._closed.wait(self.MOMENT)
            self._try()
            if self.why != "off":
                return
        self.why = "locked"

    def shut(self):
        """By hand. In this place it doesn't come by itself any more."""
        with self._one:
            self._drop()
            self.why, self._no, self._guest, self._new = "", True, False, False
        self._note("own-wifi", "turned off")

    def forget(self):
        """A new name and a new password. Who knew the old one stays outside."""
        with self._one:
            if not self.name:
                return
            on, by_itself = self.state == "on", self._by_itself
            self._drop()
            self._new_key()
            self.known = self._guest = False
            self._remember()
        if on:
            self.open(by_itself)

    def look(self):
        """Opens it where phones have had no other way for a while, if the window is open or a phone knows it. One that came like this
        goes as soon as nobody needs it. Beside another network it stays or comes back for a phone that was in it, until phones come in there."""
        kinds = self._ways()
        others = any(kind != "hotspot" or self.state != "on" for kind in kinds)
        now, before = self.clock(), self._looked
        self._looked = now
        if self.state == "on" and self._plays():
            self._played = now
        if others:
            self._alone, self._wait, self._new = None, self.ALONE, False
            if any(kind != "hotspot" for kind in kinds):  # Windows still lists the address of this one for a moment after a no.
                self._no = False
        elif self._alone is None or now - before > self.SLEPT:
            self._new = self._new or now - before > self.SLEPT
            self._alone, self._wait = now, self.WAKE if now - before > self.SLEPT else self._wait
        waits = self._guest and not self._elsewhere()  # A phone would stay behind.
        if self.state == "on":
            needed = waits if others else self.known or now - self._shown < self.REST
            if self._by_itself and not needed and now - self._played >= self.REST:
                with self._one:
                    self._drop()
                    self._guest = False
                self._note("own-wifi", "not needed any more")
        elif self.state == "off" and now >= self._again and (
                waits and self.ALONE <= now - self._ended <= self.REST if others else
                not self._no and (self.known or now - self._shown < self.GLANCE) and now - self._alone >= self._wait):
            if not self._card() or self.open(by_itself=True):
                held = self.why == "busy" and now - self._began < self.FRESH
                self._again = now + (self.PAUSE if held else self.SOON if self.why == "off" else self.AGAIN)
                if held:
                    self.why = ""  # Nothing that he has to put right.

    def _watch(self):
        while not self._closed.is_set():
            try:
                self.look()
            except Exception as error:  # Nothing may end this thread.
                self._note("own-wifi-error", f"{type(error).__name__}: {error}")
            self._wake.wait(self.PAUSE)
            if not self._closed.is_set():
                self._wake.clear()

    def _new_key(self):
        self.name, self.password = "Third Hand " + _word(2).upper(), _word(12)

    def _remember(self):
        part = self._path.with_suffix(".tmp")
        with self._count:
            try:
                with open(part, "w", encoding="ascii", opener=lambda p, f: os.open(p, f, 0o600)) as out:
                    json.dump({"name": self.name, "password": self.password, "known": self.known}, out)
                os.replace(part, self._path)
                self._kept = self.name
            except OSError as error:  # Then it has another password next time.
                self._log("own-wifi-not-saved", level="warn", reason=type(error).__name__)

    def _told(self, turn, what):
        with self._count:
            if turn != self._turn:  # One that is gone has no say any more.
                return
            if what in ("joined", "left"):
                self.phones = max(0, self.phones + (1 if what == "joined" else -1))
                self._guest = True
                if what == "joined" and not self.known:
                    self.known = True
                    self._remember()
                return
            if what == "on":
                self.state, self.why = "on", ""
            else:
                if self.state == "on":
                    self._ended = self.clock()
                self.state, self.phones, self.why = "off", 0, what if what == "missing" or self._card() else "none"
        self._note("own-wifi", self.why or "on")
        self._said.set()

    def _note(self, event, reason):
        """For the log. What it tries again and again stands there once, until something else happens."""
        if reason in ("on", "turned off", "not needed any more"):
            self._noted.clear()
        if (event, reason) not in self._noted:
            self._noted.add((event, reason))
            self._log(event, level="warn" if event == "own-wifi-error" else "info", reason=reason)

    def _drop(self):
        with self._count:
            self._turn += 1
            wifi, self._wifi, self.state, self.phones = self._wifi, None, "off", 0
        if wifi:
            try:
                wifi.close()
            except Exception as error:
                self._note("own-wifi-error", f"{type(error).__name__}: {error}")
