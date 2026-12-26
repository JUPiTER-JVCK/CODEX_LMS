#!/usr/bin/env python3
"""Check the exact examples written in gcp.md."""

import re
from pathlib import Path

BRIEF = Path(__file__).with_name("gcp.md").read_text(encoding="utf-8")


def require(phrase):
    if phrase not in BRIEF:
        raise AssertionError(f"brief is missing: {phrase}")


def parent_of(name, parents):
    if name in parents:
        return parents[name]
    return "missing"


def leftovers(inventory, commands):
    return [item["name"] for item in inventory if item["deleted_by"] not in commands]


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
    require("# Research brief: Google Cloud")
    require("What did this deploy from source create, and what is left after the delete list?")
    require("retained for 400 days")
    require("30 days")
    require("does not automatically remove container images from Artifact Registry")
    require("does not automatically delete those triggers")
    require("`shipped`")
    require("shop-image")
    require("source-bucket")
    require("example-project-b")
    require("No credentialed accounts.")
    require("NOT RUN")
    require("Lab 5 — Which image the tag runs")
    require("Lab 8 — What a VM delete leaves")
    require("sha256:bbb")
    require("lab-data")
    if "Lab 5 — Bind address" in BRIEF or "Lab 8 — Remove a lab directory" in BRIEF:
        raise AssertionError("an old lab is still present")
    for number in range(1, 9):
        require(f"### Lab {number} —")
    before_labs = BRIEF.split("### Lab 1", 1)[0]
    if "shop-image" in before_labs or "source-bucket" in before_labs:
        raise AssertionError("a project leftover is stated before the labs")
    lab_block = BRIEF.split("### Lab 1", 1)[1].split("## 6.", 1)[0]
    if "shop-image" in lab_block or "`shop`" in lab_block or "source-bucket" in lab_block:
        raise AssertionError("a lab uses the project service or its source-deploy names")
    if "gcloud` was not installed" in BRIEF or "gcloud was not installed" in BRIEF:
        raise AssertionError("the brief still says gcloud was not installed")
    if re.search(r"match(ing)? quiz|naming quiz", BRIEF, re.I):
        raise AssertionError("a quiz lab is still described")
    if "reader records their own" in BRIEF.lower():
        raise AssertionError("a lab still asks the reader to record their own result")

    parents = {"lab-notes": "lab-store", "lab-store": "Teaching"}
    assert parent_of("lab-notes", parents) == "lab-store"
    assert parent_of("lab-store", parents) == "Teaching"
    assert parent_of("other", {"lab-store": "Teaching"}) == "missing"
    require('is `lab-store`')
    require("is `missing`")

    inventory = [
        {"name": "lab-vm", "deleted_by": "delete-vm"},
        {"name": "lab-boot", "deleted_by": "delete-vm"},
        {"name": "lab-data", "deleted_by": "delete-disk"},
        {"name": "lab-ip", "deleted_by": "release-ip"},
    ]
    assert leftovers(inventory, ["delete-vm"]) == ["lab-data", "lab-ip"]
    assert leftovers(inventory, ["delete-vm", "delete-disk", "release-ip"]) == []
    require('returns `["lab-data", "lab-ip"]`')
    require("returns `[]`")
    project = [
        {"name": "source-bucket", "deleted_by": "delete-bucket"},
        {"name": "source-build", "deleted_by": "delete-build"},
        {"name": "cloud-run-source-deploy", "deleted_by": "delete-repository"},
        {"name": "shop-image", "deleted_by": "delete-repository"},
        {"name": "shop", "deleted_by": "delete-service"},
        {"name": "shop-00001", "deleted_by": "delete-service"},
        {"name": "service-logs", "deleted_by": "delete-logs"},
        {"name": "build-logs", "deleted_by": "delete-logs"},
    ]
    assert leftovers(project, ["delete-service", "delete-repository"]) == [
        "source-bucket",
        "source-build",
        "service-logs",
        "build-logs",
    ]
    require("`source-bucket`, `source-build`, `service-logs`, `build-logs`")

    check_time()
    print("all checks passed")


if __name__ == "__main__":
    main()
