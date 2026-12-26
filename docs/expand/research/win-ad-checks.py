#!/usr/bin/env python3
"""Research checks for win-ad.md. Not chapter code. Run: python3 win-ad-checks.py

The lab models use the examples written in the brief. If the brief's example
text changes, these checks fail.
"""

import re
from pathlib import Path

BRIEF = Path(__file__).with_name("win-ad.md").read_text(encoding="utf-8")


def require(phrase):
    if phrase not in BRIEF:
        raise AssertionError(f"brief is missing: {phrase}")


def lab1_example():
    match = re.search(
        r"four event objects with `Id` (\d+), (\d+), (\d+) and (\d+), "
        r"and with `TimeCreated` (\d{2}:\d{2}), (\d{2}:\d{2}), (\d{2}:\d{2}) and (\d{2}:\d{2})",
        BRIEF,
    )
    if not match:
        raise AssertionError("Lab 1 example sentence was not found")
    ids = [int(match.group(i)) for i in range(1, 5)]
    times = [match.group(i) for i in range(5, 9)]
    return [{"Id": event_id, "TimeCreated": created} for event_id, created in zip(ids, times)]


def pipeline(objects, stages):
    current = list(objects)
    for kind, arg in stages:
        if kind == "where":
            if any(arg not in obj for obj in current):
                return "property missing"
            current = [obj for obj in current if obj[arg] == 4624]
        elif kind == "select":
            current = [{key: obj[key] for key in arg if key in obj} for obj in current]
        else:
            raise ValueError(kind)
    return current


def lab3(order):
    for ace in order:
        if ace == "deny":
            return "denied"
        if ace == "allow":
            return "allowed"
    return "denied"


def lab6(domain, ou, enforced, blocked):
    """Return the winning value, or None when a block stops the domain value."""
    if enforced:
        return domain
    if ou is not None:
        return ou
    if blocked:
        return None
    return domain


def admin_path(events):
    adds = [
        event
        for event in events
        if event["id"] in (4728, 4732) and event.get("group") in {"Domain Admins", "Administrators"}
    ]
    if not adds:
        raise ValueError("no admin group add")
    add = min(adds, key=lambda event: event["time"])
    signed = any(
        event["id"] == 4624 and event.get("account") == add["member"] and event["time"] > add["time"]
        for event in events
    )
    return {
        "member": add["member"],
        "group": add["group"],
        "added_by": add["subject"],
        "signed_in": signed,
    }


def admin_path_starter(events):
    logons = [event for event in events if event["id"] == 4624]
    last = max(logons, key=lambda event: event["time"])
    return {"member": last["account"], "group": "unknown", "added_by": "unknown", "signed_in": True}


def classify_failures(events, window_seconds, spray_accounts):
    fails = [(event["time"], event["account"]) for event in events if event["id"] in (4625, 4771)]
    if not fails:
        return "ordinary"
    best_accounts = 0
    best_count = 0
    best_burst = False
    for start, _acc in fails:
        window = [(time, acc) for time, acc in fails if start <= time < start + window_seconds]
        accounts = {acc for _time, acc in window}
        if len(accounts) > best_accounts or (len(accounts) == best_accounts and len(window) > best_count):
            best_accounts = len(accounts)
            best_count = len(window)
            counts = {}
            for _time, acc in window:
                counts[acc] = counts.get(acc, 0) + 1
            best_burst = any(count >= 5 for count in counts.values())
    if best_accounts >= spray_accounts:
        return "spray"
    if best_burst:
        return "burst"
    return "ordinary"


def classify_starter(events, window_seconds, spray_accounts):
    fails = [event for event in events if event["id"] in (4625, 4771)]
    if len(fails) >= 5:
        return "burst"
    return "ordinary"


def check_brief_examples():
    require("chapter ID `win-ad`")
    require("`data/base/files.json`")
    require("Select-Object TimeCreated")
    require("`Select-Object Id` keeps `Id`, so a later filter on `Id` still works")
    require("The failing order is `Select-Object TimeCreated` and then `Where-Object Id -eq 4624`")
    require("A filter `Id -eq 4624` passes the first and third")
    require("If the OU sets its own value, blocking inheritance changes nothing")
    require("The case that shows the block is an OU with no value of its own")
    require("With the block, and with the domain link not enforced, the domain value does not apply")
    require("If the domain link is enforced, the domain value wins even when the OU blocks inheritance")
    require("Windows tools normally write explicit denies before explicit allows")
    require("An explicit allow that sits before an inherited deny can grant the right")
    require("14 April 2026")
    require("AES-SHA1 only (`0x18`)")
    require("https://support.microsoft.com/kb/5073381")
    require("1131f6aa-9c07-11d1-f79f-00c04fc2dcd2")
    require("1131f6ad-9c07-11d1-f79f-00c04fc2dcd2")
    require("expires in 180 days")
    require("Samba")
    require("`Get-LocalUser`")
    require("`Get-LocalGroupMember`")
    require("`Get-ADUser`")
    require("`Get-ADGroupMember`")
    require("reset the `krbtgt` password twice")
    require("wait 10 hours between the two resets")
    # The old Lab 1 claim must not come back.
    if "If the select runs before the filter, the filter has no `Id`" in BRIEF:
        raise AssertionError("Lab 1 still says a select before the filter always removes Id")


def check_labs():
    events = lab1_example()
    require("with `Id` 4624, 4625, 4624 and 4740")
    require("with `TimeCreated` 10:00, 10:01, 10:02 and 10:03")
    kept_id = pipeline(events, [("select", ["Id"]), ("where", "Id")])
    assert kept_id == [{"Id": 4624}, {"Id": 4624}], kept_id
    filtered = pipeline(events, [("where", "Id"), ("select", ["TimeCreated"])])
    assert filtered == [{"TimeCreated": "10:00"}, {"TimeCreated": "10:02"}], filtered
    assert pipeline(events, [("select", ["TimeCreated"]), ("where", "Id")]) == "property missing"

    # Lab 3 cases named in the brief.
    assert lab3(["allow", "deny"]) == "allowed"
    assert lab3(["deny", "allow"]) == "denied"
    assert lab3(["allow", "deny"]) == "allowed"  # explicit allow, then inherited deny

    # Lab 6 cases named in the brief. Values are the brief's domain and OU values.
    assert lab6("domain", "ou", False, False) == "ou"
    assert lab6("domain", "ou", False, True) == "ou"
    assert lab6("domain", None, False, False) == "domain"
    assert lab6("domain", None, False, True) is None
    assert lab6("domain", None, True, True) == "domain"
    assert lab6("domain", "ou", True, True) == "domain"


def check_exercises():
    require("the fixture path is 4720 for `helpdesk`, then 4728 adding `helpdesk` to `Domain Admins`")
    events = [
        {"id": 4720, "time": 1, "subject": "admin", "account": "helpdesk"},
        {"id": 4728, "time": 2, "subject": "admin", "member": "helpdesk", "group": "Domain Admins"},
        {"id": 4624, "time": 3, "account": "helpdesk"},
        {"id": 4624, "time": 4, "account": "kim"},
    ]
    assert admin_path(events) == {
        "member": "helpdesk",
        "group": "Domain Admins",
        "added_by": "admin",
        "signed_in": True,
    }
    no_logon = [event for event in events if not (event["id"] == 4624 and event.get("account") == "helpdesk")]
    assert admin_path(no_logon)["signed_in"] is False
    assert admin_path_starter(events)["member"] != "helpdesk"

    require("eight accounts with one failure each")
    require("one other account with six failures")
    spray = [{"id": 4625, "time": i * 10, "account": f"u{i}"} for i in range(8)]
    burst = [{"id": 4771, "time": i, "account": "kim"} for i in range(6)]
    assert classify_failures(spray, 600, 5) == "spray"
    assert classify_failures(burst, 600, 5) == "burst"
    assert classify_starter(spray, 600, 5) == "burst"
    assert classify_starter(spray, 600, 5) != classify_failures(spray, 600, 5)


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
    assert len(section) == 12, len(section)
    words = sum(row[0] for row in section)
    code = sum(row[1] for row in section)
    runs = sum(row[2] for row in section)
    labs = sum(row[3] for row in section)
    py = sum(row[4] for row in section)
    term = sum(row[5] for row in section)
    questions = sum(row[6] for row in section)
    minutes = sum(row[7] for row in section)
    computed = words / 200 + code / 6 + runs * 0.5 + labs * 5 + py * 12 + term * 5 + questions
    assert words == 12500, words
    assert code == 54, code
    assert labs >= 7
    assert 160 <= minutes <= 180
    assert abs(computed - minutes) < 0.01, (computed, minutes)
    assert abs(minutes - 170) < 0.01
    for row in section:
        row_minutes = row[0] / 200 + row[1] / 6 + row[2] * 0.5 + row[3] * 5 + row[4] * 12 + row[5] * 5 + row[6]
        assert abs(row_minutes - row[7]) < 0.01, (row, row_minutes)


def main():
    check_brief_examples()
    check_labs()
    check_exercises()
    check_time()
    print("all checks passed")


if __name__ == "__main__":
    main()
