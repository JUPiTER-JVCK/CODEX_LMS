#!/usr/bin/env python3
"""Check the exact examples written in cloudflare.md."""

import re
from pathlib import Path

BRIEF = Path(__file__).with_name("cloudflare.md").read_text(encoding="utf-8")


def require(phrase):
    if phrase not in BRIEF:
        raise AssertionError(f"brief is missing: {phrase}")


def from_cache(headers):
    lowered = {str(key).lower(): str(value) for key, value in headers.items()}
    return lowered.get("cf-cache-status", "").lower() == "hit" and "age" in lowered


def origin_was_asked(log_lines, path):
    return f"origin saw {path}" in log_lines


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
    require("Where did this request get its answer: the Worker, the cache, or the origin?")
    require("hera.ns.cloudflare.com.")
    require("elliott.ns.cloudflare.com.")
    require("192.0.2.2")
    require("CF-Cache-Status")
    require("25.5 ms")
    require("origin saw /item")
    require("page body")
    require("origin body")
    require("4.177.0")
    require("outbound-only")
    require("start with Workers")
    require("NOT RUN")
    require("no header that states the answer")
    require("request 1 sets the counter to 1 and is allowed")
    require("Request 3 raises the counter above 2 and is blocked")
    require("a few seconds")
    require("lock icon")
    require("expired, self-signed or missing certificate can produce 526")
    require("missing certificate can produce 525")
    if "Count 2 reaches the limit and is block" in BRIEF:
        raise AssertionError("Lab 5 still blocks the request that reaches a limit of 2")
    if "### Lab 4 — Full or Full (strict)" in BRIEF:
        raise AssertionError("Lab 4 is still the old Full versus Full (strict) card")
    if "X-Answer" in BRIEF:
        raise AssertionError("the brief still names the header that stated the answer")
    for number in range(1, 9):
        require(f"### Lab {number} —")
    before_labs = BRIEF.split("### Lab 1", 1)[0]
    if "page body" in before_labs or "origin body" in before_labs or "25.5 ms" in before_labs:
        raise AssertionError("a project result is stated before the labs")
    lab_block = BRIEF.split("### Lab 1", 1)[1].split("## 6.", 1)[0]
    if "/page" in lab_block or "/item" in lab_block or "page body" in lab_block or "origin body" in lab_block:
        raise AssertionError("a lab uses a project path or a project body")
    if re.search(r"match(ing)? quiz|naming quiz", BRIEF, re.I):
        raise AssertionError("a quiz lab is still described")
    if "reader records their own" in BRIEF.lower():
        raise AssertionError("a lab still asks the reader to record their own result")

    assert from_cache({"CF-Cache-Status": "HIT", "Age": "0"}) is True
    assert from_cache({"cf-cache-status": "hit", "age": "0"}) is True
    assert from_cache({"Cache-Control": "max-age=60"}) is False
    assert from_cache({}) is False
    assert from_cache({"CF-Cache-Status": "HIT"}) is False
    require('`{ "CF-Cache-Status": "HIT", "Age": "0" }` is true')
    require("`{}` is false")

    assert origin_was_asked(["origin saw /lab-item"], "/lab-item") is True
    assert origin_was_asked(["origin saw /lab-item"], "/lab-note") is False
    assert origin_was_asked([], "/lab-item") is False
    require("path `/lab-item` is true")
    require("path `/lab-note` is false")

    check_time()
    print("all checks passed")


if __name__ == "__main__":
    main()
