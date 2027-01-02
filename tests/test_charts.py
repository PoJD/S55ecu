from pathlib import Path
import sys
import unittest
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import bm3_plan as p
import map_charts as charts


class ChartTest(unittest.TestCase):
    def test_the_page_and_pictures_match_the_map(self):
        for path, content in charts.project_files().items():
            self.assertTrue(path.is_file() and path.read_text(encoding="utf-8") == content,
                            f"{path.relative_to(ROOT)} is out of date. Run python3 tools/map_charts.py")

    def test_stock_is_what_bmw_publishes(self):
        car = p.load_car("f87-m2c-6mt")
        self.assertEqual(charts.stock_nm(car, 2500), 550)
        for rpm in car["bmw_nm_rpm"]:
            self.assertAlmostEqual(charts.stock_nm(car, rpm), 550, delta=1.5)
        for rpm in car["bmw_kw_rpm"]:
            self.assertAlmostEqual(charts.stock_nm(car, rpm) * rpm / 9549.3, 302, delta=1)

    def test_nothing_is_drawn_outside(self):
        config = p.load_config(charts.CONFIG.read_text(encoding="utf-8"))
        for name, svg in charts.pictures(config).items():
            root = ET.fromstring(svg)
            height = float(root.get("height"))
            for line in root.iter("{http://www.w3.org/2000/svg}polyline"):
                for x, y in (map(float, point.split(",")) for point in line.get("points").split()):
                    self.assertTrue(charts.LEFT <= x <= charts.WIDTH and charts.TOP <= y <= height, name)


if __name__ == "__main__":
    unittest.main()
