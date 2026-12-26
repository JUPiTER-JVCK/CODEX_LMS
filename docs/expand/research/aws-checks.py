#!/usr/bin/env python3
"""Check the exact examples written in aws.md."""

import re
from pathlib import Path

BRIEF = Path(__file__).with_name("aws.md").read_text(encoding="utf-8")


def require(phrase):
    if phrase not in BRIEF:
        raise AssertionError(f"brief is missing: {phrase}")


def signed_decision(identity, resource):
    effects = list(identity) + list(resource)
    if "deny" in effects:
        return "explicit-deny"
    if "allow" in effects:
        return "allow"
    return "implicit-deny"


def public_decision(order, policy_public, block_public_policy, restrict_public_buckets):
    if order == "flag-then-policy" and policy_public and block_public_policy:
        return "refused"
    if not policy_public:
        return "private"
    if restrict_public_buckets:
        return "refused"
    return "allowed"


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
    py = sum(row[4] for row in rows)
    term = sum(row[5] for row in rows)
    questions = sum(row[6] for row in rows)
    minutes = sum(row[7] for row in rows)
    computed = words / 200 + code / 6 + runs * 0.5 + labs * 5 + py * 12 + term * 5 + questions
    assert words == 12000, words
    assert code == 48, code
    assert labs == 8
    assert py == 2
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
    require("# Research brief: AWS")
    require("Who can read this storage object?")
    require("set_initial_no_auth_action_count(0)")
    require("reader` returned `lab note`")
    require("bare` was refused with `AccessDenied`")
    require("owner` read `project report`")
    require("clerk` was refused with `AccessDenied`")
    require("blocked` was refused with `AccessDenied`")
    require("KeyError: 'HTTP_AUTHORIZATION'")
    require("arn:aws:sts::123456789012:assumed-role/lab-reader/lab-session")
    require("[profile lab]")
    require("region = eu-west-1")
    require("past 90 days of management events")
    require("by default users and roles do not have permission to create or modify Billing resources")
    require("NOT RUN")
    require("Lambda invoke")
    for number in range(1, 9):
        require(f"### Lab {number} —")
    if "### Lab 9" in BRIEF:
        raise AssertionError("unexpected Lab 9")
    before_labs = BRIEF.split("### Lab 1", 1)[0]
    if "project report" in before_labs or "codex-project" in before_labs:
        raise AssertionError("a project result is stated before the labs")
    lab_block = BRIEF.split("### Lab 1", 1)[1].split("## 6.", 1)[0]
    if "codex-project" in lab_block or "project report" in lab_block:
        raise AssertionError("a lab names the project bucket or its object body")
    if re.search(r"match(ing)? quiz|naming quiz", BRIEF, re.I):
        raise AssertionError("a quiz lab is still described")
    if "reader records their own" in BRIEF.lower():
        raise AssertionError("a lab still asks the reader to record their own result")

    assert signed_decision(["allow"], []) == "allow"
    assert signed_decision([], ["allow"]) == "allow"
    assert signed_decision(["deny"], ["allow"]) == "explicit-deny"
    assert signed_decision([], []) == "implicit-deny"
    require('Identity `["allow"]` and resource `[]`: `allow`')
    require('Identity `["deny"]` and resource `["allow"]`: `explicit-deny`')

    assert public_decision("policy-then-flag", True, False, False) == "allowed"
    assert public_decision("policy-then-flag", True, True, False) == "allowed"
    assert public_decision("policy-then-flag", True, False, True) == "refused"
    assert public_decision("flag-then-policy", True, True, False) == "refused"
    assert public_decision("flag-then-policy", True, False, True) == "refused"
    assert public_decision("policy-then-flag", False, True, True) == "private"
    require('`("policy-then-flag", True, True, False)` is `allowed`')
    require('`("flag-then-policy", True, True, False)` is `refused`')
    require('`("policy-then-flag", False, True, True)` is `private`')
    require("codex-region-east")
    require("0 reservations")
    require("does not affect existing access point or bucket policies")
    require("ListBuckets")
    require("policy-then-flag")
    require("flag-then-policy")
    if "Note B says Region `eu-west-1` and lists no bucket" in BRIEF:
        raise AssertionError("Lab 1 still treats S3 listing as Region-isolated")
    if "Public policy with Block Public Policy on: `refused`" in BRIEF:
        raise AssertionError("Lab 5 still treats Block Public Policy as a cut-off for an existing policy")

    check_time()
    print("all checks passed")


if __name__ == "__main__":
    main()
