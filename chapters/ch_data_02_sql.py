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
    H2('Read the query plan', 'plans'),
    P('''An index usually stores ordered keys in a B-tree. A seek can avoid inspecting most rows when only a few match, while a full scan can be cheaper when most rows match. An index increases write and storage costs. Compare EXPLAIN QUERY PLAN in SQLite with and without the index and note SEARCH and SCAN. PostgreSQL has its own EXPLAIN output.'''),
    WIDGET('sqlbench'),
    H2('Write changes safely', 'transactions'),
    P('''INSERT adds rows, UPDATE changes matching rows and DELETE removes them. Preview the WHERE filter before using it in a write. A transaction groups related writes so they succeed or roll back together. ACID means atomicity, consistency with constraints, isolation from competing work and durability after commit. Engines expose different isolation levels.'''),
    P('''Bind user-supplied values through the driver’s parameter API. String concatenation can let input change a query’s structure; bound parameters carry values separately from the SQL text. Use a trusted allowlist for dynamic identifiers, which ordinary placeholders cannot represent. See [Web security](#hack-web) for the related defensive checks.'''),
    FILE('read.py', '''
    import sqlite3

    with sqlite3.connect("catalogue.db") as db:
        rows = db.execute("SELECT id, kind FROM devices WHERE site_id = ?", (7,)).fetchall()
        print(rows)
    '''),
    H2('Practice', 'practice'),
    RUN('''
    sites = {1: "East", 2: "West"}
    devices = [(3, 1), (4, 9)]
    print([(device, sites.get(site)) for device, site in devices])
    '''),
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
                  blocks, [('foreign key', 'a constraint that references a key in another row'),
                           ('window function', 'a calculation over related rows that retains each row'),
                           ('transaction', 'a unit of work that commits or rolls back together')],
                  part='data', file='28.02-sql.gm')
