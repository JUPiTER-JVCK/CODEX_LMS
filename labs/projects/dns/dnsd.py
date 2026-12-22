"""dnsd.py: a DNS server for your home that says no.

    python3 dnsd.py --block blocklist.txt --hosts hosts.txt --upstream https://cloudflare-dns.com/dns-query
    dig @127.0.0.1 -p 5300 example.com

It refuses names on the list, knows the names of your own devices, remembers answers, and asks an upstream server for the rest,
encrypted if its address starts with https://. A page with figures is on http://127.0.0.1:8053/.
"""
import argparse
import asyncio
import collections
import html
import socket
import time
import urllib.request

import wire


def read_list(path):
    """Names from a hosts file (0.0.0.0 name), an Adblock list (||name^) or a plain list."""
    names = set()
    with open(path, encoding="utf-8") as lines:
        for line in lines:
            word = line.split("#")[0].split("!")[0].split()
            if word:
                name = word[-1].removeprefix("||").removesuffix("^").lower().strip(".")
                if "." in name and "/" not in name and not name.replace(".", "").isdigit():
                    names.add(name)
    return names


def read_hosts(path):
    with open(path, encoding="utf-8") as lines:
        pairs = [line.split("#")[0].split() for line in lines]
    return {name.lower(): address for address, *names in filter(None, pairs) for name in names}


def is_blocked(name, blocked):
    """Is this name, or anything above it, on the list? ads.shop.example is blocked by shop.example, notshop.example is not."""
    parts = name.split(".")
    return any(".".join(parts[i:]) in blocked for i in range(len(parts) - 1))


class Server:
    def __init__(self, upstream, blocked=(), hosts=None, clock=time.monotonic):
        self.upstream, self.blocked, self.hosts, self.clock = upstream, set(blocked), hosts or {}, clock
        self.cache, self.running = collections.OrderedDict(), {}
        self.counts, self.refused = collections.Counter(), collections.Counter()

    async def answer(self, query):
        try:
            name, kind, _ = wire.read_question(query)
        except (ValueError, IndexError):
            self.counts["broken"] += 1
            return None                                             # not even a question: no answer
        if name in self.hosts:
            self.counts["own"] += 1
            return wire.reply(query, self.hosts[name] if kind == 1 else None)
        if is_blocked(name, self.blocked):
            self.counts["blocked"] += 1
            self.refused[name] += 1
            return wire.reply(query, "0.0.0.0" if kind in (1, 28) else None, ttl=300)
        key = query[2:]                                             # everything except the number of the question
        if key in self.cache:
            stored, since, ttl = self.cache[key]
            if self.clock() - since < ttl:
                self.counts["remembered"] += 1
                self.cache.move_to_end(key)
                return wire.aged(stored, query, self.clock() - since)
        if key not in self.running:                                 # if ten devices ask at once, ask upstream once
            self.running[key] = asyncio.ensure_future(self.ask(query))
            self.running[key].add_done_callback(lambda _: self.running.pop(key, None))
        try:
            fresh = await asyncio.shield(self.running[key])
        except OSError:
            self.counts["failed"] += 1
            return wire.reply(query, code=2)                        # SERVFAIL: "I could not find out"
        self.counts["asked"] += 1
        self.cache[key] = fresh, self.clock(), min(wire.shortest_ttl(fresh), 3600)
        if len(self.cache) > 5000:
            self.cache.popitem(last=False)
        return query[:2] + fresh[2:]

    async def ask(self, query):
        if self.upstream.startswith("https://"):
            return await asyncio.to_thread(self.ask_https, query)
        return await asyncio.to_thread(self.ask_udp, query)

    def ask_https(self, query):
        """DNS over HTTPS (RFC 8484): the same bytes as body of a POST. The number is 0 so that it gives nothing away."""
        request = urllib.request.Request(self.upstream, b"\0\0" + query[2:], {"Content-Type": "application/dns-message", "User-Agent": "dnsd"})
        with urllib.request.urlopen(request, timeout=4) as response:
            return response.read(65535)

    def ask_udp(self, query):
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
            s.settimeout(3)
            s.connect((self.upstream, 53))                          # accept answers only from there
            s.send(query)
            while True:
                data = s.recv(65535)
                if data[:2] == query[:2]:                           # and only to this question
                    return data

    def page(self):
        total = sum(self.counts.values()) or 1
        rows = "".join(f"<tr><td>{k}<td>{n}<td>{n / total:.0%}" for k, n in self.counts.most_common())
        names = "".join(f"<li>{html.escape(n)} <b>{c}</b>" for n, c in self.refused.most_common(15))
        return (f"<!doctype html><meta charset=utf-8><meta http-equiv=refresh content=5><title>dnsd</title>"
                f"<style>body{{font:16px system-ui;margin:2rem}}td{{padding:.2rem 1rem .2rem 0}}</style>"
                f"<h1>{sum(self.counts.values())} questions</h1><table>{rows}</table><h2>Refused most often</h2><ol>{names}</ol>")


class Udp(asyncio.DatagramProtocol):
    def __init__(self, server):
        self.server, self.tasks = server, set()

    def connection_made(self, transport):
        self.transport = transport

    def datagram_received(self, query, sender):
        task = asyncio.ensure_future(self.respond(query, sender))
        self.tasks.add(task)                                        # asyncio forgets tasks that nobody holds on to
        task.add_done_callback(self.tasks.discard)

    async def respond(self, query, sender):
        answer = await self.server.answer(query)
        if answer:
            room = 1232 if query[11] else 512                       # with EDNS the sender can take more than 512 bytes
            self.transport.sendto(answer if len(answer) <= room else wire.shortened(answer, query), sender)


async def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--listen", default="127.0.0.1", help="0.0.0.0 to serve the whole home network")
    p.add_argument("--port", type=int, default=5300, help="53 is the real one")
    p.add_argument("--block")
    p.add_argument("--hosts")
    p.add_argument("--upstream", default="https://cloudflare-dns.com/dns-query", help="an https address, or the IP address of a DNS server")
    p.add_argument("--stats", type=int, default=8053)
    a = p.parse_args()
    server = Server(a.upstream, read_list(a.block) if a.block else (), read_hosts(a.hosts) if a.hosts else {})

    async def tcp(reader, writer):                                  # the same over TCP, with the length in front
        try:
            async with asyncio.timeout(10):
                size = int.from_bytes(await reader.readexactly(2), "big")
                answer = await server.answer(await reader.readexactly(size))
                if answer:
                    writer.write(len(answer).to_bytes(2, "big") + answer)
                    await writer.drain()
        except (TimeoutError, asyncio.IncompleteReadError, ConnectionError):
            pass
        finally:
            writer.close()

    async def figures(reader, writer):
        await reader.readline()
        body = server.page().encode()
        writer.write(b"HTTP/1.0 200 OK\r\nContent-Type: text/html\r\nContent-Length: %d\r\n\r\n" % len(body) + body)
        await writer.drain()
        writer.close()

    loop = asyncio.get_running_loop()
    await loop.create_datagram_endpoint(lambda: Udp(server), (a.listen, a.port))
    await asyncio.start_server(tcp, a.listen, a.port)
    await asyncio.start_server(figures, "127.0.0.1", a.stats)
    print(f"answering on {a.listen}:{a.port}, {len(server.blocked):,} names blocked, figures on http://127.0.0.1:{a.stats}/", flush=True)
    await asyncio.Event().wait()


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        pass
