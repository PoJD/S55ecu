import io
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))
import bm3_log as log

HEADER = "Time,Accel. Pedal[%],Engine speed[rpm],Gear[],Load Act. (Rel.)[%],Load Target (Rel.)[%],MAP[psig],note\n"


class LogTest(unittest.TestCase):
    def test_bands(self):
        rows, skipped = log.read(io.StringIO(HEADER + "0,100,3000,3,50,90,5,a\n0.1,100,3100,3,70,90,9,a\n"
                                             "0.2,100,3600,3,80,90,12,a\n0.3,40,3700,3,20,20,0,a\n"
                                             "0.4,100,3700,4,80,90,12,a\n0.5,,,,,,,\n"))
        self.assertEqual((len(rows), skipped), (5, 1))
        self.assertEqual(log.pulls(rows, 3), [
            {"rpm": 3000, "seconds": 0.2, "load": 60.0, "load_target": 90.0, "map_psi": 7.0},
            {"rpm": 3500, "seconds": 0.1, "load": 80.0, "load_target": 90.0, "map_psi": 12.0}])

    def test_missing_or_repeated_column(self):
        for header in (HEADER.replace("Gear[]", "x"), HEADER.replace("note", "Gear"), ""):
            with self.assertRaises(ValueError):
                log.read(io.StringIO(header))


if __name__ == "__main__":
    unittest.main()
