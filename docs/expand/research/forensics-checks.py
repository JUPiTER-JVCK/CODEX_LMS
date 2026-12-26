#!/usr/bin/env python3
"""Research checks for forensics.md. Not chapter code.

Exercise B uses the timestamps written in the brief. If that example changes,
these checks fail.
"""

import re
from datetime import datetime, timedelta
from pathlib import Path

BRIEF = Path(__file__).with_name("forensics.md").read_text(encoding="utf-8")
STAMP = "%Y-%m-%d %H:%M"


def require(phrase):
    if phrase not in BRIEF:
        raise AssertionError(f"brief is missing: {phrase}")


def parse_stamp(value):
    return datetime.strptime(value, STAMP)


def exercise_example():
    match = re.search(
        r"Event `late` is `(\d{4}-\d{2}-\d{2} \d{2}:\d{2})` UTC\. "
        r"At UTC\+(\d+) that is `(\d{4}-\d{2}-\d{2} \d{2}:\d{2})`\. "
        r"A deadline of `(\d{4}-\d{2}-\d{2} \d{2}:\d{2})` does not include `late`",
        BRIEF,
    )
    if not match:
        raise AssertionError("exercise B example sentence was not found")
    starter = re.search(
        r"For deadline `(\d{4}-\d{2}-\d{2} \d{2}:\d{2})`, the starter treats `(\d{4}-\d{2}-\d{2} \d{2}:\d{2})` as before the deadline",
        BRIEF,
    )
    if not starter:
        raise AssertionError("exercise B starter sentence was not found")
    return {
        "utc": match.group(1),
        "zone": int(match.group(2)),
        "local": match.group(3),
        "deadline_0100": match.group(4),
        "starter_deadline": starter.group(1),
        "starter_utc": starter.group(2),
    }


def before_deadline(events, zone_hours, deadline):
    if zone_hours is None:
        raise ValueError("zone")
    limit = parse_stamp(deadline)
    names = []
    for event in events:
        local = parse_stamp(event["utc"]) + timedelta(hours=zone_hours)
        if local < limit:
            names.append(event["name"])
    return sorted(names)


def before_starter(events, zone_hours, deadline):
    limit = parse_stamp(deadline)
    return sorted(event["name"] for event in events if parse_stamp(event["utc"]) < limit)


def intact_deleted(entries, free_clusters):
    seen = set()
    for entry in entries:
        for cluster in entry["clusters"]:
            if cluster in seen:
                raise ValueError("cluster reused across entries")
            seen.add(cluster)
    names = []
    for entry in entries:
        if entry["deleted"] and entry["clusters"] and all(c in free_clusters for c in entry["clusters"]):
            names.append(entry["name"])
    return sorted(names)


def intact_starter(entries, free_clusters):
    return sorted(entry["name"] for entry in entries if entry["deleted"])


def check_brief_examples():
    require("chapter ID `forensics`")
    require("`data/base/files.json`")
    require("because 02:00 is not before 01:00")
    require("Do not wrap times into one day")
    require("If both times are reduced to a clock time on one day, `00:30` sorts before `08:00`, and the order is lost.")
    require("It has no deletion-time field")
    require("`i_dtime` is “Deletion Time, in seconds since the epoch.”")
    require("`USN_REASON_FILE_DELETE` is `0x00000200`")
    require("The main recovery case is NTFS")
    require("this `debugfs` deletion did not clear the block pointers `icat` needs")
    sentence = "A normal `rm` clears what `icat` needs, while `debugfs` removal does not."
    if BRIEF.count(sentence) != 2:
        raise AssertionError("the kernel-rm sentence must appear in the ext4 text and in the could not verify row")
    require(sentence)
    require("size 0, block count 0 and no extents")
    require("`mkfs.ext4` defaults")
    require("The main recovery case stays NTFS")
    if "The kernel unlink was not run" in BRIEF:
        raise AssertionError("the brief still says the kernel unlink was not run")
    if "Do not claim what a kernel unlink does to the block pointers" in BRIEF:
        raise AssertionError("the could not verify row still refuses the kernel result")
    require("TRIM operations are issued asynchronously from when files are deleted")
    require("FileVault uses AES-XTS")
    require("with an SSD, secure erase options are not available")
    require("59b20779f69ff9f0ac5fcd2c38835a79")
    if "23:00 UTC is before a 01:00 local deadline" in BRIEF:
        raise AssertionError("exercise B still uses the false 23:00 / 01:00 claim")
    if "wrap into one day" in BRIEF and "Do not wrap times into one day" not in BRIEF:
        raise AssertionError("exercise B still wraps times into one day")


def check_exercise_b():
    example = exercise_example()
    local = parse_stamp(example["utc"]) + timedelta(hours=example["zone"])
    assert local.strftime(STAMP) == example["local"], local
    assert example["utc"] == example["starter_utc"]
    events = [{"name": "late", "utc": example["utc"]}]
    assert before_deadline(events, example["zone"], example["deadline_0100"]) == []
    assert before_deadline(events, example["zone"], example["starter_deadline"]) == []
    assert before_starter(events, example["zone"], example["starter_deadline"]) == ["late"]
    assert before_starter(events, example["zone"], example["starter_deadline"]) != before_deadline(
        events, example["zone"], example["starter_deadline"]
    )
    try:
        before_deadline(events, None, example["starter_deadline"])
        raised = False
    except ValueError:
        raised = True
    assert raised

    # Full dates keep the order that a one-day wrap loses.
    require("Event `morning` is `2026-12-25 08:00` UTC. Event `night` is `2026-12-26 00:30` UTC.")
    morning = parse_stamp("2026-12-25 08:00")
    night = parse_stamp("2026-12-26 00:30")
    assert morning < night
    assert night.strftime("%H:%M") < morning.strftime("%H:%M")


def check_exercise_a():
    entries = [
        {"name": "keep.txt", "deleted": False, "clusters": [2]},
        {"name": "gone.txt", "deleted": True, "clusters": [3]},
        {"name": "lost.txt", "deleted": True, "clusters": [4]},
        {"name": "empty.txt", "deleted": True, "clusters": []},
    ]
    free = {3}
    assert intact_deleted(entries, free) == ["gone.txt"]
    assert "lost.txt" in intact_starter(entries, free)
    assert "lost.txt" not in intact_deleted(entries, free)


def check_time():
    section = []
    for line in BRIEF.splitlines():
        if line.startswith("| ") and "Minutes" not in line and not line.startswith("| ---"):
            cells = [cell.strip().replace("*", "") for cell in line.strip("|").split("|")]
            if len(cells) == 9 and cells[0] not in {"Section", "Sum"}:
                try:
                    section.append([float(cells[i].replace(",", "")) for i in range(1, 9)])
                except ValueError:
                    pass
    assert len(section) == 11, len(section)
    words = sum(row[0] for row in section)
    code = sum(row[1] for row in section)
    runs = sum(row[2] for row in section)
    labs = sum(row[3] for row in section)
    py = sum(row[4] for row in section)
    term = sum(row[5] for row in section)
    questions = sum(row[6] for row in section)
    minutes = sum(row[7] for row in section)
    computed = words / 200 + code / 6 + runs * 0.5 + labs * 5 + py * 12 + term * 5 + questions
    assert words == 13400, words
    assert code == 30, code
    assert labs == 8
    assert 160 <= minutes <= 180
    assert abs(computed - minutes) < 0.01, (computed, minutes)
    assert abs(minutes - 170) < 0.01
    for row in section:
        row_minutes = row[0] / 200 + row[1] / 6 + row[2] * 0.5 + row[3] * 5 + row[4] * 12 + row[5] * 5 + row[6]
        assert abs(row_minutes - row[7]) < 0.01, (row, row_minutes)


def main():
    check_brief_examples()
    check_exercise_b()
    check_exercise_a()
    check_time()
    print("all checks passed")


if __name__ == "__main__":
    main()
