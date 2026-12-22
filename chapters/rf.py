"""Shared helpers for the RF and wireless instrument chapters, chapters/ch_rf_*.py.

Fixtures come from labs/rf (written by tools/rf_fixtures.py) and are read at build time, so a number in the text and the
number in a lab are the same number. Hardware facts carry an evidence label; keep the label when you edit the sentence."""
import json, os
from lib import *
from wl import WCAP, frame, field, hexs, pcap_bytes

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LABS = os.path.join(ROOT, 'labs', 'rf')


def text(name):
    with open(os.path.join(LABS, name), encoding='utf-8') as f:
        return f.read()


def data(name):
    return json.loads(text(name))


def lines(name):
    return [json.loads(l) for l in text(name).splitlines()]


def fixture(name):
    return FILE(name, text(name))


def permission(*rules):
    return CALLOUT('danger', 'Receive only what you may receive',
                   'Work with your own devices and networks, equipment you have **written permission** to test, or broadcasts meant for the public. The law on receiving, recording and publishing radio traffic differs by country, and being able to hear a signal does not make it yours to record. '
                   'The fuller summary is in [the capstone](#rf-capstone/law), and the course rules are in [Rules, Law and Your Lab](#hack-rules).', *rules)


def no_hardware(what):
    return CALLOUT('note', 'You do not need the hardware',
                   'Every exercise and check on this page runs offline on synthetic lab files. ' + what + ' The command cards are for readers who own the device.')


EVIDENCE = '''Hardware claims in these chapters carry a label. **[DS]** comes from a datasheet or official technical documentation. **[VM]** is vendor marketing. **[CR]** was reported by users, distributors or developers on public lists. **[LD]** depends on your lab: the kernel, firmware, country or room. The sources were read in December 2026. A [DS] line can go in a report with its source. A [CR] or [LD] line needs your own test first.'''
