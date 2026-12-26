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


def usable_addresses(provider, prefix):
    size = 2 ** (32 - prefix)
    reserved = 4 if provider == "google" else 5
    if provider not in {"aws", "azure", "google"}:
        raise ValueError(provider)
    return size - reserved


def lab2_rules():
    match = re.search(
        r"AWS usable addresses are ([\d,]+)\. Azure usable addresses are ([\d,]+)\. "
        r"Google Cloud usable addresses are ([\d,]+)\. An answer of ([\d,]+) fails for every provider\. "
        r"An answer of ([\d,]+) fails for Google Cloud\.",
        BRIEF,
    )
    if not match:
        raise AssertionError("Lab 2 rules sentence was not found")
    return [int(item.replace(",", "")) for item in match.groups()]


def google_reserved():
    match = re.search(
        r"the four unusable addresses are `([^`]+)`, `([^`]+)`, `([^`]+)` and `([^`]+)`",
        BRIEF,
    )
    if not match:
        raise AssertionError("Google reserved-address sentence was not found")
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


def exercise_b_cases():
    match = re.search(
        r"`usable_addresses\(\"aws\", 20\)` is `(\d+)`\. "
        r"`usable_addresses\(\"azure\", 20\)` is `(\d+)`\. "
        r"`usable_addresses\(\"google\", 20\)` is `(\d+)`\. "
        r"`usable_addresses\(\"google\", 24\)` is `(\d+)`\. "
        r"`usable_addresses\(\"azure\", 24\)` is `(\d+)`\.",
        BRIEF,
    )
    if not match:
        raise AssertionError("exercise B check-value sentence was not found")
    return [int(item) for item in match.groups()]


def recovery_fixture():
    match = re.search(
        r"The fixture’s recovery-point gap is (\d+) minutes, and its recovery time is (\d+) minutes\.",
        BRIEF,
    )
    if not match:
        raise AssertionError("recovery fixture sentence was not found")
    return int(match.group(1)), int(match.group(2))


def design_costs():
    rates = re.search(
        r"One VM copy costs `\$([0-9.]+)` an hour for (\d+) hours\.\n"
        r"- The load balancer costs `\$([0-9.]+)` an hour for (\d+) hours, and only design B has one\.\n"
        r"- Backup storage costs `\$([0-9.]+)` a GB-month for (\d+) GB-month, on both designs\.",
        BRIEF,
    )
    printed = re.search(
        r"Design A costs `\$([0-9.]+)` a month\. Design B costs `\$([0-9.]+)` a month\. Design B costs `\$([0-9.]+)` more\.",
        BRIEF,
    )
    if not rates or not printed:
        raise AssertionError("design cost sentences were not found")
    numbers = [float(item) if "." in item else int(item) for item in rates.groups()]
    return numbers, [float(item) for item in printed.groups()]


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
    assert code == 48, code
    assert labs == 8
    assert py == 3
    assert term == 4
    assert questions == 8
    assert 160 <= minutes <= 180
    assert abs(computed - minutes) < 0.01, (computed, minutes)
    assert abs(minutes - 174) < 0.01, minutes
    for row in rows:
        row_minutes = row[0] / 200 + row[1] / 6 + row[2] * 0.5 + row[3] * 5 + row[4] * 12 + row[5] * 5 + row[6]
        assert abs(row_minutes - row[7]) < 0.01, (row, row_minutes)
    require("60 + 8 + 2 + 40 + 36 + 20 + 8 = 174 minutes")


def main():
    require("Chapter ID stays `cloud`")
    require("`data/base/` has no `cloud.json`")
    require("`chapters/ch_4_cloud.py`")
    require("provider-neutral")
    require("Which design survives losing a zone?")
    require("460 km, gives a floor of 4.6 ms")
    require("17,000 km, gives 170.0 ms")
    require("You can specify allow rules, but not deny rules.")
    require("a network security group rule’s action is Allow or deny")
    require("each VPC firewall rule’s action is either `allow` or `deny`")
    require("For the later AWS brief")
    require("console maximum is 12 hours")
    require("AWS CLI maximum is 7 days")
    require("service control policy is an intersection")
    require("Block Public Access is on by default")
    if "route_to_igw and public_ip and sg_allows" in BRIEF and "That is only a conjunction" not in BRIEF:
        raise AssertionError("exercise B is still only the old conjunction")
    require("Always subtract 5. The check fails on the Google Cloud cases.")

    aws, azure, google, wrong_all, wrong_google = lab2_rules()
    network = ipaddress.ip_network("10.20.0.0/20")
    assert network.num_addresses == 4096
    assert usable_addresses("aws", 20) == aws == 4091
    assert usable_addresses("azure", 20) == azure == 4091
    assert usable_addresses("google", 20) == google == 4092
    assert wrong_all == 4096
    assert wrong_google == 4091
    require("For `10.20.0.0/20`, AWS usable addresses are 4,091.")
    require("For `10.20.0.0/20`, Azure usable addresses are 4,091.")
    if BRIEF.count("Google Cloud usable addresses are 4,092.") != 2:
        raise AssertionError("the Google Cloud usable count must appear in section 4 and in Lab 2")
    if "Google Cloud usable addresses are 4,091." in BRIEF:
        raise AssertionError("a Google Cloud usable count was changed to the five-address figure")

    reserved = google_reserved()
    assert reserved == ["10.20.0.0", "10.20.0.1", "10.20.15.254", "10.20.15.255"]
    assert str(network.network_address) == reserved[0]
    assert str(network.broadcast_address) == reserved[3]
    second_last = ipaddress.ip_address(int(network.broadcast_address) - 1)
    assert str(second_last) == reserved[2]

    assert round(2 * 460 / 200, 1) == 4.6
    assert round(2 * 17000 / 200, 1) == 170.0

    gap, restore = recovery_fixture()
    assert 95 - 60 == gap == 35
    assert restore == 40
    require("The fixture’s recovery-point gap is 35 minutes")
    require("the fixture’s recovery time is 40 minutes")

    policy = {
        "Statement": [
            {"Effect": "Allow", "Action": "s3:Get*", "Resource": "arn:aws:s3:::lab/*"},
            {"Effect": "Allow", "Action": ["s3:PutObject", "s3:DeleteObject"], "Resource": "arn:aws:s3:::lab/*"},
            {"Effect": "Deny", "Action": "s3:DeleteObject", "Resource": "arn:aws:s3:::lab/keep/*"},
        ]
    }
    stated = decide_cases()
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

    b_stated = exercise_b_cases()
    b_actual = [
        usable_addresses("aws", 20),
        usable_addresses("azure", 20),
        usable_addresses("google", 20),
        usable_addresses("google", 24),
        usable_addresses("azure", 24),
    ]
    assert b_actual == b_stated, (b_actual, b_stated)
    always_minus_five = 2 ** (32 - 20) - 5
    assert always_minus_five != usable_addresses("google", 20)

    rates, printed = design_costs()
    vm_rate, hours, lb_rate, lb_hours, backup_rate, backup_gb = rates
    design_a = 2 * vm_rate * hours + backup_rate * backup_gb
    design_b = design_a + lb_rate * lb_hours
    assert abs(design_a - printed[0]) < 0.001, (design_a, printed[0])
    assert abs(design_b - printed[1]) < 0.001, (design_b, printed[1])
    assert abs((design_b - design_a) - printed[2]) < 0.001
    require("leaves out traffic between zones")
    require("Design C costs `$26.90` and does not survive.")
    require("Design D costs `$103.55` and still has a copy.")
    require("Design D costs `$76.65` more.")
    assert abs((0.03 * 730 + 5) - 26.90) < 0.001
    assert abs((0.06 * 2 * 730 + 0.015 * 730 + 5) - 103.55) < 0.001
    assert abs((103.55 - 26.90) - 76.65) < 0.001
    require("Which design survives losing a zone?")
    require("20 successes and 0 failures")
    require("0 successes and 20 failures")
    require("NOT RUN")
    if "design A costs `$63.40` and does not survive losing its only zone." in BRIEF:
        raise AssertionError("Lab 8 still gives the cost example")
    if "Google Cloud reserves four addresses in the primary range. AWS reserves five." in BRIEF and "### Thinking 1" in BRIEF:
        thinking = BRIEF.split("### Thinking 1", 1)[1].split("### Thinking 2", 1)[0]
        if "4,092" in thinking:
            raise AssertionError("Thinking 1 still repeats Lab 2")

    check_time()
    print("all checks passed")


if __name__ == "__main__":
    main()
