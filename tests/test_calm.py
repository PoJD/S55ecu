import io
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))
import bm3_calm as calm
import bm3_log as log

HEADER = ("Time,Accel. Pedal[%],Engine speed[rpm],Gear[],Vehicle Speed[km/h],STFT Bank 1 (CtrlFactWord)[],"
          "Lambda Act. (Bank 1)[AFR],Lambda Target[AFR],HPFP Act.[psia],HPFP (Target)[psia],"
          + ",".join(f"Ignition Timing {c}[deg]" for c in range(1, 7)) + "\n")


def drive(rpm=lambda i: 2000, gear=lambda i: 3, pedal=lambda i: 10, angle=lambda i: 20, count=600):
    """Thirty seconds at 60 km/h in third."""
    return log.read(io.StringIO(HEADER + "\n".join(
        ",".join(map(str, [i * 0.05, pedal(i), rpm(i), gear(i), 60, 1.02, 14.8, 14.7, 950, 1000, *[angle(i)] * 6]))
        for i in range(count)) + "\n"))[0]


class CalmTest(unittest.TestCase):
    def test_a_wave_is_found_and_a_steady_climb_is_not(self):
        self.assertEqual(calm.surges(drive(rpm=lambda i: 2000 + i / 10)), [])
        found = calm.surges(drive(rpm=lambda i: 2000 + (60 if 300 <= i < 303 else 0)))
        self.assertEqual(len(found), 1)
        self.assertAlmostEqual(found[0][0], 15, delta=0.8)

    def test_shifts_and_the_clutch_are_not_jerks(self):
        wave = {"rpm": lambda i: 2000 + (60 if 300 <= i < 303 else 0)}
        self.assertEqual(calm.surges(drive(**wave, gear=lambda i: 3 if i < 320 else 4)), [])
        self.assertEqual(calm.surges(drive(rpm=lambda i: 2000 if i < 300 else 1300 + i % 2 * 80)), [])

    def test_steps_by_phase(self):
        # A lift at 10 s. One step half a second after it, one in steady driving, one too small.
        result = calm.ignition_steps(drive(pedal=lambda i: 0 if 195 <= i <= 200 else 10,
                                           angle=lambda i: 20 - 8 * (i >= 210) + 8 * (i >= 400) + 3 * (i >= 500)))
        self.assertEqual([steps for _, steps in result.values()], [1, 0, 1])
        self.assertAlmostEqual(result["first second after a lift"][0], 1, delta=0.1)

    def test_report(self):
        text = "\n".join(calm.report(drive()))
        for part in ("trim bank 1 1.020", "lambda bank 1 +0.7% from target, over 5 % off in 0% of rows", "rail 95% of target", "Not logged: slot",
                     "0 in 0 s, too short to compare", "Surges over 40 rpm: 0"):
            self.assertIn(part, text)

        rows = drive()
        for i, row in enumerate(rows):  # Audit A001: the mean is zero and the mixture is far off.
            row["lambda 1"] = row["lambda target"] * (1.15 if i % 2 else 0.85)
        self.assertIn("+0.0% from target, over 5 % off in 100% of rows", "\n".join(calm.report(rows)))


if __name__ == "__main__":
    unittest.main()
