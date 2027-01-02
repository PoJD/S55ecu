from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import bm3_channels as c
from bm3_plan import PlanError


class ChannelTest(unittest.TestCase):
    def test_repository_lists_load(self):
        for path in (ROOT / "logging").glob("*.toml"):
            c.load_wishes(path.read_text(encoding="utf-8"))
        for bad in ("standard = []\nram = ['a']", "standard = ['a']", "standard = ['a', 'A ']\nram = ['b']"):
            with self.assertRaises(PlanError):
                c.load_wishes(bad)

    def test_first_wishes_win_when_space_runs_out(self):
        offered = [{"pid": str(i), "name": f"Ch {i}", "bytes": 20} for i in range(4)]
        plan = c.plan_channels({"standard": ["Ch 3", "Ch 1", "Ch 2"], "ram": ["x"]}, offered)
        self.assertEqual(plan["on"], ["Ch 1", "Ch 3"])
        self.assertEqual((plan["too_big"], plan["missing"]), (["Ch 2"], ["x"]))
        twins = [{"pid": "a", "name": "IAT", "bytes": 1}, {"pid": "b", "name": "IAT", "bytes": 1, "def": True},
                 {"pid": "c", "name": "(BM3) Map Slot", "bytes": 1, "ram": True}]
        self.assertEqual(c.plan_channels({"standard": ["IAT"], "ram": ["Map Slot"]}, twins)["select"], ["b", "c"])
        with self.assertRaises(PlanError):
            c.plan_channels({"standard": ["a"], "ram": ["b"]}, [])


if __name__ == "__main__":
    unittest.main()
