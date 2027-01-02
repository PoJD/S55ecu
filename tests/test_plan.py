import copy
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tests")]
import bm3_plan as p
import fake_bm3 as fake

CONFIG = '''name = "Test map"
car = "f87-m2c-6mt"
status = "approved"
base = "stock"
pedal = "sport"
switched_off = ["catalyst monitor", "OPF monitor", "speed limiter"]
[[slot]]
role = "Road"
reduction_pct = {gear1 = 10}
[slot.torque]
rpm = [1000, 7000]
nm = [300, 444]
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
            p.map_note(config, (ROOT / "CHANGELOG.md").read_text(encoding="utf-8"))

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
        for old, new in [("rpm = [1000, 7000]", "rpm = [7000, 1000]"), ("nm = [300, 444]", ""),
                         ("nm = [300, 444]", "nm = [300]"), ("nm = [300, 444]", "nm = [300, nan]"),
                         ("nm = [300, 444]", "nm = [300, 551]"), ("gear2 = 0.5", "gear2 = 1.1"),
                         ("gear2 = 0.5", "gear7 = 1"),
                         ("gear1 = 10", "gear1 = 12"), ("gear1 = 10", "gear1 = 90"), ("gear1 = 10", "gear7 = 10"),
                         ("f87-m2c-6mt", "no-such-car"), ("f87-m2c-6mt", "../x"), ('"OPF monitor"', '"airbag"'),
                         ('base = "stock"', 'base = "stock"\nversion = "1.0"'),
                         ('base = "stock"', 'base = "stock"\nversion = "x"\ndescription = "y"'),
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
        return p.plan_change(self.config, {"id": "m1", "vin": "car", "name": "Test map", **fake.COPY}, self.tree, self.stock, self.settings,
                             p.changelog_note(CHANGELOG, "Test map"))

    def test_plan_contents(self):
        plan = self.plan()
        rows = plan["tables"]["KF_MDKMAX_GANG_MOD1"]
        self.assertEqual(rows[1], [300, 348, 396, 444])  # Interpolated onto the map's axis.
        self.assertEqual(rows[0], [550] * 4)  # Neutral is left alone.
        self.assertEqual(rows[2], [150, 174, 198, 222])  # Second gear's share.
        self.assertEqual(rows[7], [550] * 4)
        # The shared limit opens only where the curve needs it.
        self.assertEqual(plan["tables"]["KL_MDKMX_ATL_HS"], [[550, 550, 550, 444]])
        self.assertEqual(plan["tables"]["MAPSWITCH_MODES"], [[2]])
        self.assertEqual(plan["tables"]["ANTILAG_MAPACTIVATION"], [[0] * 4])
        # Slot 2 gets slot 1's stock values on its own axis, not the CustomROM preset.
        self.assertEqual(plan["tables"]["KF_ZW_PF1_MAP2"], [[5, 5.5, 7, 8]])
        self.assertNotIn("KF_ZW_PF1_MAP3", plan["tables"])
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
        longer = {**after, "multiMapConfigs": [*after["multiMapConfigs"], {}]}
        self.assertEqual(p.verify_settings(before, longer, {"settings": {}}), ["the number of slot settings changed"])
        after["multiMapConfigs"][0]["limit"] = 30
        after["multiMapConfigs"][1]["other"] = 1
        self.assertEqual(p.verify_settings(before, after, {"settings": {}}),
                         ["slot 2: setting limit", "slot 3: setting other"])

    def test_limits_hold(self):
        self.config["slot"][0]["torque"]["nm"] = [300, 500]  # 367 kW at 7,000 rpm.
        with self.assertRaisesRegex(p.PlanError, "above the project's limit"):
            self.plan()

    def test_limits_hold_between_points_and_after_rounding(self):
        self.assertAlmostEqual(p.peak_power([6000, 7500], [550, 445])[0], 351.9, places=1)  # Audit A001-4.
        for name in ("KF_MDKMAX_GANG_MOD1", "KF_MDKMAX_GANG_MOD2", "KL_MDKMX_ATL_HS"):
            for side in (self.stock, self.tree):
                side["tables"][name]["h"] = [1000, 3000, 6000, 7500]
        self.config["slot"][0]["torque"].update(rpm=[1000, 6000, 7500], nm=[550, 550, 445])
        with self.assertRaisesRegex(p.PlanError, "351.9 kW near 69"):
            self.plan()
        self.setUp()
        for side in (self.stock, self.tree):
            side["tables"]["KL_MDKMX_ATL_HS"].update(min=0, factor=4, rows=[[548, 548, 548, 400]])
            for name in [n for n in side["tables"] if n.startswith("KF_MDKMAX")]:
                side["tables"][name].update(min=0, factor=4, rows=[[548] * 4 for _ in fake.GEARS])
        self.config["slot"][0]["torque"]["nm"] = [550, 444]
        self.config["car"]["stock_nm"] = 548
        with self.assertRaisesRegex(p.PlanError, "552.0 Nm"):
            self.plan()
        self.setUp()  # The shared limit alone rounds up, while the gear limits hold 550.
        self.config["slot"][0]["torque"]["nm"] = [550, 444]
        self.config["car"]["stock_nm"] = 548
        for side in (self.stock, self.tree):
            side["tables"]["KL_MDKMX_ATL_HS"].update(min=0, factor=4, rows=[[548, 548, 548, 400]])
        with self.assertRaisesRegex(p.PlanError, "KL_MDKMX_ATL_HS: rounding gives 552.0 Nm"):
            self.plan()

    def test_compare_counts_and_names_without_values(self):
        other = copy.deepcopy(self.tree)
        self.tree["related"], other["related"] = {"A": "1", "B": "1"}, {"A": "1", "B": "2", "C": "1"}
        other["tables"]["SHARED"]["rows"][0][0] = 77
        text = p.compare(self.tree, other)
        self.assertIn("1 differ, 0 only in the first, 0 only in the second", text[1])
        self.assertEqual(text[2:], ["  differs: SHARED", "Other tables: 2 compared, 1 differ, 0 only in the first, "
                                    "1 only in the second", "  differs: B"])

    def test_resampling_is_reported(self):
        self.stock["tables"]["KF_ZW_PF1"]["rows"] = [[0, 10, 0, 0]]
        tables = {**self.tree["tables"], "KF_ZW_PF1_MAP2": {**self.tree["tables"]["KF_ZW_PF1_MAP2"], "rows": [[0, 5, 0, 0]]}}
        for slot in "34":
            del tables[f"KF_ZW_PF1_MAP{slot}"]
        self.assertEqual(p.resampled(tables, self.stock), [("KF_ZW_PF1_MAP2", "KF_ZW_PF1_MAP2 (KF_ZW_PF1_MAP2): -6.67 Nm at 3000 / 0")])
        self.assertEqual(p.resampled(self.stock["tables"], self.stock), [])

    def test_monitors_for_removed_hardware_go_off(self):
        self.settings["mapConfig"].update(dpCelOff=False, opfOff=None)
        changed = self.plan()["settings"]["1"]
        self.assertEqual((changed["dpCelOff"], changed["opfOff"]), (True, True))
        self.assertNotIn("vmaxOff", changed)

    def test_burbles_are_the_same_in_every_slot(self):
        self.assertNotIn("burbleType", str(self.plan()["settings"]))
        text = CONFIG.replace("[[slot]]", "[burble]\nspeed_kmh = [20, 150]\nrpm = [1500, 5500]\nseconds = 1.5\naggression = 7.0\n[[slot]]", 1)
        self.config = p.load_config(text)
        plan, wanted = self.plan(), {
            "burbleType": "CUSTOM", "burbleMinSpeed": 20, "burbleMaxSpeed": 150, "burbleMinRPM": 1500, "burbleMaxRPM": 5500,
            "burbleDur": 1.5, "burbleDurSport": 1.5, "burbleAggNorm": 7, "burbleAgg": 7}
        for slot in "12":
            self.assertEqual({k: v for k, v in plan["settings"][slot].items() if "burble" in k}, wanted)
        self.assertNotIn("7.0", str(plan["settings"]))
        self.settings["mapConfig"].update(plan["settings"]["1"])
        self.assertNotIn("1", self.plan()["settings"])
        for old, new in (("[20, 150]", "[150, 20]"), ("[20, 150]", "[20, 201]"), ("[20, 150]", "20"), ("[1500, 5500]", "[1510, 5500]"),
                         ("= 1.5", "= 0"), ("= 7.0", "= 13"), ("= 7.0", "= true"), ("= 7.0", "= [5, 7]"), ("seconds = 1.5\n", "")):
            with self.subTest(new=new), self.assertRaisesRegex(p.PlanError, "burble"):
                p.load_config(text.replace(old, new))

    def test_nothing_goes_off_unasked(self):
        self.settings["mapConfig"].update(dpCelOff=False, opfOff=None, vmaxOff="true")
        del self.config["switched_off"]
        plan = self.plan()
        self.assertFalse(set(plan["settings"]["1"]) & set(p.SWITCHES.values()))
        text = p.report(plan, {"tree": self.tree, "settings": self.settings})
        self.assertIn("Switched off after this: speed limiter (NOT asked for by the config, set in BM3)", text)

    def test_map_that_is_not_stock_based_is_refused(self):
        self.tree["tables"]["SHARED"]["rows"][0][2] += 1
        with self.assertRaisesRegex(p.PlanError, "Not a clean copy"):
            self.plan()

    def test_conflicting_evidence_about_the_car_is_refused(self):  # Audit A002-1 and 2.
        for side, name in ((self.stock, "stock map"), (self.tree, "copy")):
            for rom in ("other", None):
                kept, side["romVersion"] = side["romVersion"], rom
                with self.subTest(name, rom=rom), self.assertRaisesRegex(p.PlanError, f"{name}'s tables are of ROM|different ROMs"):
                    self.plan()
                side["romVersion"] = kept
        note = p.changelog_note(CHANGELOG, "Test map")
        for change in ({"transmission": "DCT"}, {"engineType": "S55"}, {"fullVehicleString": "X-S55-B30-F082-HG_"}, {"fullVehicleString": None},
                       {"transmission": None}, {"romVersion": "048983"}, {"romVersion": None}):
            target = {"id": "m1", "vin": "car", "name": "Test map", **fake.COPY, **change}
            with self.subTest(change=change), self.assertRaisesRegex(p.PlanError, "copy does not belong"):
                p.plan_change(self.config, target, self.tree, self.stock, self.settings, note)
        for sides in ((self.stock, self.tree), (self.stock,), (self.tree,)):
            for side in sides:
                side["tables"]["KWBNMXALU"]["rows"] = [[7600]]
            with self.assertRaisesRegex(p.PlanError, "rpm limit is 7600"):
                self.plan()
            for side in sides:
                side["tables"]["KWBNMXALU"]["rows"] = [[7450]]
        self.plan()

    def test_an_unknown_deviation_from_stock_stops_the_plan(self):  # Audit A002-6.
        for side in (self.stock, self.tree):
            side["tables"]["KF_ZW_PF1"]["rows"] = [[5, 9, 5, 8]]
        with self.assertRaisesRegex(p.PlanError, "profile does not know it: KF_ZW_PF1_MAP2"):
            self.plan()
        self.config["car"]["conversion_resampled"] = ["KF_ZW_PF1"]
        plan = self.plan()
        self.assertEqual(len(plan["deviations"]), 1)  # Slot 2 only. Slots 3 and 4 are not used here.
        self.assertIn("Not exactly stock between points: KF_ZW_PF1_MAP2", p.report(plan, {"tree": self.tree, "settings": self.settings}))

    def test_a_switch_in_another_slot_is_shown(self):
        self.settings["mapConfig"].update(dpCelOff=None, opfOff=None, vmaxOff=None)
        self.settings["multiMapConfigs"][0]["vmaxOff"] = "true"
        del self.config["switched_off"]
        text = p.report(self.plan(), {"tree": self.tree, "settings": self.settings})
        self.assertIn("Slot 2's own settings also switch off: speed limiter (NOT asked for", text)
        self.assertNotIn("Switched off after this", text)

    def test_an_incomplete_or_shifted_copy_is_refused(self):
        def broken(change, message):
            self.setUp()
            change(self.tree["tables"])
            with self.subTest(message), self.assertRaisesRegex(p.PlanError, message):
                self.plan()
        broken(lambda t: t.pop("SHARED"), "Missing: SHARED")
        broken(lambda t: t.pop("KF_ZW_PF1_MAP3"), "Missing: KF_ZW_PF1_MAP3")
        broken(lambda t: t["KL_MDKMX_ATL_HS"]["h"].__setitem__(-1, 7500), "differ: KL_MDKMX_ATL_HS")
        broken(lambda t: [t.pop(f"KF_ZW_PF1_MAP{n}") for n in "234"], "Missing: KF_ZW_PF1_MAP2")
        broken(lambda t: t["KF_ZW_PF1_MAP2"].update(factor=0.2), "another scale: KF_ZW_PF1_MAP2")
        broken(lambda t: t["SHARED"].update(units="kg"), "differ: SHARED")
        broken(lambda t: t["SHARED"].update(factor=0.2), "differ: SHARED")
        broken(lambda t: t["KF_MDKMAX_GANG_MOD1_MAP2"]["v"].__setitem__(-1, 3), "does not rise: KF_MDKMAX_GANG_MOD1_MAP2")

    def test_id_follows_all_content_and_the_destination(self):
        def other(**target):
            return p.plan_change(self.config, {"id": "m1", "vin": "car", "name": "Test map", **fake.COPY, **target}, self.tree, self.stock, self.settings,
                                 p.changelog_note(CHANGELOG, "Test map"))["plan_id"]
        ids = {self.plan()["plan_id"]}
        self.assertNotIn(other(id="m2"), ids)
        self.assertNotIn(other(vin="other"), ids)
        with self.assertRaisesRegex(p.PlanError, "which car"):
            other(vin=None)
        kept, self.tree["saveId"] = self.tree["saveId"], "c2"
        self.assertNotIn(self.plan()["plan_id"], ids)
        self.tree["saveId"] = kept
        self.tree["tables"]["SHARED"]["rows"][0] = [1.0, 2.0, 3.0, 4.0]
        self.assertEqual({self.plan()["plan_id"]}, ids)
        self.tree["tables"]["KF_ZW_PF1_MAP4"]["rows"][0][0] = 8  # Not in the plan, still covered.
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
        after["tables"]["KF_ZW_PF1"]["h"] = [1, 2, 3, 4]
        after["tables"]["MAPSWITCH_MODES"]["rows"] = [[1]]
        self.assertEqual(len(p.verify(self.tree, after, plan)), 3)
        self.tree["related"], after["related"] = {"HIDDEN": "1"}, {"HIDDEN": "2"}
        after["tables"]["KF_ZW_PF1"]["units"] = "kg"
        after["romVersion"] = "y"
        self.assertEqual(len(p.verify(self.tree, after, plan)), 6)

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
