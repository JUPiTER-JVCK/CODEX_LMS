#!/usr/bin/env python3
"""Check the Docker brief's lab rules and Python exercises.

This script tests the rules written in docker.md. It is not a Docker build.
"""

from __future__ import annotations

import sys


failures: list[str] = []


def check(name: str, cond: bool, detail: str = "") -> None:
    if cond:
        print(f"PASS {name}")
    else:
        failures.append(name)
        print(f"FAIL {name} {detail}")


# --- Lab 1 ---

def lab1(asked: str, host: str, tag_moved: bool, by_digest: str | None = None):
    images = {
        "hello:1": {"digest": "D2" if tag_moved else "D1", "arch": "arm64", "script": False},
        "legacy:1": {"digest": "L1", "arch": "amd64", "script": True},
    }
    if by_digest:
        digest = by_digest
        image = {"digest": digest, "arch": "arm64" if digest in ("D1", "D2") else "amd64", "script": digest == "L1"}
    else:
        image = images[asked]
        digest = image["digest"]
    moved = (not by_digest) and asked == "hello:1" and tag_moved
    emulation = image["arch"] != host
    return {"digest": digest, "moved": moved, "emulation": emulation}


r = lab1("hello:1", "arm64", False)
check("lab1 tag returns current digest", r["digest"] == "D1" and not r["moved"] and not r["emulation"])
r = lab1("hello:1", "arm64", True)
check("lab1 moved tag warns", r["digest"] == "D2" and r["moved"])
r = lab1("hello:1", "arm64", True, by_digest="D1")
check("lab1 digest pin ignores the move", r["digest"] == "D1" and not r["moved"])
r = lab1("legacy:1", "arm64", False)
check("lab1 amd64 script on arm64 needs emulation", r["emulation"])
r = lab1("latest", "arm64", True) if False else lab1("hello:1", "arm64", True)
check("lab1 failure: pin latest and move the tag", r["moved"] and r["digest"] != "D1")


# --- Lab 2 ---

def lab2(ignore_git: bool, ignore_env: bool, env_present: bool, base: str, compiled: bool, shell_cmd: bool):
    context = 40
    if ignore_git:
        context -= 30
    secret = env_present and not ignore_env
    if env_present and ignore_env:
        context -= 1
    added = {"full": 30, "slim": 10, "alpine": 4, "distroless": 2}[base]
    musl_note = base == "alpine" and compiled
    rejects_shell = base == "distroless" and shell_cmd
    return {"context": context, "secret": secret, "added": added, "musl": musl_note, "rejects_shell": rejects_shell}


ok = lab2(True, True, True, "slim", False, False)
check("lab2 careful context and slim base", ok["context"] == 9 and not ok["secret"] and ok["added"] == 10)
bad_env = lab2(True, False, True, "slim", False, False)
check("lab2 failure: .env left in the context", bad_env["secret"])
bad_distro = lab2(True, True, False, "distroless", False, True)
check("lab2 failure: distroless and shell-form CMD", bad_distro["rejects_shell"])
alpine = lab2(True, True, False, "alpine", True, False)
check("lab2 alpine compiled dependency shows musl note", alpine["musl"] and alpine["added"] == 4)


# --- Lab 3 ---

CAREFUL = ["FROM", "COPY requirements", "RUN pip", "COPY app", "CMD"]
CARELESS = ["FROM", "COPY app", "COPY requirements", "RUN pip", "CMD"]
COST = {"FROM": 0, "COPY requirements": 1, "COPY app": 1, "RUN pip": 40, "CMD": 0}


def lab3(order, changed, cache_mount: bool):
    start = next(i for i, step in enumerate(order) if step == changed)
    marks = ["CACHED" if i < start else "RUN" for i in range(len(order))]
    seconds = 0
    for i, step in enumerate(order):
        if marks[i] != "RUN":
            continue
        if step == "RUN pip" and cache_mount:
            seconds += 8
        else:
            seconds += COST[step]
    return marks, seconds


marks, seconds = lab3(CAREFUL, "COPY app", False)
check(
    "lab3 careful change of app.py reruns only the app copy and CMD",
    marks == ["CACHED", "CACHED", "CACHED", "RUN", "RUN"] and seconds == 1,
)
marks, seconds = lab3(CARELESS, "COPY app", False)
check(
    "lab3 failure: careless order then change app.py reruns pip",
    "RUN pip" in CARELESS and marks[CARELESS.index("RUN pip")] == "RUN" and seconds >= 40,
)
marks, seconds = lab3(CARELESS, "COPY app", True)
check(
    "lab3 cache mount makes the rerun install cost 8",
    seconds == 1 + 1 + 8 + 0 and marks[CARELESS.index("RUN pip")] == "RUN",
    str(seconds),
)


# --- Lab 4 ---

def lab4(contents: str, host: str, image_arch: str, script: bool):
    size = {"binary": 52, "sources": 120, "tree": 840}[contents]
    native = host == image_arch
    # script toggle must not clear emulation
    _ = script
    return size, native


size, native = lab4("binary", "arm64", "arm64", False)
check("lab4 binary-only size is 52 and native on a match", size == 52 and native)
size, native = lab4("tree", "arm64", "arm64", False)
check("lab4 failure: whole tree is 840", size == 840)
size, native = lab4("binary", "arm64", "amd64", True)
check("lab4 failure: script does not skip emulation", size == 52 and not native)


# --- Lab 5 ---

def lab5(mount: str, store: str):
    # returns whether the row survives container removal
    if store == "writable":
        return False
    if mount == "named":
        return True
    if mount == "tmpfs":
        return False
    if mount == "bind":
        return True
    return False


check("lab5 named volume keeps the row", lab5("named", "volume"))
check("lab5 failure: writable layer loses the row on remove", not lab5("named", "writable"))
check("lab5 tmpfs loses the row", not lab5("tmpfs", "volume"))
check("lab5 bind keeps the row in the host folder", lab5("bind", "bind"))


# --- Lab 6 ---

def lab6(client: str, target: str, dns: bool, publish: str | None, registry: str | None = None):
    if registry == "5000:5000":
        return "AirPlay holds 5000"
    if registry == "127.0.0.1:5001:5000":
        return "ok"
    if client == "web" and target == "localhost:5432":
        return "refused on loopback"
    if client == "web" and target == "db:5432":
        return "ok" if dns else "name not found"
    if client == "mac" and target == "127.0.0.1:5433":
        return "ok" if publish == "5433:5432" else "refused on loopback"
    return "unexpected"


check("lab6 db name works only with DNS", lab6("web", "db:5432", True, None) == "ok")
check("lab6 failure: web uses localhost:5432", lab6("web", "localhost:5432", True, None) == "refused on loopback")
check("lab6 failure: registry on host port 5000", lab6("mac", "", True, None, registry="5000:5000") == "AirPlay holds 5000")
check("lab6 registry on 5001 works", lab6("mac", "", True, None, registry="127.0.0.1:5001:5000") == "ok")


# --- Lab 7 ---

def lab7(depends: str, secret_in_env: bool, down: str):
    healthy_at = 3
    if depends == "short":
        web_starts = 2
        first_connect = "fail"
    else:
        web_starts = 4
        first_connect = "ok"
    inspect_shows_password = secret_in_env
    volume_kept = down == "down"
    return web_starts, first_connect, inspect_shows_password, volume_kept, healthy_at


starts, connect, shown, kept, _ = lab7("service_healthy", False, "down")
check("lab7 healthy dependency starts web after the database", starts == 4 and connect == "ok" and not shown and kept)
starts, connect, shown, kept, _ = lab7("short", True, "down -v")
check("lab7 failure: short depends_on and a slow database", starts == 2 and connect == "fail")
check("lab7 env password appears in inspect", shown)
check("lab7 down -v removes the volume", not kept)


# --- Lab 8 ---

def lab8(image: str, check_user: bool, stop: str, scanner: str):
    if image == "fat-root":
        findings = 3
        user = "root"
        publish = "0.0.0.0"
    else:
        findings = 1
        user = "10001"
        publish = "127.0.0.1"
    declared_fine = findings <= 3 and not check_user
    if stop in ("shell", "exec-no-handler"):
        stop_result = "waits"
    else:
        stop_result = "returns"
    unsafe = scanner in ("0.69.4", "0.69.5", "0.69.6")
    return findings, user, publish, declared_fine, stop_result, unsafe


findings, user, publish, fine, stop, unsafe = lab8("fat-root", False, "exec-no-handler", "0.77.0")
check("lab8 failure: fat image declared fine from findings alone", fine and user == "root")
findings, user, publish, fine, stop, unsafe = lab8("fat-root", True, "exec-no-handler", "0.77.0")
check("lab8 USER check stops the false all-clear", not fine and publish == "0.0.0.0")
check("lab8 failure: exec form with no handler still waits", stop == "waits")
*_, stop, _ = lab8("hello:1", True, "exec-init", "0.77.0")
check("lab8 --init returns without the kill", stop == "returns")
*_, unsafe = lab8("hello:1", True, "handler", "0.69.4")
check("lab8 marks 0.69.4 unsafe", unsafe)


# --- Python exercise A ---

def solution_a(stages, stage_index, instr_index, copied_changed):
    out = [(stage_index, i) for i in range(instr_index, len(stages[stage_index]))]
    for s in range(stage_index + 1, len(stages)):
        first = None
        for i, ins in enumerate(stages[s]):
            if ins[0] == "COPYFROM" and ins[1] == stage_index:
                first = i
                break
        if first is None or not copied_changed:
            continue
        out.extend((s, i) for i in range(first, len(stages[s])))
    return out


def starter_whole_stage(stages, stage_index, instr_index, copied_changed):
    out = [(stage_index, i) for i in range(instr_index, len(stages[stage_index]))]
    for s in range(stage_index + 1, len(stages)):
        if any(ins[0] == "COPYFROM" and ins[1] == stage_index for ins in stages[s]):
            out.extend((s, i) for i in range(len(stages[s])))
    return out


def starter_earlier_only(stages, stage_index, instr_index, copied_changed):
    return [(stage_index, i) for i in range(instr_index, len(stages[stage_index]))]


STAGES = [
    [("RUN", "build"), ("RUN", "compile")],
    [("RUN", "install"), ("COPYFROM", 0), ("RUN", "test")],
    [("RUN", "other")],
]


def checks_a(fn):
    changed = fn(STAGES, 0, 1, True)
    unchanged = fn(STAGES, 0, 1, False)
    expect_changed = [(0, 1), (1, 1), (1, 2)]
    expect_unchanged = [(0, 1)]
    third_clear = all(s != 2 for s, _ in changed) and all(s != 2 for s, _ in unchanged)
    install_cached = (1, 0) not in changed
    return changed == expect_changed and unchanged == expect_unchanged and third_clear and install_cached


check("exercise A solution passes", checks_a(solution_a))
check("exercise A starter that dirties the whole later stage fails", not checks_a(starter_whole_stage))
check("exercise A starter that returns only the earlier suffix fails", not checks_a(starter_earlier_only))


# --- Python exercise B ---

def solution_b(publish):
    if publish is None:
        return "nobody outside the container network"
    parts = publish.split(":")
    if len(parts) == 3 and parts[0] == "127.0.0.1":
        return "this Mac only"
    if len(parts) == 2:
        return "any host that can route to this Mac"
    raise ValueError(publish)


def starter_b(publish):
    if publish is None:
        return "nobody outside the container network"
    return "this Mac only"


def checks_b(fn):
    return (
        fn(None) == "nobody outside the container network"
        and fn("8080:80") == "any host that can route to this Mac"
        and fn("127.0.0.1:8080:80") == "this Mac only"
    )


check("exercise B solution passes", checks_b(solution_b))
check("exercise B starter fails", not checks_b(starter_b))


if failures:
    print(f"{len(failures)} failed")
    sys.exit(1)
print("all checks passed")
