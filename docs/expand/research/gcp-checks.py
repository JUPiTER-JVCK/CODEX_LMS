#!/usr/bin/env python3
"""Check the exact examples written in gcp.md."""

from pathlib import Path

BRIEF = Path(__file__).with_name("gcp.md").read_text(encoding="utf-8")


def require(phrase):
    if phrase not in BRIEF:
        raise AssertionError(f"brief is missing: {phrase}")


def listen_port(environ):
    if "PORT" in environ:
        return int(environ["PORT"])
    return 8080


def leftovers(port_open, process_running, directory_present):
    names = []
    if port_open:
        names.append("port")
    if process_running:
        names.append("process")
    if directory_present:
        names.append("directory")
    return names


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
    require("Can I ship a small service and remove every trace?")
    require("must listen for requests on `0.0.0.0`")
    require("By default, requests are sent to `8080`")
    require("doesn't automatically cap usage or spending")
    require("response shipped")
    require("nothing listening on 18090")
    require("process stopped")
    require("service directory removed")
    require("NOT RUN")
    require("budget alert")
    require("least privilege")
    for number in range(1, 9):
        require(f"### Lab {number} —")
    lab_block = BRIEF.split("### Lab 1", 1)[1].split("## 6.", 1)[0]
    if "18090" in lab_block or "shipped" in lab_block:
        raise AssertionError("a lab uses the project port or the project body")

    assert listen_port({}) == 8080
    assert listen_port({"PORT": "8080"}) == 8080
    assert listen_port({"PORT": "18091"}) == 18091
    require('`listen_port({})` is `8080`')
    require('`listen_port({"PORT": "18091"})` is `18091`')

    assert leftovers(False, False, False) == []
    assert leftovers(True, False, False) == ["port"]
    assert leftovers(True, True, True) == ["port", "process", "directory"]
    require('All false: `[]`')
    require('Port true only: `["port"]`')

    check_time()
    print("all checks passed")


if __name__ == "__main__":
    main()
