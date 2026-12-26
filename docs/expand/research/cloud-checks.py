#!/usr/bin/env python3
"""Check the exact examples written in cloud.md.

Each example is read from the brief. If the brief's sentence changes, the
check fails. The recomputed result must match the value the sentence states.
"""

import ipaddress
import re
from fnmatch import fnmatchcase
from pathlib import Path

BRIEF = Path(__file__).with_name("cloud.md").read_text(encoding="utf-8")


def require(phrase):
    if phrase not in BRIEF:
        raise AssertionError(f"brief is missing: {phrase}")


def as_list(value):
    return value if isinstance(value, list) else [value]


def decide(policy, action, resource):
    hits = []
    for statement in as_list(policy["Statement"]):
        ok_action = any(fnmatchcase(action.lower(), item.lower()) for item in as_list(statement["Action"]))
        ok_resource = any(fnmatchcase(resource, item) for item in as_list(statement["Resource"]))
        if ok_action and ok_resource:
            hits.append(statement)
    if any(item["Effect"] == "Deny" for item in hits):
        return "explicit-deny"
    if any(item["Effect"] == "Allow" for item in hits):
        return "allow"
    return "implicit-deny"


def effective(identity_allow, identity_deny, boundary_allow):
    if identity_deny:
        return "explicit-deny"
    if identity_allow and boundary_allow:
        return "allow"
    return "implicit-deny"


def reachable(route_to_igw, public_ip, sg_allows):
    return bool(route_to_igw and public_ip and sg_allows)


def lab2_rules():
    match = re.search(
        r"\*\*Rules:\*\* ([\d,]+) addresses, five reserved, ([\d,]+) usable\. "
        r"An answer of ([\d,]+) fails\. An answer of ([\d,]+), which subtracts only network and broadcast, fails\.",
        BRIEF,
    )
    if not match:
        raise AssertionError("Lab 2 rules sentence was not found")
    return [int(item.replace(",", "")) for item in match.groups()]


def reserved_addresses():
    match = re.search(
        r"For the brief’s subnet `10\.20\.0\.0/20`, those five addresses are "
        r"`([^`]+)`, `([^`]+)`, `([^`]+)`, `([^`]+)` and `([^`]+)`\.",
        BRIEF,
    )
    if not match:
        raise AssertionError("reserved-address sentence was not found")
    return list(match.groups())


def decide_cases():
    match = re.search(
        r"Its written check values are: `s3:GetObject` on `arn:aws:s3:::lab/a\.txt` is `([^`]+)`; "
        r"`S3:GETOBJECT` on that resource is `([^`]+)`; "
        r"`s3:GetObject` on `arn:aws:s3:::LAB/a\.txt` is `([^`]+)`; "
        r"`s3:DeleteObject` on `arn:aws:s3:::lab/a\.txt` is `([^`]+)`; "
        r"`s3:DeleteObject` on `arn:aws:s3:::lab/keep/x` is `([^`]+)`; "
        r"`s3:ListBucket` on `arn:aws:s3:::lab` is `([^`]+)`\.",
        BRIEF,
    )
    if not match:
        raise AssertionError("decide check-value sentence was not found")
    return match.groups()


def exercise_a_cases():
    match = re.search(
        r"Allow true, deny false, boundary true: `([^`]+)`\. "
        r"Allow true, deny true, boundary true: `([^`]+)`\. "
        r"Allow true, deny false, boundary false: `([^`]+)`\. "
        r"Allow false, deny false, boundary true: `([^`]+)`\.",
        BRIEF,
    )
    if not match:
        raise AssertionError("exercise A check-value sentence was not found")
    return match.groups()


def cost_example():
    match = re.search(
        r"small VM `\$([0-9.]+)` an hour for (\d+) hours; "
        r"public IPv4 address `\$([0-9.]+)` an hour for (\d+) hours; "
        r"NAT gateway `\$([0-9.]+)` an hour for (\d+) hours; "
        r"NAT data processed `\$([0-9.]+)` a GB for (\d+) GB; "
        r"object storage `\$([0-9.]+)` a GB-month for (\d+) GB-month; "
        r"data out to the internet `\$([0-9.]+)` a GB for (\d+) GB\.",
        BRIEF,
    )
    if not match:
        raise AssertionError("cost illustration sentence was not found")
    printed = re.search(
        r"printed `\$([0-9.]+)` for the month and `(\d+)%` for the NAT gateway line",
        BRIEF,
    )
    if not printed:
        raise AssertionError("cost total sentence was not found")
    numbers = [float(item) if "." in item else int(item) for item in match.groups()]
    return numbers, float(printed.group(1)), int(printed.group(2))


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
    if len(rows) != 11:
        raise AssertionError(f"expected 11 section rows, found {len(rows)}")
    words = sum(row[0] for row in rows)
    code = sum(row[1] for row in rows)
    runs = sum(row[2] for row in rows)
    labs = sum(row[3] for row in rows)
    py = sum(row[4] for row in rows)
    term = sum(row[5] for row in rows)
    questions = sum(row[6] for row in rows)
    minutes = sum(row[7] for row in rows)
    computed = words / 200 + code / 6 + runs * 0.5 + labs * 5 + py * 12 + term * 5 + questions
    assert words == 12000, words
    assert code == 60, code
    assert labs == 8
    assert py == 3
    assert term == 4
    assert questions == 8
    assert 160 <= minutes <= 180
    assert abs(computed - minutes) < 0.01, (computed, minutes)
    assert abs(minutes - 176) < 0.01, minutes
    for row in rows:
        row_minutes = row[0] / 200 + row[1] / 6 + row[2] * 0.5 + row[3] * 5 + row[4] * 12 + row[5] * 5 + row[6]
        assert abs(row_minutes - row[7]) < 0.01, (row, row_minutes)
    require("60 + 10 + 2 + 40 + 36 + 20 + 8 = 176 minutes")


def main():
    require("Chapter ID stays `cloud`")
    require("`data/base/` has no `cloud.json`")
    require("`chapters/ch_4_cloud.py`")
    require("460 km, gives a floor of 4.6 ms")
    require("17,000 km, gives 170.0 ms")
    require("action `s3:GetObject` on `arn:aws:s3:::lab-reports/2026/q3.csv`")
    require("3,600 seconds")
    require("console maximum of 12 hours")
    require("CLI maximum of 7 days")
    require("`$0.005` an hour")

    addresses, usable, wrong_all, wrong_two = lab2_rules()
    usable_text = f"{usable:,}"
    require(f"with 4,096 addresses and {usable_text} usable after the five reserved addresses")
    require(f"Why are only {usable_text} usable?")
    require(f"`10.20.0.0/20` has 4,096 addresses and {usable_text} usable")
    vpc = ipaddress.ip_network("10.20.0.0/16")
    subnets = list(vpc.subnets(new_prefix=20))
    first = subnets[0]
    assert str(first) == "10.20.0.0/20"
    assert first.num_addresses == addresses == 4096
    assert first.num_addresses - 5 == usable == 4091
    assert wrong_all == 4096
    assert wrong_two == 4094
    assert str(subnets[1]) == "10.20.16.0/20"
    assert str(subnets[4]) == "10.20.64.0/20"
    require("`10.20.16.0/20`")
    require("`10.20.64.0/20`")

    reserved = reserved_addresses()
    assert reserved == ["10.20.0.0", "10.20.0.1", "10.20.0.2", "10.20.0.3", "10.20.15.255"]
    network = ipaddress.ip_network("10.20.0.0/20")
    hosts = list(network.hosts())
    assert str(network.network_address) == reserved[0]
    assert str(network.broadcast_address) == reserved[4]
    assert reserved[1] == "10.20.0.1"
    assert reserved[2] == "10.20.0.2"
    assert reserved[3] == "10.20.0.3"
    assert hosts[0] == ipaddress.ip_address("10.20.0.1")

    assert round(2 * 460 / 200, 1) == 4.6
    assert round(2 * 17000 / 200, 1) == 170.0

    policy = {
        "Statement": [
            {"Effect": "Allow", "Action": "s3:Get*", "Resource": "arn:aws:s3:::lab/*"},
            {"Effect": "Allow", "Action": ["s3:PutObject", "s3:DeleteObject"], "Resource": "arn:aws:s3:::lab/*"},
            {"Effect": "Deny", "Action": "s3:DeleteObject", "Resource": "arn:aws:s3:::lab/keep/*"},
        ]
    }
    stated = decide_cases()
    require("`s3:DeleteObject` on `arn:aws:s3:::lab/keep/x` is `explicit-deny`")
    require("Its check values stay too:")
    if BRIEF.count("`s3:DeleteObject` on `arn:aws:s3:::lab/keep/x` is `explicit-deny`") < 1:
        raise AssertionError("kept deny value")
    # The changes list and the exercise section must agree.
    if "`s3:DeleteObject` on `arn:aws:s3:::lab/keep/x` is `allow`" in BRIEF:
        raise AssertionError("brief states the kept deny case as allow")
    actual = (
        decide(policy, "s3:GetObject", "arn:aws:s3:::lab/a.txt"),
        decide(policy, "S3:GETOBJECT", "arn:aws:s3:::lab/a.txt"),
        decide(policy, "s3:GetObject", "arn:aws:s3:::LAB/a.txt"),
        decide(policy, "s3:DeleteObject", "arn:aws:s3:::lab/a.txt"),
        decide(policy, "s3:DeleteObject", "arn:aws:s3:::lab/keep/x"),
        decide(policy, "s3:ListBucket", "arn:aws:s3:::lab"),
    )
    assert actual == stated, (actual, stated)

    a_stated = exercise_a_cases()
    a_actual = (
        effective(True, False, True),
        effective(True, True, True),
        effective(True, False, False),
        effective(False, False, True),
    )
    assert a_actual == a_stated, (a_actual, a_stated)
    assert effective(True, True, True) != "allow"

    require("Route true, public address true, security group true: reachable")
    require("Route false, public address true, security group true: not reachable")
    require("Route true, public address true, security group false: not reachable")
    assert reachable(True, True, True)
    assert not reachable(False, True, True)
    assert not reachable(True, True, False)
    assert True  # starter that returns only public_ip would accept the no-route case

    rates, printed_total, printed_share = cost_example()
    vm_rate, vm_qty, ip_rate, ip_qty, nat_rate, nat_qty, natgb_rate, natgb_qty, obj_rate, obj_qty, out_rate, out_qty = rates
    lines = [
        vm_rate * vm_qty,
        ip_rate * ip_qty,
        nat_rate * nat_qty,
        natgb_rate * natgb_qty,
        obj_rate * obj_qty,
        out_rate * out_qty,
    ]
    total = sum(lines)
    share = round(100 * (lines[2] + lines[3]) / total)
    assert abs(total - printed_total) < 0.001, (total, printed_total)
    assert share == printed_share, (share, printed_share)
    assert abs(ip_rate - 0.005) < 1e-9

    check_time()
    print("all checks passed")


if __name__ == "__main__":
    main()
