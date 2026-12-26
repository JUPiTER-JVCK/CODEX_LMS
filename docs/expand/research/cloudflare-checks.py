#!/usr/bin/env python3
"""Check the exact examples written in cloudflare.md."""

from pathlib import Path

BRIEF = Path(__file__).with_name("cloudflare.md").read_text(encoding="utf-8")


def require(phrase):
    if phrase not in BRIEF:
        raise AssertionError(f"brief is missing: {phrase}")


def header(headers, name):
    for key, value in headers.items():
        if key.lower() == name:
            return value
    return None


def source_of(headers):
    value = header(headers, "x-answer")
    if value in {"cache", "edge", "origin"}:
        return value
    return "unknown"


def is_hit(headers):
    value = header(headers, "cf-cache-status")
    return value is not None and value.upper() == "HIT"


def check_time():
    rows = []
    for line in BRIEF.splitlines():
        if line.startswith("| ") and not line.startswith("| ---") and "Minutes" not in line:
            cells = [cell.strip().replace("*", "") for cell in line.strip("|").split("|")]
            if len(cells) == 9 and cells[0] not in {"Section", "Sum"}:
                try:
                    rows.append([float(cells[i].replace(",", "")) for i in range(1, 9)])
                except ValueError:
                    pass
    if len(rows) != 9:
        raise AssertionError(f"expected 9 section rows, found {len(rows)}")
    words = sum(row[0] for row in rows)
    code = sum(row[1] for row in rows)
    runs = sum(row[2] for row in rows)
    labs = sum(row[3] for row in rows)
    exercises = sum(row[4] for row in rows)
    term = sum(row[5] for row in rows)
    questions = sum(row[6] for row in rows)
    minutes = sum(row[7] for row in rows)
    computed = words / 200 + code / 6 + runs * 0.5 + labs * 5 + exercises * 12 + term * 5 + questions
    assert words == 12000, words
    assert code == 48, code
    assert labs == 8
    assert exercises == 2
    assert term == 4
    assert questions == 8
    assert 160 <= minutes <= 180
    assert abs(computed - minutes) < 0.01, (computed, minutes)
    assert abs(minutes - 162) < 0.01, minutes
    for row in rows:
        row_minutes = row[0] / 200 + row[1] / 6 + row[2] * 0.5 + row[3] * 5 + row[4] * 12 + row[5] * 5 + row[6]
        assert abs(row_minutes - row[7]) < 0.01, (row, row_minutes)
    require("60 + 8 + 2 + 40 + 24 + 20 + 8 = 162 minutes")


def main():
    require("# Research brief: Cloudflare")
    require("Where did this request get its answer: cache, edge or origin?")
    require("Ready on http://127.0.0.1:8787")
    require("4.177.0")
    require("X-Answer: edge")
    require("x-answer: cache")
    require("CF-Cache-Status: HIT")
    require("X-Answer: origin")
    require("lab plain")
    require("X-Lab: fresh")
    require("Network connection lost")
    require("They do not pause or limit usage")
    require("NOT RUN")
    require("budget alert")
    for number in range(1, 9):
        require(f"### Lab {number} —")
    lab_block = BRIEF.split("### Lab 1", 1)[1].split("## 6.", 1)[0]
    if "/edge" in lab_block or "/from-origin" in lab_block or "edge answer" in lab_block:
        raise AssertionError("a lab uses a project path or the project body")

    assert source_of({"X-Answer": "edge"}) == "edge"
    assert source_of({"x-answer": "cache"}) == "cache"
    assert source_of({"X-Answer": "origin"}) == "origin"
    assert source_of({}) == "unknown"
    require('`{ "X-Answer": "edge" }` returns `edge`')
    require("`{}` returns `unknown`")

    assert is_hit({"CF-Cache-Status": "HIT"}) is True
    assert is_hit({"cf-cache-status": "hit"}) is True
    assert is_hit({"CF-Cache-Status": "MISS"}) is False
    assert is_hit({}) is False
    require('`{ "CF-Cache-Status": "HIT" }` is true')
    require("`{}` is false")

    check_time()
    print("all checks passed")


if __name__ == "__main__":
    main()
