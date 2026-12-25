from lib import *
from itp import *
import sqlite3

# Field Projects P12. Chapter file 43p-4-itp-12-phone.gm. Files: labs/itp/p12-phone. Labs: itpkit (a), itpdb, itpepoch (src/ws-9-itp-d.js).
# Facts: docs/itp-facts.md (#HEX panel); ByteTools/DataTools.swift (Timestamps: Unix, FILETIME, .NET, Apple absolute 2001, Excel).

PJ = 'p12-phone'
_db = sqlite3.connect('file:%s?immutable=1' % os.path.join(LABS, PJ, 'messages.db').replace('?', '%3f'), uri=True)
one = lambda q: _db.execute(q).fetchone()[0]
N, LAST = one('SELECT count(*) FROM message'), one('SELECT text FROM message ORDER BY id DESC LIMIT 1')
D1, S1, V1 = one('SELECT date FROM message WHERE id = 1'), one('SELECT start FROM call WHERE id = 1'), one('SELECT time FROM visit WHERE id = 1')
MISSING = one("SELECT group_concat(id) FROM (WITH RECURSIVE n(i) AS (SELECT 1 UNION ALL SELECT i + 1 FROM n WHERE i < (SELECT max(id) FROM message)) SELECT i AS id FROM n WHERE i NOT IN (SELECT id FROM message))").split(',')
MISSING = [int(x) for x in MISSING]
RUNS = [(a, b) for a, b in ((i, max(j for j in MISSING if all(k in MISSING for k in range(i, j + 1)))) for i in MISSING if i - 1 not in MISSING)]
SINGLE = RUNS[1][0]
NEAR = _db.execute("SELECT strftime('%d', date / 1000000000 + 978307200, 'unixepoch') FROM message WHERE id IN (?, ?) ORDER BY id", (SINGLE - 1, SINGLE + 1)).fetchall()
STORY_SQL = """SELECT * FROM (
      SELECT 'message' AS kind, datetime(date / 1000000000 + 978307200, 'unixepoch') AS utc, person FROM message
      UNION ALL SELECT 'call', datetime(start, 'unixepoch'), person FROM call
      UNION ALL SELECT 'page', datetime(time / 1000000 - 11644473600, 'unixepoch'), page FROM visit)
    WHERE utc BETWEEN '2026-02-05 23:00' AND '2026-02-06 19:00' ORDER BY utc"""
STORY = _db.execute(STORY_SQL).fetchall()
assert {k for k, _, _ in STORY} == {'message', 'call', 'page'}, STORY
_db.close()
_head = raw(PJ, 'messages.db')
FREE, PAGES, PSIZE = int.from_bytes(_head[36:40], 'big'), int.from_bytes(_head[28:32], 'big'), int.from_bytes(_head[16:18], 'big')
assert len(RUNS) == 2 and RUNS[1][0] == RUNS[1][1], RUNS

blocks = [
    P('''[P11](#itp-site) compared a website with its release. A phone is another store of records, and it forgets less than its owner thinks.
    Mrs Lund’s phone fell into the harbour. A friend was able to copy the database of her messaging app from it, and now it lies on your desk. She has two wishes. The last messages of that evening are missing when she opens the copy. And on the day before she deleted one by mistake, the one with the door code of the holiday house. She does not remember which message was next to it, but she would like to have it back.'''),
    P('''Half of all apps, on phones as on computers, keep their data in **SQLite**: messages, calls, browser history, photos, notes. Whoever can read this format can answer a surprising number of questions. In this project you learn its three secrets: a second file in which the newest things are, times that seem to come from other planets, and a very relaxed attitude to deleting.'''),
    about('#HEX (Hex, Strings, Find, Inspector)', '#HEX → Evidence…', 'Bytes → Timestamps'),
    danger('**These are somebody’s most private data.** Mrs Lund asked for it and was present, and `about.txt` says so. Without the owner’s consent, reading somebody’s messages is a crime in most countries, even within a family and even if you know the code of the phone. If somebody asks you to do it “just to be sure”, say no.',
           'Do only what you were asked to do. She wants one message and the last evening. The rest is none of your business.'),
    weak('This database was made with `secure_delete` switched off, so that deleted texts stay readable. That is SQLite’s own default, but several systems and apps switch it on. Then nothing is left, and that is good.',
         'Real protection: `PRAGMA secure_delete = ON`, encryption of the whole device, and a good passcode.'),

    kit(PJ, 'The copy from the phone: a database, its log, and a note saying whose it is.'),
    toolbox([
        ['Look at the beginning of the file', '#HEX: Hex with the Inspector (big-endian)', '`xxd -l 100 messages.db`'],
        ['Read without changing anything', '—', "`sqlite3 -readonly 'file:copy.db?immutable=1'`"],
        ['Find texts, deleted ones as well', '#HEX → Strings, #HEX → Find', '`strings -n 8 messages.db`'],
        ['Convert a time', 'Bytes → Timestamps: reads a Unix number or a date, and shows the same moment as FILETIME, .NET ticks, Apple time and Excel', '`date -u -r SECONDS`, or `datetime(x, \'unixepoch\')` in SQL'],
        ['Keep the original provably unchanged', '#HEX → Evidence… → Capture Original…', '`shasum -a 256`, `chmod 400`'],
    ]),

    H2('The write-ahead log: do not open it!', 'careful'),
    P('''The first impulse is `sqlite3 messages.db`. That would be a mistake that cannot be undone. Next to the database lies `messages.db-wal`. [Transactions, Locks and Recovery](#db-tx/wal) explains the write-ahead log. In it are the newest changes, which the app had not yet merged. SQLite merges them itself as soon as somebody opens the database. On this Mac, opening the copy with sqlite3 merged the log, and `messages.db-wal` was still there afterward. Try it with a copy of the copy:'''),
    TERM(f'''
    $ mkdir try && cp messages.db messages.db-wal try/
    $ ls try
    messages.db      messages.db-wal
    $ sqlite3 try/messages.db 'SELECT count(*) FROM message'
    {N + 4}
    $ ls try
    messages.db      messages.db-shm  messages.db-wal
    '''),
    P(f'''One harmless question, and the database has changed: the log was merged, and `messages.db-wal` was still there afterward. If you had done that with the original, nobody could ever check again what was in the database before and what came from the log.'''),
    P('''So: fingerprints, copies, and then read with two words that SQLite takes seriously. `-readonly` forbids changes. `immutable=1` says “pretend that nobody will ever change this file”, and then the log is not touched, but **not read** either.'''),
    TERM(f'''
    $ shasum -a 256 messages.db*
    $ sqlite3 -readonly 'file:messages.db?immutable=1' 'SELECT count(*) FROM message; SELECT text FROM message ORDER BY id DESC LIMIT 1'
    {N}
    {LAST}
    '''),
    P(f'''{N} messages without the log, {N + 4} with it. This is the first of Mrs Lund’s wishes. The four messages of the last evening were never lost. Whoever copies only the file ending in `.db` from a phone loses the most recent part every time.'''),

    H2('Time formats: times from other planets', 'epoch'),
    P(f'''The database has three tables. Messages, calls and visited pages each have a time, and each is different: `{D1}`, `{S1}` and `{V1}`. Three teams of programmers, three calendars. Unix time, seconds from 1970, is the one [Shell Scripting in zsh](#scripting) already used.'''),
    WIDGET('itpepoch', samples=[[str(D1), 'message.date'], [str(S1), 'call.start'], [str(V1), 'visit.time']]),
    P('''Unix counts seconds from 1970. Apple counts from the first of January 2001, and in newer databases not seconds but billionths of seconds. Chrome counts millionths from the year 1601, because the calendar in Windows begins there. With a wrong guess you land in the year 1995 or 2057. The art is to recognise the size of the number at a glance: ten digits, thirteen, seventeen, eighteen.'''),
    TERM("$ sqlite3 -readonly 'file:messages.db?immutable=1' \"\n    " + STORY_SQL + '"\n' + ''.join('%s\n' % '|'.join(row) for row in STORY)),
    P('''Now everything is in one order, and the story of an evening becomes visible: which message, which call, which page looked up afterwards. Note what `datetime` returns: UTC. For the family’s memory (“it was after dinner”) you have to convert to local time, and write that down.'''),

    H2('Deleted records: deleted is not gone', 'deleted'),
    P(f'''Now the door code. Look at the numbers of the messages. They are handed out in order, and two stretches are missing: {RUNS[0][0]} to {RUNS[0][1]}, and a single one, number {SINGLE}. The long stretch is advertising that she cleaned up in one go. The single one is what we are looking for.'''),
    SH('''
    sqlite3 -readonly 'file:messages.db?immutable=1' "SELECT id - 1 AS missing_before, person, text FROM message m
      WHERE NOT EXISTS (SELECT 1 FROM message WHERE id = m.id - 1) AND id > 1"
    '''),
    P(f'''A SQLite file consists of **pages**, here {PAGES} of {PSIZE:,} bytes. On each page the records stand from the back to the front, and at the beginning there is a list of where each one starts. If you delete a record, its entry disappears from the list, and its place is marked as free. The text itself is not touched, until something new needs the space. Whole pages that have become empty go on a list of free pages, here {FREE}.'''),
    WIDGET('itpdb', project=PJ),
    TABLE(['Try', 'What you see'], [
        ['Search for `code`', 'The message is there, twice even: when the page became full, SQLite moved half of it to a new one and left the old copy behind.'],
        ['The dashed page', 'It belongs to nobody. All of it is old advertising.'],
        ['Page 1', 'The register of the tables. The commands that created them are stored as text.'],
        ['Compare “records” and “texts in free space” of one page', 'The free space shows what was there before, sometimes only half of it, where something new has been written over it.'],
    ]),
    P('''In the terminal `strings messages.db | grep -i code` is enough for this find. But the lab shows more: **where** it stands. That is the difference between “somewhere in the file” and “in the free space of the page that belongs to the table `message`, between the messages of ''' + (f'{int(NEAR[0][0])} January' if NEAR[0] == NEAR[1] else f'{int(NEAR[0][0])} and {int(NEAR[1][0])} January') + '''”. The second one you can defend.'''),
    CALLOUT('warn', 'What you may conclude and what not',
            'You found a text. That it was a message, from Birgit and from that week, follows from its surroundings: the name stands directly in front of it, and the number is missing in the list. Say it like that. Fragments can also come from drafts, from another app that shares the file, or from an old copy. “In the free space there is …” is a finding. “She was told …” is a conclusion, and it needs its reasons.'),
    P('''And the other way round, for yourself: if **you** delete something, it is not gone. `VACUUM` rewrites the whole database without the gaps, and `secure_delete` overwrites with zeros at once. Whoever builds an app for private messages should switch it on.'''),
    H2('Practice', 'practice'),
    EX('itp-phone-ex1', 'Recognise the calendar', 'py',
       'Write `when(value)`, which returns the time as a `datetime` in UTC. Try six calendars in this order: Unix seconds, Unix milliseconds, Apple seconds and Apple nanoseconds (both from 2001), WebKit microseconds and Windows steps of 100 nanoseconds (both from 1601). Return the first reading whose year is between 2005 and 2035. If none fits, raise `ValueError`.',
       '''
       from datetime import datetime, timedelta

       CALENDARS = [(datetime(1970, 1, 1), 1), (datetime(1970, 1, 1), 10**3), (datetime(2001, 1, 1), 1),
                    (datetime(2001, 1, 1), 10**9), (datetime(1601, 1, 1), 10**6), (datetime(1601, 1, 1), 10**7)]

       def when(value):
           for start, per_second in CALENDARS:
               try:
                   t = start + timedelta(seconds=value / per_second)
               except OverflowError:
                   continue
               if 2005 <= t.year <= 2035:
                   return t
           raise ValueError(value)
       ''',
       hints=['Go through a list of (start, units per second) and take the first plausible one.', 'A far too large number makes `timedelta` raise `OverflowError`. Catch it.'],
       starter='from datetime import datetime, timedelta\n\ndef when(value):\n    return datetime(1970, 1, 1) + timedelta(seconds=value)',
       check=f'''
       assert when({D1}).strftime("%Y-%m-%d") == "2026-01-04"
       assert when({S1}).strftime("%Y-%m-%d") == "2026-01-06" and when({V1}).year == 2026
       assert when(1767736140000).strftime("%Y-%m-%d") == "2026-01-06", "Unix milliseconds"
       assert when(789241642).strftime("%Y-%m-%d") == "2026-01-04", "Apple seconds"
       try:
           when(5)
       except ValueError:
           pass
       else:
           raise AssertionError("5 is not a plausible time")
       ''',
       why='For 9 digits two readings can be plausible: 789241642 is 1995 for Unix and 2026 for Apple. That is why the years are limited.'),

    PROJECT('itp-phone-pr', 'What does this phone still remember?', 'intermediate', 120, ['SQLite', 'forensics', 'time formats', 'hex', 'privacy'],
            H3('1. Question and scope'), P('''Write down the two wishes and who gave them to you. Everything else is out of scope. Fingerprints of both files. Work on copies.'''),
            H3('2. The header'), P(f'''Look at the first 100 bytes. Find the page size (bytes 16 and 17), the number of pages (28 to 31), the number of free ones (36 to 39), and the byte that says that a log belongs to it (18 and 19: value 2). All numbers are big-endian.'''),
            H3('3. The last evening'), P('''Read the database with and without the log, on two copies. Which messages are only in the log? List them with local time (UTC+1).'''),
            H3('4. One order'), P('''Put messages, calls and pages into one list for 5 to 10 February. Note for every column which calendar it uses and how you recognised it.'''),
            H3('5. The deleted message'), P('''Find it. Note page, offset, the text, and why you believe that it is the missing number.'''),
            H3('6. Hand over'), P('''Give Mrs Lund a sheet with the four messages and the code. Nothing else. Delete your copies, and tell her so.'''),
            H3('7. Report'), P('''For your own files, without the contents: what you were asked, what you did, the fingerprints before and after, and what you could not check (for example, whether other messages were overwritten).''')),

    EX('itp-phone-ex2', 'Read the header', 'py',
       'Write `header(data)` for the first 100 bytes of a SQLite file. Return a dictionary with `page_size` (bytes 16–17, where the value 1 means 65,536), `pages` (28–31), `free` (36–39) and `wal` (True if byte 18 is 2). All numbers are big-endian. Raise `ValueError` if the file does not begin with `SQLite format 3` and a zero byte.',
       '''
       def header(data):
           if data[:16] != b"SQLite format 3\\0":
               raise ValueError("not a SQLite file")
           number = lambda a, n: int.from_bytes(data[a:a + n], "big")
           size = number(16, 2)
           return {"page_size": 65536 if size == 1 else size, "pages": number(28, 4), "free": number(36, 4), "wal": data[18] == 2}
       ''',
       hints=['`int.from_bytes(data[16:18], "big")`', '65,536 does not fit into two bytes. That is why 1 stands for it.'],
       starter='def header(data):\n    return {"page_size": int.from_bytes(data[16:18], "little"), "pages": 0, "free": 0, "wal": False}',
       check=f'''
       real = bytes.fromhex("{_head[:100].hex()}")
       assert header(real) == {{"page_size": {PSIZE}, "pages": {PAGES}, "free": {FREE}, "wal": True}}, header(real)
       big = bytearray(real); big[16:18] = b"\\0\\1"; big[18] = 1
       assert header(bytes(big))["page_size"] == 65536 and header(bytes(big))["wal"] is False
       try:
           header(b"PK" + real[2:])
       except ValueError:
           pass
       else:
           raise AssertionError("that was a ZIP archive")
       ''',
       why='Four values, and you know how large the file has to be, whether something was deleted, and whether a second file is missing.'),

    CHECK('itp-phone-check', 'Check your understanding',
          Q('You get only `messages.db` from a phone, without a file ending in `-wal`. What may be missing?', [('The newest entries', True), ('The oldest entries', False), ('Nothing', False)], 'The header even says that a log belongs to it.'),
          Q('A time in a database is 789241642. When was that?', [('In January 2026, if it is an Apple time', True), ('In January 1995, in any case', False)], 'Look for a second time whose date you know.'),
          Q('What happens to a deleted record in SQLite, if nothing else is set?', [('Its place is given back and the bytes stay until they are needed', True), ('It is overwritten with zeros', False)], '`secure_delete` would do the latter.'),
          Q('A jealous husband asks you to look at the phone of his wife “only for her safety”. What do you do?', [('Refuse', True), ('Look, but report only what is dangerous', False)], 'Consent comes from the owner of the data and from nobody else.')),


    H2('See it for real: your own Mac remembers', 'real'),
    P('''Your browser keeps its history in this format. Copy first, because the browser has it open. Safari’s file needs *Full Disk Access* for the terminal.'''),
    SH('''
    mkdir -p ~/lab/mine && cp ~/Library/Safari/History.db* ~/lab/mine/ && cd ~/lab/mine && ls
    sqlite3 History.db "SELECT datetime(visit_time + 978307200, 'unixepoch', 'localtime'), title FROM history_visits ORDER BY 1 DESC LIMIT 5"
    '''),
    P('''Apple seconds since 2001, with fractions. In Chrome the file is called `History`, and `last_visit_time` counts microseconds from 1601. Delete the folder afterwards.'''),

    H2('Key terms and what comes next', 'next'),
    P('''The [description of the file format](https://www.sqlite.org/fileformat2.html) is one of the best specifications there are, and the lab above is written from it. For real cases there are free tools such as [iLEAPP and ALEAPP](https://github.com/abrignoni/iLEAPP), which know hundreds of app databases. The phone remembered more than its owner thought. Next: [P13: Why is this page so slow?](#itp-slow) asks where time goes when a page feels slow.'''),]

terms = [
    ('write-ahead log (SQLite WAL file)', 'a second file next to a SQLite database that holds the newest changes until they are merged'),
    ('epoch (time)', 'the moment from which a system counts time'),
    ('free page', 'a page of a database that no longer belongs to any table and still contains its old bytes'),
    ('immutable (SQLite)', 'a promise to SQLite that a file will not change, so that it neither writes nor looks at the log'),
    ('scope of consent', 'what the owner of the data has allowed you to look at'),
]

CHAPTER = chapter('itp-phone', 'P12: What Does This Phone Still Remember?',
                  'A message database from a drowned phone: the last evening that hides in a second file, times from three calendars, and a deleted message that is still there',
                  'itp-site', 120,
                  ['Handle a SQLite database without destroying evidence',
                   'Recognise time formats by the size of the number',
                   'Find deleted records in free space, and say exactly what the find proves',
                   'Keep to what the owner of the data has allowed'],
                  blocks, terms, part='proj', file='43p-4-itp-12-phone.gm', section=SECTION,
                  needs=['db-engine', 'db-tx', 'formats'],
                  summary=[
                      'Do not open the original database. The write-ahead log holds the newest changes, and opening the file merges them.',
                      'Times in a phone database come from several calendars. Recognise the size of the number before you convert it.',
                      'A deleted SQLite record leaves its bytes until something else needs the space.',
                      'Say what the find proves, and keep to what the owner of the data allowed.',
                  ])
