import contextlib
import io
import json
from pathlib import Path
import sys
import tempfile
import tomllib
import unittest

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tests")]
import bm3
import bm3_plan as p
import fake_bm3 as fake
from test_plan import CHANGELOG, CONFIG

OURS = (ROOT / "cars" / "f87-m2c-6mt.toml").read_text(encoding="utf-8")


def dct_stock():
    """A DCT as we imagine it: its own limit table and a seventh gear."""
    tree = fake.stock_tree()
    tree["tables"]["KL_MDKMX_ATL_DKG"] = fake.table("KL_MDKMX_ATL_DKG", [[550, 550, 550, 400]], fake.RPM)
    tree["tables"]["EXTRA"] = fake.table("EXTRA", [[1]])
    return {**tree, "identity": {**p.identity(fake.CAR), "transmission": "DCT"}}


def pulled_copy(stock, gearbox):
    made = {**fake.COPY, "transmission": gearbox}
    return {**fake.converted(stock), "settings": fake.settings(), "identity": p.identity(made), "map": made}


class CarTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.folder = Path(folder.name)

    def run_cli(self, *args):
        output = io.StringIO()
        with contextlib.redirect_stdout(output), contextlib.redirect_stderr(output):
            code = bm3.main([str(a) for a in args])
        return code, output.getvalue()

    def save(self, name, data):
        path = self.folder / name
        path.write_text(data if isinstance(data, str) else json.dumps(data))
        return path

    def test_repository_cars_load(self):
        for path in (ROOT / "cars").glob("*.toml"):
            p.load_car(path.stem)

    def test_bad_profiles_are_refused(self):
        for old, new in (('"readback"', '"fine"'), ("gears = 6", "gears = 8"), ("gears = 6", ""), ('"Manual"', '""'),
                         ("KL_MDKMX_ATL_HS", "KF_ZW_PF1"), ("red_line = 7450", "red_line = 9000"), ("gears = 6", "gears = 6\nx = 1"),
                         ('evidence = "Road', 'evidence = ""  # "Road')):
            self.save("other.toml", OURS.replace(old, new, 1))
            with self.subTest(new=new), self.assertRaises(p.PlanError):
                p.load_car("other", self.folder)

    def test_gearbox_gears_and_limit_belong_together(self):  # Audit A002-2.
        dct = OURS.replace('"Manual"', '"DCT"')
        whole = dct.replace("gears = 6", "gears = 7").replace("KL_MDKMX_ATL_HS", "KL_MDKMX_ATL_DKG")
        for text in (dct, OURS.replace("gears = 6", "gears = 7"), OURS.replace("KL_MDKMX_ATL_HS", "KL_MDKMX_ATL_DKG"),
                     whole.replace('"DCT"', '"Automatic"'),  # Confirmed, but nobody knows this word.
                     OURS.replace('converted_rom = "020001"', 'converted_rom = ""')):
            self.save("other.toml", text)
            with self.assertRaises(p.PlanError):
                p.load_car("other", self.folder)
        for word, known in (("DCT", True), ("Unknown", False), ("manual", False), ("dct", False), ("Automatic", False)):
            self.save("other.toml", whole.replace('"readback"', '"candidate"').replace('"DCT"', f'"{word}"'))
            car = p.load_car("other", self.folder)  # Offline all of them may be looked at.
            with self.subTest(word), contextlib.nullcontext() if known else self.assertRaisesRegex(p.PlanError, "Nothing can be written"):
                p.check_gearbox(car)
            code, text = self.run_cli("car", self.save("stock.json", {**dct_stock(), "identity": {**dct_stock()["identity"], "transmission": word}}))
            self.assertEqual((code, "NOT KNOWN which gearbox" in text), (0, not known), text)

    def test_another_car_is_refused(self):
        car = p.load_car("f87-m2c-6mt")
        p.check_car(car, p.identity(fake.CAR))
        for change in ({"transmission": "DCT"}, {"engineType": "S55"}, {"romVersion": "1"}, {"fullVehicleString": None},
                       {"fullVehicleString": "X-S55-B30-F082-HG__"}):
            with self.subTest(change=change), self.assertRaisesRegex(p.PlanError, "not the car of the config"):
                p.check_car(car, p.identity({**fake.CAR, **change}))

    def test_a_stock_map_with_another_limit_is_refused(self):
        stock = fake.stock_tree()
        tree = fake.converted(stock)
        for side in (stock, tree):
            side["tables"]["KL_MDKMX_ATL_HS"]["rows"] = [[600, 600, 550, 400]]
        with self.assertRaisesRegex(p.PlanError, "permits 600 Nm"):
            p.check_base(tree, stock, p.load_car("f87-m2c-6mt"))

    def test_from_a_pulled_dct_to_a_preview_of_its_own_tables(self):
        stock = dct_stock()
        copy = pulled_copy(stock, "DCT")
        del copy["tables"]["EXTRA"]
        code, text = self.run_cli("car", self.save("stock.json", stock), self.save("copy.json", copy))
        self.assertEqual(code, 0, text)
        draft = tomllib.loads(text)
        self.assertEqual((draft["transmission"], draft["gears"], draft["engine_limit"]), ("DCT", 7, "KL_MDKMX_ATL_DKG"))
        self.assertEqual((draft["status"], draft["conversion_missing"]), ("candidate", ["EXTRA"]))
        self.assertEqual((draft["converted_rom"], draft["conversion_resampled"]), ("020001", []))
        self.save("my-dct.toml", text)
        config = p.load_config(CONFIG.replace("f87-m2c-6mt", "my-dct").replace("gear2 = 0.5", "gear7 = 0.5"), self.folder)
        plan = p.plan_change(config, {"id": "m", "vin": "v", "name": "Test map", **fake.COPY, "transmission": "DCT"}, copy, stock, copy["settings"],
                             p.map_note(config, CHANGELOG))
        self.assertEqual(plan["tables"]["KL_MDKMX_ATL_DKG"], [[550, 550, 550, 444]])
        self.assertNotIn("KL_MDKMX_ATL_HS", plan["tables"])
        self.assertEqual(plan["tables"]["KF_MDKMAX_GANG_MOD1"][7], [150, 174, 198, 222])

    def test_the_offline_preview_checks_the_car(self):
        stock = dct_stock()
        copy = self.save("copy.json", pulled_copy(stock, "Manual"))
        config = self.save("map.toml", CONFIG.replace('base = "stock"', 'base = "stock"\nversion = "1.0"\ndescription = "Mine."'))
        code, text = self.run_cli("plan", config, "--copy", copy, "--stock", self.save("stock.json", stock))
        self.assertEqual(code, 2)
        self.assertIn("transmission is DCT, not Manual", text)
        stock["identity"] = p.identity(fake.CAR)
        code, text = self.run_cli("plan", config, "--copy", copy, "--stock", self.save("stock.json", stock))
        self.assertEqual(code, 0, text)
        self.assertIn("| Mine.", text)
        other = self.save("other.json", pulled_copy(stock, "DCT"))
        self.assertEqual(self.run_cli("plan", config, "--copy", other, "--stock", self.save("stock.json", stock))[0], 2)
        del stock["identity"]
        code, text = self.run_cli("plan", config, "--copy", copy, "--stock", self.save("stock.json", stock))
        self.assertEqual(code, 2)
        self.assertIn("Pull both maps again", text)

    def test_table_needs_no_account(self):
        code, text = self.run_cli("table", ROOT / "maps" / "road-v2.toml", "--at", "2500,6000")
        self.assertEqual(code, 0, text)
        self.assertIn("  rpm        2500  6000\n  gear 1      351   422  Nm\n", text)
        self.assertIn("top 340 at", text)
        bad = self.save("bad.toml", CONFIG.replace("nm = [300, 444]", "nm = [300, 500]"))
        self.assertEqual(self.run_cli("table", bad)[0], 2)


if __name__ == "__main__":
    unittest.main()
