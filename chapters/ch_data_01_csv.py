from lib import *

blocks = [
    P("A CSV row describes one record. Commas mark field boundaries until a field is quoted, in which case the same comma belongs to the value. Let a parser decide where a row ends before you infer what kinds of values its fields hold."),
    CALLOUT('tip', 'Keep parsing and cleaning distinct', 'A parser can correctly read an empty string. Your schema decides whether it means no value, zero, or a deliberate blank.'),
    TABLE(['Feature', 'Example', 'What to preserve'], [
        ['Quoted field', '"Hall, East"', 'The comma in the name'],
        ['Doubled quote', '"Unit ""A"""', 'The quote character'],
        ['Quoted newline', 'A note over two lines', 'One record containing both lines'],
        ['UTF-8 BOM', 'Bytes EF BB BF before the header', 'Decode with utf-8-sig when a BOM may be present'],
    ]),
    H2('Read rows with a grammar', 'grammar'),
    P('RFC 4180 describes comma-separated records, CRLF records and doubled quotes inside quoted fields. A CSV parser can accept LF as well. TSV and semicolon-separated exports use different delimiters; choose the dialect before parsing. Preserve embedded newlines by opening files with newline="" and passing the file directly to csv.DictReader.'),
    WIDGET('csvparse'),
    RUN('''
    import csv
    from io import StringIO

    source = StringIO('site,notes\\r\\n"Hall, East","Checked ""A""\\r\\nReady"\\r\\n', newline="")
    row = next(csv.DictReader(source))
    print(row["site"], row["notes"].splitlines())
    '''),
    H2('Clean and aggregate', 'clean'),
    P('''Read identifiers with leading zeroes as strings. Convert measured values only after deciding which units and missing-value spellings the source uses. An empty field, NA and null are ordinary strings until the schema assigns meaning. Record rejected rows instead of silently treating them as zero.'''),
    P('''A loop over DictReader processes one row at a time. A running total needs constant memory, while grouping needs one accumulator per key and a lookup join needs a retained side of the join. DictWriter quotes fields as needed; give it a fixed field list and write the header once.'''),
    FILE('summary.py', '''
    import csv
    from collections import defaultdict

    totals = defaultdict(int)
    with open("readings.csv", encoding="utf-8-sig", newline="") as stream:
        for row in csv.DictReader(stream):
            if row["count"] not in {"", "NA", "null"}:
                totals[row["site"]] += int(row["count"])
    with open("summary.csv", "w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=["site", "total"])
        writer.writeheader()
        writer.writerows({"site": site, "total": total} for site, total in sorted(totals.items()))
    '''),
    CALLOUT('warn', 'Exporting to a spreadsheet', 'Spreadsheet programs may interpret cells beginning with =, +, - or @ as formulas. For a human-facing spreadsheet export, treat untrusted text as text and neutralise formula prefixes under a documented policy. Keep the original data separately for machines. See [Web Studio](#httpclient/export).'),
    H2('Practice', 'practice'),
    EX('csv-ex-total', 'Group counts without losing missing values', 'py',
       'Parse the text with DictReader. Return sum by site for non-missing counts, skipping "", NA and null.',
       '''
       import csv
       import io

       def totals(text):
           sums = {}
           for row in csv.DictReader(io.StringIO(text, newline="")):
               if row["count"] not in {"", "NA", "null"}:
                   sums[row["site"]] = sums.get(row["site"], 0) + int(row["count"])
           return sums

       print(totals('site,count\\n"Hall, East",3\\n"Hall, East",2\\nWest,NA\\n'))
       ''',
       starter='def totals(text):\n    return {}',
       check='assert totals(\'site,count\\n"Hall, East",3\\n"Hall, East",2\\nWest,NA\\nNorth,0\\n\') == {"Hall, East":5, "North":0}'),
    CHECK('csv-check', 'Check your understanding',
          Q('Can a quoted field have a newline?', [('Yes', True), ('Only in TSV', False)], 'The record boundary is outside the quoted field.'),
          Q('How is a quote represented inside a quoted field?', [('A doubled quote', True), ('A tab', False)], 'RFC 4180 uses two quotes for one literal quote.'),
          Q('Where do you decide that NA is missing?', [('In the schema or cleaning rule', True), ('In the delimiter setting', False)], 'Parsing produces the original field, including its spelling.'),
          Q('What does a grouped total need in memory?', [('One accumulator per group', True), ('Every raw row', False)], 'A streaming sum updates the accumulator as each row arrives.'),
          Q('Why neutralise a leading = in untrusted text for spreadsheet export?', [('The spreadsheet may evaluate it', True), ('It always breaks the CSV parser', False)], 'The parser and the spreadsheet apply different rules.')),
    PROJECT('csv-project', 'Publish a clean readings summary', 'core', 45, ['CSV', 'schema', 'grouping'],
            H3('Design a fixture'), P('Make a CSV with three sites, quoted names, a quoted newline, a missing count and a leading-zero ID. Write the schema beside it.'),
            H3('Join and summarise'), P('Join each reading to a site lookup table by ID. Group the counts by site and record which rows were missing or rejected.'),
            H3('Check the export'), P('Read your output again with DictReader. Compare the totals and rejected rows with a hand calculation and test a spreadsheet-targeted text field.')),
    H2('See it for real: tools and formats', 'real'),
    P('Use cut or awk for a simple delimiter where quoting is excluded. Use Miller (mlr), csvkit or DuckDB for quoted CSV. JSONL handles nested records, SQLite supplies keys and transactions, and Parquet targets column-oriented analytics. Choose based on the next operation.'),
    SH('mlr --csv stats1 -a sum -f count -g site readings.csv\ncsvstat readings.csv'),
    P('[RFC 4180](https://www.rfc-editor.org/rfc/rfc4180) documents the record and field grammar.'),
    H2('Glossary and next steps', 'glossary-and-next-steps'),
    P('Return to [Python and the network](#py-net) for sources of text data. Continue to [SQL](#sql) to keep related tables in one database.'),
]

CHAPTER = chapter('csv', 'Working with CSV and Tabular Data',
                  'Read quoted records, validate a schema and summarise a table.', 'py-net', 65,
                  ['Parse quoted records', 'Distinguish empty and missing values', 'Stream an aggregate and export it'],
                  blocks, [('dialect', 'CSV choices such as delimiter, quotation and record ending'),
                           ('BOM', 'an optional byte marker at the start of some text exports'),
                           ('lookup join', 'matching a record to related data by key')],
                  part='data', file='28.01-csv.gm', level='core')
