"""python3 -m unittest: a client written by hand, so that it can also misbehave."""
import asyncio
import json
import os
import struct
import unittest

import server
from server import CLOSE, PING, PONG, TEXT


def masked(kind, data=b"", last=True, mask=None, length=None):
    mask = mask or os.urandom(4)
    n = len(data) if length is None else length
    head = bytes([(0x80 if last else 0) | kind]) + (bytes([0x80 | n]) if n < 126 else b"\xfe" + struct.pack(">H", n) if n < 65536 else b"\xff" + struct.pack(">Q", n))
    return head + mask + bytes(b ^ mask[i % 4] for i, b in enumerate(data))


class Client:
    @classmethod
    async def connect(cls, port, name=None, **headers):
        me = cls()
        me.reader, me.writer = await asyncio.open_connection("127.0.0.1", port)
        h = {"Host": f"127.0.0.1:{port}", "Upgrade": "websocket", "Connection": "Upgrade", "Sec-WebSocket-Key": "dGhlIHNhbXBsZSBub25jZQ==", "Sec-WebSocket-Version": "13", **headers}
        me.writer.write(("GET /chat HTTP/1.1\r\n" + "".join(f"{k}: {v}\r\n" for k, v in h.items()) + "\r\n").encode())
        me.head = (await me.reader.readuntil(b"\r\n\r\n")).decode()
        if name:
            me.send(name=name)
            assert (await me.event())["kind"] == "you"
        return me

    def send(self, **message):
        self.writer.write(masked(TEXT, json.dumps(message).encode()))

    async def frame(self):
        async with asyncio.timeout(3):
            first, n = await self.reader.readexactly(2)
            if n == 126:
                n = struct.unpack(">H", await self.reader.readexactly(2))[0]
            return first & 15, await self.reader.readexactly(n)

    async def event(self, kind=None):
        while True:
            op, data = await self.frame()
            if op == TEXT and (kind is None or json.loads(data)["kind"] == kind):
                return json.loads(data)


class Chat(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        self.chat = server.Chat(idle=0.2)
        self.s = await asyncio.start_server(self.chat.visitor, "127.0.0.1", 0)
        self.port = self.s.sockets[0].getsockname()[1]

    async def asyncTearDown(self):
        self.s.close()

    async def test_handshake_from_the_standard(self):
        c = await Client.connect(self.port)
        self.assertIn("101 Switching", c.head)
        self.assertIn("s3pPLMBiTxaQ9kYGzzhZRbK+xOo=", c.head)

    async def test_two_people(self):
        a = await Client.connect(self.port, "Ari")
        b = await Client.connect(self.port, "Dana")
        b.send(say="Hello <b>Ari</b> ☕")
        self.assertEqual((await a.event("say"))["text"], "Hello <b>Ari</b> ☕")
        self.assertEqual((await b.event("say"))["here"], ["Ari", "Dana"])
        b.writer.write(masked(CLOSE))
        self.assertEqual((await a.event("leave"))["here"], ["Ari"])

    async def test_same_name_and_the_past(self):
        a = await Client.connect(self.port, "Ari")
        a.send(say="first")
        await a.event("say")
        b = await Client.connect(self.port)
        b.send(name="  Ari ")
        self.assertEqual((await b.event())["who"], "Ari 2")
        self.assertEqual((await b.event())["text"], "first")

    async def test_a_text_in_pieces_with_a_ping_in_between(self):
        a = await Client.connect(self.port, "Ari")
        whole = json.dumps({"say": "grün"}, ensure_ascii=False).encode()
        cut = whole.index(b"\xc3") + 1                               # in the middle of the ü
        a.writer.write(masked(TEXT, whole[:cut], last=False) + masked(PING, b"you?") + masked(0, whole[cut:]))
        seen = []
        while not any(op == TEXT and "grün" in data.decode() for op, data in seen):
            seen.append(await a.frame())
        self.assertIn((PONG, b"you?"), seen)

    async def test_against_the_rules(self):
        cases = {"not masked": (bytes([0x81, 2]) + b"{}", 1002), "longer than allowed": (masked(TEXT, length=10 ** 12), 1009), "a long ping": (masked(PING, bytes(126)), 1002),
                 "continuation of nothing": (masked(0, b"x"), 1002), "no UTF-8": (masked(TEXT, b"\xff"), 1007), "no JSON": (masked(TEXT, b"hello"), 1008), "binary": (masked(2, b"x"), 1003), "reserved bit": (b"\xc1" + masked(TEXT)[1:], 1002)}
        for what, (data, code) in cases.items():
            c = await Client.connect(self.port)
            c.writer.write(data)
            while (got := await c.frame())[0] == PING:
                pass
            self.assertEqual(got, (CLOSE, struct.pack(">H", code)), what)

    async def test_a_foreign_page_is_refused(self):
        c = await Client.connect(self.port, Origin="https://evil.example")
        self.assertIn("403", c.head)
        c = await Client.connect(self.port, Origin=f"http://127.0.0.1:{self.port}")
        self.assertIn("101", c.head)

    async def test_whoever_is_silent_is_asked_and_then_shown_out(self):
        a = await Client.connect(self.port, "Ari")
        b = await Client.connect(self.port, "Dana")                  # answers no ping
        for _ in range(8):
            op, _ = await a.frame()
            if op == PING:
                a.writer.write(masked(PONG))
            if "Dana" not in self.chat.room.people:
                break
        self.assertEqual(list(self.chat.room.people), ["Ari"])
        await b.reader.read()
        self.assertTrue(b.reader.at_eof(), "the connection must be closed")

    async def test_a_slow_reader_does_not_hold_up_the_others(self):
        room = server.Room()
        _, quick = room.join("quick")
        room.join("slow")
        for n in range(150):
            room.say("quick", str(n))
            while not quick.empty():
                quick.get_nowait()
        self.assertEqual(list(room.people), ["quick"])


if __name__ == "__main__":
    unittest.main()
