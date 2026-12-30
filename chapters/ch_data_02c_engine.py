from more import *
import samples

blocks = [
    P('A shop’s order page took 40 milliseconds when it opened and takes nine seconds now. The code has not changed. The table has: it grew from two thousand rows to four million. Somebody adds one line of SQL, `CREATE INDEX`, and the page is back at 40 milliseconds. [SQL for Analysis](#sql-analytics) asked harder questions of the same language; this chapter is about what that line did, what it costs, and how to find out which line your own database needs.'),
    H2('A table is a stack of pages', 'pages'),
    P('A database does not read rows from disk. It reads **pages**, blocks of a fixed size: 4 KB in SQLite, 8 KB in PostgreSQL, 16 KB in MySQL’s InnoDB. To see one row it loads the whole page the row lives in. So the cost of a query is, to a first approximation, the number of pages it touches. [Hardware](#hardware/disk) works out why one page from a hard disk costs what it does.'),
    RUN('''
    rows, row_bytes, page = 4_000_000, 120, 8192
    per_page = page // row_bytes
    pages = rows // per_page
    print(per_page, "rows on a page,", f"{pages:,} pages,", pages * page // 10**6, "MB")

    for name, read_page in [("spinning disk, one after the other", 0.00005), ("spinning disk, jumping about", 0.008), ("SSD, jumping about", 0.0001), ("SSD, one after the other", 0.000004), ("already in memory", 0.0000002)]:
        print(f"{name:36} whole table {pages * read_page:8.2f} s   one page {read_page * 1000:7.4f} ms")
    '''),
    P('Reading everything is a **full scan**. It is not always wrong. If the question needs most of the rows, a scan is the best plan there is. It is wrong when the question needs three rows out of four million, and the database has no way to know where they are.'),
    H3('Inside a table page, byte by byte', 'page-bytes'),
    P('''So far a page has been a black box holding dozens of rows. Inside SQLite, a **table leaf page** (`0x0d`) is a **slotted page**: fixed metadata at the front, packed row data (**cells**) at the back, and empty space between them. Although SQLite normally uses 4 KB pages as noted above, this example was made with a **512-byte** page size so the entire page is small enough to read whole. It shows **page 2** rather than page 1, because page 1 starts with SQLite's 100-byte file header. A later project, [P12](#itp-phone/practice), parses that file header to read the page size, page count and write-ahead log format bytes.'''),
    P('''Page 2 begins with an **8-byte header**. Byte 0 is the page type (`0x0d` for a table leaf). Bytes 1 to 2 point to the first **freeblock** (0 when no gaps from deleted rows sit inside the cell area). Bytes 3 to 4 hold the **cell count**, bytes 5 to 6 point to where the packed cells begin, and byte 7 counts loose fragmented free bytes.'''),
    P('''Immediately after the header sits the **cell pointer array**: one 2-byte big-endian offset per live row, ordered by **rowid**. Those pointers grow forward from offset 8 toward the middle of the page. Meanwhile the cells themselves are added backward from the end of the page toward offset 0, leaving an unallocated gap in the middle until the page fills.'''),
    P('''Follow pointer 3 (`480`) to see one row up close. Every table leaf cell starts with two **varints**, the variable-length integers introduced in [Codes](#codes/framing) (SQLite puts the most significant bits first, using the top bit of each byte to say whether another byte follows). Here they give the payload size (`11` bytes) and `rowid` (`3`). Next comes the **SQLite record**: a header length varint (`3`), then one **serial type** varint per column describing both type and byte width. For serial types `12` and above, even numbers store raw BLOBs of `(N - 12) / 2` bytes, while odd numbers `13` and above store UTF-8 text of `(N - 13) / 2` bytes. In row 3, `25` means 6 bytes of UTF-8 text and `2` means a 2-byte signed integer; right after the header sit the raw column values `'washer'` and `300`.'''),
    P('''That split between pointers and data explains what happens when you delete a row in the middle of a page. SQLite removes its 2-byte pointer and turns the first 4 bytes of the old cell into a **freeblock** header (next freeblock offset and block size). When `secure_delete` is off (SQLite's default), the remaining bytes stay intact until overwritten, which is how [P12](#itp-phone/deleted) recovers a deleted message from free space. Several systems and apps switch `secure_delete` on, in which case SQLite overwrites those remaining bytes with zeros right away.'''),
    TABLE(['Part', 'Offset', 'Size', 'Role'], [
        ['Page header', '`0`', '`8 B`', 'Page type (`0x0d`), first freeblock, cell count, content start, fragmented bytes'],
        ['Cell pointer array', '`8`', '`2 B × count`', 'Big-endian offsets to each live cell, sorted by `rowid`'],
        ['Unallocated space', '`14`', '`466 B`', 'Free middle between pointers (growing forward) and cells (growing backward)'],
        ['Cell area (rows 3, 2, 1)', '`480`', '`32 B`', 'Packed records: payload size, `rowid`, serial-type header and column bytes'],
    ], 'Inside a SQLite table leaf page (page 2, 512 bytes)'),
    P('''A slotted page is a notebook written from both ends: the front holds a tidy table of contents pointing to each entry, while the entries themselves are written backward from the last page so the two lists only meet when the page is full.'''),
    ASCII('''
      0      8          14                        480        512
      +------+----------+-------------------------+----------+
      | hdr  | ptrs --> |    unallocated space    | <--cells |
      | 8 B  | 6 B (3)  |      466 zero bytes     |  32 B    |
      +------+----------+-------------------------+----------+
                                   row 3 @480, row 2 @493,
                                   row 1 @502
    '''),
    WIDGET('fmtanat', samples=samples.samples('sqlite'), select='row 3: payload size', title='Inside a SQLite table leaf page',
           sub='Page 2 (512 bytes, chosen so the whole page is small enough to read whole; SQLite normally uses 4 KB) of a real SQLite database built by tools/make_samples.py, with three rows (bolt, nut, washer). Click a byte or a row to trace from the 8-byte header and cell pointers down to row 3 at offset 480.'),
    H2('B-trees: an index is a second, sorted copy', 'btree'),
    P('An index stores one column, sorted, with a pointer from every value to its row. Sorted data can be searched by halving: twenty-two steps find one value among four million. Databases do better by using a tree whose nodes are pages. One page holds a few hundred keys, so each step down the tree divides the remaining data by a few hundred instead of by two.'),
    LAB('btree', 'Insert keys one at a time and wait for a page to fill. It splits in the middle and sends one key up to its parent. Every leaf stays at the same depth, whatever order you insert in.'),
    RUN('''
    import math
    keys_per_page = 300
    for rows in [10_000, 1_000_000, 100_000_000, 10_000_000_000]:
        depth = math.ceil(math.log(rows) / math.log(keys_per_page))
        print(f"{rows:>14,} rows   {depth} pages from root to leaf   halving would take {math.ceil(math.log2(rows))} steps")
    '''),
    P('Ten billion rows, five pages. The top of the tree is used by every lookup and is almost always in memory already, so in practice a lookup reads one or two pages from disk. In the usual **B+tree** all pointers to rows are in the leaves, and the leaves are chained together. That is why an index also answers `BETWEEN`, `ORDER BY` and `min()`: find the first leaf, then walk along the chain.'),
    H2('Query plans: ask the database what it will do', 'plans'),
    P('SQL says what you want. The **planner** decides how to get it. `EXPLAIN QUERY PLAN` prints the decision. The table below has 120,000 log lines and no index apart from its primary key. Run the query and note the time. Then press **Explain plan**.'),
    SQL("SELECT count(*), sum(bytes) FROM events WHERE user_id = 1234;", db='events', title='Before', about='The first run also builds the table, so run it twice before you believe the time.'),
    P('`SCAN events` means: every row, every time. Now give it an index. The box below creates one and then asks the same question.'),
    SQL('''
    CREATE INDEX IF NOT EXISTS ev_user ON events(user_id);
    SELECT count(*), sum(bytes) FROM events WHERE user_id = 1234;
    ''', db='events', title='After', about='Run it twice: the first run pays for building the index. To see the plan, delete the first line and press **Explain plan**. SCAN has become SEARCH.'),
    H3('Four ways to have an index and not use it'),
    TABLE(['The query says', 'What happens', 'Instead'], [
        ["`WHERE lower(name) = 'east'`", 'The index is sorted by `name`, not by `lower(name)`.', 'Index the expression, or store the value in one form.'],
        ["`WHERE name LIKE '%rt1'`", 'A sorted list helps when you know the beginning, not the end.', 'A full-text or trigram index, which looks up pieces of the text rather than a sorted prefix.'],
        ['`WHERE price + 10 > 500`', 'The column is hidden inside a calculation.', '`WHERE price > 490`'],
        ['Index on `(site, kind)`, query on `kind`', 'Like looking up a first name in a phone book sorted by surname.', 'Put the column you always filter by first.'],
    ]),
    SQL('''
    SELECT kind, count(*) AS n
    FROM events
    WHERE substr(logged_at, 1, 10) = '2026-02-14'
    GROUP BY kind;
    ''', db='events', setup='CREATE INDEX ev_time ON events(logged_at);', title='Rescue this query', about='There is an index on `logged_at`, and the plan still says SCAN. Rewrite the WHERE clause so that it can be used.', tasks=(
        ('The same result, with a plan that says SEARCH.', "SELECT kind, count(*) FROM events WHERE logged_at >= '2026-02-14' AND logged_at < '2026-02-15' GROUP BY kind", 'Compare the bare column with two bounds: from midnight, up to but not including the next midnight.'),
    )),
    H3('An index that contains the answer'),
    P('After an index search the database still has to visit each matching row in the table to fetch the other columns. If the index already holds every column the query needs, that visit is saved. This is a **covering index**. Explain the query below. Then remove `bytes` from the index in your head and say what would change.'),
    SQL('SELECT sum(bytes) FROM events WHERE user_id = 1234;', db='events', setup='CREATE INDEX ev_cover ON events(user_id, bytes);', title='No visit to the table', about='The plan says COVERING INDEX.'),
    H3('Why the order of columns in an index matters', 'index-order'),
    P('The phone book sorted by surname deserves a second look. Picture a printed directory arranged first by site and then by device kind. All entries for East occupy one continuous section. Within East the routers sit together. How many sections would you have to inspect to find every router across the country? An ordering that is convenient for one question can be surprisingly awkward for another.'),
    P("Take the `devices` table of [SQL and Relational Databases](#sql/model), with its `site_id` and `kind`. An ordinary multi-column B-tree index follows this principle. A search uses comparisons to locate a starting point and can then walk through adjacent entries. With an index on `(site_id, kind)`, the condition `site_id = 1 AND kind = 'Router'` identifies a narrow range. Asking for everything at site one still identifies a single range. Asking for routers alone can leave many separate ranges to visit."),
    P('The next two queries use that table, not the `events` table of the boxes above. Run them at a SQLite prompt where you have set up that fixture.'),
    CODE('sql', '''
    CREATE INDEX devices_site_kind ON devices(site_id, kind);
    EXPLAIN QUERY PLAN
    SELECT kind FROM devices WHERE site_id = 1 ORDER BY kind;
    EXPLAIN QUERY PLAN
    SELECT site_id FROM devices WHERE kind = 'Router';
    '''),
    P('For the first query the engine may already encounter matching kinds in the requested order. That can save a separate sorting step. In the second query a scan of the index may still be attractive because it contains all the values the query needs. Some planners can also jump between groups when the leading column has many repeated values. Inspect the actual plan before inferring the cost from the spelling of the query.'),
    P('The three devices of that fixture make an excellent example for checking which rows a query returns and a poor benchmark for a national inventory. With so few rows a scan may be cheaper than extra navigation. At larger sizes the distribution matters too. A query for a site owning almost every device has little to skip.'),
    P('The best order of columns follows the searches people perform, even when it differs from the order of the columns in the table.'),
    H3('Why not index everything?'),
    P('Every insert and delete must also change every index. An update changes an index only when a column of that index changes. An index takes space, competes for memory, and gives the planner one more thing to consider. A table with twelve indexes has twelve sorted copies to maintain. Keep a short list of frequent questions, compare their plans on representative data and measure write costs as well. Add an index for a query you have measured, and drop the ones nobody uses.'),
    H2('How the planner chooses', 'planner'),
    P('For a query over three tables there are several orders in which to join them, and they give the same rows at very different cost. The planner estimates, from statistics about the data, how many rows each step will produce, and picks the cheapest order. When the statistics are old, the estimate is wrong, and a query that was fast yesterday is slow today with nothing changed.'),
    LAB('queryplan', 'Drag the selectivity of the filter, the share of rows that pass it, and watch the six orders change places. Then click the worst one and read how many rows it would carry through the middle.'),
    H3('Three ways to join'),
    P('A nested loop compares every pair, and is unbeatable when one side is tiny or indexed. A hash join builds a dictionary of the smaller side. A sort-merge join walks through two sorted lists together. You choose none of them directly, but the plan names them, and a nested loop over two large tables is the most common reason for a nine-second page.'),
    LAB('joins', 'Same tables, same result, three amounts of work. Add rows to one side and compare how the counts grow.'),
    LAB('gracejoin', 'What if neither table fits in memory? Step through the partitioning: matching keys always land in the same pair of buckets, so each pair can be joined alone.'),
    H2('The buffer pool: memory decides the speed', 'cache'),
    P('A database keeps recently used pages in memory, in a **buffer pool**. When it is full, reading a new page means throwing out an old one. Which one? A good guess keeps the hit rate at 99%. The difference between 99% and 95% sounds small and means five times as many trips to disk.'),
    LAB('pagereplace', 'Play the same sequence of requests against four strategies. Then give FIFO one more frame and watch it make more mistakes, not fewer.'),
    P('LRU, “throw out what was used longest ago”, has a weakness: one full scan of a large table pushes everything useful out of memory. That is why databases use variants which make a page prove itself before it may stay.'),
    H2('Built for writing: the LSM tree', 'lsm'),
    P('A B-tree changes pages in place, so inserting rows in random order writes to pages all over the file. Systems that take in millions of events per second do something else. They collect writes in memory, keep them sorted, and from time to time write the whole batch out as a new file that is never changed again. Reads then have to look in several files. In the background, files are merged.'),
    LAB('lsm', 'Write until the memory table flushes, several times. Then read a key that lives in the oldest file and count the files searched. Compact, and read it again.'),
    P('RocksDB, Cassandra, and the storage layers of many cloud databases work this way. The choice is a trade between three costs: reading, updating, and space. Improve two and the third gets worse.'),
    LAB('rum', 'Grow the data set and see which design keeps reads cheap, which keeps writes cheap, and what each one gives up for it.'),
    H2('Built for analysis: columns', 'columns'),
    P('“Average latency per site over a year” touches two columns of a table with forty. A row store reads all forty, because they lie next to each other on the page. A **column store** keeps each column in its own place. It reads two, and because neighbouring values are alike, they compress extremely well.'),
    LAB('columnar', 'Compare a sorted column with few different values, the same values shuffled, and unique IDs. Two of them shrink and one does not. Say why before you read the explanation.'),
    RUN('''
    from itertools import groupby
    import zlib

    site = ["East"] * 4000 + ["North"] * 3000 + ["West"] * 3000        # sorted
    raw = sum(len(s) + 1 for s in site)
    codes = {name: i for i, name in enumerate(sorted(set(site)))}
    dictionary = len(site) + sum(len(k) + 1 for k in codes)              # one byte per row
    runs = [(codes[k], len(list(g))) for k, g in groupby(site)]
    print("raw text        ", raw, "bytes")
    print("dictionary      ", dictionary)
    print("run lengths     ", len(runs) * 5 + sum(len(k) + 1 for k in codes), runs)
    print("general zlib    ", len(zlib.compress("\\n".join(site).encode())))
    ''',),
    P('Run-length encoding does more than save space. To count the rows from East the engine reads one pair, `(0, 4000)`, and never looks at four thousand rows. For columns with few distinct values, bitmaps go one step further: a filter becomes an AND of two long rows of bits.'),
    LAB('bitmapindex', 'Click together a filter from three columns and follow it through the bits. No row is opened until the very end.'),
    LAB('roaring', 'Add a few scattered numbers, then a dense block. Each region of the number line picks the cheapest container for itself.'),
    TABLE(['', 'Row store', 'Column store'], [
        ['Examples', 'SQLite, PostgreSQL, MySQL', 'DuckDB, ClickHouse, BigQuery, Parquet files'],
        ['Good at', 'one order, all of it, now', 'one number about all orders'],
        ['A write', 'changes one page', 'waits to be part of a batch'],
        ['Typical question', '“show order 1234”', '“revenue per week and country”'],
    ]),
    H2('Other kinds of index', 'other-indexes'),
    P('Sorted order is not the only useful order. If you only ever ask for exact matches, hashing the key gets you to the right page in one step, at the price of losing ranges.'),
    LAB('exthash', 'Insert keys until a bucket overflows. Only that bucket splits. When the directory has to double, it copies pointers and leaves the keys alone.'),
    P('“The nearest charging station” needs an order in two dimensions, and there is none: points that are close on the map can be far apart in any sorted list. Two ways out are to cut the map into boxes with names that sort well, or to build a tree that splits the plane again and again.'),
    LAB('geohash', 'Compare two places in the same city, then two on either side of a grid line. Neighbours usually share a prefix, and at the edges they do not. Real systems therefore search the surrounding boxes too.'),
    LAB('kdtree', 'Move the query point and count how many of the points it really compares. Every split that is farther away than the best match so far cuts off half of what is left.'),
    P('The same idea in hundreds of dimensions finds “the most similar document”. There the exact trees stop working, and approximate graphs take over. You will meet them in [Retrieval](#ai-rag).'),
    H2('Practice', 'practice'),
    EX('dbeng-ex-btree', 'Search a sorted page', 'py',
       'Inside one page a database still has to find a key. Write `find(keys, wanted)` for a sorted list: return the position of `wanted`, or the position where it would have to be inserted. Do not use a loop over every key. Compare at most about log₂(n) keys.',
       '''
       def find(keys, wanted):
           low, high = 0, len(keys)
           while low < high:
               middle = (low + high) // 2
               if keys[middle] < wanted:
                   low = middle + 1
               else:
                   high = middle
           return low
       ''',
       hints=['Keep two borders and look in the middle.', 'If the middle key is smaller than the wanted one, the answer is to its right.', 'You wrote this loop as binary search in [Thinking](#thinking). Return the insertion place when the key is missing.'],
       starter='def find(keys, wanted):\n    return 0',
       check='''
       import random
       from bisect import bisect_left
       class Counting(list):
           looked = 0
           def __getitem__(self, i):
               Counting.looked += 1
               return list.__getitem__(self, i)
       keys = Counting(sorted(random.sample(range(10**6), 5000)))
       for w in random.sample(range(10**6), 200) + [keys[0], keys[4999], -1, 10**7]:
           Counting.looked = 0
           assert find(keys, w) == bisect_left(list(keys), w)
           assert Counting.looked < 20, "looked at too many keys"
       assert find([], 5) == 0
       ''',
       why='Each comparison removes half of what is left. If the key is missing, the result is still useful: it is the place where the search has to continue one level further down, and where a new key belongs.'),
    EX('dbeng-ex-lsm', 'Read from several files', 'py',
       'An LSM store holds a list of files, newest first. Each file is a dictionary. A deleted key is stored with the value `None`, called a tombstone. Write `get(files, key)`, which returns the newest value or `None` if the key is missing or deleted, and `compact(files)`, which merges everything into one dictionary with only live keys.',
       '''
       def get(files, key):
           for f in files:
               if key in f:
                   return f[key]
           return None

       def compact(files):
           merged = {}
           for f in reversed(files):
               merged.update(f)
           return {k: v for k, v in merged.items() if v is not None}
       ''',
       hints=['The newest file that contains the key wins, even if it says None.', 'For compaction start with the oldest file and let newer ones overwrite it.'],
       starter='def get(files, key):\n    return None\n\ndef compact(files):\n    return {}',
       check='''
       files = [{"a": 3, "c": None}, {"b": 2, "c": 9}, {"a": 1, "d": 0}]
       assert get(files, "a") == 3 and get(files, "b") == 2
       assert get(files, "c") is None, "a tombstone hides older values"
       assert get(files, "d") == 0 and get(files, "zz") is None
       assert compact(files) == {"a": 3, "b": 2, "d": 0}
       assert files[2] == {"a": 1, "d": 0}, "files never change"
       ''',
       why='A deletion has to be written down, because an older file may still contain the value. The mark may be thrown away only when nothing older is left. That is why `compact` over **all** files may drop it and a partial compaction may not.'),
    EX('dbeng-ex-lru', 'Count buffer misses', 'py',
       'Write `misses(accesses, frames)`: walk through page numbers in order. Keep at most `frames` pages in memory. A hit does not evict anything; a miss loads the page, evicting the page that was used longest ago if memory is full. Return the number of misses.',
       '''
       def misses(accesses, frames):
           cache, n = [], 0
           for page in accesses:
               if page in cache:
                   cache.remove(page)
               else:
                   n += 1
                   if len(cache) >= frames:
                       cache.pop()
               cache.insert(0, page)
           return n
       ''',
       hints=['A request for a page already in the cache still counts as a use.', 'On a miss, load the page; if the cache is full, evict one page to make room.'],
       starter='def misses(accesses, frames):\n    return len(accesses)',
       check='assert misses([1,2,3,4,1,2,5,1,2,3,4,5], 3) == 10\nassert misses([], 4) == 0\nassert misses([7,7,7], 1) == 1',
       why='This is LRU: the page at the end of the list was touched longest ago. A single long scan can still evict everything useful, which is why databases use smarter variants.'),
    EX('dbeng-ex-depth', 'How deep is the tree?', 'py',
       'Write `depth(rows, keys_per_page)`: return how many B-tree levels are needed for `rows` keys when each page holds up to `keys_per_page` keys, matching the depth calculation above the btree lab. Return 0 when `rows` is 0.',
       '''
       import math

       def depth(rows, keys_per_page):
           if rows <= 0:
               return 0
           return math.ceil(math.log(rows) / math.log(keys_per_page))
       ''',
       hints=['Each level shrinks the search space by about `keys_per_page`.', 'Zero rows means no tree yet.'],
       starter='def depth(rows, keys_per_page):\n    return rows',
       check='import math\nassert depth(0, 300) == 0\nassert depth(10_000, 300) == 2\nassert depth(1_000_000, 300) == 3\nassert depth(100, 10) == math.ceil(math.log(100, 10))',
       why='Each level divides the key space by hundreds, so even billions of rows are a handful of page reads from the root.'),
    CHECK('dbeng-check', 'Check your understanding',
          Q('A query needs 80% of a table. What will a good planner do, even if there is an index?', [('Scan the table', True), ('Use the index', False), ('Refuse', False)], 'Visiting rows one by one through an index would touch the same pages many times.'),
          Q('There is an index on (user_id, created). Which filter cannot use it well?', [('created > yesterday', True), ('user_id = 7', False), ('user_id = 7 AND created > yesterday', False)], 'The index is sorted by user first. Without a user the matching rows are spread over all of it.'),
          Q('Why does an LSM store need compaction?', [('Reads have to search every file, and old versions take up space', True), ('The files are not sorted', False)], 'Merging leaves one newest version per key and fewer files to look in.'),
          Q('What makes column stores compress so well?', [('Values of the same kind lie next to each other', True), ('They drop NULLs', False), ('They store fewer rows', False)], 'Dictionary and run-length encoding live on similar neighbours.')),
    CHECK('dbeng-page-check', 'SQLite page bytes check',
          Q('In a SQLite record header, a column has serial type `29` (an odd number `>= 13`). What type and byte length is that column?',
            [('UTF-8 text, 8 bytes', True),
             ('BLOB, 8 bytes', False),
             ('UTF-8 text, 16 bytes', False),
             ('Signed integer, 29 bytes', False)],
            'For odd serial types `>= 13`, SQLite stores text with length `(N - 13) / 2`: `(29 - 13) / 2 = 8` bytes.'),
          Q('Why does the page-bytes lab inspect page 2 of a SQLite file instead of page 1?',
            [('Page 1 begins with the 100-byte database file header before its B-tree header', True),
             ('Page 1 never holds table rows', False),
             ('Page 1 is encrypted by default', False),
             ('Page 2 holds the write-ahead log', False)],
            'Every other page starts straight at offset 0 with its B-tree header, so cell offsets match the page bytes directly.'),
          Q('When SQLite deletes a row in the middle of a leaf page, what happens to the old cell bytes?',
            [('Its pointer drops; the cell stays or is zeroed per `secure_delete`', True),
             ('Every byte of the whole page is immediately overwritten with zeros', False),
             ('The whole database file immediately shrinks by one 512-byte page', False),
             ('The page type byte changes from `0x0d` to `0x00` until vacuumed', False)],
            'SQLite removes the 2-byte pointer and turns the cell\'s first 4 bytes into a freeblock header. When `secure_delete` is off (SQLite\'s default), the remaining bytes stay until overwritten; when on (as several systems and apps set it), SQLite overwrites them with zeros.')),
    H2('See it for real: plans in SQLite and PostgreSQL', 'real'),
    P('On your Mac, SQLite is already installed. Any application that keeps a `.db` or `.sqlite` file can be examined, on a copy.'),
    TERM('''
    $ sqlite3 shop.db
    sqlite> .timer on
    sqlite> .eqp on
    sqlite> SELECT count(*) FROM events WHERE user_id = 1234;
    QUERY PLAN
    `--SEARCH events USING COVERING INDEX ev_user (user_id=?)
    52
    Run Time: real 0.000 user 0.000086 sys 0.000050
    sqlite> ANALYZE;
    '''),
    P('`.eqp on` prints the plan before every result. `ANALYZE` counts what is in the tables so that the planner can estimate better. In PostgreSQL, `EXPLAIN (ANALYZE, BUFFERS)` runs the query and prints, for every step, the estimated rows, the real rows, the time, and how many pages came from memory and how many from disk.'),
    EXPECT(('estimated 1 row, really 40,000', 'The statistics are out of date, or two filters are related. Run `ANALYZE`.'),
           ('`Seq Scan` with a filter that throws away almost everything', 'A missing index, or one of the four mistakes above.'),
           ('`Buffers: read=` much larger than `hit=`', 'The data is not in memory. The second run will look better than the first, so measure both.')),
    P('Read [Use The Index, Luke](https://use-the-index-luke.com/) for the best free explanation of indexes, and SQLite’s own [description of its query planner](https://sqlite.org/optoverview.html).'),
    H2('Key terms and what comes next', 'glossary-and-next-steps'),
    P('Next: [Transactions](#db-tx). So far one person used the database at a time.'),
]

CHAPTER = chapter('db-engine', 'Inside a Database: Pages, Indexes and Plans',
                  'Open the engine, see why one query takes a millisecond and another nine seconds, and read one SQLite table page byte by byte.', 'sql-analytics', 165,
                  ['Estimate the cost of a query from the pages it reads',
                   'Read a query plan and choose an index',
                   'Explain B-trees, LSM trees and column stores',
                   'Say when a full scan is the right answer',
                   'Read a SQLite table leaf page\'s 8-byte header, cell pointer array and packed record bytes (varint length, rowid, serial types and column values) using a slotted-page layout',
                   'Explain what deleting a middle row changes on a SQLite page: its pointer is removed and its first 4 bytes become a freeblock header, leaving the remaining bytes in place when secure_delete is off (SQLite\'s default) or overwriting them with zeros when secure_delete is on (as several systems and apps do), and explain why page 1 starts differently from later table pages'],
                  blocks, [('page', 'the fixed-size block a database reads and writes'),
                           ('B+tree', 'a balanced tree of pages with all row pointers in linked leaves'),
                           ('query plan', 'the steps a database chooses to answer a query'),
                           ('buffer pool', 'the memory in which a database keeps recently used pages'),
                           ('LSM tree', 'a store that writes sorted batches to new files and merges them later'),
                           ('column store', 'a database that keeps the values of each column together'),
                           ('selectivity', 'the share of rows that pass a filter'),
                           ('slotted page', 'a database page whose header and cell pointers grow forward from offset 0 while variable-size row cells grow backward from the end'),
                           ('cell pointer array', 'the list of 2-byte offsets after a SQLite B-tree page header that locates each live row in key order'),
                           ('serial type', 'a varint in a SQLite record header that encodes both a column\'s data type and its byte length'),
                           ('SQLite record', 'the payload inside a SQLite table leaf cell: a header length, one serial type per column and the raw column values'),
                           ('freeblock', 'a linked gap of unused bytes inside a SQLite page\'s cell content area left behind after a row is deleted or shrunk')],
                  part='data', file='28.022-engine.gm',
                  needs=['sql', 'structures', 'machine'],
                  summary=[
                      'A database reads pages, not rows. The cost of a query is, to a first approximation, the number of pages it touches.',
                      'A SQLite table leaf page is a slotted page: header and cell pointers grow forward, packed varint records grow backward, and deleting a middle row removes its pointer and turns its first 4 bytes into a freeblock header, keeping the rest when secure_delete is off (default) or zeroing it when on.',
                      'An index is a second, sorted copy. A B+tree of pages finds a key in a handful of reads and then walks the leaves for a range.',
                      'EXPLAIN shows the plan. A scan can beat an index when most rows match, and a covering index can answer without visiting the table.',
                      'The planner estimates from statistics. Old statistics make a query that was fast yesterday slow today.',
                      'The buffer pool keeps recent pages in memory. An LSM tree writes sorted batches; a column store keeps each column together.',
                  ])
