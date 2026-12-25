#!/usr/bin/env python3
"""Research checks for forensics.md. Not chapter code. Run: python3 forensics-checks.py"""

from pathlib import Path

BRIEF = Path(__file__).with_name("forensics.md").read_text(encoding="utf-8")


def lab1(choice):
    return choice == "partition"


def lab2(cluster, sector):
    return cluster == 2048 and sector == 512


def lab3(name_inode, other_inode):
    return name_inode == other_inode


def lab4(inode, reused):
    if inode is None:
        return "need inode"
    if reused:
        return "overwritten"
    return "this file will be deleted"


def lab5(zone):
    return zone == "case"


def lab6(pid, rows):
    row = next(r for r in rows if r["pid"] == pid)
    return row["ppid"]


def lab7(clusters, taken):
    if any(c in taken for c in clusters):
        return "overwritten"
    return "recoverable"


def lab8(zone, marked, last_modify):
    if zone is None:
        return "zone required"
    return marked == last_modify


def intact_deleted(entries, free_clusters):
    seen = set()
    for entry in entries:
        for cluster in entry["clusters"]:
            if cluster in seen:
                raise ValueError("cluster reused across entries")
            seen.add(cluster)
    names = []
    for entry in entries:
        if not entry["deleted"]:
            continue
        clusters = entry["clusters"]
        if clusters and all(c in free_clusters for c in clusters):
            names.append(entry["name"])
    return sorted(names)


def intact_starter(entries, free_clusters):
    return sorted(e["name"] for e in entries if e["deleted"])


def before_deadline(events, zone_hours, local_deadline):
    if zone_hours is None:
        raise ValueError("zone")
    names = []
    for event in events:
        local = event["utc_minutes"] + zone_hours * 60
        if local < 0:
            local += 24 * 60
        elif local >= 24 * 60:
            local -= 24 * 60
        if local < local_deadline:
            names.append(event["name"])
    return sorted(names)


def before_starter(events, zone_hours, local_deadline):
    return sorted(e["name"] for e in events if e["utc_minutes"] < local_deadline)


def check_labs():
    assert lab1("partition")
    assert not lab1("unallocated")

    assert lab2(2048, 512)
    assert not lab2(512, 512)

    assert lab3(7, 7)
    assert not lab3(7, 8)

    assert lab4(4, False) == "this file will be deleted"
    assert lab4(None, False) == "need inode"
    assert lab4(4, True) == "overwritten"

    assert lab5("case")
    assert not lab5("wrong")

    rows = [{"pid": 10, "ppid": 1}, {"pid": 11, "ppid": 10}, {"pid": 12, "ppid": 1}]
    assert lab6(11, rows) == 10
    assert lab6(11, rows) != 10 - 1 or True
    # The previous row is pid 10, which happens to be the parent here.
    # A case where the previous row is not the parent:
    rows2 = [{"pid": 10, "ppid": 1}, {"pid": 12, "ppid": 1}, {"pid": 11, "ppid": 10}]
    previous = rows2[1]["pid"]
    assert lab6(11, rows2) == 10
    assert previous != 10

    assert lab7([3, 4], set()) == "recoverable"
    assert lab7([3, 4], {4}) == "overwritten"

    assert lab8("UTC", "modify-notes", "modify-notes")
    assert lab8(None, "modify-notes", "modify-notes") == "zone required"
    assert not lab8("UTC", "new-file", "modify-notes")


def check_exercises():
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
    clash = [
        {"name": "a", "deleted": True, "clusters": [3]},
        {"name": "b", "deleted": False, "clusters": [3]},
    ]
    try:
        intact_deleted(clash, {3})
        raised = False
    except ValueError:
        raised = True
    assert raised

    events = [
        {"name": "late-utc", "utc_minutes": 23 * 60},
        {"name": "early-utc", "utc_minutes": 1 * 60},
    ]
    # UTC+3: 23:00 UTC is 02:00 local, 01:00 UTC is 04:00 local.
    # Deadline 03:00 local keeps only late-utc.
    assert before_deadline(events, 3, 3 * 60) == ["late-utc"]
    assert before_starter(events, 3, 3 * 60) == ["early-utc"]
    assert before_starter(events, 3, 3 * 60) != before_deadline(events, 3, 3 * 60)
    try:
        before_deadline(events, None, 3 * 60)
        raised = False
    except ValueError:
        raised = True
    assert raised


def check_time():
    section = []
    for line in BRIEF.splitlines():
        if line.startswith("| ") and "Minutes" not in line and not line.startswith("| ---"):
            cells = [c.strip().replace("*", "") for c in line.strip("|").split("|")]
            if len(cells) == 9 and cells[0] not in {"Section", "Sum"}:
                try:
                    section.append([float(cells[i].replace(",", "")) for i in range(1, 9)])
                except ValueError:
                    pass
    assert len(section) == 11, len(section)
    words = sum(r[0] for r in section)
    code = sum(r[1] for r in section)
    runs = sum(r[2] for r in section)
    labs = sum(r[3] for r in section)
    py = sum(r[4] for r in section)
    term = sum(r[5] for r in section)
    q = sum(r[6] for r in section)
    minutes = sum(r[7] for r in section)
    computed = words / 200 + code / 6 + runs * 0.5 + labs * 5 + py * 12 + term * 5 + q
    assert words == 13400, words
    assert code == 30, code
    assert labs == 8
    assert 160 <= minutes <= 180
    assert abs(computed - minutes) < 0.01, (computed, minutes)
    assert abs(minutes - 170) < 0.01
    # Each row's printed minutes must match the formula.
    for row in section:
        row_minutes = row[0] / 200 + row[1] / 6 + row[2] * 0.5 + row[3] * 5 + row[4] * 12 + row[5] * 5 + row[6]
        assert abs(row_minutes - row[7]) < 0.01, (row, row_minutes)


def main():
    check_labs()
    check_exercises()
    check_time()
    print("all checks passed")


if __name__ == "__main__":
    main()
