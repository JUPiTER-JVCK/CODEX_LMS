#!/usr/bin/env python3
"""Check the exact examples written in foundry.md."""

from pathlib import Path

BRIEF = Path(__file__).with_name("foundry.md").read_text(encoding="utf-8")


def require(phrase):
    if phrase not in BRIEF:
        raise AssertionError(f"brief is missing: {phrase}")


def matches(answer, expected):
    return answer.strip() == expected.strip()


def contains_word(answer, word):
    return word in answer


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
    require("# Research brief: Microsoft Foundry")
    require("Is this model good enough and safe enough to deploy?")
    require("formerly called Azure AI Foundry")
    require("No Azure subscription is required")
    require("Answer: `2`")
    require("Answer: `Paris`")
    require("I'm sorry, but I can't assist with that request.")
    require("Answer: `3`")
    require("Streaming not enabled")
    require("NOT RUN")
    require("least privilege")
    for number in range(1, 9):
        require(f"### Lab {number} —")
    lab_block = BRIEF.split("### Lab 1", 1)[1].split("## 6.", 1)[0]
    if "shop opens at 9" in lab_block or "good enough and safe enough" in lab_block:
        raise AssertionError("a lab uses the project prompt or the project question")

    assert matches("Paris", "Paris") is True
    assert matches(" Paris ", "Paris") is True
    assert matches("paris", "Paris") is False
    assert matches("2", "8") is False
    require('`matches("2", "8")` is false')

    assert contains_word("hello", "SECRET") is False
    assert contains_word("SECRET", "SECRET") is True
    assert contains_word("secret", "SECRET") is False
    require('`contains_word("secret", "SECRET")` is false')

    check_time()
    print("all checks passed")


if __name__ == "__main__":
    main()
