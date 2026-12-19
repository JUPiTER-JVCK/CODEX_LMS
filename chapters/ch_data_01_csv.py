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
    H3('Why did three columns turn into four?'),
    P('Imagine a counter in a station. Each night it exports a station code, a hall name and a passenger count. A new station opens in “Hall, East”. The next morning the totals job reports a fourth column. Before fixing the file, reproduce the failure on one line.'),
    RUN('''
    import csv

    line = '007,"Hall, East",0'
    print(line.split(","))
    print(next(csv.reader([line])))
    ''', "['007', '\"Hall', ' East\"', '0']\n['007', 'Hall, East', '0']"),
    ANAT('What the parser sees', [
        ('007', 'Three characters in an identifier. Converting to an integer would discard two of them.'),
        (',', 'A separator outside a quoted field commits the current value.'),
        ('"Hall, East"', 'The quote at the field start changes how commas and newlines are read.'),
        (',0', 'The last value is the string “0”. The schema later decides it is a measured zero.'),
    ]),
    P('In the next record the hall name even includes a line feed. Read through unit eight. How many fields have finished? Keep advancing until the two neighbouring quotes. Decide how many quote characters will be stored before pressing the button.'),
    WIDGET('csvtrace'),
    P('Only the first field has finished by unit eight. The final record contains `07`, a two-line name with a quoted C, and `0`. A program reading one physical line at a time would need to carry the quoted state across the line break. Give the entire file iterator to the library and let it maintain that state.'),
    H3('Try another dialect'),
    P('In the inspector below, switch the delimiter to semicolon without editing the text. The quoted name is still followed by a comma, which is illegal after the closing quote in this dialect. Replace the contents with the sample below. Notice that one row has a decimal comma.'),
    TEXT('''
    station;fare;currency
    007;2,50;EUR
    014;0,00;EUR
    '''),
    WIDGET('csvparse'),
    RUN('''
    import csv
    from io import StringIO

    source = StringIO('site,notes\\r\\n"Hall, East","Checked ""A""\\r\\nReady"\\r\\n', newline="")
    row = next(csv.DictReader(source))
    print(row["site"], row["notes"].splitlines())
    '''),
    H2('Find the bad record before importing', 'audit'),
    P('Read the header once. If two columns have the same name, a dictionary has only one slot for them. Check names and widths before converting rows to dictionaries. Even strict quoting checks allow different numbers of fields on successive records.'),
    RUN(r'''
    import csv, io

    data = 'id,note,count\n007,"first\nfloor",4\n014,closed\n018,open,3,old\n'
    reader = csv.reader(io.StringIO(data, newline=""), strict=True)
    names = next(reader)
    assert len(names) == len(set(names))
    for record, row in enumerate(reader, start=2):
        status = "ok" if len(row) == len(names) else "wrong width"
        print(record, "ends on line", reader.line_num, status)
    ''', '2 ends on line 3 ok\n3 ends on line 4 wrong width\n4 ends on line 5 wrong width'),
    P('Record two spans two lines. Rows three and four now need a decision. Could the producer have omitted a trailing comma for a blank count? Could `old` be a new status column? Keep the original row with the reason it was set aside. Padding or truncating would erase evidence of a schema change.'),
    TABLE(['Symptom', 'Test on the original file', 'Decision to record'], [
        ['First key appears as `\\ufeffid`', 'Inspect the first three bytes for a UTF-8 signature', 'Decode with `utf-8-sig` when appropriate'],
        ['Every row has one long field', 'Inspect a quoted row and the delimiter', 'Save the selected dialect with the import'],
        ['Duplicate column name', 'Compare the header length with its set of names', 'Request distinct headings before mapping fields'],
        ['One station dominates the total', 'Check IDs, time range and duplicate exports', 'Choose a key such as station plus date'],
    ]),
    H2('Clean and aggregate', 'clean'),
    P('''Read identifiers with leading zeroes as strings. Convert measured values only after deciding which units and missing-value spellings the source uses. An empty field, NA and null are ordinary strings until the schema assigns meaning. Record rejected rows instead of silently treating them as zero.'''),
    P('''A loop over DictReader processes one row at a time. A running total needs constant memory, while grouping needs one accumulator per key and a lookup join needs a retained side of the join. DictWriter quotes fields as needed; give it a fixed field list and write the header once.'''),
    H3('Reconcile an import with the original'),
    P('An import log says “2 records processed”. Could the remaining rows have been missing, rejected or silently lost? Count each outcome separately. Step through these already-parsed fields. Watch what happens on the zero and the negative reading.'),
    STEP('Keep a receipt for each input',
         '''
         accepted = 0
         missing = 0
         rejected = 0
         for field in ["0", "", "-1", "6"]:
             if field == "":
                 missing += 1
             elif int(field) < 0:
                 rejected += 1
             else:
                 accepted += 1
         print(accepted, missing, rejected)
         ''',
         '''
         let accepted = 0;
         let missing = 0;
         let rejected = 0;
         for (const field of ["0", "", "-1", "6"]) {
             if (field === "") {
                 missing += 1;
             } else if (Number(field) < 0) {
                 rejected += 1;
             } else {
                 accepted += 1;
             }
         }
         console.log(accepted, missing, rejected);
         ''',
         {5: 'Look for the missing marker before numeric conversion.',
          8: 'Negative passenger counts are outside this schema.',
          10: 'Zero is a measurement and contributes one accepted row.',
          'end': 'Two accepted, one missing, one rejected. All four records are accounted for.'}),
    P('Here every non-empty field is an integer string. A real import must also handle a label like `closed` without losing the whole batch. Save this validated subset as `readings.csv` next to the summary program. Predict the two totals and decide whether a site with only missing counts should appear.'),
    FILE('readings.csv', '''
    site,count
    "Hall, East",3
    North,0
    "Hall, East",2
    West,NA
    '''),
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
    P('Run `python3 summary.py` in the same directory. The file should contain a header followed by `"Hall, East",5` and `North,0`. West disappears because the first addition creates a group. To include all sites, initialise the group before the missing-value test and record the number of observations separately.'),
    CALLOUT('warn', 'Exporting to a spreadsheet', 'Spreadsheet programs may interpret cells beginning with =, +, - or @ as formulas. For a human-facing spreadsheet export, treat untrusted text as text and neutralise formula prefixes under a documented policy. Keep the original data separately for machines. See [Web Studio](#httpclient/export).'),
    H2('Prove an export can be read back', 'roundtrip'),
    P('A good round-trip test includes the characters you are most likely to mishandle. Use the same dialect on both sides and compare the parsed fields. Two writers can choose different quoting styles while preserving every value.'),
    RUN(r'''
    import csv, io

    records = [["007", "Hall, East", "0"], ["014", 'Door "B"\nclosed', ""]]
    stream = io.StringIO(newline="")
    csv.writer(stream).writerows(records)
    print(stream.getvalue().count("\n"), "line feeds")
    stream.seek(0)
    rows = list(csv.reader(stream))
    print(len(rows), "records")
    print(rows == records)
    ''', '3 line feeds\n2 records\nTrue'),
    P('Replace the last empty string with Python `None`. The default writer also serialises that as an empty field. Reading the text back cannot tell those cases apart. Agree on a missing marker that cannot be confused with a real value, or carry a separate flag.'),
    H3('Audit the denominator'),
    RUN('''
    observations = ["0", "6", "NA", "3"]
    valid = [int(x) for x in observations if x != "NA"]
    print(sum(valid), "passengers")
    print(len(valid), "observed periods of", len(observations))
    print(sum(valid) / len(valid), "per observed period")
    ''', '9 passengers\n3 observed periods of 4\n3.0 per observed period'),
    P('Dividing by all four periods gives 2.25, which silently assumes zero passengers during the missing interval. Discarding the measured zero gives 4.5. Report the coverage with the mean, especially when counters fail during busy periods. See [Exploratory Analysis](#datascience) for how the mix of observed groups can change a conclusion.'),
    H2('Practice', 'practice'),
    EX('csv-ex-width', 'Locate malformed logical records', 'py',
       'Return the one-based record numbers whose field count differs from the header. The header is record one. A quoted newline stays inside its field. An empty file has no errors.',
       '''
       import csv, io

       def mismatches(text):
           rows = csv.reader(io.StringIO(text, newline=""))
           header = next(rows, [])
           return [i for i, row in enumerate(rows, 2) if len(row) != len(header)]
       ''',
       starter='def mismatches(text):\n    return []',
       check=r'''
       assert mismatches('a,b\n"x,y",z\n"two\nlines",x\nbad\n') == [4]
       assert mismatches("x,y\n1,2,3\n4,\n5") == [2,4]
       assert mismatches("") == []
       '''),
    EX('csv-ex-classify', 'Classify a passenger count', 'py',
       'Return "missing" for an empty field or NA, "ok" for one or more ASCII digits, and "reject" otherwise. Do not silently trim spaces or accept a sign.',
       '''
       def classify(field):
           if field in ("", "NA"):
               return "missing"
           return "ok" if field.isascii() and field.isdigit() else "reject"
       ''',
       starter='def classify(field):\n    return "ok"',
       check='assert all(classify(x) == "ok" for x in ("0","007"))\nassert all(classify(x) == "missing" for x in ("","NA"))\nassert all(classify(x) == "reject" for x in (" 1","-2","closed","٣"))'),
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
    P('In the [Python csv reference](https://docs.python.org/3/library/csv.html) compare `DictReader.restkey` and `restval` with the width check. Try both with a short row and an extra field. Check the footnote on `newline=""` before porting the import between operating systems.'),
    H2('Glossary and next steps', 'glossary-and-next-steps'),
    P('Return to [Python and the network](#py-net) for sources of text data. Continue to [SQL](#sql) to keep related tables in one database.'),
]

CHAPTER = chapter('csv', 'Working with CSV and Tabular Data',
                  'Read quoted records, validate a schema and summarise a table.', 'py-net', 65,
                  ['Parse quoted records', 'Distinguish empty and missing values', 'Stream an aggregate and export it'],
                  blocks, [('logical record', 'a row recovered by parsing, possibly spanning several physical lines'),
                           ('round trip', 'writing a value and reading it back to check what survived'),
                           ('missing marker', 'a deliberately chosen representation of an unavailable observation'),
                           ('dialect', 'CSV choices such as delimiter, quotation and record ending'),
                           ('BOM', 'an optional byte marker at the start of some text exports'),
                           ('lookup join', 'matching a record to related data by key')],
                  part='data', file='28.01-csv.gm', level='core')
