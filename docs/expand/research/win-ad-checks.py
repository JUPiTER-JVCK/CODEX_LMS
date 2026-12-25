#!/usr/bin/env python3
"""Research checks for win-ad.md. Not chapter code. Run: python3 win-ad-checks.py"""

import re
from pathlib import Path

BRIEF = Path(__file__).with_name("win-ad.md").read_text(encoding="utf-8")


def pipeline(objects, stages):
    current = list(objects)
    for kind, arg in stages:
        if kind == "where":
            missing = [o for o in current if arg not in o]
            if missing:
                return "property missing"
            current = [o for o in current if o[arg] == 4624]
        elif kind == "select":
            current = [{arg: o[arg]} for o in current if arg in o]
    return current


def lab1(stages):
    objects = [
        {"Id": 4624, "TimeCreated": "10:00"},
        {"Id": 4625, "TimeCreated": "10:01"},
        {"Id": 4624, "TimeCreated": "10:02"},
        {"Id": 4740, "TimeCreated": "10:03"},
    ]
    return pipeline(objects, stages)


def lab2(renamed, elevated):
    name = "lee" if renamed else "kim"
    token = "filtered" if not elevated else "full"
    return {"name": name, "sid": "S-1-5-21-1-2-3-1104", "token": token}


def lab3(order):
    # order is ACE kinds the check reads
    for ace in order:
        if ace == "deny":
            return "denied"
        if ace == "allow":
            return "allowed"
    return "denied"


def lab4(domain, kerberos):
    if not domain:
        return ["4776", "4624"]
    if kerberos:
        return ["4768", "4769", "4624"]
    return ["4776", "4624"]


def lab5(ids):
    rows = [4624, 4625, 4720, 4728, 4740]
    return [r for r in rows if r in ids]


def lab6(domain, ou, enforced, blocked):
    if enforced:
        return domain
    if blocked:
        return ou
    return ou


def lab7(window, threshold, failures):
    best = 0
    for start, _acc in failures:
        accounts = {acc for t, acc in failures if start <= t < start + window}
        best = max(best, len(accounts))
    counts = {}
    for _t, acc in failures:
        counts[acc] = counts.get(acc, 0) + 1
    if best >= threshold:
        return "spray"
    if any(n >= 5 for n in counts.values()):
        return "burst"
    return "ordinary"


def lab8(path):
    expected = ["4720", "4728", "4624"]
    if path == expected:
        return "domain admin path"
    if path == ["4732"]:
        return "local admin path"
    if "4624" in path and "4728" not in path and "4732" not in path:
        return "missing group add"
    return "incomplete"


ADMIN_GROUPS = {"Domain Admins", "Administrators"}


def admin_path(events):
    adds = [
        e
        for e in events
        if e["id"] in (4728, 4732) and e.get("group") in ADMIN_GROUPS
    ]
    if not adds:
        raise ValueError("no admin group add")
    add = min(adds, key=lambda e: e["time"])
    signed = any(
        e["id"] == 4624 and e.get("account") == add["member"] and e["time"] > add["time"]
        for e in events
    )
    return {
        "member": add["member"],
        "group": add["group"],
        "added_by": add["subject"],
        "signed_in": signed,
    }


def admin_path_starter(events):
    logons = [e for e in events if e["id"] == 4624]
    last = max(logons, key=lambda e: e["time"])
    return {"member": last["account"], "group": "unknown", "added_by": "unknown", "signed_in": True}


def classify_failures(events, window_seconds, spray_accounts):
    fails = [(e["time"], e["account"]) for e in events if e["id"] in (4625, 4771)]
    if not fails:
        return "ordinary"
    best_accounts = 0
    best_count = 0
    for start, _acc in fails:
        window = [(t, a) for t, a in fails if start <= t < start + window_seconds]
        accounts = {a for _t, a in window}
        if len(accounts) > best_accounts or (
            len(accounts) == best_accounts and len(window) > best_count
        ):
            best_accounts = len(accounts)
            best_count = len(window)
            counts = {}
            for _t, a in window:
                counts[a] = counts.get(a, 0) + 1
            best_burst = any(n >= 5 for n in counts.values())
    if best_accounts >= spray_accounts:
        return "spray"
    if best_burst:
        return "burst"
    return "ordinary"


def classify_starter(events, window_seconds, spray_accounts):
    fails = [e for e in events if e["id"] in (4625, 4771)]
    if len(fails) >= 5:
        return "burst"
    return "ordinary"


def check_labs():
    ok_pipe = lab1([("where", "Id"), ("select", "Id")])
    assert ok_pipe == [{"Id": 4624}, {"Id": 4624}]
    assert lab1([("select", "Id"), ("where", "TimeCreated")]) == "property missing"

    assert lab2(True, False)["sid"] == lab2(False, False)["sid"]
    assert lab2(True, False)["token"] == "filtered"
    assert lab2(True, True)["token"] == "full"

    assert lab3(["allow", "deny"]) == "allowed"
    assert lab3(["deny", "allow"]) == "denied"

    assert lab4(True, True) == ["4768", "4769", "4624"]
    assert "4768" not in lab4(True, False)
    assert "4768" not in lab4(False, True)

    assert 4728 in lab5({4625, 4728})
    assert 4728 not in lab5({4625})

    assert lab6("domain", "ou", False, False) == "ou"
    assert lab6("domain", "ou", True, True) == "domain"
    assert lab6("domain", "ou", False, True) == "ou"

    spray = [(0, "a"), (10, "b"), (20, "c"), (30, "d"), (40, "e"), (50, "f"), (60, "g"), (70, "h")]
    burst = spray + [(80, "z")] * 6
    assert lab7(600, 5, burst) == "spray"
    assert lab7(15, 5, spray) == "ordinary"
    assert lab7(600, 5, [(0, "z")] * 6) == "burst"

    assert lab8(["4720", "4728", "4624"]) == "domain admin path"
    assert lab8(["4624"]) == "missing group add"
    assert lab8(["4732"]) == "local admin path"


def check_exercises():
    events = [
        {"id": 4720, "time": 1, "subject": "admin", "account": "helpdesk"},
        {"id": 4728, "time": 2, "subject": "admin", "member": "helpdesk", "group": "Domain Admins"},
        {"id": 4624, "time": 3, "account": "helpdesk"},
        {"id": 4624, "time": 4, "account": "kim"},
    ]
    got = admin_path(events)
    assert got == {
        "member": "helpdesk",
        "group": "Domain Admins",
        "added_by": "admin",
        "signed_in": True,
    }
    no_logon = [e for e in events if not (e["id"] == 4624 and e.get("account") == "helpdesk")]
    assert admin_path(no_logon)["signed_in"] is False
    try:
        admin_path_starter(events)
        starter_ok = admin_path_starter(events)["member"] == "helpdesk"
    except Exception:
        starter_ok = False
    assert not starter_ok

    spray = [{"id": 4625, "time": i, "account": f"u{i}"} for i in range(8)]
    burst = [{"id": 4771, "time": i, "account": "kim"} for i in range(6)]
    ordinary = [{"id": 4625, "time": 0, "account": "kim"}]
    assert classify_failures(spray, 60, 5) == "spray"
    assert classify_failures(burst, 60, 5) == "burst"
    assert classify_failures(ordinary, 60, 5) == "ordinary"
    assert classify_starter(spray, 60, 5) == "burst"
    assert classify_starter(spray, 60, 5) != "spray"


def check_time():
    rows = []
    for line in BRIEF.splitlines():
        if line.startswith("| ") and line.count("|") >= 9:
            cells = [c.strip() for c in line.strip("|").split("|")]
            if cells[0] in {"Section", "Sum", "**Sum**"} or cells[0].startswith("**"):
                if cells[0].startswith("**Sum**") or cells[0] == "Sum":
                    rows.append(cells)
                continue
            if re.fullmatch(r"-?[\d,]+", cells[1].replace("*", "")):
                rows.append(cells)
    # Last matching sum row in the section table.
    section = []
    for line in BRIEF.splitlines():
        if line.startswith("| ") and "Minutes" not in line and not line.startswith("| ---"):
            cells = [c.strip().replace("*", "") for c in line.strip("|").split("|")]
            if len(cells) == 9 and cells[0] not in {"Section", "Sum"}:
                try:
                    section.append([float(cells[i].replace(",", "")) for i in range(1, 9)])
                except ValueError:
                    pass
    assert len(section) == 12, len(section)
    words = sum(r[0] for r in section)
    code = sum(r[1] for r in section)
    runs = sum(r[2] for r in section)
    labs = sum(r[3] for r in section)
    py = sum(r[4] for r in section)
    term = sum(r[5] for r in section)
    q = sum(r[6] for r in section)
    minutes = sum(r[7] for r in section)
    computed = words / 200 + code / 6 + runs * 0.5 + labs * 5 + py * 12 + term * 5 + q
    assert words == 12500, words
    assert code == 54, code
    assert labs >= 7
    assert 160 <= minutes <= 180
    assert abs(computed - minutes) < 0.01, (computed, minutes)
    assert abs(minutes - 170) < 0.01


def main():
    check_labs()
    check_exercises()
    check_time()
    print("all checks passed")


if __name__ == "__main__":
    main()
