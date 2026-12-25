#!/usr/bin/env python3
"""Check the Windows and Active Directory brief's lab rules and Python exercises."""

from __future__ import annotations

import sys

failures: list[str] = []


def check(name: str, cond: bool) -> None:
    if cond:
        print(f"PASS {name}")
    else:
        failures.append(name)
        print(f"FAIL {name}")


def lab1(old_sid: str, new_name: str, same_sid: bool) -> str:
    if same_sid:
        return "same account"
    return "different account"


check("lab1 rename keeps the SID", lab1("S-1-5-21-1-2-3-1104", "alex", True) == "same account")
check("lab1 failure: a new name with a new SID is a new account", lab1("S-1-5-21-1-2-3-1104", "alex", False) == "different account")


def lab2(is_admin: bool, elevated: bool) -> str:
    if is_admin and not elevated:
        return "filtered token"
    if is_admin and elevated:
        return "administrator token"
    return "standard token"


check("lab2 administrator desktop uses the filtered token", lab2(True, False) == "filtered token")
check("lab2 failure: daily desktop is not the full administrator token", lab2(True, False) != "administrator token")
check("lab2 elevation is a separate step", lab2(True, True) == "administrator token")


def lab3(dacl: str) -> str:
    if dacl == "missing":
        return "everyone"
    if dacl == "empty":
        return "nobody"
    return "listed trustees"


check("lab3 missing DACL grants everyone", lab3("missing") == "everyone")
check("lab3 failure: empty DACL grants nobody", lab3("empty") == "nobody")


def lab4(event_id: int, logon_type: int) -> str:
    if event_id == 4625:
        return "failed logon"
    if event_id == 4624 and logon_type == 2:
        return "interactive success"
    if event_id == 4624 and logon_type == 3:
        return "network success"
    if event_id == 4624 and logon_type == 10:
        return "remote interactive success"
    return "not classified"


check("lab4 type 2 is interactive", lab4(4624, 2) == "interactive success")
check("lab4 failure: type 3 is not a person at the keyboard", lab4(4624, 3) == "network success")
check("lab4 4625 is a failed logon", lab4(4625, 3) == "failed logon")


def lab5(linked_ou: str, computer_ou: str, block_inheritance: bool) -> bool:
    if computer_ou == linked_ou:
        return True
    if computer_ou.startswith(linked_ou + "/") and not block_inheritance:
        return True
    return False


check("lab5 child OU inherits the parent link", lab5("Staff", "Staff/Laptops", False))
check("lab5 failure: blocked inheritance stops the child", not lab5("Staff", "Staff/Laptops", True))
check("lab5 unrelated OU does not receive the link", not lab5("Staff", "Servers", False))


def lab6(daily_account_in_domain_admins: bool) -> str:
    if daily_account_in_domain_admins:
        return "too much privilege"
    return "within the daily role"


check("lab6 daily account outside Domain Admins passes", lab6(False) == "within the daily role")
check("lab6 failure: Domain Admins for daily work", lab6(True) == "too much privilege")


def parse_sid(text: str):
    parts = text.split("-")
    if len(parts) < 4 or parts[0] != "S" or parts[1] != "1":
        raise ValueError("sid")
    try:
        numbers = [int(p) for p in parts[2:]]
    except ValueError as exc:
        raise ValueError("sid") from exc
    return {"authority": numbers[0], "rid": numbers[-1], "subauthorities": numbers[1:-1]}


def starter_sid(text: str):
    parts = text.split("-")
    return {"authority": int(parts[2]), "rid": int(parts[3]), "subauthorities": []}


def checks_a(fn) -> bool:
    try:
        got = fn("S-1-5-21-100-200-300-1104")
    except ValueError:
        return False
    if got != {"authority": 5, "rid": 1104, "subauthorities": [21, 100, 200, 300]}:
        return False
    try:
        fn("not-a-sid")
        return False
    except ValueError:
        return True


check("exercise A solution passes", checks_a(parse_sid))
check("exercise A starter that treats the fourth field as the RID fails", not checks_a(starter_sid))


def event_kind(event_id: int, logon_type: int) -> str:
    if event_id == 4625:
        return "failed"
    if event_id != 4624:
        raise ValueError("event")
    names = {2: "interactive", 3: "network", 10: "remote-interactive"}
    if logon_type not in names:
        raise ValueError("type")
    return names[logon_type]


def starter_event(event_id: int, logon_type: int) -> str:
    if event_id in (4624, 4625):
        return "interactive"
    raise ValueError("event")


def checks_b(fn) -> bool:
    try:
        if fn(4624, 2) != "interactive" or fn(4624, 3) != "network" or fn(4625, 3) != "failed":
            return False
        fn(4634, 2)
        return False
    except ValueError:
        return True


check("exercise B solution passes", checks_b(event_kind))
check("exercise B starter that calls every known event interactive fails", not checks_b(starter_event))

if failures:
    print(f"{len(failures)} failed")
    sys.exit(1)
print("all checks passed")
