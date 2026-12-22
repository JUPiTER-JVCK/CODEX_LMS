"""server.py: a chat for your home, WebSocket included, without any library.

    python3 server.py [--listen 0.0.0.0] [--port 8060]       then open http://127.0.0.1:8060/ in two windows
"""
import argparse
import asyncio
import base64
import collections
import hashlib
import json
import pathlib
import struct
import time

HERE = pathlib.Path(__file__).resolve().parent
GUID = "258EAFA5-E914-47DA-95CA-C5AB0DC85B11"
TEXT, CLOSE, PING, PONG = 1, 8, 9, 10
LONGEST = 16 * 1024


class Broken(Exception):
    """The other side does not keep to the rules. The number says which one (RFC 6455, section 7.4)."""
    def __init__(self, code, why):
        super().__init__(why)
        self.code = code


def accept_key(key):
    return base64.b64encode(hashlib.sha1((key + GUID).encode()).digest()).decode()


def frame(kind, data=b""):
    """One frame from the server: never masked."""
    n = len(data)
    head = bytes([0x80 | kind]) + (bytes([n]) if n < 126 else b"\x7e" + struct.pack(">H", n) if n < 65536 else b"\x7f" + struct.pack(">Q", n))
    return head + data


class Frames:
    """Reads messages from one connection. A text may arrive in several frames, with a ping in between, so what has come so far is kept here."""
    def __init__(self, reader):
        self.reader, self.kind, self.parts = reader, None, []

    async def message(self):
        """The next complete message, or ping, pong or close, as (kind, bytes)."""
        while True:
            first, second = await self.reader.readexactly(2)
            last, op, masked, n = first & 0x80, first & 0x0F, second & 0x80, second & 0x7F
            if first & 0x70 or not masked:
                raise Broken(1002, "reserved bits, or a client that does not mask")
            if op >= 8 and (n > 125 or not last):
                raise Broken(1002, "control frames are short and in one piece")
            if n == 126:
                n = struct.unpack(">H", await self.reader.readexactly(2))[0]
            elif n == 127:
                n = struct.unpack(">Q", await self.reader.readexactly(8))[0]
            if n + sum(map(len, self.parts)) > LONGEST:              # check before reading: the length is only a claim
                raise Broken(1009, "too long")
            mask = await self.reader.readexactly(4)
            data = bytes(b ^ mask[i % 4] for i, b in enumerate(await self.reader.readexactly(n)))
            if op >= 8:
                return op, data
            if (op == 0) != (self.kind is not None):
                raise Broken(1002, "a continuation without a beginning, or a new text in the middle of one")
            self.kind = self.kind or op
            self.parts.append(data)
            if last:
                kind, whole = self.kind, b"".join(self.parts)
                self.kind, self.parts = None, []
                return kind, whole


class Room:
    def __init__(self, keep=50, clock=time.time):
        self.people, self.past, self.clock = {}, collections.deque(maxlen=keep), clock

    def join(self, name):
        """A mailbox for one person. Whoever does not read it fast enough is shown out instead of holding up everybody else."""
        base, n = " ".join(name.split())[:20] or "somebody", 1
        name = base
        while name in self.people:
            n += 1
            name = f"{base} {n}"
        box = self.people[name] = asyncio.Queue(maxsize=100)
        for event in self.past:
            box.put_nowait(event)
        self.tell({"kind": "join", "who": name})
        return name, box

    def leave(self, name):
        if self.people.pop(name, None):
            self.tell({"kind": "leave", "who": name})

    def say(self, name, text):
        text = text.strip()[:2000]
        if text:
            self.past.append(self.tell({"kind": "say", "who": name, "text": text}))

    def tell(self, event):
        event = {**event, "at": int(self.clock()), "here": sorted(self.people)}
        for name, box in list(self.people.items()):
            try:
                box.put_nowait(event)
            except asyncio.QueueFull:
                del self.people[name]
                while not box.empty():
                    box.get_nowait()
                box.put_nowait(None)                                 # tells the sender task to stop
        return event


class Chat:
    def __init__(self, room=None, idle=30):
        self.room, self.idle = room or Room(), idle

    async def visitor(self, reader, writer):
        try:
            async with asyncio.timeout(10):
                head = (await reader.readuntil(b"\r\n\r\n")).decode("latin-1")
            first, *lines = head.split("\r\n")
            method, path, _ = first.split(" ", 2)
            headers = {k.lower(): v.strip() for k, _, v in (line.partition(":") for line in lines if line)}
            if headers.get("upgrade", "").lower() == "websocket" and path == "/chat":
                await self.talk(reader, writer, headers)
            else:
                pages = {"/": ("chat.html", "text/html"), "/chat.js": ("chat.js", "text/javascript")}
                name, kind = pages.get(path, (None, "text/plain"))
                body = (HERE / name).read_bytes() if name and method == "GET" else b"not here\n"
                writer.write(f"HTTP/1.1 {'200 OK' if name else '404 Not Found'}\r\nContent-Type: {kind}; charset=utf-8\r\nContent-Length: {len(body)}\r\nConnection: close\r\n\r\n".encode() + body)
                await writer.drain()
        except (TimeoutError, asyncio.IncompleteReadError, asyncio.LimitOverrunError, ConnectionError, ValueError):
            pass
        finally:
            writer.close()

    async def talk(self, reader, writer, headers):
        host, origin = headers.get("host", ""), headers.get("origin", "")
        key = headers.get("sec-websocket-key", "")
        if not key or headers.get("sec-websocket-version") != "13" or (origin and origin.split("://")[-1] != host):
            writer.write(b"HTTP/1.1 403 Forbidden\r\nContent-Length: 0\r\n\r\n")       # a foreign page must not join in the name of its visitor
            return
        writer.write(f"HTTP/1.1 101 Switching Protocols\r\nUpgrade: websocket\r\nConnection: Upgrade\r\nSec-WebSocket-Accept: {accept_key(key)}\r\n\r\n".encode())
        frames, name, tasks, heard, code = Frames(reader), None, [], [time.monotonic()], 1000
        tasks.append(asyncio.create_task(self.pulse(writer, heard)))
        try:
            while True:
                kind, data = await frames.message()
                heard[0] = time.monotonic()
                if kind == CLOSE:
                    return
                if kind == PING:
                    writer.write(frame(PONG, data))
                elif kind == TEXT:
                    message = json.loads(data.decode())
                    if name is None:                                 # the first message introduces the person, all others speak
                        name, box = self.room.join(str(message["name"]))
                        writer.write(frame(TEXT, json.dumps({"kind": "you", "who": name}).encode()))
                        tasks.append(asyncio.create_task(self.send(box, writer)))
                    else:
                        self.room.say(name, str(message["say"]))
                elif kind != PONG:
                    raise Broken(1003, "only text, please")
        except Broken as reason:
            code = reason.code
        except UnicodeDecodeError:
            code = 1007
        except (ValueError, KeyError, TypeError):
            code = 1008
        finally:
            for task in tasks:
                task.cancel()
            if name:
                self.room.leave(name)
            if not writer.is_closing():
                writer.write(frame(CLOSE, struct.pack(">H", code)))

    async def send(self, box, writer):
        """Carries events from the mailbox to the wire. If the network of this person is slow, only this task waits."""
        while (event := await box.get()) is not None:
            writer.write(frame(TEXT, json.dumps(event, ensure_ascii=False).encode()))
            await writer.drain()
        writer.close()

    async def pulse(self, writer, heard):
        """A cable that was pulled out does not say goodbye. So ask from time to time, and give up after two silences."""
        while time.monotonic() - heard[0] < self.idle * 2.5:
            await asyncio.sleep(self.idle)
            writer.write(frame(PING))
        writer.close()


async def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--listen", default="127.0.0.1")
    p.add_argument("--port", type=int, default=8060)
    a = p.parse_args()
    async with await asyncio.start_server(Chat().visitor, a.listen, a.port):
        print(f"chat on http://{a.listen}:{a.port}/", flush=True)
        await asyncio.Event().wait()


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        pass
