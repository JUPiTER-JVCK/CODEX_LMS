from more import *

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
    P('You can also do it right here. This box is a real SQLite that runs in the page, and it already holds these tables. Nothing you do in it can break anything: **Reset** brings everything back.'),
    SQL('SELECT * FROM devices;', title='The fixture, in the page', db='campus',
        about='Open a table to see its columns. Try the rejected write from above as well, and read the message.'),
    H2('How a table grows out of a question', 'functional-dependencies'),
    P('The site manager now wants a history of inspections. A first attempt adds `inspected_on` and `inspector` to each device. That makes it easy to display the latest inspection. What happens when a second person inspects the same device next month? Overwriting the columns destroys the first visit. Adding another pair of columns postpones the same problem until the third visit.'),
    P('Try a row for each visit. Begin with a rule that one device can receive at most one inspection each day. The pair of device ID and inspection date now identifies a visit. Write several records and deliberately repeat a device and an inspector.'),
    TABLE(['Device', 'Date', 'Kind', 'Inspector ID', 'Inspector name', 'Finding'], [
        ['11', '3 May', 'Router', '7', 'Ari', 'Pass'],
        ['11', '7 May', 'Router', '9', 'Sam', 'Repair'],
        ['12', '7 May', 'Switch', '7', 'Ari', 'Pass'],
    ]),
    P('Cover the date column. Knowing device 11 still tells us the kind, but it no longer identifies a particular finding. Kind depends on only part of our proposed key. Keeping it in the device table saves us from fixing the same misspelling across years of inspections. This is the motivation behind second normal form.'),
    H3('What if Ari changes their name?'),
    P('Inspector 7 supplies another relationship. A visit tells us which inspector attended, and the inspector ID tells us their current name. Store that current name once in an inspectors table. The inspection then needs the inspector ID, date, device ID and finding. A join can assemble the display. Removing this indirect dependency is an example of moving towards third normal form.'),
    P('Ask a historian the same question and you may get a different design. If the document must preserve the name as printed on the day, that historical label is a fact about the inspection. Replacing it with today’s name would alter the record. The distinction follows from the meaning of the field.'),
    P('Finally allow two visits on the same day. Our pair no longer identifies a visit. Give each inspection its own key and record the actual time. A sample of three rows can disprove a proposed rule, but only the people who understand the process can tell you whether future rows must obey it.'),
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
    H2('Follow a missing site through a query', 'outer-filter'),
    P('Return to the original East and West fixture, or to [the box with it](#sql/model) above. We want one row per site showing the number of devices with capacity at least ten. Start on paper. East has a router with eight and a switch with twelve. West has no assigned devices. The spare has no site. Write `East 1` and `West 0` on a slip of paper before trying this query.'),
    CODE('sql', '''
    SELECT s.name, COUNT(d.id) AS large_devices
    FROM sites AS s
    LEFT JOIN devices AS d ON d.site_id = s.id
    WHERE d.capacity >= 10
    GROUP BY s.id, s.name
    ORDER BY s.name;
    '''),
    P('Only East appears. Reason about the logical stages independently of the order the database engine chooses to perform the work. The join first gives East two matches. For West it supplies a row with empty device columns represented by NULL. The WHERE condition keeps only rows for which the comparison is true. Eight fails, twelve succeeds and an unknown capacity produces unknown. The row that was keeping West alive disappears before grouping.'),
    CODE('sql', '''
    SELECT s.name, COUNT(d.id) AS large_devices
    FROM sites AS s
    LEFT JOIN devices AS d
      ON d.site_id = s.id AND d.capacity >= 10
    GROUP BY s.id, s.name
    ORDER BY s.name;
    '''),
    P('Now the capacity condition participates in deciding which devices count as matches. Whenever a site has no qualifying match, the outer join supplies the missing side. Counting non-null device IDs gives zero for West. Replace `COUNT(d.id)` with `COUNT(*)` and West shows one because the placeholder is still a row.'),
    H3('A tempting repair that fails'),
    P('Could we leave the first query alone and add `OR d.id IS NULL` to its filter? Try raising the threshold to twenty. East has real matches in the unfiltered join, so it receives no placeholder. Both real rows fail the higher threshold and East vanishes. The corrected join keeps both sites. A good test fixture includes a site with devices where none qualify as well as a site with no devices at all.'),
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
    SQL('''
    WITH readings(site, day, n) AS (
      VALUES ('East',1,3), ('East',2,5), ('East',3,2),
             ('West',1,7), ('West',2,4)
    )
    SELECT site, day, n,
           SUM(n) OVER (PARTITION BY site ORDER BY day
                        ROWS BETWEEN 1 PRECEDING AND CURRENT ROW) AS recent
    FROM readings ORDER BY site, day;
    ''', title='Move the frame', db='campus', about='Replace `1 PRECEDING` by `UNBOUNDED PRECEDING`, then remove `PARTITION BY site`. Predict each result before you press Run.'),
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
    H2('Why the order of columns in an index matters', 'index-order'),
    P('Picture a printed directory arranged first by site and then by device kind. All entries for East occupy one continuous section. Within East the routers sit together. How many sections would you have to inspect to find every router across the country? An ordering that is convenient for one question can be surprisingly awkward for another.'),
    P("An ordinary multi-column B-tree index follows this principle. A search uses comparisons to locate a starting point and can then walk through adjacent entries. With an index on `(site_id, kind)`, the condition `site_id = 1 AND kind = 'Router'` identifies a narrow range. Asking for everything at site one still identifies a single range. Asking for routers alone can leave many separate ranges to visit."),
    CODE('sql', '''
    CREATE INDEX devices_site_kind ON devices(site_id, kind);
    EXPLAIN QUERY PLAN
    SELECT kind FROM devices WHERE site_id = 1 ORDER BY kind;
    EXPLAIN QUERY PLAN
    SELECT site_id FROM devices WHERE kind = 'Router';
    '''),
    P('For the first query the engine may already encounter matching kinds in the requested order. That can save a separate sorting step. In the second query a scan of the index may still be attractive because it contains all the values the query needs. Some planners can also jump between groups when the leading column has many repeated values. Inspect the actual plan before inferring the cost from the spelling of the query.'),
    P('Three devices make an excellent example for checking which rows a query returns and a poor benchmark for a national inventory. With so few rows a scan may be cheaper than extra navigation. At larger sizes the distribution matters too. A query for a site owning almost every device has little to skip.'),
    P('Each new index takes space and creates additional work when an indexed value changes. Keep a short list of frequent questions, compare their plans on representative data and measure write costs as well. The best order follows the searches people perform, even when that order differs from the order of the columns in the table.'),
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
    H2('Two people try to claim the last port', 'conditional-write'),
    P('Imagine a shared equipment desk that tracks remaining network ports separately from device capacity. A display shows one free port. Two technicians click Reserve almost simultaneously. Each program reads one, subtracts one and writes zero. The final number looks sensible. Two people have nevertheless received confirmation for the same port.'),
    P('The error comes from separating the decision from the change. Each program treated an earlier observation as a promise about a later moment. Let the database test availability as part of the write. Here is a small experiment for the SQLite prompt. Use a fresh in-memory session so the example starts in a known state.'),
    CODE('sql', '''
    CREATE TABLE desk (
      id INTEGER PRIMARY KEY,
      free INTEGER NOT NULL CHECK (free >= 0)
    );
    INSERT INTO desk VALUES (1, 1);
    UPDATE desk SET free = free - 1 WHERE id = 1 AND free > 0;
    SELECT changes();
    UPDATE desk SET free = free - 1 WHERE id = 1 AND free > 0;
    SELECT changes();
    '''),
    P('The first update matches a row and reports one change. The second sees zero free ports and reports none. Notice that both statements are valid SQL. Receiving no database error is insufficient evidence of a successful reservation. Check the affected row count immediately and distinguish an unavailable desk from an unknown ID if the caller needs that distinction.'),
    SQL('''
    UPDATE desk SET free = free - 1 WHERE id = 1 AND free > 0;
    SELECT changes() AS changed, free FROM desk;
    ''', title='Claim the last port twice', db='campus', setup='''
    CREATE TABLE desk (id INTEGER PRIMARY KEY, free INTEGER NOT NULL CHECK (free >= 0));
    INSERT INTO desk VALUES (1, 1);
    ''', about='Press Run twice. The first person gets the port. What does the second one see? Then reset, remove `AND free > 0` and try again. The rule in the table is the last line of defence.'),
    H3('Where does the receipt fit?'),
    P('A reservation also needs a record naming the technician. Put the conditional update and the insertion of that receipt in one transaction. If the update changes no rows, abandon the attempt. If writing the receipt fails, roll back the decrement. Confirm to the technician only after the transaction commits successfully.'),
    P('This sequential rehearsal illustrates the condition each successful writer needs to satisfy. With real concurrent connections a writer may have to wait or receive a busy or transaction conflict error. Handle that outcome separately from “no ports available”. Restarting a failed transaction requires fresh observations. Reusing the original displayed count would bring back the very assumption we set out to remove.'),
    H2('Practice', 'practice'),
    SQL('SELECT * FROM inspections;', title='Six questions about the campus', db='campus',
        about='The tables are those of the chapter, with the inspections in a table of their own. Any query that returns the same rows counts as correct. Column names do not matter.', tasks=[
        ('Every site with the number of its devices. West has none and must appear all the same.',
         'SELECT s.name, COUNT(d.id) FROM sites AS s LEFT JOIN devices AS d ON d.site_id = s.id GROUP BY s.id;',
         'Start from the table whose rows must all survive. `COUNT(*)` would count the empty partner of West as one.'),
        ('Every site with the number of its devices that have a capacity of at least ten.',
         'SELECT s.name, COUNT(d.id) FROM sites AS s LEFT JOIN devices AS d ON d.site_id = s.id AND d.capacity >= 10 GROUP BY s.id;',
         'Where does the condition belong, into `ON` or into `WHERE`? One of the two makes West disappear.'),
        ('The kind of every device that nobody has ever inspected.',
         'SELECT d.kind FROM devices AS d LEFT JOIN inspections AS i ON i.device_id = d.id WHERE i.device_id IS NULL;',
         'Join all inspections to the devices and keep the rows without a partner. `NOT EXISTS` works as well.'),
        ('Each inspector by name with the number of visits, the busiest first.',
         'SELECT p.name, COUNT(*) AS visits FROM inspections AS i JOIN inspectors AS p ON p.id = i.inspector_id GROUP BY p.id ORDER BY visits DESC;',
         'Group by the ID and not by the name. Two people may be called Ari.', True),
        ('For every inspected device the **latest** visit: kind, day, name of the inspector, finding.',
         '''
         SELECT d.kind, i.day, p.name, i.finding
         FROM inspections AS i
         JOIN devices AS d ON d.id = i.device_id
         JOIN inspectors AS p ON p.id = i.inspector_id
         WHERE i.day = (SELECT MAX(day) FROM inspections WHERE device_id = i.device_id);
         ''',
         'First find the latest day of each device. A subquery in `WHERE` can do that, or `ROW_NUMBER()`.'),
        ('Move the spare to West, but only if it is still unassigned. Then show ID and site of all devices.',
         'UPDATE devices SET site_id = 2 WHERE id = 13 AND site_id IS NULL;\nSELECT id, site_id FROM devices;',
         'Two statements, separated by a semicolon. The result of the last one is compared.'),
    ]),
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
       check='assert recent([("E",3),("E",5),("E",2),("W",7),("W",4)]) == [3,8,7,7,11]\nassert recent([]) == []\nassert recent([("A",0),("B",2)]) == [0,2]',
       hints=['Go through the rows with `enumerate` and look at the row before: `rows[i-1]`.', 'Add the previous count only if there is one and it belongs to the same site.'],
       why='This is `ROWS BETWEEN 1 PRECEDING AND CURRENT ROW` with `PARTITION BY site`. Use the count from the input and not from your result, otherwise the window grows to the whole past.'),
    EX('sql-ex-null', 'Distinguish an empty sum from zero', 'py',
       'Model SQL SUM for a list of numbers and None. Return None when there is no known value.',
       '''
       def sql_sum(values):
           known = [value for value in values if value is not None]
           return sum(known) if known else None
       ''',
       starter='def sql_sum(values):\n    return sum(x for x in values if x is not None)',
       check='assert sql_sum([]) is None\nassert sql_sum([None,None]) is None\nassert sql_sum([0,None]) == 0\nassert sql_sum([3,None,2]) == 5',
       hints=['Collect the values that are not `None` first.', '`if value` would throw away zeros as well. Compare with `is not None`.'],
       why='“Nobody counted” and “somebody counted zero” are different facts. SQL keeps them apart, and a report that shows 0 for both has lost one of them.'),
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
       check='assert left_join([(1, "a"), (None, "b"), (2,"c")], [(1, "x"), (1, "y"), (None,"z")]) == [("a","x"),("a","y"),("b",None),("c",None)]',
       hints=['For each left row collect the matching right values in a list.', 'If the list is empty, use `[None]` instead. Then one row comes out in any case.'],
       why='A `None` key matches nothing, not even another `None`, because two unknown things are not known to be equal. That is SQL’s rule, and it is the reason why rows disappear from inner joins.'),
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
    P('Next: [SQL for Analysis](#sql-analytics) asks harder questions with the same language: running totals, gaps in time, the best three per group. After it, two chapters open the database itself. If you would rather go on with Python, continue with [exploratory analysis](#datascience).'),
]

CHAPTER = chapter('sql', 'SQL and Relational Databases',
                  'Model related records, query them and protect writes.', 'csv', 110,
                  ['Design a schema and constraints', 'Read joins, aggregates and a query plan', 'Use parameters and transactions'],
                  blocks, [('window frame', 'the subset of a partition used for a window calculation at the current row'),
                           ('covering index', 'an index holding all values needed from a table for a query'),
                           ('aggregate', 'a function that summarises a set of values, such as COUNT or SUM'),
                           ('foreign key', 'a constraint that references a key in another row'),
                           ('window function', 'a calculation over related rows that retains each row'),
                           ('transaction', 'a unit of work that commits or rolls back together')],
                  part='data', file='28.02-sql.gm')
