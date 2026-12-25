from buildkit import *

blocks = [
    P('Write a value into a file and pull the plug. Is it there afterwards? The honest answer is “perhaps”, “half of it”, or “the old one is gone too”. Databases promise something else: **whatever I have confirmed, stays**. In this project you build one that keeps this promise, in two hundred and fifty lines. Then you do what hardly anybody does. You let the power fail at every single place where it can fail, and check.'),
    TERM('''
    $ python3 crash.py 5
    round 1: killed after  4076 writes,   4076 confirmed in all, missing: 0, written but not yet confirmed: 1
    round 2: killed after  1160 writes,   5237 confirmed in all, missing: 0, written but not yet confirmed: 1
    round 3: killed after  4661 writes,   9899 confirmed in all, missing: 0, written but not yet confirmed: 1
    round 4: killed after  1346 writes,  11246 confirmed in all, missing: 0, written but not yet confirmed: 1
    round 5: killed after  4952 writes,  16199 confirmed in all, missing: 0, written but not yet confirmed: 1
    '''),
    TABLE(['You need', 'Details'], [
        ['Time', 'three evenings'],
        ['Chapters', '[Files](#py-files), [Inside a Database](#db-engine), [Transactions, Locks and Recovery](#db-tx); helpful: [Streams and Sketches](#data-stream/membership)'],
        ['Tools', 'Python; nothing to install'],
        ['You practise', 'binary formats, promises to the disk, merging, tests that look for the worst case'],
    ]),
    KIT('kv', 'The store and its two tests. LevelDB, RocksDB and Cassandra are built on the same plan.', 'Key–value store'),
    H2('The plan', 'plan'),
    P('Changing a value in the middle of a file is dangerous, because for a moment the old one is gone and the new one is not there yet. So we never change anything. We only append.'),
    ASCII('''
      put("a", 1) ──▶  1. to the end of the LOG, and wait for the disk
                       2. into MEMORY (a dictionary)
                                 │ when there are a thousand entries
                                 ▼
                       3. sorted into a new TABLE, which never changes again     000007.table  ◀─ newest
                                 │ when there are four tables                    000006.table
                                 ▼                                               000005.table
                       4. all of them merged into one                            000004.table  ◀─ oldest

      get("a")   ──▶  memory? then the newest table? the next one? …  the first answer counts
    '''),
    P('This arrangement is called a **log-structured merge tree**. You can watch one at work in the lab in [Inside a Database](#db-engine). Writing is fast, because everything goes to the end. Reading has to look in several places, and most of the cleverness serves to avoid that.'),
    H2('A record that knows whether it is complete', 'record'),
    P('If the power fails in the middle of writing, half a record is at the end of the log. How do we recognise it? Each one begins with a checksum over everything that follows. If it does not match, the record does not exist.'),
    SRC('kv', 'kv.py', 'def pack', '        at = end'),
    EX('prkv-ex-recover', 'What survived?', 'py',
       'A log consists of lines `CHECKSUM KEY VALUE` followed by a line break, all in bytes. `CHECKSUM` is the CRC-32 of `KEY VALUE` as eight hexadecimal digits. The value `-` means deleted. Write `recover(log)`, which returns `(state, length)`: a dictionary after applying all intact records from the start, and how many bytes of the log are good. Stop at the first line that is incomplete or wrong.',
       '''
       import zlib

       def recover(log):
           state, good = {}, 0
           while (end := log.find(b"\\n", good)) >= 0:
               check, _, rest = log[good:end].partition(b" ")
               if check != b"%08x" % zlib.crc32(rest):
                   break
               key, _, value = rest.partition(b" ")
               if value == b"-":
                   state.pop(key.decode(), None)
               else:
                   state[key.decode()] = value.decode()
               good = end + 1
           return state, good
       ''',
       hints=['A line without a line break at the end is incomplete, whatever it contains.', '`log.find(b"\\n", good)` looks for the next end of line from there on.'],
       starter='def recover(log):\n    state = {}\n    for line in log.splitlines():\n        check, key, value = line.split(b" ", 2)\n        state[key.decode()] = value.decode()\n    return state, len(log)',
       check='''
       def line(k, v):
           rest = f"{k} {v}".encode()
           return b"%08x " % zlib.crc32(rest) + rest + b"\\n"
       log = line("a", "1") + line("b", "two words") + line("a", "3") + line("b", "-")
       assert recover(log) == ({"a": "3"}, len(log))
       steps = [{}, {"a": "1"}, {"a": "1", "b": "two words"}, {"a": "3", "b": "two words"}, {"a": "3"}]
       for n in range(len(log) + 1):
           state, good = recover(log[:n])
           assert state in steps and good <= n and recover(log[:good]) == (state, good), n
       assert recover(line("a", "1") + b"rubbish\\n" + line("a", "2")) == ({"a": "1"}, len(line("a", "1")))
       assert recover(b"") == ({}, 0)
       ''',
       why='Everything after the first bad line is thrown away, even if it looks good. If the power went during a write, nobody knows what stands behind it. The returned length is needed to cut the file there, so that the next entry does not follow the rubbish.'),
    H2('fsync: when is it really on the disk?', 'sync'),
    P('`write` returns, and the data are … somewhere. First in the memory of your program. After `flush` in that of the operating system. After `fsync` with the disk, which often has a memory of its own. Only at the end of this chain are they safe. [Transactions, Locks and Recovery](#db-tx/wal) is the home of the write-ahead log that this store is built on.'),
    SRC('kv', 'kv.py', 'def sync(file)', '    os.close(fd)'),
    CALLOUT('mac', 'On a Mac fsync is not enough', 'Apple says so openly in the manual page: `fsync` hands the data to the drive, and the drive may keep them for a while. If you want to be certain, you need the special call `F_FULLFSYNC`. SQLite has a setting for it (`PRAGMA fullfsync`), which is off by default.'),
    P('The price is high. On the machine on which this book is built the store manages 60,000 writes per second without waiting, and 4,300 with it. Every database has a switch for this. Now you know what it does, and what you give up if you turn it.'),
    H2('Tables that never change', 'tables'),
    P('When the memory is full, everything is written in sorted order into a new file. First under a provisional name. Only when it is complete and safely on the disk is it renamed. Renaming happens entirely or not at all, so there is never half a table.'),
    SRC('kv', 'kv.py', '        os.replace(path', '        return cls(path)', 'kv.py (part): all or nothing'),
    P('Because the table is sorted, a small register with every sixteenth key is enough. You search in the register and then read a single block. And before reading, one more question is asked: a **Bloom filter** of ten bits per key says “certainly not here” or “perhaps”. In ninety-nine of a hundred cases this saves going to the disk in vain. The principle is in [Streams and Sketches](#data-stream).'),
    H2('Tombstones: delete without deleting', 'delete'),
    P('If tables never change, how do you delete something? You write down that it is gone: a mark called a **tombstone**. When reading, it is found first and hides the older value in the tables below. Only when all tables are merged may value and mark disappear together.'),
    SRC('kv', 'kv.py', '    def merge(self)', '            sync_folder(self.folder)', 'kv.py (part): merging'),
    P('Look at the comment at the end: *the oldest first*. Suppose the mark is in table 6 and the old value in table 4. If the power failed after table 6 had been removed but not yet table 4, the deleted value would be back from the dead. This is no invention for teaching purposes. Mistakes of exactly this kind have been found in well-known databases.'),
    H2('Pull the plug, everywhere', 'crash'),
    P('How do you test such a thing? Killing the program at random moments is a start, and `crash.py` does it. But the interesting moments last microseconds. You would have to wait for years. So we do not wait. We replace the three functions through which the store touches the disk by our own. They count, and at the n-th contact the power “fails”. Everything that had not been synchronised by then is cut off at a random place.'),
    SRC('kv', 'test_kv.py', '            def contact(real', 'safe.update', 'test_kv.py (part): a power cut on order'),
    P('Then the store is opened again and must contain exactly what was confirmed, with or without the one change that was under way. And this for the first contact, the second, the third, until the program runs through to the end.'),
    TERM('''
    $ python3 -m unittest
    121 power cuts survived ...
    Ran 4 tests in 2.6s
    OK
    '''),
    P('Is the test any good, though? Ask it. Turn the order in `merge` round, and it fails. Leave out `sync`, and it fails at the first cut. A test that has never failed has not yet proved anything.'),
    CALLOUT('note', 'A mistake that the tests found', 'In the first version, `scan` returned old values. The cause was a line that looked harmless: `((k, age, v) for k, v in t.scan(start)) for age, t in …`. Python looks up `age` only when the inner generator runs, and by then the outer loop has long finished. So all sources had the same age. The comparison with an ordinary dictionary in random steps noticed it in the first second. By reading alone, nobody would have.'),
    H2('Build it', 'build'),
    PROJECT('prkv-project', 'A store that keeps its word', 'advanced', 240, ['binary formats', 'durability', 'testing', 'algorithms'],
            H3('Only a log'), P('Write `pack` and `unpack`. Let `put` append and synchronise, and on opening read the log into a dictionary. This is already a complete database, as long as everything fits into memory. Test it with a log that is cut off at every byte.'),
            H3('A sorted table'), P('Write `Table.write` and `Table.get` without register and filter at first. Compare with a dictionary: a thousand random steps, twenty different seeds.'),
            H3('Several tables'), P('Now `get` through all of them, newest first, and `delete` with a mark.'),
            H3('Merging'), P('`heapq.merge` joins sorted sources. For equal keys the newest must come first.'),
            H3('Faster'), P('Add the register, then the filter. Measure after each step how many blocks are read per search.'),
            H3('Power cuts'), P('Build the test with the counted contacts. Expect to find something. If it finds nothing, sabotage your program until it does.')),
    H2('What it cannot do', 'limits'),
    UL('Only one program at a time may open it. A real database would lock the folder.',
       'If a bit falls over in the **middle** of the log, it discards everything after it. A better one would raise the alarm, because an incomplete record is normal only at the end.',
       'Merging stops everything else. RocksDB does it in the background, in levels.',
       'No transactions: two changes that belong together can be separated by a power cut.'),
    H2('Make it yours', 'yours'),
    UL('**Several changes at once**: a method `write([(key, value), …])` that puts all of them into one record. All or none.',
       '**Share the waiting**: if ten threads write at the same time, one `sync` is enough for all. How many writes per second does that give?',
       '**A door to the outside**: speak the simple protocol of Redis over TCP. Then `redis-cli` talks to your database.',
       '**Use it**: store the notes from [B04](#pr-search) or the blocked names from [B03](#pr-dns) in it.'),
    H2('Practice', 'practice'),
    CHECK('prkv-check', 'Check your understanding',
          Q('`put` has returned, then the power fails. What does the store promise?', [('The value is there', True), ('The value is there or not', False)], 'Before it returned, the disk had confirmed.'),
          Q('Why is the table written under a different name first?', [('So that a half-finished one is never taken for a finished one', True), ('Because the name is not known yet', False)], 'Renaming is all or nothing.'),
          Q('The filter says “perhaps”, and the key is not there. What does that cost?', [('One unnecessary read', True), ('A wrong answer', False)], 'It errs only in this direction.'),
          Q('When may a tombstone disappear?', [('When no older table can still contain the value', True), ('After one day', False)], 'Otherwise the deleted value returns.')),
    H2('Key terms and what comes next', 'glossary-and-next-steps'),
    P('The [description of LevelDB](https://github.com/google/leveldb/blob/main/doc/impl.md) fits on a few pages, and you will recognise everything. In the paper [All File Systems Are Not Created Equal](https://www.usenix.org/conference/osdi14/technical-sessions/presentation/pillai) researchers examined eleven well-known programs with the method of this project and found sixty weaknesses. Next project: [Teach a Page to Read Digits](#pr-digits).'),
]

CHAPTER = chapter('pr-kv', 'B06: A Database That Survives the Plug',
                  'Log, tables, tombstones and merging: a small store that is tested with 121 power cuts.', 'pr-climate', 240,
                  ['Say when data are really safe', 'Recover from a half-written file', 'Build a log-structured store with sorted tables', 'Test for power cuts at every step'],
                  blocks, [('durability', 'the promise that confirmed data survive a failure'),
                           ('fsync', 'the request to wait until data have really reached the disk'),
                           ('sorted table', 'a file with sorted entries that is never changed after it was written'),
                           ('tombstone', 'an entry that says that a key was deleted'),
                           ('compaction (storage)', 'merging several tables into one and dropping what is out of date')],
                  level='advanced', part='proj', file='43p-1-06-kv.gm', section=SECTION,
                  needs=['py-files', 'db-engine', 'db-tx'],
                  summary=[
                      'The store never changes a value in the middle of a file. It only appends. That arrangement is a log-structured merge tree.',
                      'Each record begins with a checksum. If the checksum does not match, the record does not exist, and everything after the first bad line is thrown away.',
                      'write returning is not enough. After fsync the data are with the disk, which often has a memory of its own. Only at the end of that chain are they safe, and on a Mac that may need F_FULLFSYNC.',
                      'A tombstone records that a key is gone. The mark may disappear only when no older table can still contain the value.',
                      'The test replaces the three functions that touch the disk and lets the power fail at every contact.',
                  ])
