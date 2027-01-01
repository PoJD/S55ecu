import io
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))
import bm3_log as log

HEADER = ("Time,Accel. Pedal[%],Engine speed[rpm],Gear[],MAP[psig],IAT[F],(RAM) Ignition Timing Corr. Cyl. 4[deg],"
          + ",".join(f"Ignition Timing {c}[deg]" for c in range(1, 7)) + "\n")


def pull(dip=0.0, whole=0.0, pedal=100, count=60):
    """Three seconds in third gear. Cylinder 4, or all of them, retard at one second."""
    lines = []
    for i in range(count):
        angles = [10 - (whole if i >= 20 else 0) - (dip if c == 4 and 20 <= i < 30 else 0) for c in range(1, 7)]
        lines.append(",".join(map(str, [i * 0.05, pedal, 3000 + 50 * i, 3, 14.5, 86, -dip if i == 20 else 0, *angles])))
    return HEADER + "\n".join(lines) + "\n"


class LogTest(unittest.TestCase):
    def pulls(self, text):
        return log.find_pulls(log.read(io.StringIO(text))[0])

    def test_one_cylinder_falling_behind_is_one_event(self):
        found = self.pulls(pull(dip=2.5))
        self.assertEqual(len(found), 1)
        s = log.summary(found[0])
        self.assertEqual([(c, rpm) for c, rpm, _ in s["events"]], [(4, 4000)])
        self.assertAlmostEqual(s["events"][0][2], 2.5)
        self.assertEqual(s["corr"], {4: -2.5})
        self.assertAlmostEqual(s["map"], 2.013, places=2)
        self.assertEqual(s["iat"], (30, 30))
        self.assertIn("worst 2.5 deg cyl 4 at 4000", log.line(s))

    def test_all_cylinders_together_or_a_small_dip_are_not_events(self):
        for text in (pull(), pull(whole=5), pull(dip=1)):
            self.assertEqual(log.drops(self.pulls(text)[0]), [])

    def test_what_is_not_a_pull(self):
        self.assertEqual(self.pulls(pull(pedal=80)), [])
        self.assertEqual(self.pulls(pull(count=15)), [])

    def test_bad_rows_and_headers(self):
        self.assertEqual(log.read(io.StringIO(pull() + "1,2\n,,\n"))[1], 2)
        with self.assertRaisesRegex(ValueError, "angle6"):
            log.read(io.StringIO(HEADER.replace("Ignition Timing 6", "x")))
        self.assertIsNone(log.column("MAP[furlong]")[0])


if __name__ == "__main__":
    unittest.main()
