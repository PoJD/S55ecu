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

    def test_private_content_stops_everything(self):
        for bad in ("FAKEFAKEFAKE12345", "someone@example.com", "Latitude[deg]", "auth0|abc", "0123456789abcdef01234567"):
            (self.source / NAMES[1]).write_text(HEAD + ROWS + bad)
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                store.store(self.source, self.target)
        self.assertFalse(self.target.exists())

    def test_what_is_stored_is_clean(self):
        for path in (ROOT / "logs").glob("*"):
            if path.suffix == ".csv":
                text = path.read_bytes().decode("utf-8")
                self.assertRegex(path.name, store.NAME)
                self.assertEqual(store.public(text), text)


if __name__ == "__main__":
    unittest.main()
