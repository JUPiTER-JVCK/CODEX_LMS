"""make_day.py: writes day.pcap, eight hours in a small office. Three machines in it do something they should not.

    python3 -m pip install scapy
    python3 make_day.py               always writes the same bytes; the solution is in truth.json
"""
import json
import random

from scapy.all import DNS, DNSQR, DNSRR, IP, TCP, UDP, Ether, Raw, wrpcap

START = 1797843600                                                   # 2026-12-21, 09:00 UTC
HOURS = 8
rng = random.Random(21)
packets = []
SERVER, MONITOR, RESOLVER, PRINTER = "10.0.0.5", "10.0.0.9", "10.0.0.1", "10.0.0.8"
PEOPLE = ["10.0.0.21", "10.0.0.22", "10.0.0.23", "10.0.0.31", "10.0.0.42"]
SITES = {"www.news.example": "192.0.2.10", "mail.office.example": "192.0.2.20", "shop.example": "192.0.2.30", "maps.example": "192.0.2.40",
         "video.example": "192.0.2.50", "wiki.example": "192.0.2.60", "docs.office.example": "192.0.2.21"}


def mac(ip):
    last = int(ip.rsplit(".", 1)[1])
    return "02:00:00:00:00:%02x" % (last if ip.startswith("10.") else 1)


def put(t, layer):
    p = Ether(src=mac(layer.src), dst=mac(layer.dst)) / layer
    p.time = START + t
    packets.append(p)


def port():
    return rng.randint(49152, 65535)


def lookup(t, who, name, kind="A", answer=None):
    ident, sport = rng.randrange(65536), port()
    put(t, IP(src=who, dst=RESOLVER) / UDP(sport=sport, dport=53) / DNS(id=ident, rd=1, qd=DNSQR(qname=name, qtype=kind)))
    an = DNSRR(rrname=name, type=kind, ttl=300, rdata=answer) if answer else None
    put(t + 0.012 + rng.random() * 0.02, IP(src=RESOLVER, dst=who) / UDP(sport=53, dport=sport) / DNS(id=ident, qr=1, rd=1, ra=1, rcode=0 if answer else 3, qd=DNSQR(qname=name, qtype=kind), an=an))


def talk(t, a, b, dport, out, back, rtt=0.02, first=b""):
    """A complete TCP conversation: handshake, `out` bytes one way, `back` bytes the other, goodbye. The content is zeros."""
    sport, s, r = port(), rng.randrange(2 ** 31), rng.randrange(2 ** 31)
    go = lambda dt, flags, seq, ack, data=b"": put(t + dt, IP(src=a, dst=b) / TCP(sport=sport, dport=dport, flags=flags, seq=seq, ack=ack) / Raw(data) if data else IP(src=a, dst=b) / TCP(sport=sport, dport=dport, flags=flags, seq=seq, ack=ack))
    come = lambda dt, flags, seq, ack, data=b"": put(t + dt, IP(src=b, dst=a) / TCP(sport=dport, dport=sport, flags=flags, seq=seq, ack=ack) / Raw(data) if data else IP(src=b, dst=a) / TCP(sport=dport, dport=sport, flags=flags, seq=seq, ack=ack))
    go(0, "S", s, 0)
    come(rtt, "SA", r, s + 1)
    go(rtt * 1.05, "A", s + 1, r + 1)
    now, s, r = rtt * 1.1, s + 1, r + 1
    data = first + bytes(max(0, out - len(first)))
    for i in range(0, len(data), 1400):
        go(now, "PA", s, r, data[i:i + 1400])
        s += len(data[i:i + 1400])
        now += 0.002
    now += rtt
    for i in range(0, back, 1400):
        come(now, "PA", r, s, bytes(min(1400, back - i)))
        r += min(1400, back - i)
        now += 0.002
    go(now + 0.01, "FA", s, r)
    come(now + 0.01 + rtt, "FA", r, s + 1)
    go(now + 0.02 + rtt, "A", s + 1, r + 1)


def refused(t, a, b, dport):
    sport, s = port(), rng.randrange(2 ** 31)
    put(t, IP(src=a, dst=b) / TCP(sport=sport, dport=dport, flags="S", seq=s))
    put(t + 0.0004, IP(src=b, dst=a) / TCP(sport=dport, dport=sport, flags="RA", seq=0, ack=s + 1))


day = HOURS * 3600
for who in PEOPLE:                                                   # ordinary people: pages in bursts, a break at noon
    t = rng.uniform(0, 900)
    while t < day:
        if not 3 * 3600 < t < 3.8 * 3600 or rng.random() < 0.1:
            name = rng.choice(list(SITES))
            lookup(t, who, name, "A", SITES[name])
            for _ in range(rng.randint(1, 3)):
                talk(t + 0.05 + rng.random(), who, SITES[name], 443, rng.randint(400, 2500), min(9000, int(rng.lognormvariate(8, 0.8))))
        t += rng.expovariate(1 / 1000)
for who in PEOPLE + [SERVER]:                                        # clocks: regular, small and harmless
    for i in range(day // 1024):
        t, sport = i * 1024 + rng.uniform(0, 3) + int(who[-2:].strip(".")), port()
        for a, b, x, y in ((who, "192.0.2.123", sport, 123), ("192.0.2.123", who, 123, sport)):
            put(t + (0.03 if x == 123 else 0), IP(src=a, dst=b) / UDP(sport=x, dport=y) / Raw((b"\x24" if x == 123 else b"\x23") + bytes(47)))
for i in range(HOURS * 4):                                           # the monitoring looks at eight ports of the server every quarter of an hour
    for n, p in enumerate((22, 80, 443, 445, 5432)):
        talk(i * 900 + n * 0.2, MONITOR, SERVER, p, 60, 120, 0.0005)
    for n, p in enumerate((3306, 8080, 9100)):
        refused(i * 900 + 2 + n * 0.2, MONITOR, SERVER, p)
for i in range(14):                                                  # long names that are harmless: a delivery network with a number per picture
    t, who = rng.uniform(0, day), rng.choice(PEOPLE)
    for _ in range(4):
        lookup(t + rng.random(), who, f"{rng.getrandbits(64):016x}.img.cdn.example", "A", "192.0.2.70")
for i in range(9):
    talk(rng.uniform(0, day), rng.choice(PEOPLE), PRINTER, 631, 9000, 300, 0.001)

# 1. one machine looks round in the network
t = 5.2 * 3600
for host in ("10.0.0.5", "10.0.0.8"):
    for p in (21, 22, 23, 25, 53, 80, 110, 111, 135, 139, 143, 389, 443, 445, 548, 631, 993, 1433, 1521, 2049, 3306, 3389, 5432, 5900, 5985, 6379, 8000, 8080, 8443, 9100, 9200, 27017):
        t += rng.uniform(1.5, 6)                                     # slowly, so that nobody notices
        if (host, p) in (("10.0.0.5", 22), ("10.0.0.5", 80), ("10.0.0.5", 443), ("10.0.0.5", 445), ("10.0.0.5", 5432), ("10.0.0.8", 631)):
            talk(t, "10.0.0.22", host, p, 0, 0, 0.0005)
        else:
            refused(t, "10.0.0.22", host, p)
# 2. one machine calls home, about every five minutes, day in, day out
t = 700
while t < day:
    talk(t, "10.0.0.31", "198.51.100.77", 443, 312, 96, 0.045)
    t += 300 + rng.uniform(-12, 12)
# 3. one machine carries something away, in the names of DNS questions
t = 6.6 * 3600
for i in range(260):
    lookup(t, "10.0.0.42", f"{rng.getrandbits(240):060x}.{i:03x}.t.sync-cdn.example", "TXT", "ok")
    t += rng.uniform(0.6, 2.4)

packets.sort(key=lambda p: p.time)
wrpcap("day.pcap", packets)
json.dump({"scan": "10.0.0.22", "beacon": "10.0.0.31", "tunnel": "10.0.0.42"}, open("truth.json", "w"))
print(len(packets), "packets")
