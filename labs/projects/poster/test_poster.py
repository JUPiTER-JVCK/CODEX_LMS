"""python3 -m unittest"""
import pathlib
import random
import unittest
import xml.dom.minidom

import poster

SAMPLES = {p.name: p.read_bytes() for p in sorted((pathlib.Path(__file__).resolve().parent / "samples").iterdir())}


def fields(data):
    return [f for g in poster.read(data)[2] for f in g["fields"]]


class Poster(unittest.TestCase):
    def test_every_byte_appears_exactly_once(self):
        for name, data in SAMPLES.items():
            self.assertEqual(b"".join(raw for _, raw, _, _, _ in fields(data)), data, name)
            at = 0
            for start, raw, *_ in fields(data):
                self.assertEqual(start, at, name)
                at += len(raw)

    def test_formats(self):
        self.assertEqual({n: poster.read(d)[0] for n, d in SAMPLES.items()}, {"animation.gif": "GIF", "picture.png": "PNG", "secret.png": "PNG", "tone.wav": "WAV", "two-files.zip": "ZIP"})

    def test_what_hides_behind_the_end(self):
        titles = lambda n: [g["title"] for g in poster.read(SAMPLES[n])[2]]
        self.assertNotIn("After the end", titles("picture.png"))
        last = poster.read(SAMPLES["secret.png"])[2][-1]
        self.assertEqual((last["title"], last["note"]), ("After the end", "looks like ZIP!"))

    def test_a_wrong_checksum_is_seen(self):
        broken = bytearray(SAMPLES["picture.png"])
        broken[0x13] ^= 1                                            # another width
        self.assertTrue(any(m.startswith("WRONG") for *_, m in fields(bytes(broken))))
        self.assertFalse(any(m.startswith("WRONG") for *_, m in fields(SAMPLES["picture.png"])))

    def test_cut_off_or_damaged_files_do_no_harm(self):
        rng = random.Random(1)
        for name, data in SAMPLES.items():
            for size in range(len(data)):
                self.assertEqual(b"".join(raw for _, raw, *_ in fields(data[:size])), data[:size])
            for _ in range(200):
                bad = bytearray(data)
                for _ in range(3):
                    bad[rng.randrange(4, len(bad))] = rng.randrange(256)
                poster.draw(bytes(bad), name)

    def test_the_picture_is_valid(self):
        for name, data in {**SAMPLES, '<&".bin': b"nothing known"}.items():
            for dark in (False, True):
                self.assertEqual(xml.dom.minidom.parseString(poster.draw(data, name, dark)).documentElement.tagName, "svg")


if __name__ == "__main__":
    unittest.main()
