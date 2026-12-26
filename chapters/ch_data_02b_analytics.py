from more import *

FILL = '''
WITH RECURSIVE hours(h) AS (
  SELECT '2026-03-06 02:00'
  UNION ALL
  SELECT strftime('%Y-%m-%d %H:00', h, '+1 hour') FROM hours WHERE h < '2026-03-06 07:00'
)
SELECT h, r.latency_ms
FROM hours LEFT JOIN readings r ON r.taken_at = h AND r.device_id = 7;
'''

blocks = [
    P('You run three sites and a router in the north is said to be “slow lately”. The numbers are in a database: ten devices, one reading an hour, two weeks. This chapter answers that complaint with SQL, and on the way it covers what analysts do all day: join without counting twice, compare a row with its neighbours, find what is missing, and turn a pile of rows into a table somebody can read.'),
    P('Every query below runs on real SQLite inside this page. Change it, press **Run**, and press **Reset** when you have broken something. The table buttons show the columns.'),
    SQL('''
    SELECT s.name AS site, d.name AS device, d.kind, d.price
    FROM devices d
    LEFT JOIN sites s ON s.id = d.site_id
    ORDER BY site, device;
    ''', title='The practice network', about='Twelve devices. Two are spares on a shelf, so they have no site. The Harbour site has no devices yet. Both facts will bite somebody later.'),
    H2('Grain: say what one row means', 'grain'),
    P('Before writing a query, finish this sentence: “one row of my result is one …”. One device? One device on one day? One site? Analysts call it the **grain** of a table. Most wrong numbers come from two tables whose grain differs, joined as if it did not.'),
    TABLE(['Question', 'One row is', 'So the query must'], [
        ['Which devices do we own?', 'one device', 'keep all rows of `devices`, spares included'],
        ['How many devices per site?', 'one site', 'group by site and keep sites that have none'],
        ['How slow was each device each day?', 'one device on one day', 'group by device and by date'],
        ['What is the latest ticket of each device?', 'one device', 'choose one of several tickets, not add them up'],
    ]),
    SQL('''
    SELECT s.name, count(d.id) AS devices, coalesce(sum(d.price), 0) AS price
    FROM sites s
    LEFT JOIN devices d ON d.site_id = s.id
    GROUP BY s.id
    ORDER BY price DESC;
    ''', title='One row per site', about='`count(d.id)` counts devices and `count(*)` counts rows. Swap one for the other and look at Harbour.'),
    H2('Join without counting twice', 'fanout'),
    P('A colleague wants one line per device: total outage minutes and number of tickets. They join all three tables and sum. North’s router had three outages and three tickets. What will the join produce for it?'),
    SQL('''
    SELECT d.name, sum(o.minutes) AS outage_minutes, count(t.id) AS tickets
    FROM devices d
    JOIN outages o ON o.device_id = d.id
    JOIN tickets t ON t.device_id = d.id
    GROUP BY d.id
    ORDER BY outage_minutes DESC;
    ''', title='A plausible, wrong report', about='The router north-rt1 was down for 35 + 50 + 95 = 180 minutes. Compare.'),
    P('Three outages times three tickets make nine rows, and every outage is counted three times: 540 minutes, nine tickets. Nothing warned you. The result looks like any other result. This is called a **fan-out**, and it appears whenever two “many” sides meet through the same “one”.'),
    ASCII('''
    outages of north-rt1        tickets of north-rt1        after the join
      35  link            ×       102                         35  102
      50  link                    103                         35  103
      95  hardware                105                         35  105
                                                              50  102
                                                              …   nine rows
    '''),
    P('The cure is to bring each table to the right grain **before** joining. Summarise outages to one row per device, summarise tickets to one row per device, and then join two tables that both say “one row is one device”.'),
    SQL('''
    WITH down AS (
      SELECT device_id, sum(minutes) AS minutes FROM outages GROUP BY device_id
    ), work AS (
      SELECT device_id, count(*) AS tickets FROM tickets GROUP BY device_id
    )
    SELECT d.name, down.minutes, coalesce(work.tickets, 0) AS tickets
    FROM devices d
    JOIN down ON down.device_id = d.id
    LEFT JOIN work ON work.device_id = d.id
    ORDER BY down.minutes DESC;
    ''', title='The same report, right', about='`WITH` names a result so the next step can read it. One row more than before appears. Which device was missing from the wrong report, and why?'),
    CALLOUT('tip', 'A ten-second check', 'After every join, compare `count(*)` with the count of the table you started from. If you started with 12 devices and have 19 rows, you must be able to say why.'),
    H2('Window functions: look sideways', 'windows'),
    P('`GROUP BY` folds rows together. A **window function** leaves every row in place and lets it look at others: the one before it, all of its group, the last seven. You met `OVER`, `PARTITION BY`, `ORDER BY` and the optional frame in [SQL and Relational Databases](#sql/windows). Here the frame also appears in its short form, where `ROWS 6 PRECEDING` means `ROWS BETWEEN 6 PRECEDING AND CURRENT ROW`.'),
    SQL('''
    WITH daily AS (
      SELECT date(taken_at) AS day, avg(latency_ms) AS ms
      FROM readings WHERE device_id = 8 GROUP BY day
    )
    SELECT day, round(ms, 1) AS ms,
      round(ms - lag(ms) OVER (ORDER BY day), 1) AS change,
      round(avg(ms) OVER (ORDER BY day ROWS 2 PRECEDING), 1) AS three_day
    FROM daily ORDER BY day;
    ''', title='Is north-rt1 getting slower?', about='Twelve of fourteen days are shown before you press Run. Read the change column downwards: when does it stop being noise?'),
    P('In the first week the daily average hovers. From 9 March it climbs by about two milliseconds every weekday, and the weekend dip, which other devices show too, is swallowed by the climb. The complaint was right, and now it has a date. Whatever changed around 9 March is the place to look.'),
    TABLE(['Function', 'Gives each row'], [
        ['`row_number()`', 'its position: 1, 2, 3, never a tie'],
        ['`rank()` / `dense_rank()`', 'its position with ties, with or without gaps after them'],
        ['`lag(x)` / `lead(x)`', 'the value in the row before or after'],
        ['`first_value(x)`', 'the first value of its window'],
        ['`sum(x) OVER (ORDER BY …)`', 'a running total'],
        ['`ntile(4)`', 'its quarter, once the rows are sorted'],
    ]),
    H3('The latest of each'),
    P('“Show the most recent ticket of every device” is the question that sends people to a window for the first time. Number the tickets of each device from newest to oldest, then keep number one. The outer query is needed because `WHERE` runs before windows are computed.'),
    SQL('''
    WITH numbered AS (
      SELECT t.*, row_number() OVER (PARTITION BY device_id ORDER BY opened DESC) AS n
      FROM tickets t WHERE device_id IS NOT NULL
    )
    SELECT d.name, numbered.id AS ticket, opened, closed
    FROM numbered JOIN devices d ON d.id = numbered.device_id
    WHERE n = 1
    ORDER BY opened DESC;
    ''', title='One newest ticket per device'),
    H2('Missing data: find what is not there', 'gaps'),
    P('Averages never mention missing data. West’s access point lost power for twelve hours and sent nothing. In a table, nothing looks like nothing: there are simply fewer rows. To see a hole you need a list of what **should** exist, and then a left join from that list.'),
    P('A recursive query can write the list. It starts with one hour and keeps adding the next until it is told to stop.'),
    SQL(FILL, title='A calendar to hold the data against', about='Rows with NULL are hours that should have a reading. Widen the range to see the whole outage.'),
    P('Going the other way, windows find holes without a calendar. Compare every reading with the one before it. If the step is longer than an hour, something is missing in between.'),
    SQL('''
    WITH steps AS (
      SELECT device_id, taken_at,
        lag(taken_at) OVER (PARTITION BY device_id ORDER BY taken_at) AS before
      FROM readings
    )
    SELECT d.name, before AS last_seen, taken_at AS back_at,
      round((julianday(taken_at) - julianday(before)) * 24) - 1 AS hours_missing
    FROM steps JOIN devices d ON d.id = device_id
    WHERE julianday(taken_at) - julianday(before) > 1.5 / 24;
    ''', title='Every hole in two weeks of readings'),
    CALLOUT('warn', 'NULL is not zero, and neither is a missing row', '`avg(latency_ms)` skips NULLs, `count(*)` does not, and neither knows about rows that never arrived. Before you publish an average, publish how many readings it is made of.'),
    H2('Time, buckets and time zones', 'time'),
    P('Most reports group by hour, day or week. Three traps wait there. The query below uses `CASE WHEN … THEN … ELSE … END`, which returns one value or another according to a condition; [Pivot](#sql-analytics/pivot) uses the same form to turn a row value into a column.'),
    UL('**Text that sorts.** `2026-03-09 07:30` sorts correctly as text. `9/3/2026` does not. Store ISO 8601.',
       '**Whose day?** A server in UTC and a reader in Oslo disagree about when Monday starts. Store UTC, convert once, at the edge, and write the zone in the column heading.',
       '**Half a bucket.** The last day of an export is usually incomplete. Comparing it with full days shows a dramatic fall that never happened.'),
    SQL('''
    SELECT CASE WHEN strftime('%w', taken_at) IN ('0', '6') THEN 'weekend' ELSE 'weekday' END AS kind,
      CAST(strftime('%H', taken_at) AS INTEGER) / 6 * 6 AS from_hour,
      count(*) AS readings, round(avg(latency_ms), 1) AS ms
    FROM readings WHERE device_id <> 8
    GROUP BY kind, from_hour
    ORDER BY kind, from_hour;
    ''', title='When is the network busy?', about='Four buckets of six hours. Change 6 to 3 for a finer picture. Why is device 8 left out?'),
    H2('Recursive queries: follow a hierarchy', 'recursion'),
    P('The staff table stores each person’s manager. One join finds the manager, two joins the manager’s manager. Nobody knows in advance how many levels there are, so the query has to walk. A recursive CTE has a starting row, a step that uses the rows found so far, and it ends when a step finds nothing new.'),
    SQL('''
    WITH RECURSIVE tree(id, name, level, path) AS (
      SELECT id, name, 0, name FROM staff WHERE manager_id IS NULL
      UNION ALL
      SELECT s.id, s.name, tree.level + 1, tree.path || ' > ' || s.name
      FROM staff s JOIN tree ON s.manager_id = tree.id
    )
    SELECT level, path FROM tree ORDER BY path;
    ''', title='Who reports to whom', about='Folders, comment threads, parts lists and network routes have the same shape. If the data could contain a loop, add `WHERE level < 20`.'),
    H2('Pivot: turn rows into columns', 'pivot'),
    P('People read tables across. Databases store them down. `CASE` inside an aggregate, or the shorter `FILTER` clause, moves one value of a column into a column of its own.'),
    SQL('''
    SELECT s.name AS site,
      count(*) FILTER (WHERE d.kind = 'router') AS routers,
      count(*) FILTER (WHERE d.kind = 'switch') AS switches,
      count(*) FILTER (WHERE d.kind = 'ap') AS access_points,
      sum(d.price) AS price
    FROM devices d JOIN sites s ON s.id = d.site_id
    GROUP BY s.id ORDER BY s.name;
    ''', title='A crosstab'),
    H2('Medians and percentiles', 'percentiles'),
    P('One outage of twelve hours moves an average a long way and a median hardly at all. Monitoring people prefer the 95th percentile, written p95: the value that 95% of readings stay under. SQL can find it by sorting and counting. The query below takes the largest reading whose rank `n` satisfies `n <= total * 0.95`, so it rounds that rank down. [Data Science](#datascience/groups) uses nearest rank and rounds up; say which rule a report uses.'),
    SQL('''
    WITH ordered AS (
      SELECT device_id, latency_ms,
        row_number() OVER w AS n, count(*) OVER (PARTITION BY device_id) AS total
      FROM readings WHERE latency_ms IS NOT NULL
      WINDOW w AS (PARTITION BY device_id ORDER BY latency_ms)
    )
    SELECT d.name,
      max(CASE WHEN n <= total * 0.5 THEN latency_ms END) AS median,
      max(CASE WHEN n <= total * 0.95 THEN latency_ms END) AS p95
    FROM ordered JOIN devices d ON d.id = device_id
    GROUP BY device_id ORDER BY p95 DESC;
    ''', title='Median and p95 per device', about='north-rt1 and north-ap1 trade places depending on which column you sort by. Which would you show to the person who complained?'),
    H2('Practice', 'practice'),
    SQL('SELECT * FROM readings LIMIT 5;', title='Six questions from the operations desk', about='Any query that returns the same rows counts as correct. Column names do not matter.', tasks=(
        ('Which sites have no device? Return the name.', 'SELECT s.name FROM sites s LEFT JOIN devices d ON d.site_id = s.id WHERE d.id IS NULL', 'Start from `sites` and look for a join partner that is missing.'),
        ('Total outage minutes per cause, with “unknown” instead of NULL. Two columns: cause, minutes.', "SELECT coalesce(cause, 'unknown'), sum(minutes) FROM outages GROUP BY 1", '`coalesce(x, y)` returns the first of its arguments that is not NULL.'),
        ('For every open ticket (no closing date): its number and the assignee’s name, or NULL if nobody has it.', 'SELECT t.id, s.name FROM tickets t LEFT JOIN staff s ON s.id = t.assignee_id WHERE t.closed IS NULL', 'An inner join would hide exactly the tickets nobody is working on.'),
        ('The three devices with the most lost packets in total: name and total, most first. Break ties by name.', 'SELECT d.name, sum(r.lost) AS n FROM readings r JOIN devices d ON d.id = r.device_id GROUP BY d.id ORDER BY n DESC, d.name LIMIT 3', 'Two sort keys: `ORDER BY total DESC, name`.', True),
        ('The highest latency of each device and when it was first measured: name, latency, time.', '''
         WITH r AS (SELECT *, row_number() OVER (PARTITION BY device_id ORDER BY latency_ms DESC, taken_at) AS n FROM readings)
         SELECT d.name, r.latency_ms, r.taken_at FROM r JOIN devices d ON d.id = r.device_id WHERE n = 1''', 'Number the readings of each device from the highest down, earliest first among equals.'),
        ('Everyone who works under Ari, directly or not. Return the names.', '''
         WITH RECURSIVE under(id, name) AS (SELECT id, name FROM staff WHERE manager_id = 2
           UNION ALL SELECT s.id, s.name FROM staff s JOIN under ON s.manager_id = under.id)
         SELECT name FROM under''', 'Start with the people whose manager is Ari (id 2), then add the people whose manager is already in the list.'),
    )),
    EX('sqlan-ex-window', 'Write lag() yourself', 'py',
       'A window function is a loop with a memory. Write `changes(rows)`: rows are `(device, day, value)` in any order. Return `(device, day, change)` sorted by device and day, where change is the difference from the same device’s previous day, or `None` for its first.',
       '''
       def changes(rows):
           last, out = {}, []
           for device, day, value in sorted(rows):
               out.append((device, day, value - last[device] if device in last else None))
               last[device] = value
           return out
       ''',
       hints=['`lag()` needs rows in partition order; tuples sort by device, then by day.', 'Each row may look at its predecessor in the same partition, like the `change` column in the latency example.'],
       starter='def changes(rows):\n    return []',
       check='assert changes([("b",1,5),("a",2,9),("a",1,4)]) == [("a",1,None),("a",2,5),("b",1,None)]\nassert changes([]) == []\nassert changes([("a",1,3),("a",2,3)])[1][2] == 0',
       why='One dictionary entry per device is all the memory that is needed, because the rows arrive in order. The database works in the same way, which is why a window function is usually cheaper than joining the table with itself.'),
    EX('sqlan-ex-fanout', 'Summarise before you join', 'py',
       'Outages are `(device, minutes)` pairs and tickets are `(device, ticket_id)` pairs. Joining both tables directly multiplies rows. Write `totals(outages, tickets)`: return a sorted list of `(device, total_minutes, ticket_count)` with each minute and ticket counted once.',
       '''
       def totals(outages, tickets):
           minutes, counts = {}, {}
           for device, m in outages:
               minutes[device] = minutes.get(device, 0) + m
           for device, _ in tickets:
               counts[device] = counts.get(device, 0) + 1
           return [(d, minutes.get(d, 0), counts.get(d, 0)) for d in sorted(set(minutes) | set(counts))]
       ''',
       hints=['Add up outages and tickets in two separate passes first.', 'Outer join the summaries: a device may appear in only one of the lists.'],
       starter='def totals(outages, tickets):\n    return [(d, sum(m for dev, m in outages if dev == d), sum(1 for dev, _ in tickets if dev == d)) for d in {d for d, _ in outages}]',
       check='assert totals([(1,10),(1,20),(2,5)], [(1,101),(1,102),(2,201)]) == [(1,30,2),(2,5,1)]\nassert totals([], [(3,1)]) == [(3,0,1)]\nassert totals([(4,7)], []) == [(4,7,0)]',
       why='Two “many” sides joined through the same “one” multiply every row. Each table must reach “one row per device” before they meet.'),
    EX('sqlan-ex-latest', 'The newest ticket of each device', 'py',
       'Tickets are `(device, ticket_id, opened)` tuples; `opened` sorts correctly as text. Write `newest(tickets)`: return `(device, ticket_id)` for the newest ticket of each device, sorted by device.',
       '''
       def newest(tickets):
           best = {}
           for device, ticket_id, opened in tickets:
               if device not in best or opened > best[device][0]:
                   best[device] = (opened, ticket_id)
           return sorted((device, best[device][1]) for device in best)
       ''',
       hints=['One row per device, like the `row_number` example with `n = 1`.', 'Sort the result by device at the end.'],
       starter='def newest(tickets):\n    return sorted((d, t) for d, t, _ in tickets)',
       check='assert newest([(2,"b","2026-03-02"),(1,"a","2026-03-01"),(1,"c","2026-03-03")]) == [(1,"c"),(2,"b")]\nassert newest([]) == []\nassert newest([(5,"x","2026-01-01"),(5,"y","2026-01-01")])[0][1] in ("x","y")',
       why='This is `row_number() OVER (PARTITION BY device ORDER BY opened DESC)` with `n = 1`, without SQL’s rule that `WHERE` runs before windows.'),
    EX('sqlan-ex-pivot', 'Turn kinds into columns', 'py',
       'Devices are `(site, kind)` pairs where `kind` is `router`, `switch` or `ap`. Write `by_site(devices)`: return a sorted list of `(site, routers, switches, aps)` counts.',
       '''
       def by_site(devices):
           counts = {}
           for site, kind in devices:
               row = counts.setdefault(site, {"router": 0, "switch": 0, "ap": 0})
               row[kind] += 1
           return sorted((site, row["router"], row["switch"], row["ap"]) for site, row in counts.items())
       ''',
       hints=['A dictionary keyed by site is the GROUP BY.', 'Count each kind inside that site’s row.'],
       starter='def by_site(devices):\n    return []',
       check='assert by_site([("East","router"),("East","switch"),("East","router"),("West","ap")]) == [("East",2,1,0),("West",0,0,1)]\nassert by_site([]) == []',
       why='This is the pivot with `FILTER (WHERE kind = …)` from earlier in the chapter: each kind becomes its own column in the result.'),
    CHECK('sqlan-check', 'Check your understanding',
          Q('A device has 2 outages and 4 tickets. How many rows does joining it to both tables give?', [('8', True), ('6', False), ('4', False)], 'Every outage pairs with every ticket. Sums over either table are then too large.'),
          Q('What does a window function do that GROUP BY does not?', [('Keeps every row while computing across several', True), ('Runs faster', False), ('Removes duplicates', False)], 'The rows stay; each gets a value computed from the rows its window can see.'),
          Q('You need the days on which nothing was recorded. What must the query start from?', [('A list of all days', True), ('The readings table', False)], 'A row that does not exist cannot be selected. Generate the calendar, then left join.'),
          Q('Why can `WHERE n = 1` not stand beside the `row_number()` that defines n?', [('WHERE is evaluated before window functions', True), ('row_number is not deterministic', False)], 'Wrap the query, or use `QUALIFY` in databases that have it, such as DuckDB.')),
    H2('See it for real: DuckDB on your own files', 'real'),
    P('**SQLite** is made for many small reads and writes: one row by its key, one row changed. **DuckDB** is made for the opposite: a few questions, each over millions of rows and a handful of columns. It is also a single program without a server, and it reads CSV, JSON and Parquet files as if they were tables. The commands below were run with DuckDB 2.0.1 on this chapter’s readings, exported as CSV.'),
    SH('''
    brew install duckdb
    cd ~/lab
    duckdb          # a prompt; .quit leaves it
    '''),
    CODE('sql', '''
    -- a file name is a table name
    SELECT column_name, column_type, null_percentage FROM (SUMMARIZE 'readings.csv');
    ''', out='''
    ┌─────────────┬─────────────┬─────────────────┐
    │ column_name │ column_type │ null_percentage │
    ├─────────────┼─────────────┼─────────────────┤
    │ device_id   │ BIGINT      │            0.00 │
    │ taken_at    │ TIMESTAMP   │            0.00 │
    │ latency_ms  │ DOUBLE      │            0.45 │
    │ lost        │ BIGINT      │            0.00 │
    └─────────────┴─────────────┴─────────────────┘
    '''),
    P('It looked at the text and decided that `taken_at` holds times. Check that guess on every new file: a column of postcodes that starts with a zero is not a number.'),
    CODE('sql', '''
    -- QUALIFY filters on a window, so no outer query is needed
    SELECT device_id, taken_at, latency_ms FROM 'readings.csv'
    QUALIFY row_number() OVER (PARTITION BY device_id ORDER BY latency_ms DESC) = 1
    ORDER BY latency_ms DESC LIMIT 3;
    ''', out='''
    ┌───────────┬─────────────────────┬────────────┐
    │ device_id │      taken_at       │ latency_ms │
    ├───────────┼─────────────────────┼────────────┤
    │         8 │ 2026-03-13 10:00:00 │       34.1 │
    │        10 │ 2026-03-03 14:00:00 │       30.8 │
    │         7 │ 2026-03-12 09:00:00 │       28.6 │
    └───────────┴─────────────────────┴────────────┘
    '''),
    CODE('sql', '''
    -- the last reading at or before each outage: an “as of” join
    SELECT o.device_id, o.started, r.taken_at, r.latency_ms
    FROM 'outages.csv' o
    ASOF JOIN 'readings.csv' r ON o.device_id = r.device_id AND o.started >= r.taken_at
    ORDER BY o.id LIMIT 3;

    -- write the readings as Parquet: columns, compressed, with types
    COPY (SELECT * FROM 'readings.csv' ORDER BY device_id, taken_at) TO 'readings.parquet';
    ''', out='''
    ┌───────────┬─────────────────────┬─────────────────────┬────────────┐
    │ device_id │       started       │      taken_at       │ latency_ms │
    ├───────────┼─────────────────────┼─────────────────────┼────────────┤
    │         7 │ 2026-03-06 04:00:00 │ 2026-03-06 03:00:00 │       18.3 │
    │         8 │ 2026-03-11 02:10:00 │ 2026-03-11 02:00:00 │       19.6 │
    │         8 │ 2026-03-12 14:25:00 │ 2026-03-12 14:00:00 │       28.7 │
    └───────────┴─────────────────────┴─────────────────────┴────────────┘
    '''),
    P('The CSV was 90 KB and the Parquet file 10 KB, with the same rows. The next chapter explains why storing columns together does that. Other shortcuts worth knowing: `GROUP BY ALL`, `PIVOT … ON kind USING sum(price)`, and `FROM \'*.csv\'` for a whole folder. The [DuckDB SQL introduction](https://duckdb.org/docs/current/sql/introduction) takes about an hour.'),
    H2('Key terms and what comes next', 'glossary-and-next-steps'),
    P('Next: [Inside a Database](#db-engine) opens the engine and shows why one of these queries takes a millisecond and another a minute.'),
]

CHAPTER = chapter('sql-analytics', 'SQL for Analysis: Joins, Windows and Time',
                  'Answer a real complaint with SQL that runs in this page, then with DuckDB on your own files.', 'sql', 125,
                  ['Name the grain of a table and join without counting twice', 'Compare rows with window functions', 'Find gaps, walk hierarchies and compute percentiles', 'Query CSV and Parquet files with DuckDB'],
                  blocks, [('grain', 'what one row of a table or result stands for'),
                           ('fan-out', 'the multiplication of rows when two “many” tables are joined through the same “one”'),
                           ('CTE', 'a named result inside one SQL statement, introduced by WITH'),
                           ('recursive CTE', 'a CTE that reads its own rows until a step adds nothing'),
                           ('as-of join', 'a join to the latest row at or before a given time'),
                           ('Parquet', 'a compressed file format that stores tables column by column')],
                  part='data', file='28.021-analytics.gm',
                  needs=['sql', 'net-reach', 'structures'],
                  summary=[
                      'Name the grain before you write the query: one row of the result is one device, one site, or one device on one day.',
                      'Joining two “many” tables through the same “one” multiplies rows. Summarise each table to the right grain before the join.',
                      'A window function keeps every row. Number the rows of a group, keep the first, and you have the latest of each.',
                      'A missing row is invisible until you generate the hours or days that should exist and left-join the readings.',
                      'Store times as ISO 8601 in UTC. A percentile needs a named rule, because rounding the rank up or down can pick different readings.',
                  ])
