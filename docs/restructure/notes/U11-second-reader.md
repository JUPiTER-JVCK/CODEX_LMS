# U11 second-reader report

The second reader compared the unit chapters at e0e9e31 with the first-pass unit HEAD. The reader did not edit the chapters. This numbered report is the reader's own text.

Compared `e0e9e31` with `c54e3a0` in the U11 worktree. Findings only; same-meaning wording is omitted.

| No. | Chapter | Section | Old claim | New claim | Verdict |
| --- | --- | --- | --- | --- | --- |
| R1 | csv | needs | (none) | Needs `py-files`, `py-data`, `formats` | ADDED |
| R2 | csv | summary | (none) | A CSV record is what a parser recovers, not what an editor shows as a line: a quoted field may hold a comma or a newline. | ADDED |
| R3 | csv | summary | (none) | Bytes come first. A wrong character set or a byte order mark can change a name while the column count stays right. | ADDED |
| R4 | csv | summary | (none) | The schema decides what a field means: a leading zero, a measured zero, or a missing value. | ADDED |
| R5 | csv | summary | (none) | Count accepted, missing, rejected and repeated records so that every incoming row has one disposition. | ADDED |
| R6 | csv | summary | (none) | A streaming reader keeps a running total without holding every row, and a round trip shows what an export preserved. | ADDED |
| R7 | csv | _opening | (none) | `[Python and the network](#py-net)` treated bytes as messages on a wire; here the same bytes are a table that a later program will join, group and trust. | ADDED |
| R8 | csv | text-decoding | (none) | `[Text is a choice of character set](#formats/charsets)` showed how the same byte can mean different letters. | ADDED |
| R9 | csv | grammar | Choose the dialect before parsing. | Choose the dialect, the set of those choices, before parsing. | ADDED |
| R10 | csv | streaming-records | The program adds `row["station"]` and `int(row["entries"])`. | The program adds `row["site"]` and `int(row["count"])`. | CHANGED |
| R11 | csv | streaming-records | The example assumes a previously validated file with a station and a non-empty integer count in each record. | The example assumes a previously validated file named `readings.csv` with a site and a non-empty integer count in each record. | CHANGED |
| R12 | csv | streaming-records | (none) | The file saved in the previous section still contains `West,NA`, so `int()` would stop on that row; set missing counts aside first, or use a copy that keeps the validated rows. | ADDED |
| R13 | csv | streaming-records | With a hundred stations, the counter needs roughly a hundred running entries; a new station identifier on every line would make the counter grow. | With a hundred sites, the counter needs roughly a hundred running entries; a new site identifier on every line would make the counter grow. | CHANGED |
| R14 | csv | real | DuckDB is named among tools for quoted CSV, with no definition. | DuckDB is a program that queries files as tables; `[SQL for Analysis](#sql-analytics)` uses it. | ADDED |
| R15 | csv | real | Parquet targets column-oriented analytics. | Parquet is a file format that stores tables column by column, which `[Inside a Database](#db-engine)` explains. | CHANGED |
| R16 | csv | glossary-and-next-steps | Return to `[Python and the network](#py-net)` for sources of text data. | (gone) | LOST |
| R17 | csv | glossary-and-next-steps | Continue to `[SQL](#sql)` to keep related tables in one database. | A table that has been parsed, given a schema and accounted for can leave this chapter. Continue to `[SQL](#sql)` to keep related tables in one database, with keys and constraints instead of a lookup by name alone. | ADDED |

csv / audit: no findings.
csv / column-contract: no findings.
csv / clean: no findings.
csv / roundtrip: no findings.
csv / import-ledger: no findings.
csv / practice: no findings.

| No. | Chapter | Section | Old claim | New claim | Verdict |
| --- | --- | --- | --- | --- | --- |
| R18 | sql | level | intermediate | core | CHANGED |
| R19 | sql | needs | (none) | Needs `csv`, `py-modules`, `py-data` | ADDED |
| R20 | sql | summary | (none) | A primary key names one row. A foreign key stores that name so that a site and its devices stay related. | ADDED |
| R21 | sql | summary | (none) | Normal forms keep each fact in one place, so a change of name or address is written once. | ADDED |
| R22 | sql | summary | (none) | A left join keeps every row of the preserved side. A condition on the optional side belongs in ON if unmatched rows must survive. | ADDED |
| R23 | sql | summary | (none) | COUNT(*) counts rows and COUNT(column) skips nulls. SUM of no known values is NULL, not zero. | ADDED |
| R24 | sql | summary | (none) | A window function keeps every row and adds a value from its neighbours. A query plan shows whether the engine scans or seeks. | ADDED |
| R25 | sql | summary | (none) | Bound parameters carry values apart from the SQL text. A transaction makes related writes succeed or roll back together. | ADDED |
| R26 | sql | _opening | SQL can join the records when you need the site name. | SQL, the language of a relational database, can join the records when you need the site name. | ADDED |
| R27 | sql | _opening | (none) | `[CSV](#csv)` imported one table and accounted for every row; here several tables keep related facts, and a write that would break a rule is refused. | ADDED |
| R28 | sql | model | In an empty directory save `schema.sql`. | In an empty folder (Unix calls it a directory) save `schema.sql`. | ADDED |
| R29 | sql | query | `RANK() OVER (ORDER BY a.devices DESC) AS capacity_rank` and `ORDER BY capacity_rank`. | The alias is `device_rank`. | CHANGED |
| R30 | sql | query | (none) | The query ranks sites by the number of devices; `RANK()` is explained below. | ADDED |
| R31 | sql | query | A CTE names a result inside one statement. | A CTE, a common table expression, names a result inside one statement. | ADDED |
| R32 | sql | query | (none) | Subsection `track-what-an-aggregate-remembers`: three-valued logic; predict COUNT(*), COUNT(capacity) and the sum; a missing capacity still identifies a device; a capacity of zero is a measured value; the stepper over `[8, None, 0, 12]` prints `4 3 20`; AVG divides 20 by 3; dividing by 4 would impute a zero. | ADDED |
| R33 | sql | query | (none) | Locked box “An empty sum”: the accumulator starts at zero; SQL `SUM` returns NULL when there are no non-null inputs; use `COALESCE(SUM(capacity), 0)` only when the report deliberately treats that case as zero. | ADDED |
| R34 | sql | plans | An index usually stores ordered keys in a B-tree. | An index usually stores ordered keys in a B-tree, a tree of pages explained in `[Inside a Database](#db-engine/btree)`. | ADDED |
| R35 | sql | plans | Look for `COVERING INDEX`. Both the key being searched and the field being returned are present in the index. Add `capacity`. Which value would now require another lookup? | Look for `COVERING INDEX`: the index already holds every column the query needs, including `kind`, so the engine need not visit the table. Add `capacity` and the cover is gone. `[An index that contains the answer](#db-engine/plans)` explains that. | CHANGED |
| R36 | sql | plans | The student is asked which value would require another lookup after adding `capacity`. | (gone) | LOST |
| R37 | sql | plans | Subsection `track-what-an-aggregate-remembers`, its lab and the locked box “An empty sum” stand here. | (moved out of this section) | LOST |
| R38 | sql | transactions | Predict which rows become peers if you order only by the site name. | Peers are rows that the window’s `ORDER BY` cannot tell apart. Predict which rows become peers if you order only by the site name. | ADDED |

sql / functional-dependencies: no findings.
sql / outer-filter: no findings.
sql / windows: no findings.
sql / practice: no findings.
sql / real: no findings.
sql / glossary-and-next-steps: no findings.

| No. | Chapter | Section | Old claim | New claim | Verdict |
| --- | --- | --- | --- | --- | --- |
| R39 | sql-analytics | needs | (none) | Needs `sql`, `net-reach`, `structures` | ADDED |
| R40 | sql-analytics | summary | (none) | Name the grain before you write the query: one row of the result is one device, one site, or one device on one day. | ADDED |
| R41 | sql-analytics | summary | (none) | Joining two “many” tables through the same “one” multiplies rows. Summarise each table to the right grain before the join. | ADDED |
| R42 | sql-analytics | summary | (none) | A window function keeps every row. Number the rows of a group, keep the first, and you have the latest of each. | ADDED |
| R43 | sql-analytics | summary | (none) | A missing row is invisible until you generate the hours or days that should exist and left-join the readings. | ADDED |
| R44 | sql-analytics | summary | (none) | Store times as ISO 8601 in UTC. A percentile needs a named rule, because rounding the rank up or down can pick different readings. | ADDED |
| R45 | sql-analytics | windows | You met `OVER`, `PARTITION BY`, `ORDER BY` and the optional frame. | You met `OVER`, `PARTITION BY`, `ORDER BY` and the frame. The word “optional” is gone. | CHANGED |
| R46 | sql-analytics | time | (none) | The query uses `CASE WHEN … THEN … ELSE … END`, which returns one value or another according to a condition; `[Pivot](#sql-analytics/pivot)` uses the same form. | ADDED |
| R47 | sql-analytics | percentiles | (none) | The query takes the largest reading whose rank `n` satisfies `n <= total * 0.95`, so it rounds that rank down. `[Data Science](#datascience/groups)` uses nearest rank and rounds up; say which rule a report uses. | ADDED |

sql-analytics / _opening: no findings.
sql-analytics / grain: no findings.
sql-analytics / fanout: no findings.
sql-analytics / gaps: no findings.
sql-analytics / recursion: no findings.
sql-analytics / pivot: no findings.
sql-analytics / practice: no findings.
sql-analytics / real: no findings.
sql-analytics / glossary-and-next-steps: no findings.

| No. | Chapter | Section | Old claim | New claim | Verdict |
| --- | --- | --- | --- | --- | --- |
| R48 | db-engine | needs | (none) | Needs `sql`, `structures`, `machine` | ADDED |
| R49 | db-engine | summary | (none) | A database reads pages, not rows. The cost of a query is, to a first approximation, the number of pages it touches. | ADDED |
| R50 | db-engine | summary | (none) | An index is a second, sorted copy. A B+tree of pages finds a key in a handful of reads and then walks the leaves for a range. | ADDED |
| R51 | db-engine | summary | (none) | EXPLAIN shows the plan. A scan can beat an index when most rows match, and a covering index can answer without visiting the table. | ADDED |
| R52 | db-engine | summary | (none) | The planner estimates from statistics. Old statistics make a query that was fast yesterday slow today. | ADDED |
| R53 | db-engine | summary | (none) | The buffer pool keeps recent pages in memory. An LSM tree writes sorted batches; a column store keeps each column together. | ADDED |
| R54 | db-engine | _opening | (none) | `[SQL for Analysis](#sql-analytics)` asked harder questions of the same language. | ADDED |
| R55 | db-engine | plans | Instead: a full-text or trigram index. | A full-text or trigram index, which looks up pieces of the text rather than a sorted prefix. | ADDED |
| R56 | db-engine | planner | Drag the selectivity of the filter. | Drag the selectivity of the filter, the share of rows that pass it. | ADDED |
| R57 | db-engine | practice | Python has this ready made as `bisect.bisect_left`. Write it once yourself. | You wrote this loop as binary search in `[Thinking](#thinking)`. Python has it ready made as `bisect.bisect_left`. Write it once yourself, and return the insertion place when the key is missing. | ADDED |

db-engine / pages: no findings.
db-engine / btree: no findings.
db-engine / cache: no findings.
db-engine / lsm: no findings.
db-engine / columns: no findings.
db-engine / other-indexes: no findings.
db-engine / real: no findings.
db-engine / glossary-and-next-steps: no findings.

| No. | Chapter | Section | Old claim | New claim | Verdict |
| --- | --- | --- | --- | --- | --- |
| R58 | db-tx | needs | (none) | Needs `sql`, `db-engine`, `os-internals` | ADDED |
| R59 | db-tx | summary | (none) | A lost update happens when two programs each write a value computed from an old reading. Running them one after the other would have been right. | ADDED |
| R60 | db-tx | summary | (none) | A transaction is atomic, consistent with the schema rules, isolated from competing work, and durable after commit. | ADDED |
| R61 | db-tx | summary | (none) | The write-ahead log records each change and the commit before the program hears “done”, so recovery can finish or undo the work. | ADDED |
| R62 | db-tx | summary | (none) | MVCC keeps old versions so that readers need not wait for writers. Isolation levels decide which mixed-up orders are still allowed. | ADDED |
| R63 | db-tx | summary | (none) | Sell the last seat with a conditional update, a version number, or a lock. After a deadlock, run the whole transaction again. | ADDED |
| R64 | db-tx | acid | Try it on the practice network, where a schema rule refuses a negative price. | Try the two updates below on the practice network. A schema rule on that table requires a price and does not refuse a negative one; consistency here means that the rules the schema does state still hold after the transaction. | CHANGED |
| R65 | db-tx | wal | The same log, sent to a second machine, is also how replicas are kept up to date. | Replicas are copies of the database on another machine. `[Distributed Systems](#distributed)` returns to that. | ADDED |
| R66 | db-tx | mvcc | A transaction sees the versions that were committed when it began, its snapshot. | Under snapshot isolation a transaction sees the versions that were committed when it began, its snapshot. PostgreSQL’s default, Read committed, takes a new snapshot for each statement, so two reads in one transaction can differ; the table in `[Isolation levels](#db-tx/serializable)` says so. | CHANGED |
| R67 | db-tx | locks | (none) | `[Locks and deadlocks](#os-internals/locks)` showed the same circle between threads. | ADDED |
| R68 | db-tx | distributed | Between the steps the world is visibly half done, so the design has to say what a customer sees in that moment. | Between the steps the world is visibly half done. The claim that the design has to say what a customer sees is gone. | LOST |

db-tx / _opening: no findings.
db-tx / lost-update: no findings.
db-tx / serializable: no findings.
db-tx / patterns: no findings.
db-tx / practice: no findings.
db-tx / real: no findings.
db-tx / glossary-and-next-steps: no findings.

| No. | Chapter | Section | Old claim | New claim | Verdict |
| --- | --- | --- | --- | --- | --- |
| R69 | datascience | time | 95 minutes | 75 minutes | CHANGED |
| R70 | datascience | after | `sql` | `db-tx` | CHANGED |
| R71 | datascience | needs | (none) | Needs `csv`, `sql`, `py-modules` | ADDED |
| R72 | datascience | summary | (none) | Write down the question, the unit and the population before you clean. Keep a log of every row you change or drop. | ADDED |
| R73 | datascience | summary | (none) | A survey that only reaches people who finished the journey describes those people, not everyone who started. | ADDED |
| R74 | datascience | summary | (none) | Draw the distribution before you quote a mean. The median stays put when one reading runs away; the mean follows it. | ADDED |
| R75 | datascience | summary | (none) | Simpson’s paradox is a change of weights: every group can improve while the average worsens. | ADDED |
| R76 | datascience | summary | (none) | A bootstrap resamples observed units. Draw at the level that is independent, and do not treat an association as a cause without a comparison. | ADDED |
| R77 | datascience | _opening | (none) | `[Transactions](#db-tx)` left the tables safe and fast; this chapter asks what the numbers in them can honestly say. | ADDED |
| R78 | datascience | distribution | Anscombe’s quartet has nearly the same Pearson correlations. Scatter plots show a curve, a high-leverage point or an outlier. | Pearson’s r, explained with the group comparisons below, measures linear association. A high-leverage point pulls a fitted line because it sits far from the others on the horizontal axis. | ADDED |
| R79 | datascience | groups | Pearson r measures the strength and direction of linear association. | Pearson r measures the strength and direction of linear association: +1 is a perfect rising line, 0 is no linear pattern, −1 is a perfect falling line. | ADDED |
| R80 | datascience | groups | Simpson’s paradox occurs when an aggregate comparison reverses or obscures a within-group comparison because group sizes differ. | Simpson’s paradox, which `[the next section](#datascience/mix)` works through, occurs when… | ADDED |
| R81 | datascience | real | In Jupyter, run the notebook from a fresh kernel. | A notebook is a document of text and runnable cells; its kernel is the Python process that holds the variables. | ADDED |

datascience / clean: no findings.
datascience / selection: no findings.
datascience / measurement-error: no findings.
datascience / mix: no findings.
datascience / resampling: no findings.
datascience / resampling-units: no findings.
datascience / causal-comparison: no findings.
datascience / practice: no findings.
datascience / glossary-and-next-steps: no findings.

| No. | Chapter | Section | Old claim | New claim | Verdict |
| --- | --- | --- | --- | --- | --- |
| R82 | stats | time | 105 minutes | 75 minutes | CHANGED |
| R83 | stats | needs | (none) | Needs `datascience`, `py-flow`, `py-modules` | ADDED |
| R84 | stats | summary | (none) | One sample is one roll of the dice. Averages of samples gather round the true value and form a bell, even when the population does not. | ADDED |
| R85 | stats | summary | (none) | The standard error shrinks with the square root of the sample size. A 95% interval is a recipe that catches the truth in 95 studies out of 100. | ADDED |
| R86 | stats | summary | (none) | A p-value is the chance of data at least this extreme if there is no effect. Power is the chance that a real effect of a given size is noticed. | ADDED |
| R87 | stats | summary | (none) | A small p-value does not say the difference is large, true, or caused by the change. Looking at the data again and again multiplies false alarms. | ADDED |
| R88 | stats | summary | (none) | Bayes’ rule starts from how rare the event is. A detector that is 99% accurate can still raise mostly false alarms. | ADDED |
| R89 | stats | _opening | No earlier statistics are needed. | `[Data Science](#datascience)` already used the mean, the median, quartiles and the standard deviation; here those numbers become a statement of how far a sample can be trusted. No earlier course in statistics is needed. | CHANGED |
| R90 | stats | sampling | The standard error is the standard deviation of the population divided by the square root of the sample size. | The standard deviation of the population is the typical distance of a value from the mean. `[Data Science](#datascience/distribution)` computed that spread. | ADDED |
| R91 | stats | tests | Raise the number of trials until power reaches 80%, and remember the number: small differences need thousands of trials, not hundreds. | Raise the number of trials as far as the slider goes. At 1,000 trials each, with A at 70%, the power is still about 71%. 80% needs about 1,250 trials, which this lab cannot set. Remember the lesson: small differences need thousands of trials, not hundreds. | CHANGED |
| R92 | stats | tests | With a million visitors, 0.01 points can be “significant” and worthless. | With a million visitors, 0.1 points can be “significant” and worthless. | CHANGED |
| R93 | stats | robust | A least-squares line tries to please every point. | A least-squares line is the straight line that makes the sum of the squared vertical gaps to the points as small as possible. It tries to please every point. | ADDED |
| R94 | stats | robust | Use numbers that ignore extremes, such as the median. | The median is the middle value of the ordered sample; quartiles cut the ordered sample into four. | ADDED |
| R95 | stats | fusion | The heading said two unsure sources are better than one; the paragraph began “Your position is known in two ways.” | The paragraph now also says: Two unsure sources are better than one. | ADDED |

stats / intervals: no findings.
stats / bayes: no findings.
stats / practice: no findings.
stats / real: no findings.
stats / glossary-and-next-steps: no findings.

| No. | Chapter | Section | Old claim | New claim | Verdict |
| --- | --- | --- | --- | --- | --- |
| R96 | datamining | after | `datascience` | `stats` | CHANGED |
| R97 | datamining | needs | (none) | Needs `datascience`, `stats`, `py-data` | ADDED |
| R98 | datamining | summary | (none) | Prepare the features before you choose a technique. Distance follows the largest scale unless you bring the columns to comparable units. | ADDED |
| R99 | datamining | summary | (none) | Decide what counts as one event. A five-minute bucket and a receipt can tell different stories about the same scans. | ADDED |
| R100 | datamining | summary | (none) | K-means assigns each point to the nearest centre and moves the centres. A different start can give a different stable grouping. | ADDED |
| R101 | datamining | summary | (none) | Support, confidence and lift answer different questions. A common consequent can make confidence high without association. | ADDED |
| R102 | datamining | summary | (none) | A search through thousands of pairs will find coincidences. Freeze the claim and test it on another sample. | ADDED |
| R103 | datamining | _opening | (none) | `[Statistics](#stats)` asked whether a difference was real; here the search itself can invent a pattern that is not there. | ADDED |
| R104 | datamining | prepare | CRISP-DM starts with understanding the question and data, then preparation, modelling, evaluation and deployment. | CRISP-DM is a cycle: understand the question and the data, then prepare, model, evaluate and deploy. | ADDED |
| R105 | datamining | prepare | One-hot encode unordered categories. | One-hot encode unordered categories: give each category its own column of 0 or 1. | ADDED |
| R106 | datamining | prepare | Subtract the training mean and divide by the training standard deviation. | Subtract the mean of the data you learn from and divide by that same standard deviation. | CHANGED |
| R107 | datamining | text | Decide how to handle case, punctuation, stop words and n-grams. | Stop words are common words such as “the” that rarely distinguish documents; n-grams are runs of n neighbouring tokens. | ADDED |
| R108 | datamining | real | `[PCA](#ml-unsup/pca)` projects data onto orthogonal directions of greatest variance. | PCA, principal component analysis, turns the axes until the first points along the greatest spread. `[PCA](#ml-unsup/pca)` is the home of that method. | CHANGED |
| R109 | datamining | real | PCA projects onto orthogonal directions. | The claim that the directions are orthogonal is gone. | LOST |
| R110 | datamining | real | Fit transformation parameters on the training data only. | Fit transformation parameters on the data you learn from only. | CHANGED |
| R111 | datamining | glossary-and-next-steps | Later, `[Machine Learning](#ml)` turns numeric features into predictions. | Later, after the web and the servers, `[Machine Learning](#ml)` turns numeric features into predictions. | ADDED |

datamining / event-construction: no findings.
datamining / groups: no findings.
datamining / initial-centres: no findings.
datamining / rules: no findings.
datamining / multiple-comparisons: no findings.
datamining / baseline: no findings.
datamining / practice: no findings.

| No. | Chapter | Section | Old claim | New claim | Verdict |
| --- | --- | --- | --- | --- | --- |
| R112 | data-stream | time | 100 minutes | 95 minutes | CHANGED |
| R113 | data-stream | needs | (none) | Needs `structures`, `datascience`, `py-modules` | ADDED |
| R114 | data-stream | summary | (none) | A stream is a table that never ends. After a crash you either lose a record or handle it twice; make the handling idempotent. | ADDED |
| R115 | data-stream | summary | (none) | Count by event time, not arrival time. A watermark is a guess that nothing older will still arrive. | ADDED |
| R116 | data-stream | summary | (none) | A Bloom filter can say “certainly not” or “probably”. HyperLogLog estimates how many different items were seen, and two sketches can be merged. | ADDED |
| R117 | data-stream | summary | (none) | A Count-Min sketch may overestimate a count and never underestimates it. Percentiles from several machines cannot be averaged; merge the sketches. | ADDED |
| R118 | data-stream | summary | (none) | Differential privacy adds noise so that no published number reveals whether one person was in the data. Each answer spends some of the budget. | ADDED |
| R119 | data-stream | _opening | This chapter is about answering such questions in one pass with a few kilobytes of memory, and about what you give up for it. | `[Data Mining](#datamining)` searched a log that still fitted in memory; this chapter answers such questions in one pass with a few kilobytes of memory, and says what you give up for it. | ADDED |
| R120 | data-stream | events | The lab: add a fourth reader to three partitions. | A partition is one ordered slice of the log. | ADDED |
| R121 | data-stream | events | Make the handling harmless when repeated. | Make the handling **idempotent**: repeating it has the same effect as doing it once. `[HTTP methods](#http/methods)` used that word for a request. | ADDED |
| R122 | data-stream | real | Start Redpanda or Kafka in a container. | A container is an isolated Linux environment that `[Containers](#containers)` builds. | ADDED |

data-stream / time: no findings.
data-stream / membership: no findings.
data-stream / distinct: no findings.
data-stream / frequent: no findings.
data-stream / quantiles: no findings.
data-stream / similar: no findings.
data-stream / timeseries: no findings.
data-stream / privacy: no findings.
data-stream / practice: no findings.
data-stream / glossary-and-next-steps: no findings.