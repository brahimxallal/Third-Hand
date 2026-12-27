"""A phone finds this PC again after one of the two has gone into another network, without another scan. A real server, and the script of the
pages in Node.js."""

import json
import re
import shutil
import subprocess
import unittest
from unittest.mock import patch
from urllib.parse import quote, unquote

import server
from test_api import misfits
from test_connectivity import cable, wifi
from test_pages import ROOT, PageCase, monitor

OWN = "http://192.168.137.1"


class ServerTests(PageCase):
    def setUp(self):
        super().setUp()
        self.here = [wifi("192.168.1.20")]
        self.net = monitor(look=lambda: list(self.here))
        self.net.ways()
        for target in (patch.object(server, "network", self.net), patch.object(server.socket, "gethostname", return_value="Studio-PC")):
            target.start()
            self.addCleanup(target.stop)
        self.port = server.HTTP_PORT
        self.page = "http://stage.test"  # Where the pages of these tests are.

    def told(self, who="control", path="/api/events", **more):
        """What a page hears about the ways to this PC, right after the whole picture."""
        stream = self.stream(path, who, **more)
        seen = {}
        while "ways" not in seen:
            self.assertNotIn("ping", seen)
            seen.update([self.event(stream, True)])
        return stream, seen["ways"]

    def urls(self, news):
        return [way["url"] for way in news["ways"]]

    def way(self, news, url=None):
        return next(way for way in news["ways"] if way["url"] == (url or self.page))

    def here_is(self, news, **more):
        """The question that a page asks at every address."""
        response = self.request("GET", f"/api/here?role={news['role']}&ask={news['ask']}", who="nobody", **more)
        self.assertEqual(response.headers["Access-Control-Allow-Origin"], "*")  # The page asks from its old address.
        said = json.loads(response.read())
        self.assertEqual(list(said), ["answer"])
        return said["answer"]

    def arrive(self, news, headers=None, **other):
        news = {**news, "go": self.way(news)["go"], **other}
        return self.request("GET", f"/move/{news['role']}/{news['ask']}/{news['go']}", who="nobody", headers=headers)

    def test_a_page_hears_under_which_addresses_it_finds_this_pc(self):
        for who, path in (("control", "/api/events"), ("band", "/api/band/events"), ("control", "/api/band/events")):
            _, news = self.told(who, path)
            self.assertEqual(list(misfits(news, {"$ref": "#/components/schemas/Ways"})), [])  # As openapi.json says.
            self.assertEqual((news["role"], self.urls(news)), (who, [f"http://192.168.1.20:{self.port}", f"{OWN}:{self.port}",
                                                                     f"http://studio-pc.local:{self.port}", self.page]))
            for code in (*self.http.pairing.values(), *self.http.pins.values()):  # They let everybody in, and for good.
                self.assertNotIn(code, json.dumps(news))

    def test_it_hears_at_once_when_that_changes(self):
        stream, _ = self.told()
        self.here.insert(0, cable("10.0.0.5"))
        self.net._look()
        self.rig._broadcast_now()
        name, news = self.event(stream, True)
        while name != "ways":
            name, news = self.event(stream, True)
        self.assertEqual(self.urls(news)[:2], [f"http://10.0.0.5:{self.port}", f"http://192.168.1.20:{self.port}"])

    def test_an_iphone_hears_of_every_address_that_this_pc_can_have_in_its_hotspot(self):
        """The PC is a guest there, and nobody can tell the phone which of the 13 it got."""
        for agent, count in (("Mozilla/5.0 (iPhone; CPU iPhone OS 18_0 like Mac OS X)", 13), ("Mozilla/5.0 (Linux; Android 15)", 0)):
            _, news = self.told(headers={"User-Agent": agent})
            self.assertEqual([url for url in self.urls(news) if "//172.20.10." in url], [f"http://172.20.10.{n + 2}:{self.port}" for n in range(count)])

    def test_the_window_on_the_pc_itself_hears_nothing_about_it(self):
        stream = self.stream("/api/events", "pc")
        self.assertEqual(self.event(stream, True)[0], "state")
        self.play(4)
        self.assertNotEqual(self.event(stream, True)[0], "ways")

    def test_a_phone_that_is_removed_in_that_moment_gets_no_way_back(self):
        """Somebody clicks "Forget paired devices" while its ways are written. Signed with the new code, they would let it in again."""
        ways = self.net.addresses

        def removed(*args):
            self.end_streams()
            return ways(*args)

        with patch.object(self.net, "addresses", side_effect=removed):
            said = self.stream("/api/events").read().decode("utf-8")
        self.assertIn("event: state", said)
        self.assertNotIn("event: ways", said)

    def test_only_the_same_third_hand_knows_the_answer(self):
        _, news = self.told()
        answer = self.way(news)["answer"]
        self.assertEqual(self.here_is(news), answer)
        self.assertNotEqual(self.here_is({**news, "role": "band"}), answer)
        self.http.rotate_pairing()  # So does another PC, and one that forgot its phones.
        self.assertNotEqual(self.here_is(news), answer)

    def test_a_machine_in_between_gets_nothing_that_is_worth_something(self):
        """It is at an address where the page asks, and passes the question on to this PC. The page sees that the answer comes from
        somewhere else. And what the page would say there opens this PC for nobody."""
        _, news = self.told()
        said = [self.here_is(news), self.here_is(news, headers={"Host": f"192.168.1.20:{self.port}"})]
        for way in news["ways"]:
            here = way["url"] == self.page
            self.assertEqual([one == way["answer"] for one in said], [here] * 2, way["url"])
            self.assertEqual(self.arrive(news, go=way["go"]).status, 200 if here else 403, way["url"])
        self.assertEqual(len({one for way in news["ways"] for one in (way["answer"], way["go"])}), 2 * len(news["ways"]))

    def test_it_is_also_found_under_its_name(self):
        _, news = self.told()
        way, name = self.way(news, f"http://studio-pc.local:{self.port}"), {"Host": f"Studio-PC.local:{self.port}"}
        self.assertEqual(self.here_is(news, headers=name), way["answer"])
        self.assertEqual((self.arrive(news, name, go=way["go"]).status, self.arrive(news, name).status), (200, 403))

    def test_nobody_gets_an_answer_to_something_else(self):
        for query in ("", "role=control", "ask=" + "0" * 16, "role=pc&ask=" + "0" * 16, "role=control&ask=0", "role=control&ask=" + "g" * 16,
                      "role=control&ask=" + "0" * 17):
            self.assertEqual(self.refusal("GET", "/api/here?" + query, who="nobody")[0], 400, query)

    def test_with_its_proof_the_page_is_let_in_at_the_new_address(self):
        for role in ("control", "band"):
            _, news = self.told(role, "/api/band/events")
            response = self.arrive(news)
            page, cookie = response.read().decode(), response.headers["Set-Cookie"]
            self.assertEqual((response.status, response.headers["Content-Type"]), (200, "text/html; charset=utf-8"))
            self.assertTrue(cookie.startswith(f"stagerig={self.http.pairing[role]}; HttpOnly"))
            self.assertIn("localStorage", page)
            self.assertNotIn(self.http.pairing[role], page)

    def test_without_it_the_pin_is_asked_as_always(self):
        _, news = self.told("band", "/api/band/events")
        way = self.way(news)
        for other in ({"go": way["answer"]}, {"role": "control"}, {"go": ""}, {"ask": "0" * 16}, {"role": "pc"}, {"go": way["go"] + "/x"}):
            response = self.arrive(news, **other)
            self.assertEqual((response.status, response.headers["Set-Cookie"]), (403, None), other)
            self.assertIn(b"PIN", response.read())
        self.http.rotate_pairing()  # The player has forgotten all phones.
        self.assertEqual(self.arrive(news).status, 403)

    def test_neither_a_proof_nor_a_way_in_stands_in_a_log(self):
        for text in ("GET /move/control/0011223344556677/%s failed", "http://10.0.0.5:8765/move/control/0011223344556677/%s", "http://10.0.0.5:8765/pair/%s"):
            self.assertEqual(server.for_log(text % "abcdef0123456789"), text % "***")

    def test_the_address_at_which_a_phone_is_counts_as_a_way_to_come_back(self):
        with patch.object(self.net, "met") as met:
            self.told()
            met.assert_called_once_with("127.0.0.1")
            met.reset_mock()
            self.event(self.stream("/api/events", "pc"))
            self.assertEqual(met.mock_calls, [])


@unittest.skipUnless(shutil.which("node"), "needs Node.js")
class PageTests(unittest.TestCase):
    """ways.js. Time goes by in steps, and a PC answers at the addresses that the test names."""
    NEWS = {"role": "control", "ask": "0011223344556677", "ways": [{"url": "http://192.168.1.20:8765", "answer": "there", "go": "stay"},
                                                                   {"url": OWN + ":8765", "answer": "same", "go": "proof"}]}

    def page(self, steps, at="http://192.168.1.20:8765", **there):
        """steps: what happens: a number lets so many milliseconds go by, a list calls Ways, and a dictionary changes who answers.
        Returns every address that was asked, with its time, and where the page went."""
        there = {"path": "/", "answers": {}, "kept": {}, **there}
        done = subprocess.run(["node", "-e", """
            var told = JSON.parse(require('fs').readFileSync(0, 'utf8')), now = 0, plans = [], seen = {asked: [], went: null}, heard = {};
            var answers = told.answers, document = {hidden: false, addEventListener: function(name, then) { heard[name] = then; }};
            var window = {AbortController: AbortController, addEventListener: function(name, then) { heard[name] = then; }};
            var localStorage = told.kept;
            Object.defineProperty(localStorage, 'getItem', {value: function(key) { return this[key]; }});
            var location = {origin: told.at, port: '8765', pathname: told.path, replace: function(to) { seen.went = to; seen.at = now; }};
            setTimeout = function(then, ms) { var plan = {at: now + ms, then: then}; plans.push(plan); return plan; };
            clearTimeout = function(plan) { plans = plans.filter(function(one) { return one !== plan; }); };
            function fetch(url, how) {
              seen.asked.push([now, url, how.credentials, how.cache]);
              var answer = answers[url.split('/api/')[0]];
              return new Promise(function(yes, no) {
                how.signal.addEventListener('abort', function() { no(new Error('aborted')); });
                if (answer === undefined) return;  // Nobody is there, and nothing says so.
                if (answer === null) return no(new TypeError('Failed to fetch'));
                setTimeout(function() { yes({json: function() { return Promise.resolve({answer: answer}); }}); }, 20);
              });
            }
            (0, eval)(told.script);
            Ways.open = function() { return {tab: 'song', text: 'harbour'}; };
            function rest() { return new Promise(function(done) { setImmediate(done); }); }
            async function pass(ms) {
              for (var end = now + ms; now < end; now += 10) {
                var due = plans.filter(function(plan) { return plan.at <= now; });
                plans = plans.filter(function(plan) { return plan.at > now; });
                due.forEach(function(plan) { plan.then(); });
                await rest();
              }
            }
            (async function() {
              for (var i = 0; i < told.steps.length; i++) {
                var step = told.steps[i];
                if (typeof step === 'number') await pass(step);
                else if (Array.isArray(step)) Ways[step[0]].apply(Ways, step.slice(1));
                else if (step.on) { if ('hidden' in step) document.hidden = step.hidden; heard[step.on](); }
                else answers = step;
              }
              console.log(JSON.stringify(seen));
              process.exit(0);
            })();
        """], input=json.dumps({"script": (ROOT / "ways.js").read_text(encoding="utf-8"), "steps": steps, "at": at, **there}),
            capture_output=True, text=True, encoding="utf-8")
        self.assertEqual(done.stderr, "")
        return json.loads(done.stdout)

    def test_it_goes_where_the_same_third_hand_answers(self):
        seen = self.page([["hear", self.NEWS], ["lost"], 3000], answers={OWN + ":8765": "same"}, kept={"stagerig_theme": "light", "passage/a": "{}", "other": "x"})
        to, brought = seen["went"].split("#")
        self.assertEqual(to, OWN + ":8765/move/control/0011223344556677/proof")
        self.assertEqual(json.loads(unquote(brought)),
                         {"to": "/", "keep": {"stagerig_theme": "light", "passage/a": "{}"}, "open": {"tab": "song", "text": "harbour"}})
        self.assertLessEqual(seen["at"], 1100)  # The old address gets a second, because it is the better one if it is only slow.
        for _, url, credentials, cache in seen["asked"]:
            self.assertRegex(url, r"^http://[\d.]+:8765/api/here\?role=control&ask=0011223344556677$")
            self.assertEqual((credentials, cache), ("omit", "no-store"))

    def test_it_goes_nowhere_else(self):
        """Another Third Hand can have the same address in another place, and somebody can pass on what the right one says elsewhere."""
        for answers in ({OWN + ":8765": "another"}, {OWN + ":8765": "there"}, {OWN + ":8765": None}, {}):
            self.assertIsNone(self.page([["hear", self.NEWS], ["lost"], 20000], answers=answers)["went"])

    def test_as_long_as_the_old_address_answers_it_stays(self):
        """Third Hand has only started again. The page connects by itself then."""
        both = {OWN + ":8765": "same", "http://192.168.1.20:8765": "there"}
        self.assertIsNone(self.page([["hear", self.NEWS], ["lost"], 20000], answers=both)["went"])
        there = {OWN + ":8765": "same", "http://192.168.1.20:8765": "another"}  # Somebody else has this address here.
        self.assertIsNotNone(self.page([["hear", self.NEWS], ["lost"], 3000], answers=there)["went"])

    def test_a_page_whose_own_address_the_pc_does_not_know_looks_all_the_same(self):
        """It came through something in between that has a name of its own."""
        seen = self.page([["hear", self.NEWS], ["lost"], 3000], at="http://studio.test", answers={OWN + ":8765": "same"})
        self.assertTrue(seen["went"].startswith(OWN))

    def test_it_asks_again_until_somebody_answers_or_the_stream_is_back(self):
        seen = self.page([["hear", self.NEWS], ["lost"], 30000, {OWN + ":8765": "same"}, 7000])
        self.assertIsNotNone(seen["went"])
        times = sorted({at for at, *_ in seen["asked"]})
        self.assertLess(times[1], 2000)
        self.assertLess(max(b - a for a, b in zip(times, times[1:])), 5200)
        seen = self.page([["hear", self.NEWS], ["lost"], 100, ["back"], {OWN + ":8765": "same"}, 20000])
        self.assertIsNone(seen["went"])
        self.assertEqual({at for at, *_ in seen["asked"]}, {0})
        self.assertEqual(len(self.page([["hear", self.NEWS], ["lost"], ["lost"], ["lost"], 100])["asked"]), 2)  # One round at a time.

    def test_it_asks_nobody_while_all_is_well_or_nobody_looks(self):
        self.assertEqual(self.page([["hear", self.NEWS], 20000])["asked"], [])
        self.assertEqual(self.page([["lost"], 20000])["asked"], [])  # This page never heard anything.
        seen = self.page([["hear", self.NEWS], ["lost"], 100, {"on": "visibilitychange", "hidden": True}, 60000, {"on": "visibilitychange", "hidden": False}, 100])
        times = sorted({at for at, *_ in seen["asked"]})
        self.assertGreater(times[-1], 60000)
        self.assertLess(len(times), 4)
        seen = self.page([["hear", self.NEWS], ["lost"], 4000, {"on": "online"}, 10])  # The phone has just joined another network.
        self.assertGreaterEqual(max(at for at, *_ in seen["asked"]), 4000)

    def test_the_band_comes_back_to_its_own_page(self):
        seen = self.page([["hear", {**self.NEWS, "role": "band"}], ["lost"], 3000], path="/band", answers={OWN + ":8765": "same"})
        self.assertIn("/move/band/", seen["went"])
        self.assertIn('%22to%22%3A%22%2Fband%22', seen["went"])

    def test_every_page_of_a_phone_that_plays_has_it(self):
        for name in ("ui.html", "band.html"):
            source = (ROOT / name).read_text(encoding="utf-8")
            self.assertIn('<script src="/ways.js"></script>', source)
            for call in ("on('ways', Ways.hear)", "Ways.lost()", "Ways.back()"):
                self.assertIn(call, source, name)


@unittest.skipUnless(shutil.which("node"), "needs Node.js")
class ArrivedTests(unittest.TestCase):
    def arrive(self, brought):
        script = re.search(r"<script>(.*)</script>", server.MOVED.decode(), re.S)[1]
        done = subprocess.run(["node", "-e", """
            var seen = {local: {}, session: {}};
            var localStorage = {setItem: function(key, value) { seen.local[key] = value; }}, sessionStorage = {setItem: function(key, value) { seen.session[key] = value; }};
            var location = {hash: process.argv[1], replace: function(to) { seen.went = to; }};
            %s
            console.log(JSON.stringify(seen));
        """ % script, brought], capture_output=True, text=True, encoding="utf-8")
        self.assertEqual(done.stderr, "")
        return json.loads(done.stdout)

    def test_what_the_phone_kept_comes_along(self):
        brought = {"to": "/band", "keep": {"stagerig_theme": "light", "passage/a": "{}", "other": "x"}, "open": {"tab": "song"}}
        self.assertEqual(self.arrive("#" + quote(json.dumps(brought))),
                         {"local": {"stagerig_theme": "light", "passage/a": "{}"}, "session": {"stagerig_open": '{"tab":"song"}'}, "went": "/band"})

    def test_whatever_stands_there_the_page_opens(self):
        for brought in ("", "#", "#%", "#" + quote('{"to": "javascript:alert(1)"}'), "#" + quote('{"to": "//elsewhere"}'), "#" + quote("[]"), "#null"):
            self.assertEqual(self.arrive(brought)["went"], "/", brought)


if __name__ == "__main__":
    unittest.main()
