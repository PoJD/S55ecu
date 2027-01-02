import copy
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tests")]
import bm3_plan as p
import fake_bm3 as fake

CONFIG = '''name = "Test map"
status = "approved"
base = "stock"
pedal = "sport"
[[slot]]
role = "Road"
reduction_pct = {gear1 = 10}
[slot.torque]
rpm = [1000, 7000]
nm = [300, 462]
gear2 = 0.5
[[slot]]
role = "Reference"
'''
CHANGELOG = '''# Changelog

## Test map

Base.

### 1.0, 2027-01-02

- First.

## Other

- No.
'''


class ConfigTest(unittest.TestCase):
    def test_repository_configs_load(self):
        files = list((ROOT / "maps").glob("*.toml"))
        self.assertTrue(files)
        for path in files:
            config = p.load_config(path.read_text(encoding="utf-8"))
            p.changelog_note((ROOT / "CHANGELOG.md").read_text(encoding="utf-8"), config["name"])

    def test_changelog_note(self):
        note = p.changelog_note(CHANGELOG, "Test map")
        self.assertEqual(note, {"desc": "Base.\n\n1.0, 2027-01-02\n\n- First.", "version": "1.0",
                                "comment": "1.0, 2027-01-02 - First."})
        self.assertFalse(p.note_differs(note, {"desc": note["desc"].replace("\n", "\r\n") + " ", "version": "1.0"}))
        self.assertTrue(p.note_differs(note, {"desc": note["desc"], "version": "0.0"}))
        for text, name in ((CHANGELOG, "Missing"), (CHANGELOG, "Other"), (CHANGELOG.replace("1.0,", "First"), "Test map")):
            with self.assertRaises(p.PlanError):
                p.changelog_note(text, name)

    def test_rejects_bad_configs(self):
        for old, new in [("rpm = [1000, 7000]", "rpm = [7000, 1000]"), ("nm = [300, 462]", ""),
                         ("nm = [300, 462]", "nm = [300]"), ("nm = [300, 462]", "nm = [300, nan]"),
                         ("nm = [300, 462]", "nm = [300, 551]"), ("gear2 = 0.5", "gear2 = 1.1"),
                         ("gear2 = 0.5", "gear7 = 1"),
                         ("gear1 = 10", "gear1 = 12"), ("gear1 = 10", "gear1 = 90"), ("gear1 = 10", "gear7 = 10"),
                         ('base = "stock"', 'base = "other"'), ('"sport"', '"eco"'), ('"approved"', '"yes"'),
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
        return p.plan_change(self.config, {"id": "m1"}, self.tree, self.stock, self.settings,
                             p.changelog_note(CHANGELOG, "Test map"))

    def test_plan_contents(self):
        plan = self.plan()
        rows = plan["tables"]["KF_MDKMAX_GANG_MOD1"]
        self.assertEqual(rows[1], [300, 354, 408, 462])  # Interpolated onto the map's axis.
        self.assertEqual(rows[0], [550] * 4)  # Neutral is left alone.
        self.assertEqual(rows[2], [150, 177, 204, 231])  # Second gear's share.
        self.assertEqual(rows[7], [550] * 4)
        # The shared limit opens only where the curve needs it.
        self.assertEqual(plan["tables"]["KL_MDKMX_ATL_HS"], [[550, 550, 550, 462]])
        self.assertEqual(plan["tables"]["MAPSWITCH_MODES"], [[2]])
        self.assertEqual(plan["tables"]["ANTILAG_MAPACTIVATION"], [[0] * 4])
        # Slot 2 gets slot 1's stock values on its own axis, not the CustomROM preset.
        self.assertEqual(plan["tables"]["SPARK_MAP2"], [[5, 5.5, 7, 8]])
        self.assertNotIn("SPARK_MAP3", plan["tables"])
        self.assertEqual(plan["settings"], {"1": {"boostRedux1st": 10, "boostReduxEnabled": True,
                                                  "antiLagCustom": "false"}})

    def test_sport_pedal_in_every_mode(self):
        plan = self.plan()["tables"]
        for name in ("KF_PEDAL_0", "KF_PEDAL_2", "KF_PEDAL_0_ANF", "KF_PEDAL_2_ANF"):
            # At half pedal Sport gives 30 + 70 * 10 / 60.
            self.assertEqual(plan[name], [[0] * 4, [41.7] * 4, [100] * 4])
        self.assertNotIn("KF_PEDAL_1", plan)
        del self.config["pedal"]
        self.assertFalse([name for name in self.plan()["tables"] if "PEDAL" in name])

    def test_display_scales(self):
        self.assertFalse([name for name in self.plan()["tables"] if "SCAL" in name])
        self.config["display"] = {"power_ps": 560, "torque_nm": 560}
        plan = self.plan()
        self.assertEqual(plan["tables"]["K_EDA_MD_ANZ_BS_SCAL_CODE1"], [[70]])
        self.assertEqual(plan["tables"]["K_EDA_P_ANZ_SPORT_BS_SCAL_CODE2_MAP2"], [[70]])
        self.assertEqual(plan["settings"]["1"]["sportDisplayTorqueNmMax"], 560)
        self.assertEqual(plan["settings"]["2"], {"sportDisplayPowerHpPsMax": 560})
        with self.assertRaisesRegex(p.PlanError, "display"):
            p.load_config(CONFIG.replace("[[slot]]", "[display]\npower_ps = 480\ntorque_nm = 600\n[[slot]]", 1))

    def test_settings_bm3_fills_in_are_not_problems(self):
        before, after = self.settings, copy.deepcopy(self.settings)
        before["mapConfig"]["limit"] = after["mapConfig"]["limit"] = 23.2
        after["mapConfig"]["changedDate"] = "now"
        after["multiMapConfigs"][0]["limit"] = 23.2
        self.assertEqual(p.verify_settings(before, after, {"settings": {}}), [])
        after["multiMapConfigs"][0]["limit"] = 30
        after["multiMapConfigs"][1]["other"] = 1
        self.assertEqual(p.verify_settings(before, after, {"settings": {}}),
                         ["slot 2: setting limit", "slot 3: setting other"])

    def test_limits_hold(self):
        self.config["slot"][0]["torque"]["nm"] = [300, 500]  # 367 kW at 7,000 rpm.
        with self.assertRaisesRegex(p.PlanError, "above the project's limit"):
            self.plan()

    def test_monitors_for_removed_hardware_go_off(self):
        self.settings["mapConfig"].update(dpCelOff=False, opfOff=None)
        changed = self.plan()["settings"]["1"]
        self.assertEqual((changed["dpCelOff"], changed["opfOff"]), (True, True))
        self.assertNotIn("vmaxOff", changed)

    def test_map_that_is_not_stock_based_is_refused(self):
        self.tree["tables"]["SHARED"]["rows"][0][2] += 1
        with self.assertRaisesRegex(p.PlanError, "Not a clean copy"):
            self.plan()

    def test_id_follows_all_content_and_not_bm3_ids(self):
        ids = {self.plan()["plan_id"]}
        self.tree["saveId"] = "c2"
        self.assertEqual({self.plan()["plan_id"]}, ids)
        self.tree["tables"]["SHARED"]["rows"][0] = [1.0, 2.0, 3.0, 4.0]
        self.assertEqual({self.plan()["plan_id"]}, ids)
        self.tree["tables"]["SPARK_MAP4"]["rows"][0][0] = 8  # Not in the plan, still covered.
        ids.add(self.plan()["plan_id"])
        self.settings["mapConfig"]["vmaxOff"] = "false"
        ids.add(self.plan()["plan_id"])
        self.config["slot"][0]["torque"]["gear6"] = 0.9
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
        mine = {**own, "tunerId": "me"}
        self.assertEqual(p.find_map([mine], "Test map", "me"), mine)
        for other in ({**mine, "tunerId": "t"}, {**mine, "mapRequestId": "r"}, {**mine, "locked": True}):
            with self.assertRaises(p.PlanError):
                p.find_map([other], "Test map", "me")
        with self.assertRaises(p.PlanError):
            p.find_map([own, own], "Test map")


if __name__ == "__main__":
    unittest.main()
