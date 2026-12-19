from lib import *

blocks = [
    P("A device belongs to a site. Give each site a key and store that key with the device. SQL can join the records when you need the site name, while constraints protect that relationship when data changes."),
    CALLOUT('note', 'Build a small schema first', 'A device ID identifies one row. A site name can change without changing any device IDs or foreign keys.'),
    TABLE(['Concept', 'Question it answers', 'Example'], [
        ['Primary key', 'Which single row is this?', 'devices.id'],
        ['Foreign key', 'Which existing row does this reference?', 'devices.site_id → sites.id'],
        ['Constraint', 'What facts must remain true on write?', 'positive capacity or non-null name'],
        ['Index', 'How can the planner find matching rows?', 'devices(site_id)'],
    ]),
    H2('Model rows and constraints', 'model'),
    P('''First normal form keeps individual values in fields and repeated items in rows. Second normal form removes dependencies on only part of a composite key. Third normal form removes dependencies between non-key fields. Put a site’s address in sites instead of copying it into each device row. Use constraints such as NOT NULL, UNIQUE, CHECK and FOREIGN KEY to express what a valid write means.'''),
    FILE('schema.sql', '''
    CREATE TABLE sites (id INTEGER PRIMARY KEY, name TEXT NOT NULL UNIQUE);
    CREATE TABLE devices (
      id INTEGER PRIMARY KEY,
      site_id INTEGER REFERENCES sites(id),
      kind TEXT NOT NULL,
      capacity INTEGER CHECK (capacity >= 0)
    );
    CREATE INDEX devices_site ON devices(site_id);
    '''),
    H3('Give a row a precise meaning'),
    P('Start with a spreadsheet containing `East, Router, 8` and `East, Switch, 12`. If East moves, which rows store its address? If you remove the last device at West, how will you remember that West exists? Separating sites from devices lets each fact live at its own level.'),
    ASCII('''
    sites                       devices
    id  name                    id   site_id   kind     capacity
     1  East ────────────────┬─ 11      1      Router       8
                             └─ 12      1      Switch      12
     2  West                    13   NULL      Spare     NULL
    '''),
    P('Reproduce this fixture locally. In an empty directory save `schema.sql` from above, open `sqlite3 :memory:` and paste these lines at its prompt. The dot commands belong to the SQLite shell. The in-memory database disappears when you quit.'),
    TEXT('''
    .headers on
    .mode column
    PRAGMA foreign_keys = ON;
    .read schema.sql
    INSERT INTO sites VALUES (1, 'East'), (2, 'West');
    INSERT INTO devices VALUES
      (11, 1, 'Router', 8),
      (12, 1, 'Switch', 12),
      (13, NULL, 'Spare', NULL);
    '''),
    CALLOUT('tip', 'Try a rejected write', 'At that same prompt try `INSERT INTO devices VALUES (14, 99, \'Hub\', 4);`. With foreign keys enabled it fails because site 99 is missing. The spare succeeds because `site_id` allows NULL. Add `NOT NULL` to a fresh schema if every device must be assigned.'),
    H2('Select, join and aggregate', 'query'),
    P('''SELECT specifies result columns. WHERE filters input rows, DISTINCT removes duplicate results, ORDER BY sets their order and LIMIT caps the output. NULL introduces unknown in three-valued logic; use IS NULL instead of equality with NULL. COUNT(*) includes every row, while COUNT(column) excludes its nulls. Group with GROUP BY, aggregate with SUM and AVG, and filter aggregate groups with HAVING.'''),
    TABLE(['Join', 'Rows it keeps'], [
        ['INNER', 'Matching pairs only'],
        ['LEFT / RIGHT', 'Every row from the named preserved side, with NULL for an absent partner'],
        ['FULL', 'Matches and unmatched rows from both sides'],
        ['CROSS', 'Every pair'],
        ['Self-join', 'Two aliases for the same table, matched as separate inputs'],
    ]),
    WIDGET('sqljoin'),
    FILE('readings.sql', '''
    WITH active_sites AS (
      SELECT site_id, COUNT(*) AS devices
      FROM devices
      WHERE capacity > 0
      GROUP BY site_id
      HAVING COUNT(*) >= 2
    )
    SELECT s.name, a.devices, RANK() OVER (ORDER BY a.devices DESC) AS capacity_rank
    FROM active_sites a
    JOIN sites s ON s.id = a.site_id
    ORDER BY capacity_rank, s.name;
    '''),
    P('''A derived table or subquery supplies rows to another query. A CTE names a result inside one statement. Window functions such as ROW_NUMBER, RANK and SUM(...) OVER (...) calculate across related rows while keeping each row in the result. Use an explicit window order and tie-break if row order matters.'''),
    H3('Find the site with no routers'),
    P('Return a count for every site, including sites with no matching device. Start at `sites` so the left-hand side contains every site you promised to report. Use the local fixture above.'),
    CODE('sql', '''
    SELECT s.name, COUNT(*) AS pairs, COUNT(d.id) AS routers
    FROM sites AS s
    LEFT JOIN devices AS d
      ON d.site_id = s.id AND d.kind = 'Router'
    GROUP BY s.id, s.name
    ORDER BY s.name;
    '''),
    TABLE(['name', 'pairs', 'routers'], [['East', '1', '1'], ['West', '1', '0']]),
    P('For West the join produces one extended row whose device columns are NULL. `COUNT(*)` sees that row. `COUNT(d.id)` counts only present IDs. Move the kind condition from `ON` to a `WHERE` clause after the join. West vanishes because the comparison with NULL cannot pass the filter.'),
    ANAT('Reason about a grouped query', [
        ('FROM / JOIN', 'Form the input rows and matching pairs.'),
        ('WHERE', 'Keep individual rows whose condition is true.'),
        ('GROUP BY', 'Make one group for each distinct grouping key.'),
        ('HAVING', 'Filter groups, for example with `COUNT(d.id) = 0`.'),
        ('ORDER BY', 'Give results a repeatable order. Include a unique tie-breaker for paging.'),
    ]),
    P('This order is a way to reason about results. The query planner can rearrange physical work while preserving those results. Grouping also changes the unit of a row. Joining a device to three repair tickets and then summing device capacity can count the capacity three times. Aggregate tickets per device first.'),
    H2('Keep the rows and add a running total', 'windows'),
    P('A daily count is one observation. You want yesterday plus today beside each observation. In window terminology, the site chooses a partition, the day positions a row inside that partition and a frame chooses which neighbours contribute. Slide from the third row to the fourth. Does the last East reading follow you into West?'),
    WIDGET('sqlframe'),
    P('Run the following query in SQLite. The five results should read 3, 8, 7, 7 and 11 in the last column. Switch the start to `UNBOUNDED PRECEDING`. Only the third total changes.'),
    CODE('sql', '''
    WITH readings(site, day, n) AS (
      VALUES ('East',1,3), ('East',2,5), ('East',3,2),
             ('West',1,7), ('West',2,4)
    )
    SELECT site, day, n,
           SUM(n) OVER (PARTITION BY site ORDER BY day
                        ROWS BETWEEN 1 PRECEDING AND CURRENT ROW) AS recent
    FROM readings ORDER BY site, day;
    '''),
    P('`ROWS` counts physical rows in the specified order. If day two is missing, the previous reading might be a week old. A calendar requirement calls for an explicit date range or a complete calendar table. Decide how to handle two readings on the same day before choosing a tie-breaker.'),
    H2('Read the query plan', 'plans'),
    P('''An index usually stores ordered keys in a B-tree. A seek can avoid inspecting most rows when only a few match, while a full scan can be cheaper when most rows match. An index increases write and storage costs. Compare EXPLAIN QUERY PLAN in SQLite with and without the index and note SEARCH and SCAN. PostgreSQL has its own EXPLAIN output.'''),
    WIDGET('sqlbench'),
    H3('Why would a database ignore my index?'),
    P('Suppose the East site has three devices out of a million. Walking a tree of site keys and fetching three matching entries sounds promising. If East owns almost every device, the cost of looking up each row separately may exceed a single pass through the table. A scan on a tiny table is perfectly reasonable.'),
    CODE('sql', '''
    EXPLAIN QUERY PLAN
    SELECT kind FROM devices WHERE site_id = 1;

    CREATE INDEX site_kind ON devices(site_id, kind);
    EXPLAIN QUERY PLAN
    SELECT kind FROM devices WHERE site_id = 1;
    '''),
    P('In the local fixture, look for `COVERING INDEX` in the second plan. Both the key being searched and the field being returned are present in the index. Add `capacity` to the result columns. Which value would now require another lookup? The offline query lab above counts steps in a simplified model. Run these statements at the SQLite prompt to see your engine’s actual choice.'),
    H3('Track what an aggregate remembers'),
    P('SQL uses three-valued logic for missing information. Try predicting the three aggregates below before stepping through the code. A missing capacity still identifies a device. A capacity of zero is a measured value.'),
    STEP('COUNT(*), COUNT(capacity) and the sum of known capacities',
         '''
         rows = 0
         known = 0
         total = 0
         for value in [8, None, 0, 12]:
             rows += 1
             if value is not None:
                 known += 1
                 total += value
         print(rows, known, total)
         ''',
         '''
         let rows = 0;
         let known = 0;
         let total = 0;
         for (const value of [8, null, 0, 12]) {
             rows += 1;
             if (value !== null) {
                 known += 1;
                 total += value;
             }
         }
         console.log(rows, known, total);
         ''',
         {5: 'Every input row contributes to COUNT(*).',
          7: 'A present zero contributes to the divisor for AVG.',
          'end': 'AVG divides 20 by 3 known capacities. Dividing by 4 would impute a zero.'}),
    CALLOUT('gotcha', 'An empty sum', 'This accumulator starts at zero. SQL `SUM` returns NULL when there are no non-null inputs. Use `COALESCE(SUM(capacity), 0)` only when your report deliberately treats that case as zero.'),
    H2('Write changes safely', 'transactions'),
    P('''INSERT adds rows, UPDATE changes matching rows and DELETE removes them. Preview the WHERE filter before using it in a write. A transaction groups related writes so they succeed or roll back together. ACID means atomicity, consistency with constraints, isolation from competing work and durability after commit. Engines expose different isolation levels.'''),
    P('''Bind user-supplied values through the driver’s parameter API. String concatenation can let input change a query’s structure; bound parameters carry values separately from the SQL text. Use a trusted allowlist for dynamic identifiers, which ordinary placeholders cannot represent. See [Web security](#hack-web) for the related defensive checks.'''),
    FILE('read.py', '''
    import sqlite3

    with sqlite3.connect("catalogue.db") as db:
        rows = db.execute("SELECT id, kind FROM devices WHERE site_id = ?", (7,)).fetchall()
        print(rows)
    '''),
    H3('Rehearse an update and undo it'),
    CODE('sql', '''
    BEGIN;
    UPDATE devices SET site_id = 2 WHERE id = 13 AND site_id IS NULL;
    SELECT changes();
    SELECT id, site_id FROM devices WHERE id = 13;
    ROLLBACK;
    SELECT id, site_id IS NULL AS unassigned FROM devices WHERE id = 13;
    '''),
    P('The first check should report one changed row. Inside this transaction the spare belongs to West. After rollback its unassigned flag is 1. The extra condition in the update prevents this move from overwriting an assignment that has already happened. A real application should inspect the affected count before committing.'),
    P('Follow the null-extension rule in [SQLite SELECT](https://sqlite.org/lang_select.html) and compare the examples for `ROWS` and `RANGE` in [Window Functions](https://sqlite.org/windowfunctions.html). Predict which rows become peers if you order only by the site name.'),
    H2('Practice', 'practice'),
    RUN('''
    sites = {1: "East", 2: "West"}
    devices = [(3, 1), (4, 9)]
    print([(device, sites.get(site)) for device, site in devices])
    '''),
    EX('sql-ex-frame', 'Reproduce a two-row window', 'py',
       'Rows are (site, count) pairs ordered by site and then day. Return the sum of current and preceding counts for each row, restarting on a site change. Use only the current count at a partition boundary.',
       '''
       def recent(rows):
           result = []
           for i, (site, count) in enumerate(rows):
               if i and rows[i-1][0] == site:
                   count += rows[i-1][1]
               result.append(count)
           return result
       ''',
       starter='def recent(rows):\n    return []',
       check='assert recent([("E",3),("E",5),("E",2),("W",7),("W",4)]) == [3,8,7,7,11]\nassert recent([]) == []\nassert recent([("A",0),("B",2)]) == [0,2]'),
    EX('sql-ex-null', 'Distinguish an empty sum from zero', 'py',
       'Model SQL SUM for a list of numbers and None. Return None when there is no known value.',
       '''
       def sql_sum(values):
           known = [value for value in values if value is not None]
           return sum(known) if known else None
       ''',
       starter='def sql_sum(values):\n    return sum(x for x in values if x is not None)',
       check='assert sql_sum([]) is None\nassert sql_sum([None,None]) is None\nassert sql_sum([0,None]) == 0\nassert sql_sum([3,None,2]) == 5'),
    EX('sql-ex-left', 'Model a left join', 'py',
       'Given lists of (key, value) tuples, return (left value, right value) for every matching pair. Keep unmatched left rows with None, and treat None keys as unknown.',
       '''
       def left_join(left, right):
           output = []
           for key, value in left:
               matches = [other for k, other in right if key is not None and k == key]
               output.extend((value, other) for other in (matches or [None]))
           return output

       print(left_join([(1, "East"), (9, "Unknown")], [(1, "Router")]))
       ''',
       starter='def left_join(left, right):\n    return []',
       check='assert left_join([(1, "a"), (None, "b"), (2,"c")], [(1, "x"), (1, "y"), (None,"z")]) == [("a","x"),("a","y"),("b",None),("c",None)]'),
    CHECK('sql-check', 'Check your understanding',
          Q('How do you test for a NULL column?', [('= NULL', False), ('IS NULL', True)], 'Equality produces unknown when an operand is NULL.'),
          Q('Which filter sees grouped totals?', [('WHERE', False), ('HAVING', True)], 'HAVING filters groups after aggregation.'),
          Q('What does a left join keep?', [('Every left row', True), ('Only matching rows', False)], 'An unmatched left row has nulls for its missing partner.'),
          Q('Does an index always make a query faster?', [('Yes', False), ('The planner may prefer a scan', True)], 'A scan can be cheaper when most rows are needed.'),
          Q('Where do user values belong?', [('Bound parameters', True), ('String interpolation into SQL', False)], 'The driver passes them separately from the statement text.')),
    PROJECT('sql-project', 'Build a site inventory database', 'intermediate', 60, ['constraints', 'joins', 'query plan'],
            H3('Import the fixtures'), P('Create sites and devices, then load the cleaned [CSV](#csv) records. Try one intentionally invalid foreign key and check the outcome. Enable SQLite foreign keys on each connection.'),
            H3('Answer a reporting question'), P('Find every site including sites with zero devices, then rank sites by number of devices. Explain what NULL means in one result.'),
            H3('Measure a query'), P('Compare the plan with and without a site index. Verify that a parameterised read returns the same rows for the same typed site ID.')),
    H2('See it for real: SQLite and PostgreSQL', 'real'),
    SH('sqlite3 catalogue.db < schema.sql\nsqlite3 catalogue.db < readings.sql\npsql -d catalogue -f readings.sql'),
    P('Use SQLite’s sqlite3 driver or PostgreSQL drivers such as Psycopg for Python and node-postgres for Node. Parameter placeholder syntax is driver-specific. [SQLite query plans](https://sqlite.org/eqp.html) explains its output.'),
    H2('Glossary and next steps', 'glossary-and-next-steps'),
    P('Move from querying tables to [exploratory analysis](#datascience).'),
]

CHAPTER = chapter('sql', 'SQL and Relational Databases',
                  'Model related records, query them and protect writes.', 'csv', 90,
                  ['Design a schema and constraints', 'Read joins, aggregates and a query plan', 'Use parameters and transactions'],
                  blocks, [('window frame', 'the subset of a partition used for a window calculation at the current row'),
                           ('covering index', 'an index holding all values needed from a table for a query'),
                           ('aggregate', 'a function that summarises a set of values, such as COUNT or SUM'),
                           ('foreign key', 'a constraint that references a key in another row'),
                           ('window function', 'a calculation over related rows that retains each row'),
                           ('transaction', 'a unit of work that commits or rolls back together')],
                  part='data', file='28.02-sql.gm')
