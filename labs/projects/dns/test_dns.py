"""python3 -m unittest: no network needed, the upstream server is a function."""
import asyncio
import struct
import unittest

import dnsd
import wire


def query(name, kind=1, number=0x1234):
    labels = b"".join(bytes([len(p)]) + p.encode() for p in name.split("."))
    return struct.pack(">6H", number, 0x0100, 1, 0, 0, 0) + labels + b"\0" + struct.pack(">HH", kind, 1)


def upstream_answer(q, ttl=100, address=(192, 0, 2, 7)):
    return b"\0\0" + struct.pack(">5H", 0x8180, 1, 1, 0, 0) + q[12:] + b"\xc0\x0c" + struct.pack(">HHIH", 1, 1, ttl, 4) + bytes(address)


class Fake(dnsd.Server):
    """A server whose upstream counts and waits a little, and whose clock we set ourselves."""
    def __init__(self, **more):
        self.now, self.asked, self.down = 1000.0, 0, False
        super().__init__("nowhere", clock=lambda: self.now, **more)

    async def ask(self, q):
        self.asked += 1
        await asyncio.sleep(0.01)
        if self.down:
            raise OSError("no route")
        return upstream_answer(q)


class Wire(unittest.TestCase):
    def test_question(self):
        self.assertEqual(wire.read_question(query("Www.Example.COM", 28))[:2], ("www.example.com", 28))

    def test_names_that_point_at_themselves(self):
        with self.assertRaises(ValueError):
            wire.read_name(b"\xc0\x00", 0)

    def test_answers_and_refusals_are_no_questions(self):
        for bad in (b"", b"\0" * 12, upstream_answer(query("a.example"))):
            with self.assertRaises((ValueError, IndexError)):
                wire.read_question(bad)

    def test_ttl(self):
        a = upstream_answer(query("a.example"), ttl=100)
        self.assertEqual(wire.shortest_ttl(a), 100)
        older = wire.aged(a, query("a.example", number=7), 40)
        self.assertEqual((older[:2], wire.shortest_ttl(older)), (b"\0\7", 60))


class Lists(unittest.TestCase):
    def test_formats(self):
        self.assertEqual(dnsd.read_list("blocklist.txt"), {"ads.example", "tracker.example", "metrics.shop.example"})
        self.assertEqual(dnsd.read_hosts("hosts.txt")["nas"], "192.168.1.50")

    def test_parents(self):
        b = {"ads.example"}
        for name, want in {"ads.example": True, "eu.ads.example": True, "notads.example": False, "example": False}.items():
            self.assertEqual(dnsd.is_blocked(name, b), want, name)


class Answers(unittest.IsolatedAsyncioTestCase):
    async def test_blocked_and_own(self):
        s = Fake(blocked={"ads.example"}, hosts={"nas": "192.168.1.50"})
        self.assertEqual((await s.answer(query("x.ads.example")))[-4:], bytes(4))
        self.assertEqual((await s.answer(query("x.ads.example", 28)))[-16:], bytes(16))
        self.assertEqual((await s.answer(query("nas")))[-4:], bytes([192, 168, 1, 50]))
        self.assertEqual(s.asked, 0)

    async def test_remembers_until_the_ttl_is_over(self):
        s = Fake()
        await s.answer(query("a.example"))
        s.now += 99
        second = await s.answer(query("a.example", number=9))
        self.assertEqual((s.asked, second[:2], wire.shortest_ttl(second)), (1, b"\0\x09", 1))
        s.now += 2
        await s.answer(query("a.example"))
        self.assertEqual(s.asked, 2)

    async def test_ten_at_once_ask_upstream_once(self):
        s = Fake()
        answers = await asyncio.gather(*(s.answer(query("a.example", number=n)) for n in range(10)))
        self.assertEqual(s.asked, 1)
        self.assertEqual([int.from_bytes(a[:2], "big") for a in answers], list(range(10)))

    async def test_upstream_down(self):
        s = Fake()
        s.down = True
        self.assertEqual((await s.answer(query("a.example")))[3] & 15, 2)
        s.down = False
        self.assertEqual((await s.answer(query("a.example")))[3] & 15, 0, "a failure must not be remembered")

    async def test_rubbish(self):
        self.assertIsNone(await Fake().answer(b"hello"))


if __name__ == "__main__":
    unittest.main()
