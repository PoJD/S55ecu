from pathlib import Path
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import log_store as store

HEAD = "Time,Gear[],bootmod3_1.0_A map,0123456789abcdef01234567"
ROWS = "\r\n0.1234567890123456789,3\r\n"
NAMES = ("log_2020-12-02121747_0123abcd.csv", "log_2027-01-02101500_0123abcd.csv")


class StoreTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.source, self.target = Path(folder.name) / "in", Path(folder.name) / "out"
        self.source.mkdir()
        for name in NAMES:
            (self.source / name).write_bytes((HEAD + ROWS).encode())

    def test_only_the_map_id_changes(self):
        self.assertEqual(store.store(self.source, self.target), 2)
        for name in NAMES:
            text = (self.target / name).read_bytes().decode()
            self.assertRegex(text, r"^Time,Gear\[\],bootmod3_1\.0_A map,map-[0-9a-f]{8}\r\n")
            self.assertTrue(text.endswith(ROWS))
        self.assertEqual(store.store(self.source, self.target), 0)

    def test_one_bad_log_stops_the_batch(self):
        good = HEAD + ROWS
        for bad in (good.replace("Gear[]", "Gear[],Lat[deg],Lon[deg]"), good.replace("Gear[]", "access_token"),
                    good.replace("A map", "fakefakefake12345"), good.replace("A map", "0123456789ABCDEF01234567"),
                    good.replace("A map", "someone@example.com"), good.replace("Gear[]", "FAKEFAKEFAKE12345[]"),
                    good.replace("0123456789abcdef01234567", "x"), good + "auth0|abc", "Time\n1\n", ""):
            (self.source / NAMES[1]).write_text(bad)
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                store.store(self.source, self.target)
        self.assertFalse(self.target.exists())

    def test_wished_channels_are_known(self):
        text = (HEAD + ROWS).replace("Gear[]", "(RAM) bootmod3 Map Slot[],(RAM) Map Slot[],Ignition Timing Corr. Cyl. 1[deg]")
        with self.assertRaisesRegex(ValueError, "1 unknown columns, the first is '.RAM. bootmod3 Map Slot"):
            store.public(text)
        store.public(text.replace("(RAM) bootmod3 Map Slot[],", ""))

    def test_what_is_stored_is_clean(self):
        for path in (ROOT / "logs").rglob("*"):
            if path.suffix == ".csv":
                text = path.read_bytes().decode("utf-8")
                self.assertRegex(path.name, store.NAME)
                self.assertEqual(store.public(text), text)


if __name__ == "__main__":
    unittest.main()
