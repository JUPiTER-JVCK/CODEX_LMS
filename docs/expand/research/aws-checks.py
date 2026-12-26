#!/usr/bin/env python3
"""Check the exact examples written in aws.md."""

import re
from pathlib import Path

BRIEF = Path(__file__).with_name("aws.md").read_text(encoding="utf-8")


def require(phrase):
    if phrase not in BRIEF:
        raise AssertionError(f"brief is missing: {phrase}")


def decision(statements, action):
    hits = [item for item in statements if item["Action"] == action]
    if any(item["Effect"] == "Deny" for item in hits):
        return "explicit-deny"
    if any(item["Effect"] == "Allow" for item in hits):
        return "allow"
    return "implicit-deny"


def inside_limit(where, seconds):
    limit = 43200 if where == "console" else 604800
    return seconds <= limit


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
    require("Who can read this storage bucket?")
    require("console maximum expiration is 12 hours")
    require("The AWS CLI maximum is 7 days")
    require("--expires-in` is in seconds")
    require("604800")
    require("the intersection of the identity policy, service control policies")
    require("new buckets, access points, and objects don't allow public access")
    require("S3 Block Public Access settings override these policies and permissions")
    require("lab closed refused 403")
    require("read named note")
    require("IsPublic: False")
    require("read open note")
    require("Moto did not refuse the unsigned read after Block Public Access was set")
    require("NOT RUN")
    require("budget alert")
    require("least privilege")
    for number in range(1, 9):
        require(f"### Lab {number} —")
    if "### Lab 9" in BRIEF:
        raise AssertionError("unexpected Lab 9")
    lab_block = BRIEF.split("### Lab 1", 1)[1].split("## 6.", 1)[0]
    if "codex-notes" in lab_block or "open note" in lab_block:
        raise AssertionError("a lab names the project bucket or its object body")
    if re.search(r"match(ing)? quiz|naming quiz", BRIEF, re.I):
        raise AssertionError("a quiz lab is still described")

    assert 12 * 60 * 60 == 43200
    assert 7 * 24 * 60 * 60 == 604800
    assert 604800 / 3600 == 168

    assert decision([{"Effect": "Allow", "Action": "s3:GetObject"}], "s3:GetObject") == "allow"
    assert decision(
        [
            {"Effect": "Allow", "Action": "s3:GetObject"},
            {"Effect": "Deny", "Action": "s3:GetObject"},
        ],
        "s3:GetObject",
    ) == "explicit-deny"
    assert decision([{"Effect": "Allow", "Action": "s3:PutObject"}], "s3:GetObject") == "implicit-deny"
    require('Allow `s3:GetObject` only: `allow`')
    require("Allow and deny for `s3:GetObject`: `explicit-deny`")
    require("Allow for `s3:PutObject` when the action is `s3:GetObject`: `implicit-deny`")

    assert inside_limit("console", 43200) is True
    assert inside_limit("console", 43201) is False
    assert inside_limit("cli", 604800) is True
    assert inside_limit("cli", 604801) is False
    assert inside_limit("console", 604800) is False
    require('`inside_limit("console", 43200)` is true')
    require('`inside_limit("cli", 604800)` is true')
    require('`inside_limit("console", 604800)` is false')

    check_time()
    print("all checks passed")


if __name__ == "__main__":
    main()
