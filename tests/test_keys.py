"""The keys that somebody presses, from Live and from the PC to the phone."""

import json
import sys
import time
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import osc_bundle  # noqa: E402
import server  # noqa: E402
from chords import key_name, read_key  # noqa: E402
from tests.test_bridge import Stage  # noqa: E402
from tests.test_pages import PageCase  # noqa: E402


class InLive(unittest.TestCase):
    """The script hears the keyboard that is chosen as its Input in Live, and the tracks go on playing every note."""

    def setUp(self):
        self.said, self.can, self.offers, self.faults = [], None, None, 0
        receive = Stage.receive

        def heard(stage, address, args, way):
            if address == "/stagerig/keys":
                self.said.append(list(args))
            elif address == "/stagerig/stat_script":
                about = json.loads(args[1])
                self.can, self.offers, self.faults = about["can"], about["inputs"], about["faults"]
            return receive(stage, address, args, way)
        patcher = patch.object(Stage, "receive", heard)
        patcher.start()
        self.addCleanup(patcher.stop)
        self.stage = Stage(self)
        self.live = self.stage.live
        self.stage.run(1)
        self.said.clear()

    def test_third_hand_hears_what_the_tracks_play(self):
        for note in (60, 64, 67):
            self.live.press(note)
        self.assertEqual([[60], [60, 64], [60, 64, 67]], self.said, "They don't come at once, or not all of them.")
        self.live.press(64, 0)
        self.live.press(67, 64, status=0x80)
        self.assertEqual([[60, 67], [60]], self.said[3:])
        self.assertEqual([(0, note, velocity) for note, velocity in ((60, 100), (64, 100), (67, 100), (64, 0), (67, 64))], self.live.sounded,
                         "A track doesn't get its notes any more.")

    def test_it_says_which_inputs_a_track_can_hear(self):
        """Live offers a track only the inputs whose Track switch is on in its settings, beside its own three and the other tracks."""
        self.stage.run(3)
        self.assertEqual(["All Ins", "Computer Keyboard", "Upper Keys", "No Input"], self.offers)
        self.live.keyboards = ["Upper Keys", "Lower Keys"]
        self.stage.run(4)
        self.assertEqual(["All Ins", "Computer Keyboard", "Upper Keys", "Lower Keys", "No Input"], self.offers)

    def test_the_answer_comes_also_where_live_does_not_name_them(self):
        """Without this answer the PC would believe that there is no script in Live at all. One error says enough for a whole evening."""
        with patch.object(type(self.live.song.tracks[0]), "available_input_routing_types", property(lambda track: 1 / 0)):
            self.stage.run(8)
        self.assertIsNone(self.offers)
        self.assertEqual(1, self.faults)
        self.assertIn("keys", self.can)

    def test_channels_stay_apart_and_drums_are_left_alone(self):
        self.live.press(60, channel=2)
        self.live.press(36, channel=9)
        self.live.press(60, channel=0)
        self.assertEqual([[2 * 128 + 60], [60, 2 * 128 + 60]], self.said)
        self.assertNotIn((9, 36), self.live.manager.forwarded)
        self.assertEqual(15 * 128, len(self.live.manager.forwarded))

    def test_the_last_word_comes_twice_in_case_a_packet_is_lost(self):
        self.live.press(60)
        self.live.press(60, 0)
        self.stage.run(1)
        self.assertEqual([[60], [], []], self.said)
        self.stage.run(5)
        self.assertEqual(3, len(self.said))

    def test_only_what_knows_it_says_so(self):
        """An older script in Live can't hear keys. Then the phone doesn't ask the player to choose an Input."""
        self.assertIn("keys", self.can)

    def test_a_live_without_this_changes_nothing(self):
        with patch.object(self.live.module, "MidiMap", None):
            self.stage.anew()
            self.stage.run(1)
        self.live.press(60)
        self.assertEqual(([], (0, 60, 100)), (self.said, self.live.sounded[-1]))
        self.assertNotIn("keys", self.can)

    def test_a_new_input_and_panic_let_go_of_what_nobody_lets_go(self):
        self.live.press(60)
        self.live.manager.request_rebuild_midi_map()  # As Live does it when another keyboard is chosen.
        self.stage.run(.2)
        self.live.press(62)
        self.live.ask("/stagerig/panic", 1)
        self.stage.run(.1)
        self.assertEqual([[60], [], [62], []], [said for n, said in enumerate(self.said) if n == 0 or said != self.said[n - 1]])

    def test_it_leaves_nothing_behind(self):
        """Live starts the script anew with another set, or the player takes it out of the settings."""
        manager = self.live.manager
        self.stage.anew()
        self.assertEqual([], manager.ears)
        self.assertNotIn("build_midi_map", vars(manager))
        self.stage.run(1)
        self.live.press(62)
        self.assertEqual([[62]], self.said)

    def test_the_file_goes_into_live(self):
        self.assertIn("stagerig_keys.py", osc_bundle.PARTS)


class OnThePc(PageCase):
    """The PC shows sounding pitches in the current song's key."""

    def setUp(self):
        super().setUp()
        self.played = self.rig.played
        self.songs.active["key"] = "Bbm"
        self.songs.tell()

    def end_streams(self):
        super().end_streams()
        self.played.hold("the end", {(0, 1)})

    def test_live_says_which_keys_are_down(self):
        self.rig._receive("/stagerig/keys", [60, 64, 128 + 67])
        self.assertEqual([0, 4, 7], self.played.look()["on"])
        self.rig._receive("/stagerig/keys", ["60", -1, 5000])
        self.assertEqual([0, 4, 7], self.played.look()["on"], "A broken packet counts.")
        self.rig._receive("/stagerig/keys", [])
        self.assertEqual([], self.played.look()["on"])

    def test_live_isnt_asked_twice_for_what_the_pc_hears_by_itself(self):
        """Live hears the same keys a little later. Then an old chord would still lie under the new one."""
        self.rig._receive("/stagerig/keys", [60])
        with patch.object(self.rig, "keyboards", SimpleNamespace(hears="yes", complete=True)):
            self.rig._receive("/stagerig/keys", [60, 64])
            self.assertEqual([], self.played.look()["on"])
        with patch.object(self.rig, "keyboards", SimpleNamespace(hears="yes", complete=False)):
            self.rig._receive("/stagerig/keys", [60, 64])
            self.assertEqual([0, 4], self.played.look()["on"], "A keyboard that only Live can hear is missing.")

    def test_panic_and_a_closed_live_let_go_of_everything(self):
        self.rig._receive("/stagerig/keys", [60])
        self.rig.perform({"type": "panic"})
        self.assertEqual([], self.played.look()["on"])
        self.rig._receive("/stagerig/keys", [62])
        with patch.object(server, "DEMO", False), patch.object(self.rig, "last_rx_mono", .1), patch.object(self.rig, "send_osc"):
            self.rig._heartbeat(3)
        self.assertEqual([], self.played.look()["on"])

    def test_the_key_is_the_sounding_song_key_and_the_keys_and_chord_follow_transpose(self):
        self.rig._broadcast_now()
        self.assertEqual("Bbm", self.played.look()["key"])
        self.played.hold("live", [(0, 60), (0, 64), (0, 67)])
        time.sleep(.08)
        for step, up in ((1, 1), (1, 2), (-1, 1), (-1, 0), (-1, -1)):
            self.rig.perform({"type": "transpose", "step": step})
            self.rig._broadcast_now()
            seen = self.played.look()
            self.assertEqual("Bbm", seen["key"])
            self.assertEqual(sorted((note + up) % 12 for note in (0, 4, 7)), seen["on"])
            if up == 2:
                self.assertEqual("D", seen["chord"])
        self.played.hold("live", ())
        self.assertFalse(self.played.look()["on"])
        self.songs.active["key"] = ""
        self.songs.tell()
        self.rig._broadcast_now()
        self.assertEqual("", self.played.look()["key"])

    def test_every_key_can_be_read_back(self):
        for mode in ("major", "minor"):
            for tonic in range(12):
                self.assertEqual((tonic, mode), read_key(key_name(tonic, mode)))
        for nothing in ("", None, "H", "Cmaj7"):
            self.assertIsNone(read_key(nothing))

    def test_the_phone_hears_it_on_a_line_of_its_own(self):
        phone = self.stream("/api/keys")
        name, picture = self.event(phone)
        self.assertEqual(("keys", [], "", "yes"), (name, picture["on"], picture["chord"], picture["hears"]))
        self.rig._receive("/stagerig/keys", [60, 63, 67])
        self.assertEqual([0, 3, 7], self.event(phone)[1]["on"])
        self.assertEqual("Cm", self.event(phone)[1]["chord"])

    def test_the_demo_plays_chords_of_its_song_while_somebody_looks(self):
        self.rig.is_playing, self.rig.tempo, stays, chords = True, 480, [True], set()
        self.rig._broadcast_now()
        end = time.monotonic() + 6
        for event in self.played.events(lambda: stays[0], asked=self.rig.look_at_keys, quiet=.1):
            if event.startswith("event: keys"):
                picture = json.loads(event.split("data: ", 1)[1])
                if picture["kind"] == "chord":
                    chords.add(picture["chord"])
            stays[0] = len(chords) < 4 and time.monotonic() < end
        self.assertEqual({"Bbm", "Gbmaj7", "Db", "Ab"}, chords)
        until = time.monotonic() + 2
        while self.played.look()["on"] and time.monotonic() < until:
            time.sleep(.02)
        self.assertEqual([], self.played.look()["on"], "It goes on although nobody looks.")

    def test_what_can_be_heard_is_told_in_plain_cases(self):
        """The phone says "Play a chord", or what is missing for it."""
        class Script:
            def __init__(self, *can):
                self.can = can
        for demo, ears, script, said, told in (
                (True, "", Script(), False, "yes"), (False, "yes", Script(), False, "yes"), (False, "none", Script("keys"), False, "none"),
                (False, "no", Script("keys"), False, "no"), (False, None, Script("keys"), False, "no"), (False, "no", Script(), False, ""),
                (False, "", Script("keys"), False, ""), (False, "none", Script(), True, "yes")):
            self.played.gone("live")
            if said:
                self.played.hold("live", ())
            with patch.object(server, "DEMO", demo), patch.object(self.rig, "keyboards", ears is not None and SimpleNamespace(hears=ears)), \
                    patch.object(self.rig, "performance", script):
                self.assertEqual(told, self.rig.hears_keys(), (demo, ears, script.can, said))

    def test_the_keyboards_of_the_pc_are_those_that_the_tracks_use(self):
        self.assertEqual({"Upper", "Lower"}, self.rig.inputs())
        self.rig.raw_tracks[2]["input_type"] = "All Ins"
        self.assertEqual({"Upper", "Lower"}, self.rig.inputs(), "Every keyboard counts because of a track that nobody plays.")
        self.rig.raw_tracks[2]["arm"] = True
        self.assertEqual({"Upper", "Lower", "All Ins"}, self.rig.inputs())
        self.rig.connected = False
        self.assertIsNone(self.rig.inputs())

    def test_a_controller_that_only_starts_clips_is_no_keyboard(self):
        """Its Track switch is off in Live's settings, so Live doesn't offer it. Its buttons would show as notes and chords."""
        def offers(*names):
            with patch.object(self.rig.performance, "script", {"can": [], "inputs": ["All Ins", "Computer Keyboard", *names, "No Input"]}):
                return self.rig.inputs()
        self.assertEqual({"Upper", "Lower"}, offers("Upper", "Lower", "Third"))
        self.rig.raw_tracks[2].update(input_type="All Ins", arm=True)
        self.assertEqual({"Upper", "Lower", "Third"}, offers("Upper", "Lower", "Third"))
        self.rig.raw_tracks[2]["arm"] = False
        self.assertEqual({"Stage Piano"}, offers("Stage Piano"), "The keyboard of the set isn't here today, and another one is.")
        self.assertEqual(set(), offers(), "Nobody can play a track with a keyboard now.")


if __name__ == "__main__":
    unittest.main()
