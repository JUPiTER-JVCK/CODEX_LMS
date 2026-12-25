"""climate.py: is it getting warmer where I live? Two hundred years of thermometer readings, one answer.

    python3 climate.py find 59.86 17.63          stations near a place, longest record first
    python3 climate.py report SWE00139148        download, check, analyse, write report.html

Data: GHCN-Daily, NOAA National Centers for Environmental Information, public domain. Needs: python3 -m pip install duckdb
"""
import math
import pathlib
import random
import sys
import urllib.request

import duckdb

STATIONS = "https://www.ncei.noaa.gov/pub/data/ghcn/daily/"
BY_STATION = "https://noaa-ghcn-pds.s3.amazonaws.com/csv/by_station/{}.csv"
BASE = (1961, 1990)                                                  # "normal" is the average of these years
CACHE = pathlib.Path("data")


def fetch(url):
    """Download once, then use the copy."""
    path = CACHE / url.rsplit("/", 1)[1]
    if not path.exists():
        CACHE.mkdir(exist_ok=True)
        print("downloading", url)
        with urllib.request.urlopen(url, timeout=120) as r:
            path.write_bytes(r.read())
    return path


def table(name):
    return fetch(STATIONS + name).read_text(encoding="latin-1").splitlines()


def find(lat, lon, count=8, reach=150):
    """Stations within `reach` km whose record goes on to this day. Both files have fixed columns."""
    span = {}
    for line in table("ghcnd-inventory.txt"):
        if line[31:35] in ("TMAX", "TMIN"):
            first, last = int(line[36:40]), int(line[41:45])
            old = span.get(line[:11], (0, 9999))
            span[line[:11]] = max(old[0], first), min(old[1], last)
    newest = max(last for _, last in span.values())
    near = []
    for line in table("ghcnd-stations.txt"):
        first, last = span.get(line[:11], (0, 0))
        if last >= newest - 1:
            a, b = float(line[12:20]), float(line[21:30])
            half = math.sin(math.radians(a - lat) / 2) ** 2 + math.cos(math.radians(lat)) * math.cos(math.radians(a)) * math.sin(math.radians(b - lon) / 2) ** 2
            km = 12742 * math.asin(math.sqrt(half))
            if km <= reach:
                near.append((first, km, line[:11], line[41:71].strip()))
    return sorted(near)[:count]


DAYS = """
CREATE TABLE days AS
  SELECT strptime(CAST("DATE" AS VARCHAR), '%Y%m%d')::DATE AS day,
         max(DATA_VALUE / 10.0) FILTER (ELEMENT = 'TMAX') AS high,          -- stored in tenths of a degree
         max(DATA_VALUE / 10.0) FILTER (ELEMENT = 'TMIN') AS low
  FROM read_csv(?, nullstr = '', types = {'M_FLAG': 'VARCHAR', 'Q_FLAG': 'VARCHAR', 'S_FLAG': 'VARCHAR', 'OBS_TIME': 'VARCHAR'})
  WHERE ELEMENT IN ('TMAX', 'TMIN') AND Q_FLAG IS NULL                       -- a letter here means: failed a plausibility check
  GROUP BY day
  HAVING high IS NOT NULL AND low IS NOT NULL AND high >= low"""

YEARS = """
CREATE TABLE months AS
  SELECT year(day) AS year, month(day) AS month, avg((high + low) / 2) AS t
  FROM days GROUP BY ALL HAVING count(*) >= 25;                              -- a month with more than a few gaps does not count
CREATE TABLE years AS
  SELECT year, avg(t) AS t FROM months GROUP BY year HAVING count(*) = 12;   -- and neither does a year without its January
"""


def slope(points):
    n, mx, my = len(points), sum(x for x, _ in points) / len(points), sum(y for _, y in points) / len(points)
    return sum((x - mx) * (y - my) for x, y in points) / sum((x - mx) ** 2 for x, _ in points)


def trend(points, tries=2000, block=5, seed=1):
    """Degrees per decade, and the range that holds 95% of 2,000 repetitions with re-drawn deviations.
    The deviations are drawn in blocks of five years, because a warm year is often followed by another one."""
    s = slope(points)
    mx, my = sum(x for x, _ in points) / len(points), sum(y for _, y in points) / len(points)
    line = [my + s * (x - mx) for x, _ in points]
    off = [y - p for (_, y), p in zip(points, line)]
    rng, slopes = random.Random(seed), []
    for _ in range(tries):
        drawn = []
        while len(drawn) < len(points):
            at = rng.randrange(len(off) - block + 1)
            drawn += off[at:at + block]
        slopes.append(slope([(x, p + d) for (x, _), p, d in zip(points, line, drawn)]))
    slopes.sort()
    return s * 10, slopes[int(tries * 0.025)] * 10, slopes[int(tries * 0.975)] * 10


def colour(x):
    """Blue below, red above, light in the middle: x from -1 to 1."""
    x = max(-1, min(1, x))
    middle, end = (242, 240, 235), ((103, 0, 13) if x > 0 else (8, 48, 107))
    return "#" + "".join(f"{round(m + (e - m) * abs(x) ** 0.8):02x}" for m, e in zip(middle, end))


def stripes(points, normal, spread, width=900, height=220):
    first, last = points[0][0], points[-1][0]
    w = width / (last - first + 1)
    bars = "".join(f'<rect x="{(y - first) * w:.2f}" width="{w + 0.3:.2f}" height="{height}" fill="{colour((t - normal) / spread)}"><title>{y}: {t:.1f} °C, {t - normal:+.1f}</title></rect>' for y, t in points)
    return f'<svg viewBox="0 0 {width} {height}" role="img" aria-label="One stripe per year, {first} to {last}, blue is colder and red warmer than normal">{bars}</svg>'


def report(station):
    db = duckdb.connect()
    db.execute(DAYS, [str(fetch(BY_STATION.format(station)))])
    db.execute(YEARS)
    points = db.sql("SELECT year, t FROM years ORDER BY year").fetchall()
    normal, spread = db.execute("SELECT avg(t), stddev(t) * 2.6 FROM years WHERE year BETWEEN ? AND ?", BASE).fetchall()[0]
    name = next((line[41:71].strip().title() for line in table("ghcnd-stations.txt") if line.startswith(station)), station)
    recent = [p for p in points if p[0] > points[-1][0] - 50]
    now, low, high = trend(recent)
    decades = db.sql("""
        SELECT year(day) // 10 * 10 AS decade, count(DISTINCT year(day)) AS years,
               round(count(*) FILTER (high >= 25) / years, 1) AS warm_days, round(count(*) FILTER (low < 0) / years, 1) AS frost_nights
        FROM days WHERE year(day) IN (SELECT year FROM years) GROUP BY decade HAVING years >= 8 ORDER BY decade""").fetchall()
    seasons = db.sql("""
        SELECT ['winter', 'spring', 'summer', 'autumn'][month % 12 // 3 + 1] AS season, regr_slope(t, year) * 10 AS per_decade
        FROM months WHERE year > (SELECT max(year) - 50 FROM years) GROUP BY season ORDER BY per_decade DESC""").fetchall()
    warmest = sorted(points, key=lambda p: -p[1])[:10]
    lines = [
        f"{name}: {len(points)} complete years between {points[0][0]} and {points[-1][0]}.",
        f"Normal ({BASE[0]} to {BASE[1]}) is {normal:.1f} °C. The last ten complete years were {sum(t for _, t in points[-10:]) / 10 - normal:+.1f} °C from that.",
        f"Over the last 50 years: {now:+.2f} °C per decade; the middle 95% of the resampled slopes lie between {low:+.2f} and {high:+.2f}.",
        f"Of the ten warmest years, {sum(y >= 2000 for y, _ in warmest)} were after 1999. The warmest was {warmest[0][0]} with {warmest[0][1]:.1f} °C.",
        "Fastest change: " + ", ".join(f"{s} {v:+.2f}" for s, v in seasons) + " °C per decade.",
    ]
    print("\n".join(lines))
    rows = "".join(f"<tr><td>{d}s<td>{w}<td>{f}" for d, _, w, f in decades)
    pathlib.Path("report.html").write_text(
        f"<!doctype html><html lang=en><meta charset=utf-8><meta name=viewport content='width=device-width'><title>{name}</title>"
        "<style>body{max-width:60rem;margin:2rem auto;padding:0 1rem;font:17px/1.6 system-ui}svg{width:100%;height:auto}td,th{padding:.2rem 1.5rem .2rem 0;text-align:left}</style>"
        f"<h1>{name}</h1>{stripes(points, normal, spread)}" + "".join(f"<p>{line}" for line in lines[1:]) +
        f"<table><tr><th>Decade<th>Days above 25 °C per year<th>Nights with frost per year{rows}</table>"
        f"<p><small>Station {station}, GHCN-Daily, NOAA NCEI. Years with gaps are left out.</small></html>", encoding="utf-8")
    print("wrote report.html")
    return points, normal


if __name__ == "__main__":
    if sys.argv[1:2] == ["find"] and len(sys.argv) == 4:
        for first, km, station, name in find(float(sys.argv[2]), float(sys.argv[3])):
            print(f"{station}  since {first}  {km:4.0f} km  {name}")
    elif sys.argv[1:2] == ["report"] and len(sys.argv) == 3:
        report(sys.argv[2])
    else:
        sys.exit(__doc__)
