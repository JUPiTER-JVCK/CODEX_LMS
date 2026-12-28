#!/usr/bin/env python3
"""Check the numbers, code and shape of screens.md. Run: python3.12 -B docs/media/research/screens-checks.py"""

import ast
import contextlib
import io
import math
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
BRIEF = (HERE / "screens.md").read_text(encoding="utf-8")

sys.path.insert(0, str(ROOT / "tools"))
from restructure import EACH, PACE, in_fives  # noqa: E402  the one formula of Task 1.4

def require(*phrases):
    for phrase in phrases:
        assert phrase in BRIEF, f"brief is missing: {phrase}"


def block(lang, tag):
    m = re.search(rf"```{lang} {re.escape(tag)}\n(.*?)```", BRIEF, re.S)
    assert m, f"no block {lang} {tag}"
    return m.group(1)


def run(code, argv=None):
    out, old = io.StringIO(), sys.argv
    sys.argv = argv or ["x"]
    try:
        with contextlib.redirect_stdout(out):
            exec(compile(code, "brief", "exec"), {"__name__": "__main__"})
    finally:
        sys.argv = old
    return out.getvalue()


def sections():
    """One row per section of part 4: name, words (draft and analogy), code lines, run blocks, labs."""
    body = BRIEF.split("## 4. Sections")[1].split("## 5. Labs")[0]
    rows = []
    for chunk in re.split(r"^### ", body, flags=re.M)[1:]:
        head, _, text = chunk.partition("\n")
        name = head.split("`")[1] if "`" in head else "opening"
        codes = re.findall(r"```python run:\w+\n(.*?)```", text, re.S)
        labs = len(re.findall(r"^\*\*Lab:\*\*", text, re.M))
        draft = re.split(r"\*\*(?:Analogy:|Picture|Then:)", text)[0]
        draft = re.sub(r"```.*?```", " ", draft, flags=re.S)
        draft += " " + " ".join(re.findall(r"^\*\*Analogy:\*\*(.*)$", text, re.M))
        words = len([w for w in draft.split() if re.search(r"\w", w)])
        lines = sum(bool(x.strip()) for c in codes for x in c.splitlines())
        rows.append((name, words, lines, len(codes), labs))
    return rows


def examples():
    tags = re.findall(r"```python run:(\w+)", BRIEF)
    for tag in tags:
        assert run(block("python", "run:" + tag)) == block("text", "out:" + tag), f"output of {tag} differs"
    return len(tags)


def exercises():
    ids = re.findall(r"```python solution:([\w-]+)", BRIEF)
    for ident in ids:
        check = block("python", "check:" + ident)
        solved = {}
        exec(block("python", "solution:" + ident), solved)
        exec(check, solved)
        start = {}
        exec(block("python", "starter:" + ident), start)
        try:
            exec(check, start)
        except AssertionError:
            pass
        else:
            raise AssertionError(f"the starter of {ident} already passes")
    return ids


def project():
    screen = block("python", "file:screen.py")
    ast.parse(screen)
    assert run(screen, ["screen.py", "2560", "1600", "13.3", "50"]) == block("text", "out:screen")

    solved = {}
    exec(block("python", "solution:screens-ex-contacts"), solved)
    log = block("csv", "file:touch-log.csv")
    assert log.split()[0] == "time_ms,code,value"
    reader = {"contacts": solved["contacts"], "open": lambda name: io.StringIO(log)}
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        exec(block("python", "step:read-log"), reader)
    printed = out.getvalue().splitlines()
    assert [int(line.split()[0]) for line in printed] == [0, 90, 600, 800, 1000, 1040], printed
    require("six snapshots at 0, 90, 600, 800, 1000 and 1040 ms")
    events, times = reader["events"], reader["times"]
    frames = solved["contacts"](events)
    assert frames == [
        {41: (540, 960)},
        {},
        {42: (400, 900), 43: (680, 1020)},
        {42: (300, 840), 43: (780, 1080)},
        {43: (780, 1080)},
        {},
    ], frames
    assert times[1] - times[0] == 90 < 300, "the first gesture is a tap by the project's rule"
    assert math.dist(*frames[3].values()) > math.dist(*frames[2].values()), "the two fingers spread apart"


def numbers():
    ppi = lambda w, h, d: math.hypot(w, h) / d
    ppd = lambda density, cm: 2 * (cm / 2.54) * math.tan(math.radians(0.5)) * density

    # pixels and the density lab
    assert 1920 * 1080 == 2_073_600 and 3840 * 2160 == 8_294_400 == 4 * 2_073_600
    assert 1920 * 1080 * 3 == 6_220_800
    monitor = ppi(3840, 2160, 27)
    assert (round(ppd(monitor, 60), 1), round(ppd(monitor, 120), 1)) == (67.3, 134.6)
    lab_tv, lab_monitor = ppd(ppi(3840, 2160, 55), 250), ppd(ppi(3840, 2160, 32), 75)
    assert (round(lab_tv), round(lab_monitor)) == (138, 71)
    assert ppd(ppi(3840, 2160, 55), 75) < lab_monitor, "at one distance the bigger screen has fewer pixels per degree"
    require("67.3 pixels per degree at 60 cm and 134.6 at 120 cm")

    # shapes: same diagonal, area = d^2 * w*h / (w^2 + h^2)
    area = lambda d, w, h: d * d * w * h / (w * w + h * h)
    assert (round(area(27, 16, 9)), round(area(27, 4, 3))) == (312, 350)
    assert (3840 - 2160 * 16 // 10) // 2 == 192 and (3840 - 2160 * 4 // 3) // 2 == 480

    # television names
    assert 3840 / 1920 == 2 and 3840 / 1280 == 3 and 1080 / 720 == 1.5

    # matrix lab, ideal model
    assert 64 * 100 == 6400

    # LED wall
    assert 1920 * 1.25 / 1000 == 2.4

    # refresh
    assert (round(1000 / 60, 2), round(1000 / 120, 2), round(1000 / 240, 1)) == (16.67, 8.33, 4.2)
    assert 1800 / 90 == 20 and round(1000 / 90, 1) == 11.1 and 1800 / 60 == 30

    # resistive: the lab steps in 10 %, so neither answer can be produced on it
    assert (round(2.475 / 3 * 100, 1), round(0.495 / 3 * 100, 1)) == (82.5, 16.5)  # the 3 V mistake
    x, y = round(2.475 / 3.3 * 100, 6), round(0.495 / 3.3 * 100, 6)
    assert (x, y) == (75, 15) and x % 10 and y % 10
    assert 1.65 / 3.3 == 0.5

    # capacitive
    assert 5 / 20 == 0.25 and 5 / 100 == 0.05

    # grid: self = one per line, mutual = one per crossing
    assert (9 + 12, 9 * 12) == (21, 108)
    candidates = lambda touches: len({r for r, _ in touches}) * len({c for _, c in touches})
    assert candidates([(2, 3), (5, 7)]) == 4 and candidates([(0, 0), (1, 1), (2, 2)]) == 9

    # the wear lab's own rule: 0.01 % of light for each hour at full level;
    # the moving logo shares the same hours over 10 places that do not overlap
    left = lambda hours, level, places: round(100 - hours / places * level * 0.01, 6)
    for hours in (500, 1000, 2000):
        for level in (0.5, 1.0):
            still, each = left(hours, level, 1), left(hours, level, 10)
            assert round(10 * (100 - each), 6) == round(100 - still, 6), "moving the logo spreads the same wear"
    assert (left(2000, 1.0, 1), left(2000, 1.0, 10)) == (80, 98)
    assert (100 - left(1500, 0.5, 1), 100 - left(500, 1.0, 1)) == (7.5, 5.0)


def study_time(runs, exercise_ids):
    rows = sections()
    words = sum(r[1] for r in rows)
    lines = sum(r[2] for r in rows)
    assert sum(r[3] for r in rows) == runs
    labs = len(re.findall(r"^### `lab-screens-", BRIEF, re.M))
    assert sum(r[4] for r in rows) == labs
    think = len(re.findall(r"^- `screens-ex-", BRIEF, re.M))
    questions = len(re.findall(r"^\d+\. ", BRIEF.split("**Checkpoint `screens-check`**")[1].split("**Glossary terms:**")[0], re.M))
    total = (words / PACE["words"] + lines / PACE["code"] + runs * EACH["run"] + labs * EACH["lab"]
             + len(exercise_ids) * EACH["py"] + think * EACH["think"] + questions * EACH["question"])
    assert (runs, labs, len(exercise_ids), think, questions) == (5, 7, 2, 4, 10)
    assert 90 <= in_fives(total) <= 200
    cells = [f"`{r[0]}` {r[1]}/{r[2]}/{r[3]}/{r[4]}" for r in rows]
    sums = "/".join(str(sum(r[i] for r in rows)) for i in range(1, 5))
    table = ["Per section, words/code lines/run blocks/labs: " + "; ".join(cells) + f". **Sum** {sums}."]
    values = {"WORDTABLE": "\n".join(table), "WORDS": f"{words:,}", "WMIN": f"{words / PACE['words']:.1f}",
              "LINES": str(lines), "LMIN": f"{lines / PACE['code']:.1f}", "TOTAL": f"{total:.1f}", "STATED": str(in_fives(total))}
    return values


def shape():
    heads = re.findall(r"^## (\d+)\. ", BRIEF, re.M)
    assert heads == [str(n) for n in range(1, 11)], heads
    count = len(BRIEF.split())
    assert count <= 6000, f"{count} words, the limit is 6,000"
    ids = re.findall(r"^### `([a-z-]+)`: ", BRIEF, re.M)
    assert len(ids) == len(set(ids)), ids
    for path in (ROOT / "chapters").glob("*.py"):
        if path.name == "ch_screens.py":
            continue
        text = path.read_text(encoding="utf-8")
        assert "screens-ex-" not in text and "lab-screens-" not in text, f"ID already used in {path.name}"
    cited = {int(n) for group in re.findall(r"\[SOURCE ([\d, ]+)", BRIEF) for n in group.split(",") if n.strip()}
    listed = {int(n) for n in re.findall(r"^(\d+)\. ", BRIEF.split("## 10. Sources")[1], re.M)}
    assert cited <= listed, f"cited but not listed: {sorted(cited - listed)}"
    for barred in ("openstax", "ss64.com", "ccrma.stanford", "macbook", "UNVERIFIED"):
        assert barred.lower() not in BRIEF.lower(), f"the brief holds: {barred}"
    return count


def main():
    runs = examples()
    ids = exercises()
    project()
    numbers()
    values = study_time(runs, ids)
    if "--fill" in sys.argv:  # used once, to write the computed figures into the brief
        text = BRIEF
        for key, value in values.items():
            text = re.sub(rf"\b{key}\b", lambda _: value, text)
        (HERE / "screens.md").write_text(text, encoding="utf-8")
        print(values)
        return
    for key, value in values.items():
        assert not re.search(rf"\b{key}\b", BRIEF), f"unfilled figure {key}"
    require(values["WORDTABLE"], f"{values['WORDS']} words / 200 = {values['WMIN']}",
            f"{values['LINES']} run-block code lines / 6 = {values['LMIN']}",
            f"**{values['TOTAL']}**, shown in fives as **{values['STATED']}**", f"**{values['STATED']} minutes**")
    print(f"study time: {values['TOTAL']} minutes, shown as {values['STATED']}")
    print(f"words in brief: {shape()}")
    print("all checks passed")


if __name__ == "__main__":
    main()
