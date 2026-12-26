#!/usr/bin/env python3
"""Check the embedded-hardware brief's lab rules and Python exercises.

These are the teaching rules in hw-embedded.md, not measurements of a chip.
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

def lab1(source: float, target: float, ground: bool) -> str:
    if not ground:
        return "undefined"
    if source == 5 and target == 3.3:
        return "damage"
    if source == 3.3 and target == 5:
        return "unread high"
    if source == target:
        return "safe"
    return "unexpected"


check("lab1 3.3 into 3.3 with ground is safe", lab1(3.3, 3.3, True) == "safe")
check("lab1 5 into 3.3 is damage", lab1(5, 3.3, True) == "damage")
check("lab1 failure: 3.3 into 5 V may not be read as high", lab1(3.3, 5, True) == "unread high")
check("lab1 missing ground is undefined", lab1(3.3, 3.3, False) == "undefined")
check("lab1 3.3 is below 0.7 of 5 V", 3.3 < 0.7 * 5)


# --- Lab 2 ---

FRAME = [0, 1, 1, 0, 1, 0, 0, 1, 0, 1]  # 0x4B, start through stop


def sample_uart(decoder_bits_per_wire_bit: float) -> int:
    # decoder bit n is sampled at (n + 0.5) * ratio wire-bit times after the start edge
    data = 0
    for n in range(1, 9):
        t = (n + 0.5) * decoder_bits_per_wire_bit
        index = int(t)  # bit index on the wire; times past the frame are idle high
        bit = FRAME[index] if index < len(FRAME) else 1
        # a sample exactly on a boundary belongs to the bit that starts there
        if t == int(t) and index < len(FRAME):
            bit = FRAME[index]
        data |= bit << (n - 1)
    return data


check("lab2 matched 115200 reads 0x4B", sample_uart(1) == 0x4B)
wrong = sample_uart(12)
check("lab2 failure: 115200 read at 9600 gives 0xFF", wrong == 0xFF, hex(wrong))


# --- Lab 3 ---

def lab3(pullups: bool, target_holds: bool, target_present: bool) -> str:
    if not pullups and not target_holds:
        return "floating"
    if target_holds:
        return "held low"
    if target_present:
        return "ack"
    return "nack"


check("lab3 target present acknowledges", lab3(True, False, True) == "ack")
check("lab3 absent target nacks", lab3(True, False, False) == "nack")
check("lab3 missing pull-ups float", lab3(False, False, True) == "floating")
check("lab3 failure: a held line is not a missing pull-up", lab3(False, True, True) == "held low")
check("lab3 address byte for a write to 0x50", (0x50 << 1) == 0xA0)


# --- Lab 4 ---

def lab4(mode: int, wiring: str) -> str:
    if wiring == "one-way":
        miso = None
    elif wiring == "three-wire":
        miso = "later turnaround"
    else:
        miso = "returned byte"
    decoded_ok = mode == 3
    if not decoded_ok:
        return "wrong mode"
    if miso is None:
        return "no MISO"
    return "ok"


check("lab4 mode 3 four-wire decodes", lab4(3, "four-wire") == "ok")
check("lab4 failure: mode 0 is the wrong mode", lab4(0, "four-wire") == "wrong mode")
check("lab4 failure: one-way wiring has no MISO byte", lab4(3, "one-way") == "no MISO")
check("lab4 three-wire return is a later turnaround", lab4(3, "three-wire") == "ok")


# --- Lab 5 ---

def lab5(pins: tuple[str, ...]) -> str:
    sets = {
        ("TCK", "TMS", "TDI", "TDO"): "JTAG",
        ("SWCLK", "SWDIO"): "SWD",
        ("TX", "RX"): "UART",
    }
    return sets.get(pins, "not one port")


check("lab5 JTAG pins", lab5(("TCK", "TMS", "TDI", "TDO")) == "JTAG")
check("lab5 failure: SWCLK and SWDIO are not UART", lab5(("SWCLK", "SWDIO")) == "SWD")
check("lab5 mixed list is not one port", lab5(("SWDIO", "TX")) == "not one port")


# --- Lab 6 ---

def pulse_seen(samples_per_bit: float) -> bool:
    # half-bit pulse from 0.25 to 0.75 of the bit; samples at interval starts
    if samples_per_bit <= 0:
        return False
    t = 0.0
    step = 1.0 / samples_per_bit
    while t < 1.0:
        if 0.25 <= t < 0.75:
            return True
        t += step
    return False


check("lab6 failure: 1 sample per bit misses the half-bit pulse", not pulse_seen(1))
check("lab6 2 samples per bit sees the half-bit pulse", pulse_seen(2))


def whole_bit_seen(samples_per_bit: float) -> bool:
    t = 0.0
    step = 1.0 / samples_per_bit
    while t < 1.0:
        if 0.0 <= t < 1.0:
            return True
        t += step
    return False


check("lab6 a one-bit pulse is seen at 1 sample per bit", whole_bit_seen(1))


# --- Lab 7 ---

def lab7(scl: int, sda: int) -> bool:
    return scl == 1 and sda == 0


check("lab7 correct channel assignment decodes", lab7(1, 0))
check("lab7 failure: swapped SCL and SDA", not lab7(0, 1))


# --- Lab 8 ---

def lab8(choice: str) -> bool:
    # one line idles high with start bits; no clock; third channel still
    return choice == "UART"


check("lab8 UART is the bus", lab8("UART"))
check("lab8 failure: SPI because three channels are visible", not lab8("SPI"))


# --- Python A ---

def uart_byte(bits):
    if len(bits) != 10 or bits[0] != 0 or bits[9] != 1:
        raise ValueError("frame")
    value = 0
    for i in range(8):
        value |= bits[1 + i] << i
    return value


def starter_uart(bits):
    if len(bits) != 10:
        raise ValueError("frame")
    value = 0
    for i in range(8):
        value = (value << 1) | bits[1 + i]
    return value


def checks_a(fn):
    good = [0, 1, 1, 0, 1, 0, 0, 1, 0, 1]
    try:
        if fn(good) != 0x4B:
            return False
        fn([1, 1, 1, 0, 1, 0, 0, 1, 0, 1])
        return False
    except ValueError:
        pass
    try:
        fn([0, 1, 1, 0, 1, 0, 0, 1, 0, 0])
        return False
    except ValueError:
        return True


check("exercise A solution passes", checks_a(uart_byte))
check("exercise A MSB-first starter fails", not checks_a(starter_uart))


# --- Python B ---

def i2c_first_byte(samples):
    start = None
    for i in range(1, len(samples)):
        sda_prev, scl_prev = samples[i - 1]
        sda, scl = samples[i]
        if scl_prev == 1 and scl == 1 and sda_prev == 1 and sda == 0:
            start = i
            break
    if start is None:
        raise ValueError("no START")
    rises = []
    for i in range(start + 1, len(samples)):
        if samples[i - 1][1] == 0 and samples[i][1] == 1:
            rises.append(samples[i][0])
    if len(rises) < 9:
        raise ValueError("short")
    byte = 0
    for bit in rises[:8]:
        byte = (byte << 1) | bit
    return byte, rises[8] == 0


def starter_i2c(samples):
    byte, ack = i2c_first_byte(samples)
    # read the same bits least-significant bit first
    flipped = 0
    for i in range(8):
        flipped |= ((byte >> i) & 1) << (7 - i)
    return flipped, ack


def i2c_samples(byte: int, ack_low: bool):
    bits = [(bit) for bit in [(byte >> s) & 1 for s in range(7, -1, -1)]]
    bits.append(0 if ack_low else 1)
    samples = [(1, 1), (0, 1)]  # START: SDA falls while SCL high
    for bit in bits:
        samples.append((bit, 0))
        samples.append((bit, 1))
    return samples


def checks_b(fn):
    try:
        byte, ack = fn(i2c_samples(0xA0, True))
    except ValueError:
        return False
    if byte != 0xA0 or ack is not True:
        return False
    try:
        fn([(1, 1), (1, 0)])
        return False
    except ValueError:
        return True


check("exercise B solution passes", checks_b(i2c_first_byte))
check("exercise B LSB-first starter fails", not checks_b(starter_i2c))


if failures:
    print(f"{len(failures)} failed")
    sys.exit(1)
print("all checks passed")
