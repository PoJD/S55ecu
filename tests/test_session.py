import contextlib
import io
import json
import os
import re
from pathlib import Path
import pty
import socket
import sys
import tempfile
import threading
import unittest
from unittest import mock

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tests")]
import bm3
import bm3_plan as planner
import bm3_session as s
from bm3_plan import with_id
import fake_bm3 as fake
import quickstart
from test_plan import CHANGELOG, CONFIG

ORIGINAL_REQUEST = s.request
try:
    from playwright.sync_api import sync_playwright
except ImportError:
    sync_playwright = None


class GateTest(unittest.TestCase):
    def setUp(self):
        self.gate = s.Gate()

    def test_reads(self):
        for path in ("/maps", "/mapconfig/a1-b", "/www/js/app.js", "/logout"):
            self.assertTrue(self.gate.allows("GET", s.HOST + path), path)
        self.assertTrue(self.gate.allows("POST", s.HOST + "/map/v2/tabletree", "{}"))

    def test_everything_else_is_refused(self):
        for method, path in [("GET", "/liketuner/1"), ("GET", "/clearlogs"), ("GET", "/logconfigreset"),
                             ("GET", "/flash/x.json"), ("POST", "/map/saveconfig"), ("POST", "/map/export"),
                             ("POST", "/removemap"), ("POST", "/vehicle/transfer"), ("DELETE", "/maps"),
                             ("PUT", "/map/v2/tabletree"), ("GET", "/maps/../clearlogs")]:
            self.assertFalse(self.gate.allows(method, s.HOST + path, "{}"), path)
        for url in ("http://www.bootmod3.net/maps", "https://bootmod3.net.evil.test/maps", "https://evil.test/"):
            self.assertFalse(self.gate.allows("GET", url), url)

    def test_a_write_passes_once_and_only_as_armed(self):
        url, data = s.HOST + "/map/rename", {"id": "1", "name": "x"}
        self.gate.arm("/map/rename", data)
        self.assertFalse(self.gate.allows("POST", url, json.dumps({**data, "id": "2"})))
        self.assertFalse(self.gate.allows("POST", url, json.dumps(data)))  # The attempt was used up.
        self.gate.arm("/map/rename", data)
        self.assertTrue(self.gate.allows("POST", url, json.dumps(data)))
        self.assertFalse(self.gate.allows("POST", url, json.dumps(data)))
        for sent, passes in (('{"on": 1}', False), ('{"on": true}', True)):
            self.gate.arm("/map/rename", {"on": True})
            self.assertEqual(self.gate.allows("POST", url, sent), passes)

    def test_a_redirect_out_of_the_lists_stops_writes(self):
        self.gate.follow("GET", s.HOST + "/www/index.html")
        self.gate.arm("/map/rename", {})
        self.gate.follow("GET", s.HOST + "/clearlogs")
        with self.assertRaisesRegex(s.SessionError, "redirected"):
            self.gate.arm("/map/rename", {})

    def test_an_approval_covers_its_requests_once_and_in_order(self):
        def plan(**extra):
            return with_id({"writes": [["/map/crom", {"id": "a"}], ["/map/rename", {"id": None, "name": "x"}]],
                            "maps": ["a", "b"], **extra})
        good = s.Approval(plan())
        good.take("/map/crom", {"id": "a"})
        good.take("/map/rename", {"id": "new", "name": "x"})
        for bad in (lambda a: a.take("/map/rename", {"id": "new", "name": "x"}),  # Out of order.
                    lambda a: a.take("/map/crom", {"id": "b"}),
                    lambda a: [a.take("/map/crom", {"id": "a"}) for _ in range(2)],
                    lambda a: [a.take("/map/crom", {"id": "a"}), a.take("/map/rename", {"id": "b", "name": "x"})]):
            with self.assertRaises(s.SessionError):
                bad(s.Approval(plan()))
        with self.assertRaises(s.SessionError):
            good.take("/map/rename", {"id": "new", "name": "x"})
        late = s.Approval(plan())
        late.ends = 0
        with self.assertRaises(s.SessionError):
            late.take("/map/crom", {"id": "a"})
        for forged in ({**plan(), "maps": []}, with_id({"writes": [["/flash", {}]]})):
            with self.assertRaises(s.SessionError):
                s.Approval(forged)

    def test_forbidden_writes_cannot_be_armed(self):
        for path in ("/flash", "/map/export", "/removemap", "/vehicle/transfer", "/updateEmail", "/map/replace"):
            with self.assertRaises(s.SessionError):
                self.gate.arm(path, {})


class TextTest(unittest.TestCase):
    def test_link(self):
        link = "https://bootmod3.net/auth/link#t=good-token"
        self.assertEqual(s.link_token(f"Open {link}\nor {link}"), "good-token")
        for text in ("", "https://evil.test/auth/link#t=good-token", link + "1 " + link):
            with self.assertRaises(s.SessionError):
                s.link_token(text)

    def test_the_link_is_never_echoed(self):  # Audit A002-8. A real terminal, as another process sees it.
        code = "import sys; sys.path.insert(0, 'tools'); import bm3; print(len(bm3.read_link()))"
        pid, terminal = pty.fork()
        if not pid:
            os.chdir(ROOT)
            os.execv(sys.executable, [sys.executable, "-c", code])
        shown = b""
        while b"Enter: " not in shown:
            shown += os.read(terminal, 1000)
        os.write(terminal, b"harmless-marker\n")
        with contextlib.suppress(OSError):
            while more := os.read(terminal, 1000):
                shown += more
        os.waitpid(pid, 0)
        self.assertNotIn(b"marker", shown)
        self.assertIn(b"15", shown)

    def test_redaction(self):
        text = s.redact("WBSTESTVEHNCLE123 eyJabc.def.ghi https://x/#t=good-token")
        for secret in ("WBSTEST", "eyJ", "good-token"):
            self.assertNotIn(secret, text)


@unittest.skipUnless(sync_playwright, "Playwright is not installed")
class EndToEndTest(unittest.TestCase):
    """The real CLI, gate and Chromium against the synthetic BM3."""

    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.folder = Path(folder.name)
        self.config = self.folder / "map.toml"
        self.config.write_text(CONFIG)
        self.changelog = self.folder / "CHANGELOG.md"
        self.changelog.write_text(CHANGELOG)
        patch = mock.patch.object(bm3, "CHANGELOG", self.changelog)
        patch.start()
        self.addCleanup(patch.stop)
        self.bm3, self.ready, self.failure = fake.FakeBM3(), threading.Event(), None
        path = self.folder / "s.sock"
        patch = mock.patch.object(s, "socket_path", lambda: path)
        patch.start()
        self.addCleanup(patch.stop)
        self.thread = threading.Thread(target=self.serve, args=(path,), daemon=True)
        self.thread.start()
        self.assertTrue(self.ready.wait(60))
        self.assertIsNone(self.failure)
        self.addCleanup(self.stop)

    def serve(self, path):
        try:
            with sync_playwright() as playwright, socket.socket(socket.AF_UNIX) as listener:
                browser = s.Browser(playwright, self.bm3.forward)
                browser.sign_in("good-token")
                listener.bind(str(path))
                listener.listen(1)
                self.ready.set()
                s.serve(browser, listener)
        except Exception as error:
            self.failure = error
            self.ready.set()

    def stop(self):
        if self.thread.is_alive():
            self.run_cli("logout")
        self.thread.join(30)
        self.assertFalse(self.thread.is_alive())

    def run_cli(self, *args):
        output = io.StringIO()
        with contextlib.redirect_stdout(output), contextlib.redirect_stderr(output):
            code = bm3.main([str(a) for a in args])
        return code, output.getvalue()

    def plan_id(self):
        code, text = self.run_cli("plan", self.config)
        self.assertEqual(code, 0, text)
        return text.split()[1]

    def writes(self):
        return [path for _, path in self.bm3.seen if path in s.WRITES]

    def test_from_stock_to_a_verified_map(self):
        state = json.loads(self.run_cli("status")[1])
        self.assertTrue(state["signed_in"])
        self.assertIn("POST www.bootmod3.net/map/export", state["refused"])
        self.assertIn("GET www.bootmod3.net/liketuner/1", state["refused"])

        create = self.plan_id()
        self.assertEqual(self.run_cli("apply", self.config, "--approve", "000000000000")[0], 2)
        self.assertEqual(self.writes(), [])
        self.assertEqual(self.run_cli("apply", self.config, "--approve", create)[0], 0)
        self.assertEqual(self.writes(), ["/map/crom", "/map/rename"])

        change = self.plan_id()
        self.assertEqual(self.run_cli("apply", self.config, "--approve", create)[0], 2)  # A used approval.
        code, text = self.run_cli("apply", self.config, "--approve", change)
        self.assertEqual(code, 0, text)
        self.assertEqual(self.writes()[2:], ["/map/v2/saveall", "/map/saveconfig"])
        self.assertEqual(self.bm3.trees["m1"]["tables"]["KF_ZW_PF1_MAP2"]["rows"], [[5, 5.5, 7, 8]])
        self.assertEqual(self.bm3.settings["m1"]["mapConfig"]["vmaxOff"], "true")  # Untouched.
        self.assertIn("No changes", self.run_cli("plan", self.config)[1])

        # A changelog edit alone reaches the description. Nothing else is written.
        self.assertEqual(self.bm3.comments, ["1.0, 2027-01-02 - First."])
        self.changelog.write_text(CHANGELOG.replace("First.", "First, flashed."))
        code, text = self.run_cli("apply", self.config, "--approve", self.plan_id())
        self.assertEqual(code, 0, text)
        self.assertEqual(self.writes()[4:], ["/map/rename"])
        self.assertIn("First, flashed.", self.bm3.maps[-1]["desc"])
        self.assertNotIn("Other", self.bm3.maps[-1]["desc"])

        with self.assertRaisesRegex(s.SessionError, "approved"):  # Nothing is left of the approvals.
            bm3.write("/map/rename", {"id": "m1", "name": "x"})
        self.assertEqual(len(self.writes()), 5)

        out = self.folder / "pull.json"
        out.write_text("x" * 10**6)
        out.chmod(0o644)
        self.assertEqual(self.run_cli("pull", "Test map", "--out", out)[0], 0)
        self.assertEqual(out.stat().st_mode & 0o777, 0o600)
        self.assertEqual(self.run_cli("pull", "Test map", "--out", ROOT / "x.json")[0], 2)
        self.assertEqual(self.run_cli("logout"), (0, "Signed out.\n"))
        self.assertEqual(self.run_cli("status")[0], 2)

    def test_logs_are_downloaded_once(self):
        out = self.folder / "logs"
        out.mkdir()
        out.chmod(0o755)
        self.addCleanup(os.umask, os.umask(0o022))
        code, text = self.run_cli("logs", "--out", out)  # Two logs of the same second.
        self.assertEqual(code, 0, text)
        self.assertIn("10:15:00 UTC: 2 rows, 1 s, BM3 lists 1 s\n", text)
        self.assertIn("2 new logs.", text)
        files = list(out.iterdir())
        self.assertEqual([(f.stat().st_mode & 0o777, f.read_text()) for f in files], [(0o600, self.bm3.csv)] * 2)
        self.assertEqual(self.run_cli("logs", "--out", out), (0, "0 new logs.\n"))
        files[0].unlink()
        self.bm3.csv = self.bm3.csv[:-1]
        code, text = self.run_cli("logs", "--out", out)
        self.assertEqual(code, 1)
        self.assertIn("INCOMPLETE", text)
        self.assertEqual((len(list(out.glob("*.csv"))), len(list(out.glob("*.short")))), (1, 1))
        self.assertEqual(self.run_cli("logs", "--out", out)[0], 1)  # Asked for again, still flagged.
        self.bm3.csv += "\n"
        next(out.glob("*.csv")).write_text("Time,Gear[]\n0,1")  # A short file saved as a good one before.
        code, text = self.run_cli("logs", "--out", out)
        self.assertEqual((code, len(list(out.glob("*.short")))), (0, 0), text)
        self.assertEqual([f.read_text() for f in out.iterdir()], [self.bm3.csv] * 2)
        self.assertEqual(self.run_cli("logs", "--out", out), (0, "0 new logs.\n"))
        self.assertEqual(self.run_cli("logs", "--out", ROOT / "logs")[0], 2)
        self.assertEqual(self.writes(), [])

    def test_what_counts_as_a_whole_log(self):
        def whole(last, listed, step=1, end="\n"):
            return bm3.covers("Time,Gear[]\n" + "\n".join(f"{i},3" for i in range(0, last + 1, step)) + end, listed)[2]
        for last, listed in ((10, 10), (9, 10), (14, 14), (55, 60), (780, 804), (197, 180)):
            self.assertTrue(whole(last, listed), (last, listed))
        for last, listed in ((0, 10), (3, 10), (0, 1), (5, 60), (700, 804), (10, 0)):
            self.assertFalse(whole(last, listed), (last, listed))
        self.assertFalse(whole(10, 10, end=""))

    def test_a_short_listing_recovers_from_one_row(self):
        out = self.folder / "logs"
        self.bm3.duration, whole = "10", "Time,Gear[]\n" + "".join(f"{i},3\n" for i in range(11))
        self.bm3.csv = "Time,Gear[]\n0,3\n"
        self.assertEqual(self.run_cli("logs", "--out", out)[0], 1)
        self.assertEqual(list(out.glob("*.csv")), [])
        next(out.glob("*.short")).rename(next(out.glob("*.short")).with_suffix(".csv"))  # As saved by the old rule.
        self.assertEqual(self.run_cli("logs", "--out", out)[0], 1)
        self.assertEqual(list(out.glob("*.csv")), [])
        self.bm3.csv = whole
        self.assertEqual(self.run_cli("logs", "--out", out)[0], 0)
        self.assertEqual([f.read_text() for f in out.iterdir()], [whole] * 2)
        self.assertEqual(self.run_cli("logs", "--out", out), (0, "0 new logs.\n"))

    def test_log_channels(self):
        wishes = self.folder / "log.toml"
        wishes.write_text('standard = ["IAT[C]", "Nothing"]\nram = ["Map Slot"]')
        code, text = self.run_cli("channels", wishes)
        self.assertEqual((code, self.writes()), (0, []), text)
        self.assertIn("turned off (1): Oil", text)
        self.assertIn("not offered (1): Nothing", text)
        self.assertEqual(self.run_cli("channels", wishes, "--approve", "000000000000")[0], 2)
        self.assertEqual(self.writes(), [])
        code, text = self.run_cli("channels", wishes, "--approve", text.split()[1])
        self.assertEqual(code, 0, text)
        self.assertEqual({c["pid"] for c in self.bm3.channels if c["selected"]}, {"1", "2", "4"})
        self.assertEqual(self.writes(), ["/updatelogchannels"])

    def test_draft_and_bad_readback(self):
        self.run_cli("apply", self.config, "--approve", self.plan_id())
        change, before = self.plan_id(), len(self.writes())
        self.config.write_text(CONFIG.replace('"approved"', '"draft"'))
        self.assertEqual(self.run_cli("apply", self.config, "--approve", change)[0], 2)
        self.assertEqual(len(self.writes()), before)
        self.config.write_text(CONFIG)
        self.bm3.corrupt = True
        code, text = self.run_cli("apply", self.config, "--approve", change)
        self.assertEqual(code, 1)
        self.assertIn("Do not flash", text)
        self.assertIn("SHARED: changed without being planned", text)

    def test_a_strange_conversion_or_an_unmarked_map_is_left_alone(self):
        create = self.plan_id()
        for odd in ({"tunerId": "someone"}, {"vin": "ANOTHER"}, {"vin": None}):
            self.bm3.odd = odd
            with self.subTest(odd=odd):
                self.assertEqual(self.run_cli("apply", self.config, "--approve", create)[0], 2)
                self.assertNotIn("/map/rename", self.writes())
            self.bm3.maps = [m for m in self.bm3.maps if m["id"] != "m1"]
        self.bm3.odd = {}
        self.assertEqual(self.run_cli("apply", self.config, "--approve", create)[0], 0)
        del self.bm3.maps[-1]["vin"]
        self.assertEqual(self.run_cli("plan", self.config)[0], 2)

    def test_an_unconfirmed_or_another_car_needs_more_than_an_approval(self):
        create = self.plan_id()
        car = {**planner.load_car("f87-m2c-6mt"), "status": "candidate"}
        with mock.patch.object(planner, "load_car", lambda *_: car):
            code, text = self.run_cli("apply", self.config, "--approve", create)
            self.assertEqual((code, self.writes()), (2, []), text)
            self.assertIn("--unproven", text)
            self.assertEqual(self.run_cli("apply", self.config, "--approve", create, "--unproven")[0], 0)
        done = len(self.writes())
        for word in ("Unknown", "manual"):  # Audit A002-2. Everything agrees, but nobody knows the word.
            for kept in self.bm3.maps:
                kept["transmission"] = word
            odd = {**car, "transmission": word, "gears": 7, "engine_limit": "KL_MDKMX_ATL_DKG"}
            with mock.patch.object(planner, "load_car", lambda *_: odd):
                code, text = self.run_cli("apply", self.config, "--approve", create, "--unproven")
            self.assertEqual((code, len(self.writes())), (2, done), text)
            self.assertIn("Nothing can be written", text)
        self.bm3.maps[0]["transmission"] = "DCT"
        code, text = self.run_cli("plan", self.config)
        self.assertEqual(code, 2)
        self.assertIn("transmission is DCT, not Manual", text)

    LINK = "https://bootmod3.net/auth/link#t=good-token"

    def quickstart(self, *answers, link=LINK):
        """Answers in order. ID stands for the ID of the plan just shown. A function acts while the person reads."""
        output, left = io.StringIO(), list(answers)

        def ask(_):
            answer = left.pop(0)
            if callable(answer):
                answer = answer() or "ID"
            return re.findall(r"^Plan (\w+)", output.getvalue(), re.M)[-1] if answer == "ID" else answer

        def kept(message):  # One session serves all runs here.
            return {"data": True} if message["op"] == "logout" else ORIGINAL_REQUEST(message)
        with contextlib.redirect_stdout(output), contextlib.redirect_stderr(output), \
                mock.patch.object(s, "start", lambda text: s.link_token(text)), mock.patch.object(s, "request", kept), \
                mock.patch.object(quickstart, "CONFIG", self.config):
            code = quickstart.main(ask, True, lambda: link)
        self.assertEqual(left, [], output.getvalue())
        return code, output.getvalue()

    def test_quickstart_asks_before_every_step(self):
        self.assertEqual(quickstart.main(lambda _: self.fail("asked"), False), 2)  # Not a person.
        with mock.patch.object(quickstart, "CONFIG", ROOT / "maps/road-v2.toml"), mock.patch.object(bm3, "CHANGELOG", ROOT / "CHANGELOG.md"):
            self.assertFalse({"burble", "switched_off"} & set(quickstart.quick_config()))  # One owner's choices.
        for answers in (("",), ("i accept",)):
            self.assertEqual(self.quickstart(*answers)[0], 2)
        self.assertEqual(self.quickstart("I ACCEPT", link="no link")[0], 2)
        code, text = self.quickstart("I ACCEPT", "")
        self.assertEqual((code, self.writes()), (1, []), text)
        self.assertNotIn("good-token", text)
        code, text = self.quickstart("I ACCEPT", "ID", "no")  # Stops with an empty copy, and says what it is.
        self.assertEqual((code, self.writes()), (1, ["/map/crom", "/map/rename"]), text)
        self.assertIn("NOT finished. DO NOT FLASH it", text)
        code, text = self.quickstart("I ACCEPT", "ID")
        self.assertEqual(code, 0, text)
        self.assertIn("An earlier run made the copy", text)
        self.assertEqual(self.writes()[2], "/map/v2/saveall")
        made = self.bm3.maps[-1]
        self.assertEqual(made["name"], "S55 Road v2 quick start")
        self.assertNotIn("monitor", made["desc"])
        self.assertIn("NOT asked for by the config", text)  # The synthetic conversion has them off.
        self.assertIn("It is NOT in the car", text)
        self.assertEqual(self.quickstart("I ACCEPT")[0], 0)  # Nothing left to do.

    def test_quickstart_refuses_drafts_other_cars_and_foreign_maps(self):  # Audit A002-1, 4 and 5.
        self.config.write_text(CONFIG.replace('"approved"', '"draft"'))
        self.assertIn("is a draft", self.quickstart()[1])
        self.config.write_text(CONFIG)
        odd = {**planner.load_car("f87-m2c-6mt"), "stock_rom": "1"}  # Marked as confirmed by a local edit.
        with mock.patch.object(planner, "load_car", lambda *_: odd):
            self.assertIn("manual F87 M2 Competition only", self.quickstart()[1])
        for change in ({"transmission": "DCT"}, {"romVersion": "030000"}):
            self.bm3.odd = change
            code, text = self.quickstart("I ACCEPT", "ID")
            self.assertEqual((code, self.writes()[-1]), (2, "/map/crom"), text)
            self.assertIn("without our name. DO NOT FLASH", text)
            self.bm3.maps.pop()
        self.bm3.odd = {}
        for change, words in (({"romVersion": "030000"}, "copy's tables are of ROM 030000"), ({"romVersion": None}, "ROM unknown"),
                              ({"locked": True}, "does not open")):
            self.bm3.odd_tree = change
            code, text = self.quickstart("I ACCEPT", "ID")
            self.assertEqual((code, self.writes()[-1]), (2, "/map/crom"), text)
            self.assertIn(words, text)
            self.assertIn("without our name. DO NOT FLASH", text)
            self.bm3.maps.pop()
        self.bm3.odd_tree, before = {}, len(self.writes())
        for key, value in (("romVersion", "030000"), ("romVersion", None)):
            with mock.patch.dict(self.bm3.trees["m0"], {key: value}):
                code, text = self.quickstart("I ACCEPT")
            self.assertEqual((code, len(self.writes())), (2, before), text)
            self.assertIn("stock map's tables are of ROM", text)
        self.bm3.maps.append({"id": "m5", "name": quickstart.NAME, "customRom": True, "vin": fake.VIN, "desc": "Mine.", **fake.COPY})
        code, text = self.quickstart("I ACCEPT")
        self.assertEqual((code, len(self.writes())), (2, before), text)
        self.assertIn("did not make", text)

    def test_quickstart_plans_again_after_the_answer(self):  # Audit A002-3.
        def gearbox():
            self.bm3.maps[0]["transmission"] = "DCT"
        code, text = self.quickstart("I ACCEPT", gearbox)
        self.assertEqual((code, self.writes()), (2, []), text)
        self.bm3.maps[0]["transmission"] = "Manual"

        def switches():
            self.bm3.settings["m1"]["mapConfig"].update(vmaxOff="false", dpCelOff=False, opfOff=False)
        code, text = self.quickstart("I ACCEPT", "ID", switches, "")
        self.assertEqual((code, self.writes()), (1, ["/map/crom", "/map/rename"]), text)
        self.assertIn("YOUR ACCOUNT CHANGED", text)
        self.assertEqual(self.quickstart("I ACCEPT", "ID")[0], 0)
        self.assertEqual(self.bm3.settings["m1"]["mapConfig"]["vmaxOff"], "false")

    def test_quickstart_notices_a_replaced_copy(self):
        def replaced():
            self.bm3.maps[-1].update(id="m2")
            self.bm3.trees["m2"], self.bm3.settings["m2"] = self.bm3.trees["m1"], self.bm3.settings["m1"]
        code, text = self.quickstart("I ACCEPT", "ID", replaced)
        self.assertEqual((code, self.writes()), (2, ["/map/crom", "/map/rename"]), text)

    def test_an_edit_elsewhere_or_half_a_write_is_reported(self):
        self.run_cli("apply", self.config, "--approve", self.plan_id())
        change, build = self.plan_id(), bm3.build

        def edited(config):
            result = build(config)
            self.bm3.maps[-1]["saveId"] = "other"
            return result
        def switched(config):
            result = build(config)
            self.bm3.settings["m1"]["mapConfig"]["vmaxOff"] = "false"
            return result
        for changed in (edited, switched):
            with mock.patch.object(bm3, "build", changed):
                code, text = self.run_cli("apply", self.config, "--approve", change)
            self.assertEqual((code, len(self.writes())), (2, 2), text)
            self.assertIn("Nothing was written", text)
            self.bm3.settings["m1"]["mapConfig"]["vmaxOff"] = "true"
        self.bm3.fail = "/map/saveconfig"
        code, text = self.run_cli("apply", self.config, "--approve", change)
        self.assertEqual(code, 2)
        self.assertIn("1 of 2 writes were confirmed. DO NOT FLASH", text)


if __name__ == "__main__":
    unittest.main()
