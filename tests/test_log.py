import contextlib
import io
from pathlib import Path
import sys
import tempfile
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

    def test_slots_are_never_averaged(self):
        lines = pull(count=120).splitlines()
        mixed = "\n".join([lines[0] + ",(RAM) bootmod3 Map Slot[]"]
                          + [line + (",1" if i < 60 else ",3") for i, line in enumerate(lines[1:])])
        self.assertEqual([log.summary(p)["slot"] for p in self.pulls(mixed)], [1, 3])

    def test_a_missing_channel_is_not_a_clean_result(self):
        s = log.summary(self.pulls(pull())[0])
        self.assertIsNone(s["knock"])
        self.assertIn("knock flag not logged", log.line(s))
        lines = pull().splitlines()
        flagged = "\n".join([lines[0] + ",Knock Detected[0/1]"] + [line + ",0" for line in lines[1:]])
        s = log.summary(self.pulls(flagged)[0])
        self.assertEqual(s["knock"], 0)
        self.assertNotIn("knock", log.line(s).lower())
        with tempfile.TemporaryDirectory() as folder:
            path, output = Path(folder) / "log.csv", io.StringIO()
            path.write_text(pull(pedal=40))
            with contextlib.redirect_stdout(output):
                log.main([str(path)])
        self.assertIn("0 pulls. Nothing here says anything about full load", output.getvalue())
        self.assertIn("Not logged: slot, knock, corr1", output.getvalue())

    def test_gaps_are_found_in_the_whole_log(self):
        rows = log.read(io.StringIO(pull(pedal=40)))[0]
        self.assertEqual(log.timing(rows), "  Timing: 0.050 s a row")
        self.assertIn("1 gaps, worst 1.05 s at 1.0 s", log.timing(rows[:21] + rows[41:]))

    def test_bad_rows_and_headers(self):
        self.assertEqual(log.read(io.StringIO(pull() + "1,2\n,,\n"))[1], 2)
        with self.assertRaisesRegex(ValueError, "angle6"):
            log.read(io.StringIO(HEADER.replace("Ignition Timing 6", "x")))
        self.assertIsNone(log.column("MAP[furlong]")[0])


if __name__ == "__main__":
    unittest.main()
