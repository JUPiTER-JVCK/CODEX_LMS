from lib import *

blocks = [
    P("A CSV row describes one record. Commas mark field boundaries until a field is quoted, in which case the same comma belongs to the value. Let a parser decide where a row ends before you infer what kinds of values its fields hold. [Python and the network](#py-net) treated bytes as messages on a wire; here the same bytes are a table that a later program will join, group and trust."),
    CALLOUT('tip', 'Keep parsing and cleaning distinct', 'A parser can correctly read an empty string. Your schema, the decisions about what each field means, decides whether it means no value, zero, or a deliberate blank.'),
    TABLE(['Feature', 'Example', 'What to preserve'], [
        ['Quoted field', '"Hall, East"', 'The comma in the name'],
        ['Doubled quote', '"Unit ""A"""', 'The quote character'],
        ['Quoted newline', 'A note over two lines', 'One record containing both lines'],
        ['UTF-8 BOM, a byte order mark', 'Bytes EF BB BF before the header', 'Decode with utf-8-sig, which drops that mark when it is present'],
    ]),
    H2('Text encoding: before the first comma there are bytes', 'text-decoding'),
    P('A station sends a file named `entrances.csv`. The first hall is called Café Nord. On one computer the name looks right. On another the last letter of Café looks like two strange characters. Both computers find the same number of fields. Why did a check on the column count miss the problem?'),
    P('A disk stores numbers between 0 and 255. A text encoding describes how sequences of those bytes represent characters. [Text is a choice of character set](#formats/charsets) showed how the same byte can mean different letters. In UTF-8 the first three letters of Café each take one byte. The last takes two, C3 and A9 in hexadecimal. A reader using a different convention can assign a separate character to each of those bytes. The comma that follows is a single byte common to both conventions, so the damaged name can sit inside a perfectly well formed record.'),
    RUN('''
    raw = bytes.fromhex("43 61 66 c3 a9 2c 37")
    print(raw.decode("utf-8"))
    print(raw.decode("latin-1"))
    print(len(raw), len(raw.decode("utf-8")))
    ''', 'Café,7\nCafÃ©,7\n7 6'),
    P('Now imagine joining two monthly reports by hall name. The corrupted form sorts into a separate group. Each month balances by itself, yet the annual chart shows a closure and a new opening. A known station identifier would have helped detect this. Keep a small test file with names containing accents and characters from each writing system the stations actually use.'),
    H3('The invisible first character'),
    P('Some exporters put three bytes, EF BB BF, at the beginning of a UTF-8 file. This signature is called a byte order mark. A plain UTF-8 decoder can leave it as an invisible character at the start of the first heading. A lookup for `station` then fails even though the heading looks correct. Inspect `repr` of the first field. Python’s `utf-8-sig` codec consumes an initial signature if present.'),
    P('Ask the sender which encoding the export uses. Silently dropping undecodable bytes can turn two different names into the same name. Retain the incoming file so a corrected interpretation can be applied to the same evidence later.'),
    H2('Quotes and delimiters: read rows with a grammar', 'grammar'),
    P('RFC 4180 describes comma-separated records, CRLF records and doubled quotes inside quoted fields. A CSV parser can accept LF as well. TSV and semicolon-separated exports use different delimiters; choose the dialect, the set of those choices, before parsing. Preserve embedded newlines by opening files with newline="" and passing the file directly to csv.DictReader.'),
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
    H2('Schema: how to give a column a meaning', 'column-contract'),
    P('Consider the text `0012`. On a parcel it could identify a station. On a tally sheet it could mean twelve people. In a timetable written as four digits it could mean twelve minutes past midnight. All three interpretations survive perfect CSV parsing. Which operations would be meaningful in each case?'),
    P('Station 0012 and station 0013 can be compared for equality. Averaging them is meaningless. The number of visitors can be added across non-overlapping entrances for the same period if the question concerns entries. Calculating the time elapsed between 0059 and 0101 requires understanding hours and minutes. Treating both as integers gives a difference of 42 instead of two minutes.'),
    TABLE(['Column', 'Stored example', 'Interpretation', 'Decision on import'], [
        ['station', '0012', 'Four ASCII digits', 'Keep leading zeroes'],
        ['entries', '0', 'Recorded non-negative count', 'Include in averages'],
        ['entries', 'empty field', 'Counter failed', 'Record missing observation'],
        ['local_time', '0059', 'Hour and minute', 'Validate each part'],
    ]),
    H3('What disappears during conversion?'),
    P('A spreadsheet may convert the first column to a number on opening the file and write it back as 12. You could add zeroes until the code has four digits again if the station authority guarantees fixed width. Without that guarantee there is no way to tell whether the original was 12, 012 or 0012. Some transformations discard evidence that a later program needs.'),
    P('The same issue appears with money. A vendor in one region may write one and a half as `1,50`. Quoting keeps the amount together inside a comma-delimited file. The resulting text still needs a decimal convention. Removing every comma would turn one and a half into one hundred and fifty. Establish the currency, decimal symbol and scale before conversion.'),
    P('Take three sample records to the person who produced them. Ask which fields may be absent, which are identifiers and what a zero means. Write down the answers beside the importer. These decisions form a **schema** even when the file itself contains only headings and rows.'),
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
    CALLOUT('warn', 'Exporting to a spreadsheet', 'Spreadsheet programs may interpret cells beginning with =, +, - or @ as formulas. For a human-facing spreadsheet export, treat untrusted text as text and neutralise formula prefixes under a documented policy. Keep the original data separately for machines. See [Web Studio](#httpclient-explore/export).'),
    H2('Large files: why a row can cross a read boundary', 'streaming-records'),
    P('A year of readings is too large to load into the analysis program all at once. A colleague suggests reading a few kilobytes at a time and splitting each piece into lines. Before writing that loop, imagine the operating system happens to return one piece just after the first quote in a pair of escaped quotes. Is that quote the end of a field?'),
    P('The answer may be in the next piece. The same problem occurs if the pieces separate the two bytes of an accented letter or the carriage return and line feed of a line ending. A buffer boundary is a convenience for moving bytes. It has no special significance to the person who exported the records.'),
    P('A streaming reader handles these decisions at several levels. The decoder can hold the first bytes of an unfinished character. The text reader can supply physical lines. The CSV parser can consume as many lines as necessary to complete a quoted record. Our reporting code finally receives fields and can update an aggregate without retaining every row.'),
    CODE('python', '''
    import csv
    from collections import Counter

    totals = Counter()
    with open("readings.csv", encoding="utf-8-sig", newline="") as source:
        for row in csv.DictReader(source):
            totals[row["site"]] += int(row["count"])
    print(totals)
    '''),
    P('This local example assumes a previously validated file named `readings.csv` with a site and a non-empty integer count in each record. The file saved in the previous section still contains `West,NA`, so `int()` would stop on that row; set missing counts aside first, or use a copy that keeps the validated rows. Notice the absence of a list around the reader. With a hundred sites, the counter needs roughly a hundred running entries however many intervals the file contains. A single very large quoted field can still require substantial memory, and a new site identifier on every line would make the counter itself grow.'),
    P('Try adding a quoted comment column that spans two lines. Compare the number of lines in a text editor with the number of iterations of the loop. If an import fails late, record both the logical record number and the parser’s physical line position. Someone opening the file in an editor will appreciate knowing which one to search for.'),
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
    H2('Reconciling an import: can you account for every record?', 'import-ledger'),
    P('The station sends 1,000 data records. Your program accepts 980 and reports no errors. The old dashboard usually shows about 980 entries, so the result seems plausible. But what did we count? One row in this export describes a quarter hour. It might contain no visitors or several hundred. Comparing the number of rows with the number of visitors tests the wrong thing.'),
    P('Give every complete input record one final disposition. In a trial run, 980 pass validation, twelve are retransmissions of previously accepted readings and eight have an invalid count. The sum of those three groups is 1,000. This accounting check catches a common bug where a loop skips a row without recording why.'),
    H3('When is a repeated value a duplicate?'),
    P('Two consecutive intervals at a quiet station both show zero. Removing identical counts would erase genuine observations. Instead define a reading by station, entrance and start instant. Include the offset when local clocks can repeat an hour. If the same key arrives twice with identical content, record a retransmission. If the counts differ, you need a policy for corrections.'),
    P('Suppose the first file says 18 and a later file says 21 for that interval. Adding both yields 39. Keeping the last line encountered makes the answer depend on which directory entry the operating system returned first. A revision issued by the source can settle the order. Without one, set aside the conflict and ask which reading supersedes the other.'),
    P('Rehearse the import twice with the same file. The accepted total in storage should stay fixed on the second pass, while the run report may now consist mostly of recognised repeats. Then change one reading and give it a later revision. The total should change by the difference alone. These two trials expose errors that a single successful import cannot reveal.'),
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
       ''',
       hints=['Let `csv.reader` find the records. A count of lines would trip over the quoted newline.', '`next(rows, [])` reads the header and gives an empty list if there is none. `enumerate(rows, 2)` starts counting at two.'],
       why='A record is what the grammar says it is, not what the editor shows as a line. Reporting the record numbers instead of repairing the rows leaves the decision with the person who knows the source.'),
    EX('csv-ex-classify', 'Classify a passenger count', 'py',
       'Return "missing" for an empty field or NA, "ok" for one or more ASCII digits, and "reject" otherwise. Do not silently trim spaces or accept a sign.',
       '''
       def classify(field):
           if field in ("", "NA"):
               return "missing"
           return "ok" if field.isascii() and field.isdigit() else "reject"
       ''',
       starter='def classify(field):\n    return "ok"',
       check='assert all(classify(x) == "ok" for x in ("0","007"))\nassert all(classify(x) == "missing" for x in ("","NA"))\nassert all(classify(x) == "reject" for x in (" 1","-2","closed","٣"))',
       hints=['`isdigit()` is also true for digits of other scripts such as ٣. `isascii()` excludes them.', 'For an empty string `isdigit()` is false, so deal with the missing values first.'],
       why='Three answers instead of two: a missing value is not a wrong one. `int()` would have accepted `" 7 "`, `"+7"` and `"1_000"` without a word.'),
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
       check='assert totals(\'site,count\\n"Hall, East",3\\n"Hall, East",2\\nWest,NA\\nNorth,0\\n\') == {"Hall, East":5, "North":0}',
       hints=['`csv.DictReader(io.StringIO(text, newline=""))` gives one dictionary per record.', 'Test for the missing spellings before `int()`. `sums.get(site, 0)` starts at zero.'],
       why='West does not appear in the result at all. That is right for “sum of the known counts”, and it is misleading in a report about all sites. Decide which of the two you are writing.'),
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
    P('Use cut or awk for a simple delimiter where quoting is excluded. Use Miller (mlr), csvkit or DuckDB for quoted CSV. DuckDB is a program that queries files as tables; [SQL for Analysis](#sql-analytics) uses it. JSONL handles nested records, SQLite supplies keys and transactions, and Parquet targets column-oriented analytics: it is a file format that stores tables column by column, which [Inside a Database](#db-engine) explains. Choose based on the next operation.'),
    SH('mlr --csv stats1 -a sum -f count -g site readings.csv\ncsvstat readings.csv'),
    P('[RFC 4180](https://www.rfc-editor.org/rfc/rfc4180) documents the record and field grammar.'),
    P('In the [Python csv reference](https://docs.python.org/3/library/csv.html) compare `DictReader.restkey` and `restval` with the width check. Try both with a short row and an extra field. Check the footnote on `newline=""` before porting the import between operating systems.'),
    H2('Key terms and what comes next', 'glossary-and-next-steps'),
    P('Return to [Python and the network](#py-net) for sources of text data. A table that has been parsed, given a schema and accounted for can leave this chapter. Continue to [SQL](#sql) to keep related tables in one database, with keys and constraints instead of a lookup by name alone.'),
]

CHAPTER = chapter('csv', 'Working with CSV and Tabular Data',
                  'Read quoted records, validate a schema, the decisions about what each field means, and summarise a table.', 'py-net', 85,
                  ['Parse quoted records', 'Distinguish empty and missing values', 'Stream an aggregate and export it'],
                  blocks, [('logical record', 'a row recovered by parsing, possibly spanning several physical lines'),
                           ('round trip', 'writing a value and reading it back to check what survived'),
                           ('missing marker', 'a deliberately chosen representation of an unavailable observation'),
                           ('dialect', 'CSV choices such as delimiter, quotation and record ending'),
                           ('BOM', 'an optional byte marker at the start of some text exports'),
                           ('lookup join', 'matching a record to related data by key')],
                  part='data', file='28.01-csv.gm', level='core',
                  needs=['py-files', 'py-data', 'formats'],
                  summary=[
                      'A CSV record is what a parser recovers, not what an editor shows as a line: a quoted field may hold a comma or a newline.',
                      'Bytes come first. A wrong character set or a byte order mark can change a name while the column count stays right.',
                      'The schema decides what a field means: a leading zero, a measured zero, or a missing value.',
                      'Count accepted, missing, rejected and repeated records so that every incoming row has one disposition.',
                      'A streaming reader keeps a running total without holding every row, and a round trip shows what an export preserved.',
                  ])
