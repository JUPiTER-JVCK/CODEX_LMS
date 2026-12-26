#!/usr/bin/env python3
"""Check the exact examples written in devtools.md."""

import re
from pathlib import Path

BRIEF = Path(__file__).with_name("devtools.md").read_text(encoding="utf-8")


def require(phrase):
    if phrase not in BRIEF:
        raise AssertionError(f"brief is missing: {phrase}")


def lab4_rules():
    match = re.search(
        r"[Tt]he list length is `(\d+)`\. When `i` is `(\d+)`, `list\[i\]` is `undefined` and the read of `online` throws\. "
        r"The summary stays `([^`]+)`\. Changing the loop to `i < list\.length` makes the summary `([^`]+)`\.",
        BRIEF,
    )
    if not match:
        raise AssertionError("Lab 4 rules sentence was not found")
    return match.groups()


def lab5_rules():
    match = re.search(
        r"the first request is `(\d+) ([^`]+)` and size `(\d+)`\. The revalidated request is `(\d+)` and size `(\d+)`\.",
        BRIEF,
    )
    if not match:
        raise AssertionError("Lab 5 rules sentence was not found")
    return match.groups()


def scrape_rules():
    match = re.search(
        r"four clients; the second client is `([^`]+)` at `([^`]+)`; the fourth link is `([^`]+)`; the third MAC is `([^`]+)`\.",
        BRIEF,
    )
    if not match:
        raise AssertionError("scrape check-value sentence was not found")
    return match.groups()


def safari_only():
    match = re.search(
        r"Chrome 159 set the status to `([^`]+)`\. Safari 26\.6\.2 reported `([^`]+)` at `safari-only\.html` line (\d+), column (\d+)\.",
        BRIEF,
    )
    if not match:
        raise AssertionError("Safari-only recording sentence was not found")
    return match.groups()


def cors_recording():
    match = re.search(
        r"The page’s `catch` received `([^`]+)`\. Safari 26\.6\.2’s page `catch` received `([^`]+)`\.",
        BRIEF,
    )
    if not match:
        raise AssertionError("CORS catch sentence was not found")
    return match.groups()


def count_online(devices, inclusive):
    online = 0
    last = len(devices) + 1 if inclusive else len(devices)
    for i in range(last):
        item = devices[i] if i < len(devices) else None
        if item is None:
            raise TypeError("undefined")
        if item["online"]:
            online += 1
    return online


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
    if len(rows) != 10:
        raise AssertionError(f"expected 10 section rows, found {len(rows)}")
    words = sum(row[0] for row in rows)
    code = sum(row[1] for row in rows)
    runs = sum(row[2] for row in rows)
    labs = sum(row[3] for row in rows)
    js = sum(row[4] for row in rows)
    term = sum(row[5] for row in rows)
    questions = sum(row[6] for row in rows)
    minutes = sum(row[7] for row in rows)
    computed = words / 200 + code / 6 + runs * 0.5 + labs * 5 + js * 12 + term * 5 + questions
    assert words == 9800, words
    assert code == 60, code
    assert labs == 9
    assert js == 3
    assert term == 6
    assert questions == 8
    assert 160 <= minutes <= 180
    assert abs(computed - minutes) < 0.01, (computed, minutes)
    assert abs(minutes - 180) < 0.01, minutes
    for row in rows:
        row_minutes = row[0] / 200 + row[1] / 6 + row[2] * 0.5 + row[3] * 5 + row[4] * 12 + row[5] * 5 + row[6]
        assert abs(row_minutes - row[7]) < 0.01, (row, row_minutes)
    require("49 + 10 + 2 + 45 + 36 + 30 + 8 = 180 minutes")


def main():
    require("Chapter ID stays `devtools`")
    require("`data/base/devtools.json`")
    require("`data/base/` has no `cookies.json`")
    require("`chapters/ch_9_cookies.py`")
    require("Cannot read properties of undefined (reading 'online')")
    require("undefined is not an object (evaluating 'list[i].online')")
    require("`200 text/javascript 675`")
    require("status `304` and size `0`")
    require("`{\"ok\":true,\"attempt\":2}`")
    require("`Cookie`, `Set-Cookie` and `Authorization`")
    require("Why does this page break only in Safari?")
    require("Timelines")
    require("window.showOpenFilePicker is not a function")
    require("missing: using file input")
    require("long tasks ms: 80")
    require("Responsive Design Mode")
    require("Lighthouse")
    require("Lab 9 — Find the long task")
    if "The plan is 176" in BRIEF or "The plan is 178" in BRIEF:
        raise AssertionError("time plan is inconsistent")
    if "### Lab 1 — The same question in both browsers" in BRIEF:
        raise AssertionError("Lab 1 is still the naming quiz")
    require("Enable the Web Inspector toggle.")
    require("Apps > Safari")
    require("No 'Access-Control-Allow-Origin' header is present on the requested resource.")
    require("indexedDB pi | cache cached-app")
    require("Lab 1 was a four-question quiz, and Lab 2 repeated the scrape exercise.")
    if "### Lab 1 — Which panel answers the question" in BRIEF:
        raise AssertionError("Lab 1 is still the old quiz")
    if "### Lab 2 — Scrape the client table" in BRIEF:
        raise AssertionError("Lab 2 still repeats the scrape exercise")

    length, index, summary, fixed = lab4_rules()
    assert length == index == "4"
    assert summary == "loading..."
    assert fixed == "3 of 4 online"
    devices = [
        {"name": "router", "online": True},
        {"name": "pi", "online": True},
        {"name": "nas", "online": False},
        {"name": "printer", "online": True},
    ]
    try:
        count_online(devices, inclusive=True)
        raised = False
    except TypeError:
        raised = True
    assert raised
    assert count_online(devices, inclusive=False) == 3

    status, mime, size, again, again_size = lab5_rules()
    assert (status, mime, size, again, again_size) == ("200", "text/javascript", "675", "304", "0")

    name, ip, link, mac = scrape_rules()
    assert (name, ip, link, mac) == ("pi", "192.168.1.50", "wired", "3c:2a:f4:12:34:70")

    chrome_status, safari_error, line, column = safari_only()
    assert chrome_status == "today 2026-12-25"
    assert safari_error == "ReferenceError: Can't find variable: Temporal"
    assert (line, column) == ("11", "21")
    require("today 2026-12-25")
    require("Can't find variable: Temporal")
    require("showOpenFilePicker type: function")

    chrome_catch, safari_catch = cors_recording()
    assert chrome_catch == "TypeError: Failed to fetch"
    assert safari_catch == "TypeError: Load failed"

    check_time()
    print("all checks passed")


if __name__ == "__main__":
    main()
