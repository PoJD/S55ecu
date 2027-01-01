import copy
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tests")]
import bm3_plan as p
import fake_bm3 as fake

CURVE = "\n".join(["rpm = [1000, 7000]"] + [f"gear{g} = [300, 360]" for g in range(1, 7)])
CONFIG = f'''name = "Test map"
status = "approved"
base = "stock"
[[slot]]
role = "Road"
reduction_pct = {{gear1 = 10}}
[slot.torque_nm]
{CURVE}
[[slot]]
role = "Reference"
'''


class ConfigTest(unittest.TestCase):
    def test_repository_configs_load(self):
        files = list((ROOT / "maps").glob("*.toml"))
        self.assertTrue(files)
        for path in files:
            p.load_config(path.read_text(encoding="utf-8"))

    def test_rejects_bad_configs(self):
        for old, new in [("rpm = [1000, 7000]", "rpm = [7000, 1000]"), ("gear3 = [300, 360]", ""),
                         ("gear3 = [300, 360]", "gear3 = [300]"), ("gear3 = [300, 360]", "gear3 = [300, nan]"),
                         ("gear1 = 10", "gear1 = 12"), ("gear1 = 10", "gear1 = 90"), ("gear1 = 10", "gear7 = 10"),
                         ('base = "stock"', 'base = "other"'), ('"approved"', '"yes"'),
                         ('role = "Road"', 'role = "Road"\nboost = 3'), ('name = "Test map"', "")]:
            with self.subTest(new=new), self.assertRaises(p.PlanError):
                p.load_config(CONFIG.replace(old, new, 1))


class PlanTest(unittest.TestCase):
    def setUp(self):
        self.config = p.load_config(CONFIG)
        self.stock = fake.stock_tree()
        self.tree = fake.converted(self.stock)
        self.settings = fake.settings()

    def plan(self):
        return p.plan_change(self.config, {"id": "m1"}, self.tree, self.stock, self.settings)

    def test_plan_contents(self):
        plan = self.plan()
        rows = plan["tables"]["KF_MDKMAX_GANG_MOD1"]
        self.assertEqual(rows[1], [300, 320, 340, 360])  # Interpolated onto the map's axis.
        self.assertEqual(rows[0], [550] * 4)  # Neutral is left alone.
        self.assertEqual(rows[7], [550] * 4)
        self.assertEqual(plan["tables"]["MAPSWITCH_MODES"], [[2]])
        self.assertEqual(plan["tables"]["ANTILAG_MAPACTIVATION"], [[0] * 4])
        # Slot 2 gets slot 1's stock values on its own axis, not the CustomROM preset.
        self.assertEqual(plan["tables"]["SPARK_MAP2"], [[5, 5.5, 7, 8]])
        self.assertNotIn("SPARK_MAP3", plan["tables"])
        self.assertEqual(plan["settings"], {"1": {"boostRedux1st": 10, "boostReduxEnabled": True,
                                                  "antiLagCustom": "false"}})

    def test_torque_above_stock_is_refused(self):
        self.config["slot"][0]["torque_nm"]["gear4"] = [300, 401]  # Stock holds 400 Nm at 7,000 rpm.
        with self.assertRaisesRegex(p.PlanError, "above the stock limit"):
            self.plan()

    def test_map_that_is_not_stock_based_is_refused(self):
        self.tree["tables"]["SHARED"]["rows"][0][2] += 1
        with self.assertRaisesRegex(p.PlanError, "Not a clean copy"):
            self.plan()

    def test_id_follows_revision_values_and_settings(self):
        ids = {self.plan()["plan_id"]}
        self.tree["saveId"] = "c2"
        ids.add(self.plan()["plan_id"])
        self.settings["mapConfig"]["vmaxOff"] = "false"
        ids.add(self.plan()["plan_id"])
        self.config["slot"][0]["torque_nm"]["gear6"] = [300, 350]
        ids.add(self.plan()["plan_id"])
        self.assertEqual(len(ids), 4)

    def test_verify_finds_every_kind_of_difference(self):
        plan, after = self.plan(), copy.deepcopy(self.tree)
        for name, rows in plan["tables"].items():
            after["tables"][name]["rows"] = rows
        self.assertEqual(p.verify(self.tree, after, plan), [])
        after["tables"]["SHARED"]["rows"][0][0] += 1
        after["tables"]["SPARK"]["h"] = [1, 2, 3, 4]
        after["tables"]["MAPSWITCH_MODES"]["rows"] = [[1]]
        self.assertEqual(len(p.verify(self.tree, after, plan)), 3)

    def test_an_applied_map_needs_nothing(self):
        plan = self.plan()
        for name, rows in plan["tables"].items():
            self.tree["tables"][name]["rows"] = rows
        self.settings["mapConfig"].update(plan["settings"]["1"])
        again = self.plan()
        self.assertEqual((again["tables"], again["settings"]), ({}, {}))

    def test_only_own_maps_are_targets(self):
        own = {"id": "a", "name": "Test map", "customRom": True}
        self.assertEqual(p.find_map([own], "Test map"), own)
        self.assertIsNone(p.find_map([own], "Other"))
        for extra in ({"stock": True}, {"customRom": False}, {"exportBlocked": True}, {"tunerId": "t"},
                      {"mapRequestId": "r"}, {"locked": True}):
            with self.subTest(extra=extra), self.assertRaises(p.PlanError):
                p.find_map([{**own, **extra}], "Test map")
        with self.assertRaises(p.PlanError):
            p.find_map([own, own], "Test map")


if __name__ == "__main__":
    unittest.main()
