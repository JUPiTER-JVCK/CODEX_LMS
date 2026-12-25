#!/usr/bin/env python3
"""Check the forensics brief's lab rules and Python exercises."""

from __future__ import annotations

import hashlib
import sys

failures: list[str] = []


def check(name: str, cond: bool) -> None:
    if cond:
        print(f"PASS {name}")
    else:
        failures.append(name)
        print(f"FAIL {name}")


def lab1(recorded: str, current: str) -> str:
    return "unchanged" if recorded == current else "do not examine yet"


check("lab1 matching image hash", lab1("abc", "abc") == "unchanged")
check("lab1 failure: hash mismatch stops the examination", lab1("abc", "abd") == "do not examine yet")


def lab2(working_on: str) -> str:
    return "allowed" if working_on == "copy" else "stop: this is the original"


check("lab2 examination uses the copy", lab2("copy") == "allowed")
check("lab2 failure: editing the original", lab2("original") == "stop: this is the original")


def lab3(name_in_directory: bool, inode_allocated: bool) -> str:
    if name_in_directory and inode_allocated:
        return "present"
    if (not name_in_directory) and (not inode_allocated):
        return "deleted name; contents may still be recoverable"
    return "inconsistent listing"


check("lab3 live file", lab3(True, True) == "present")
check("lab3 failure: a missing name is not proof the bytes are gone", lab3(False, False).startswith("deleted"))


def lab4(signature_found: bool, length_matches_footer: bool) -> str:
    if signature_found and length_matches_footer:
        return "candidate file"
    if signature_found:
        return "signature only; not yet a file"
    return "no candidate"


check("lab4 signature plus footer is a candidate", lab4(True, True) == "candidate file")
check("lab4 failure: a signature alone is not a recovered file", lab4(True, False) == "signature only; not yet a file")


def lab5(clock_note: str) -> str:
    if clock_note == "unknown":
        return "times cannot be ordered against another machine"
    return "times may be compared inside this note"


check("lab5 known clock can be ordered", lab5("UTC") == "times may be compared inside this note")
check("lab5 failure: unknown clock", lab5("unknown") == "times cannot be ordered against another machine")


def lab6(claim: str, evidence: set[str]) -> str:
    if claim in evidence:
        return "supported"
    return "not shown by this image"


check("lab6 supported claim", lab6("file notes.txt is present", {"file notes.txt is present"}) == "supported")
check("lab6 failure: claim beyond the image", lab6("the user sent the file", {"file notes.txt is present"}) == "not shown by this image")


def sha256_hex(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def starter_hash(data: bytes) -> str:
    return hashlib.md5(data).hexdigest()


def checks_a(fn) -> bool:
    digest = fn(b"codex-image")
    return digest == hashlib.sha256(b"codex-image").hexdigest() and len(digest) == 64


check("exercise A solution passes", checks_a(sha256_hex))
check("exercise A MD5 starter fails", not checks_a(starter_hash))


def timeline_order(events):
    for event in events:
        if event.get("clock") == "unknown":
            raise ValueError("clock")
    return [event["id"] for event in sorted(events, key=lambda event: event["utc"])]


def starter_timeline(events):
    return [event["id"] for event in events]


def checks_b(fn) -> bool:
    events = [
        {"id": "b", "utc": "2026-12-02T10:00:00Z", "clock": "UTC"},
        {"id": "a", "utc": "2026-12-01T10:00:00Z", "clock": "UTC"},
    ]
    if fn(events) != ["a", "b"]:
        return False
    try:
        fn([{"id": "c", "utc": "2026-12-01T10:00:00Z", "clock": "unknown"}])
        return False
    except ValueError:
        return True


check("exercise B solution passes", checks_b(timeline_order))
check("exercise B starter that keeps the given order fails", not checks_b(starter_timeline))

if failures:
    print(f"{len(failures)} failed")
    sys.exit(1)
print("all checks passed")
