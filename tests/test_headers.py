import io
import unittest

from tools.bm3_headers import inventory


class InventoryTests(unittest.TestCase):
    def test_six_individual_channels(self):
        names = [f"(RAM) Ignition Timing Corr. Cyl. {i} [°]" for i in range(1, 7)]
        log = io.StringIO("Time,Engine speed (1/min)," + ",".join(names) + "\n1,2,3")
        self.assertEqual(inventory(log)["unrecognized_cylinders"], [])
        self.assertEqual(log.readline(), "1,2,3")

    def test_no_inference_from_total_or_advance(self):
        data = "Time;RPM;Ignition Cyl 1;(RAM) Ignition Timing Corr. (Total);Knock Detected"
        out = inventory(io.StringIO(data))
        self.assertEqual(out["unrecognized_cylinders"], list(range(1, 7)))
        self.assertEqual(out["recognized_counts"], {"rpm": 1, "correction_total": 1})

    def test_preamble_quotes_duplicates_and_private_fields(self):
        log = 'PRIVATE\nTime [s],"PRIVATE,FIELD",RPM,Accel. Pedal (%),bootmod3 Map Slot,'
        log += 'Ignition Timing Corr. Cyl. 2,Ignition Timing Corr. Cyl. 2'
        out = inventory(io.StringIO(log))
        self.assertNotIn("PRIVATE", str(out))
        self.assertEqual(out["columns"], 7)
        self.assertEqual(out["recognized_counts"], dict(rpm=1, pedal=1, slot=1, correction_2=2))

    def test_distinct_torque_signals(self):
        data = "Time\t(RAM) Engine Speed\tTorque at Clutch (Target) (Pre-DrivDynmcs)"
        data += "\tTorque at Clutch (Actual) [Nm]\tTorque at Clutch (Target) [Nm]"
        out = inventory(io.StringIO(data))
        self.assertEqual(out["recognized_counts"], dict(rpm=1, torque_actual=1, torque_target=1))

    def test_gear_and_slot_are_independent(self):
        for label in ("Gear (-)", "(RAM) Current Gear", "Gear (Actual)"):
            with self.subTest(label=label):
                data = f"Time,RPM,{label},bootmod3 Map Slot,Gear Target,Gear Ratio"
                out = inventory(io.StringIO(data))
                self.assertEqual(out["recognized_counts"], dict(rpm=1, gear=1, slot=1))

    def test_no_gear_inferred_from_gear_settings(self):
        data = "Time,RPM,Map Slot,Torque by Gear Reduction (%),Gear Target"
        self.assertEqual(inventory(io.StringIO(data))["recognized_counts"], dict(rpm=1, slot=1))

    def test_no_header(self):
        for data in ("", "time,slot", "RPM,accelerator", "Time,Engine speed target"):
            with self.subTest(data=data), self.assertRaises(ValueError):
                inventory(io.StringIO(data))
