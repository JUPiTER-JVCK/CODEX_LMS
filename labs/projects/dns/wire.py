"""Just enough of the DNS message format (RFC 1035) to read a question, and to answer it or pass it on."""
import struct

TYPES = {1: "A", 2: "NS", 5: "CNAME", 6: "SOA", 12: "PTR", 15: "MX", 16: "TXT", 28: "AAAA", 33: "SRV", 65: "HTTPS"}


def read_name(data, at):
    """Returns the name that starts at this place, and the place after it. A length above 191 is a pointer to an earlier name."""
    labels, after, jumps = [], None, 0
    while True:
        length = data[at]
        if length >= 0xC0:
            after = at + 2 if after is None else after
            at = (length & 0x3F) << 8 | data[at + 1]
            jumps += 1
            if jumps > 20:
                raise ValueError("a name that points at itself")
        elif length > 63:
            raise ValueError("a label that is too long")
        elif length == 0:
            return ".".join(labels).lower(), at + 1 if after is None else after
        else:
            labels.append(data[at + 1:at + 1 + length].decode("latin-1"))
            at += 1 + length


def read_question(data):
    """The name, the type and the place after the only question of a message."""
    if len(data) < 17 or data[2] & 0x80 or struct.unpack(">H", data[4:6])[0] != 1:
        raise ValueError("not a question")
    name, at = read_name(data, 12)
    kind, _ = struct.unpack(">HH", data[at:at + 4])
    return name, kind, at + 4


def records(data):
    """Every record after the question: the place of its TTL, its type, its TTL."""
    counts = struct.unpack(">4H", data[4:12])
    at = 12
    for _ in range(counts[0]):
        at = read_name(data, at)[1] + 4
    for _ in range(sum(counts[1:])):
        at = read_name(data, at)[1]
        kind, _, ttl, size = struct.unpack(">HHIH", data[at:at + 10])
        yield at + 4, kind, ttl
        at += 10 + size


def shortest_ttl(answer, default=60):
    """How long may this answer be kept? Type 41 is not a real record, and its TTL field means something else."""
    return min((ttl for _, kind, ttl in records(answer) if kind != 41), default=default)


def aged(answer, query, seconds):
    """A stored answer for a new question: its number, and every TTL less by the time that has passed."""
    out = bytearray(answer)
    out[:2] = query[:2]
    for at, kind, ttl in records(answer):
        if kind != 41:
            out[at:at + 4] = struct.pack(">I", max(0, ttl - int(seconds)))
    return bytes(out)


def reply(query, address=None, ttl=60, code=0):
    """An answer of our own: one address, or nothing at all."""
    name, kind, end = read_question(query)
    body = b""
    if address:
        packed = bytes(int(p) for p in address.split(".")) if kind == 1 else bytes(16)
        body = b"\xc0\x0c" + struct.pack(">HHIH", kind, 1, ttl, len(packed)) + packed       # c00c: the name from the question
    flags = 0x8080 | (query[2] & 0x01) << 8 | code
    return query[:2] + struct.pack(">5H", flags, 1, 1 if body else 0, 0, 0) + query[12:end] + body


def shortened(answer, query):
    """Too long for UDP: only the question, with the mark that says "ask again over TCP"."""
    end = read_question(query)[2]
    return query[:2] + bytes([answer[2] | 0x02, answer[3]]) + b"\0\1\0\0\0\0\0\0" + query[12:end]
