"""python3 -m unittest: no download, a made-up station instead. Needs duckdb."""
import contextlib
import datetime
import io
import json
import os
import pathlib
import random
import tempfile
import unittest

try:
    import climate
except ImportError:
    climate = None
HERE = pathlib.Path(__file__).resolve().parent


@unittest.skipIf(climate is None, "duckdb is not installed")
class Climate(unittest.TestCase):
    def test_slope_and_range(self):
        rng = random.Random(3)
        points = [(y, 10 + 0.03 * (y - 1975) + rng.gauss(0, 0.5)) for y in range(1975, 2025)]
        now, low, high = climate.trend(points, tries=400)
        self.assertTrue(low < 0.3 < high and low < now < high, (now, low, high))
        flat = climate.trend([(y, rng.gauss(0, 1)) for y in range(1975, 2025)], tries=400)
        self.assertTrue(flat[1] < 0 < flat[2], flat)

    def test_real_values_in_the_book(self):
        for station in json.loads((HERE / "years.json").read_text()):
            points = [(station["first"] + i, t) for i, t in enumerate(station["t"]) if t is not None]
            self.assertGreater(climate.trend(points[-50:], tries=200)[1], 0, station["name"])

    def test_colours(self):
        self.assertEqual((climate.colour(0), climate.colour(1), climate.colour(-5)), ("#f2f0eb", "#67000d", "#08306b"))

    def test_report_of_a_made_up_station(self):
        rows, day = ["ID,DATE,ELEMENT,DATA_VALUE,M_FLAG,Q_FLAG,S_FLAG,OBS_TIME"], datetime.date(1960, 1, 1)
        while day.year < 2026:
            season = [-40, -30, 10, 60, 110, 150, 170, 160, 120, 70, 20, -20][day.month - 1] + (day.year - 1960)
            if not (day.year == 1970 and day.month == 1):                                   # a missing January
                rows += [f"X,{day:%Y%m%d},TMAX,{season + 50},,,E,", f"X,{day:%Y%m%d},TMIN,{season - 50},,,E,"]
            day += datetime.timedelta(1)
        rows.append("X,20200701,TMAX,900,,X,E,")                                            # 90 degrees, marked as wrong
        old = os.getcwd()
        with tempfile.TemporaryDirectory() as d:
            os.chdir(d)
            try:
                os.mkdir("data")
                pathlib.Path("data/X.csv").write_text("\n".join(rows))
                pathlib.Path("data/ghcnd-stations.txt").write_text("X".ljust(41) + "TESTVILLE\n")
                with contextlib.redirect_stdout(io.StringIO()) as out:
                    points, normal = climate.report("X")
                page = pathlib.Path("report.html").read_text()
            finally:
                os.chdir(old)
        self.assertEqual(len(points), 65, "1970 has no January and must be missing")
        self.assertAlmostEqual(points[-1][1] - points[0][1], 6.5, places=1)                 # a tenth of a degree per year
        self.assertIn("+1.00 °C per decade", out.getvalue())
        self.assertEqual(page.count("<rect"), 65)


if __name__ == "__main__":
    unittest.main()
