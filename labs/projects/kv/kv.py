"""kv.py: a small key-value store that loses nothing it has confirmed, even if the power fails in the middle of a word.

    store = Store("folder")
    store.put("name", b"value")            when this returns, the value is on the disk
    store.get("name"), store.delete("name"), list(store.scan("a", "b"))

Every change goes to the end of a log first. In memory the newest values wait in a dictionary. When there are many,
they are written out, sorted, into a table that never changes again. From time to time tables are merged.
"""
import bisect
import fcntl
import hashlib
import heapq
import json
import os
import struct
import zlib

HEAD = struct.Struct("<III")                                         # check sum, length of the key, length of the value
GONE = 0xFFFFFFFF                                                    # instead of a length: this key was deleted


def pack(key, value):
    k = key.encode()
    body = struct.pack("<II", len(k), GONE if value is None else len(value)) + k + (value or b"")
    return struct.pack("<I", zlib.crc32(body)) + body


def unpack(data, at=0):
    """Read records one after the other. Stops at the first one that is incomplete or damaged."""
    while at + HEAD.size <= len(data):
        check, klen, vlen = HEAD.unpack_from(data, at)
        end = at + HEAD.size + klen + (0 if vlen == GONE else vlen)
        if end > len(data) or zlib.crc32(data[at + 4:end]) != check:
            return
        middle = at + HEAD.size + klen
        yield data[at + HEAD.size:middle].decode(), None if vlen == GONE else data[middle:end], end
        at = end


def sync(file):
    """Wait until the disk has it. On a Mac, fsync only hands the data to the disk, which may still be holding them in its own memory."""
    file.flush()
    if hasattr(fcntl, "F_FULLFSYNC"):
        fcntl.fcntl(file.fileno(), fcntl.F_FULLFSYNC)
    else:
        os.fsync(file.fileno())


def sync_folder(path):
    """A new file is only safe when its name is on the disk too, and the name belongs to the folder."""
    fd = os.open(path, os.O_RDONLY)
    os.fsync(fd)
    os.close(fd)


class Bloom:
    """Answers "certainly not" or "perhaps", with ten bits per key. Wrong in about one case in a hundred, and only towards "perhaps"."""
    def __init__(self, bits):
        self.bits = bits

    @classmethod
    def of(cls, keys):
        bloom = cls(bytearray(max(8, len(keys) * 10 // 8 + 1)))
        for key in keys:
            for p in bloom.places(key):
                bloom.bits[p >> 3] |= 1 << (p & 7)
        return bloom

    def places(self, key):
        a, b = struct.unpack("<QQ", hashlib.blake2b(key.encode(), digest_size=16).digest())
        return [(a + i * b) % (len(self.bits) * 8) for i in range(7)]

    def __contains__(self, key):
        return all(self.bits[p >> 3] >> (p & 7) & 1 for p in self.places(key))


class Table:
    """A sorted file that never changes: records, then a register of every 16th key, then the filter, then where the register starts."""
    EVERY = 16

    def __init__(self, path):
        self.path = path
        with open(path, "rb") as f:
            f.seek(-8, os.SEEK_END)
            self.end = struct.unpack("<Q", f.read(8))[0]
            f.seek(self.end)
            foot = json.loads(f.read()[:-8])
        self.keys, self.places, self.count = foot["keys"], foot["places"], foot["count"]
        self.bloom = Bloom(bytes.fromhex(foot["bloom"]))
        self.file = open(path, "rb")

    @classmethod
    def write(cls, path, records):
        keys, places, names, at = [], [], [], 0
        with open(path + ".new", "wb") as f:
            for key, value in records:
                if len(names) % cls.EVERY == 0:
                    keys.append(key)
                    places.append(at)
                names.append(key)
                at += f.write(pack(key, value))
            f.write(json.dumps({"keys": keys, "places": places, "count": len(names), "bloom": Bloom.of(names).bits.hex()}).encode())
            f.write(struct.pack("<Q", at))
            sync(f)
        os.replace(path + ".new", path)                              # all or nothing
        sync_folder(os.path.dirname(path))
        return cls(path)

    def block(self, i):
        self.file.seek(self.places[i])
        return self.file.read((self.places[i + 1] if i + 1 < len(self.places) else self.end) - self.places[i])

    def get(self, key):
        """(found?, value). A deleted key is found, with None as its value."""
        i = bisect.bisect_right(self.keys, key) - 1
        if i >= 0 and key in self.bloom:
            for k, v, _ in unpack(self.block(i)):
                if k == key:
                    return True, v
        return False, None

    def scan(self, start=""):
        for i in range(max(0, bisect.bisect_right(self.keys, start) - 1), len(self.keys)):
            for k, v, _ in unpack(self.block(i)):
                if k >= start:
                    yield k, v


class Store:
    def __init__(self, folder, limit=1000, merge_at=4, careful=True):
        os.makedirs(folder, exist_ok=True)
        self.folder, self.limit, self.merge_at, self.careful = folder, limit, merge_at, careful
        self.memory = {}
        numbers = sorted(int(n[:-6]) for n in os.listdir(folder) if n.endswith(".table"))
        self.tables = [Table(self.path(n)) for n in numbers]         # oldest first
        self.next = numbers[-1] + 1 if numbers else 1
        self.logpath = os.path.join(folder, "log")
        good = 0
        if os.path.exists(self.logpath):
            with open(self.logpath, "rb") as f:
                for key, value, good in unpack(f.read()):            # what is in the log may not be in any table yet
                    self.memory[key] = value
        self.log = open(self.logpath, "ab")
        self.log.truncate(good)                                      # a half-written record at the end is thrown away
        sync_folder(folder)

    def path(self, number):
        return os.path.join(self.folder, f"{number:06}.table")

    def put(self, key, value):
        self.log.write(pack(key, value))
        if self.careful:
            sync(self.log)                                           # only now is it safe, and only then do we say so
        self.memory[key] = value
        if len(self.memory) >= self.limit:
            self.flush()

    def delete(self, key):
        self.put(key, None)

    def get(self, key, default=None):
        if key in self.memory:
            value = self.memory[key]
            return default if value is None else value
        for table in reversed(self.tables):                          # newest first: the first answer is the right one
            found, value = table.get(key)
            if found:
                return default if value is None else value
        return default

    def scan(self, start="", stop=None):
        """All keys from start up to but not including stop, in order. Merges the sorted sources like a zip."""
        def aged(records, age):
            for k, v in records:
                yield k, age, v

        newest_first = [((k, self.memory[k]) for k in sorted(self.memory) if k >= start), *(t.scan(start) for t in reversed(self.tables))]
        sources = [aged(records, age) for age, records in enumerate(newest_first)]
        last = None
        for key, _, value in heapq.merge(*sources, key=lambda r: r[:2]):
            if stop is not None and key >= stop:
                return
            if key != last:                                          # the newest version comes first, older ones are skipped
                last = key
                if value is not None:
                    yield key, value

    def flush(self):
        """Write the memory into a table, then empty the log. If the power fails in between, both contain the same, and that does no harm."""
        if self.memory:
            self.tables.append(Table.write(self.path(self.next), sorted(self.memory.items())))
            self.next += 1
            self.memory = {}
            self.log.truncate(0)
            sync(self.log)
        if len(self.tables) >= self.merge_at:
            self.merge()

    def merge(self):
        """All tables into one. Deleted keys can go for good, because there is nothing older that they would have to hide."""
        old, self.memory, waiting = self.tables, {}, self.memory
        new = Table.write(self.path(self.next), self.scan())
        self.memory, self.tables = waiting, [new]
        self.next += 1
        for table in old:                                            # the oldest first: a mark "deleted" must never vanish
            table.file.close()                                       # before the value it hides
            os.remove(table.path)
            sync_folder(self.folder)

    def close(self):
        self.log.close()
        for table in self.tables:
            table.file.close()
