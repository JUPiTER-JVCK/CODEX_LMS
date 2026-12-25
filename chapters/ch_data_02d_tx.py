from more import *

blocks = [
    P('Two people press “Buy” at the same moment. One seat is left. Both programs read the number of free seats, both see 1, both subtract 1 and write 0, and both send a confirmation. No line of either program is wrong. The mistake is in the space between them. **Transactions** are how a database closes that space.'),
    H2('Lost updates: the update that disappeared', 'lost-update'),
    P('Step through the two programs below in the order a busy server might run them. Predict the last line before you run it.'),
    RUN('''
    seats = {"flight 7": 1}
    sold = []

    a_sees = seats["flight 7"]          # program A reads
    b_sees = seats["flight 7"]          # program B reads, before A has written
    if a_sees > 0:
        seats["flight 7"] = a_sees - 1
        sold.append("A")
    if b_sees > 0:
        seats["flight 7"] = b_sees - 1
        sold.append("B")
    print("free:", seats["flight 7"], " sold to:", sold)
    '''),
    P('The final number looks sensible, and yet two people have a confirmation for the same seat. This is a **lost update**: B wrote a value computed from an old reading, and A’s change is gone. Run A completely and then B, or B and then A, and everything is right. That observation is the whole idea of this chapter. We want programs to run side by side, for speed, and to end up as if they had run one after the other.'),
    H2('What a transaction promises', 'acid'),
    TABLE(['Letter', 'Promise', 'Without it'], [
        ['**A**tomic', 'All of it happens or none of it', 'Money leaves one account and never reaches the other'],
        ['**C**onsistent', 'The rules in the schema hold before and after', 'An order for a customer who does not exist'],
        ['**I**solated', 'Others do not see the middle of it', 'A report adds up half a transfer'],
        ['**D**urable', 'Once confirmed, it survives a power cut', 'The confirmation mail exists and the order does not'],
    ]),
    P('In SQL, everything between `BEGIN` and `COMMIT` is one unit. `ROLLBACK` takes it all back. Try the two updates below on the practice network. A schema rule on that table requires a price and does not refuse a negative one; consistency here means that the rules the schema does state still hold after the transaction.'),
    SQL('''
    BEGIN;
    UPDATE devices SET price = price - 300 WHERE name = 'east-rt1';
    UPDATE devices SET price = price + 300 WHERE name = 'west-rt1';
    SELECT name, price FROM devices WHERE name IN ('east-rt1', 'west-rt1');
    ROLLBACK;
    SELECT name, price FROM devices WHERE name IN ('east-rt1', 'west-rt1');
    ''', title='Change your mind', about='The result shown is that of the last SELECT, after the rollback. Replace ROLLBACK by COMMIT and run it twice.'),
    H2('The write-ahead log: surviving a crash', 'wal'),
    P('A transaction changes several pages. The power can fail between the first page and the last. No disk can write them all in one instant, so databases write a note first. The **write-ahead log** gets one line for every change and one line for “committed”, and only when that line is safely on disk does the program hear “done”. The pages themselves can follow later, at leisure.'),
    LAB('wal', 'Move the crash through time. After every restart, compare what recovery repeats with what it takes back. The line that matters is the commit record.'),
    P('After a crash the database reads the log. Changes of committed transactions that did not reach the pages are done again. Changes of unfinished transactions that did reach the pages are undone. The same log, sent to a second machine, is also how replicas, copies of the database on another machine, are kept up to date. [Distributed Systems](#distributed) returns to that.'),
    CALLOUT('warn', 'Durable means the disk said so', 'Programs, operating systems and disks all like to answer “written” when the data is still in a cache. `fsync` asks for the truth and is slow, which is why settings like SQLite’s `PRAGMA synchronous` or PostgreSQL’s `synchronous_commit` let you trade the last few transactions for speed. Decide it on purpose.'),
    H2('Snapshots and MVCC: readers and writers side by side', 'mvcc'),
    P('A report that runs for ten minutes should not see half of a change made in minute five. One way is to make all writers wait for ten minutes. The way most databases chose is to keep old versions of rows. Under snapshot isolation a transaction sees the versions that were committed when it began, its **snapshot**, and writers simply add newer versions next to them. PostgreSQL’s default, Read committed, takes a new snapshot for each statement, so two reads in one transaction can differ; the table in [Isolation levels](#db-tx/serializable) says so.'),
    LAB('mvcc', 'Start the long reader, then let the writer change a row twice. Look at which version each of them sees, and at the version nobody needs any more.'),
    P('Old versions pile up and have to be cleared away. PostgreSQL calls it `VACUUM`. A transaction that somebody opened on Friday and forgot keeps all the versions of the weekend alive. “Our database doubled in size” often has exactly this cause.'),
    H2('Locks and deadlocks', 'locks'),
    P('When two transactions want to change the same row, one has to wait. The first takes a **lock** and holds it until it commits. [Locks and deadlocks](#os-internals/locks) showed the same circle between threads. Waiting is normal. Waiting in a circle is not: A holds row 1 and wants row 2, B holds row 2 and wants row 1. Neither will ever move.'),
    LAB('locking', 'Play the deadlock scenario and watch the wait-for graph close into a ring. Then run the scenario in which both take the rows in the same order.'),
    P('Databases look for such rings and cancel one of the participants with an error. That is not a bug to hide. The program must be ready to start the transaction again from the beginning. To have fewer of them, touch rows in a fixed order, for instance by ascending ID, and keep transactions short. Never wait for a person or a web service inside one.'),
    H2('Isolation levels: when is a mixed-up order still right?', 'serializable'),
    P('Interleaving is harmless as long as the outcome equals **some** order in which the transactions ran alone. There is a neat test. Draw an arrow from one transaction to another whenever they touch the same item, at least one of them writes, and the first came first. If the arrows form no circle, an equivalent order exists, and the arrows tell you which.'),
    LAB('serializable', 'Look at the lost update from the start of the chapter as a graph. Two arrows, one in each direction. That is the circle.'),
    TABLE(['Isolation level', 'What can still go wrong', 'Typical use'], [
        ['Read committed', 'Two reads in one transaction give different answers; lost updates are possible', 'The default in PostgreSQL and Oracle'],
        ['Repeatable read / snapshot', 'Two transactions each read what the other changes, and together break a rule', 'Reports, and the default in MySQL'],
        ['Serializable', 'Nothing of this kind. Some transactions are refused and must be repeated', 'Money, stock, bookings'],
    ]),
    P('The names mislead: databases mean slightly different things by them. Read the page about isolation in the manual of the one you use, and write a test with two connections for the case you worry about.'),
    H2('Conditional update, version number, lock: three ways to sell the last seat once', 'patterns'),
    P('**One statement.** Three methods follow. The two programs that [lost an update](#db-tx/lost-update) each treated an earlier reading as a promise about a later moment. So let the database do the reading and the writing in a single step, and look at how many rows it changed.'),
    SQL('''
    UPDATE flights SET free = free - 1 WHERE id = 7 AND free > 0;
    SELECT changes() AS sold, (SELECT free FROM flights WHERE id = 7) AS free;
    ''', setup='CREATE TABLE flights (id INTEGER PRIMARY KEY, free INTEGER NOT NULL CHECK (free >= 0), version INTEGER NOT NULL DEFAULT 1); INSERT INTO flights VALUES (7, 1, 1);',
        title='The conditional update', about='Run it once and a seat is sold. Before you run it again without Reset, say what `sold` will show. Nobody gets a seat that is not there. Then press Reset, remove `AND free > 0` and run it twice. The table has the rule `CHECK (free >= 0)`, the last line of defence.'),
    P('`sold` counts the rows that the update changed. When it is 0, the statement was still valid SQL and raised no error: receiving no database error is insufficient evidence of a successful booking. Check the affected row count immediately and distinguish a sold-out flight from an unknown ID if the caller needs that distinction.'),
    P('**A version number.** Read the row and its version. Do your work, even over minutes, without holding any lock. When you write, demand that the version is still the same. If it is not, somebody was faster: read again and decide again. This is **optimistic concurrency**, and web APIs offer it as `ETag` and `If-Match`.'),
    EX('dbtx-ex-optimistic', 'Write only if nobody else did', 'py',
       'A store maps an ID to `(value, version)`. Write `save(store, id, value, version)`. It replaces the value and raises the version by one if the version you pass is the current one, and returns `True`. Otherwise it changes nothing and returns `False`. Then write `add(store, id, n)`, which adds n to the value and keeps trying until its save succeeds.',
       '''
       def save(store, id, value, version):
           if store[id][1] != version:
               return False
           store[id] = (value, version + 1)
           return True

       def add(store, id, n):
           while True:
               value, version = store[id]
               if save(store, id, value + n, version):
                   return
       ''',
       hints=['Compare before you change anything.', 'add() must read the value again after every failed attempt. Trying the same old value again would bring the lost update back.'],
       starter='def save(store, id, value, version):\n    store[id] = (value, version + 1)\n    return True\n\ndef add(store, id, n):\n    pass',
       check='''
       s = {"x": (10, 1)}
       assert save(s, "x", 11, 1) and s["x"] == (11, 2)
       assert not save(s, "x", 99, 1) and s["x"] == (11, 2)
       add(s, "x", 5)
       assert s["x"] == (16, 3)
       class Rival(dict):
           n = 0
           def __getitem__(self, k):
               v = dict.__getitem__(self, k)
               Rival.n += 1
               if Rival.n == 1:
                   dict.__setitem__(self, k, (v[0] + 100, v[1] + 1))   # somebody else writes right after your first read
               return v
       r = Rival({"x": (0, 1)})
       add(r, "x", 1)
       assert dict.__getitem__(r, "x")[0] == 101, "the rival's 100 must survive"
       ''',
       why='Nobody waits for a lock. Whoever comes second notices it by the version, reads again and repeats the calculation. That is excellent if collisions are rare and wasteful if everybody wants the same row.'),
    P('**A lock taken early.** `SELECT … FOR UPDATE` reads and locks in one go. It is the right tool when conflicts are frequent and repeating the work is expensive. It is the wrong tool when a person sits between reading and writing.'),
    H3('Where does the receipt fit?'),
    P('A booking also needs a record naming the passenger. Put the conditional update and the insertion of that receipt in one transaction. If the update changes no rows, abandon the attempt. If writing the receipt fails, roll back the decrement. Confirm to the passenger only after the transaction commits successfully.'),
    P('The box with the conditional update runs one booking after the other. That rehearsal illustrates the condition each successful writer needs to satisfy. With real concurrent connections a writer may have to wait or receive a busy or transaction conflict error. Handle that outcome separately from “no seats available”. Restarting a failed transaction requires fresh observations. Reusing the original displayed count would bring back the very assumption we set out to remove.'),
    H2('Two-phase commit: one transaction, two databases', 'distributed'),
    P('The payment lives in one database and the booking in another. `COMMIT` in one says nothing about the other. The classical answer is **two-phase commit**: a coordinator first asks everybody “could you?”, and only if all say yes does it say “do it”.'),
    LAB('twopc', 'Let everybody vote yes, then crash the coordinator before the decision. The participants have promised and cannot go back. They hold their locks and wait.'),
    P('That waiting is why many systems avoid it and use a **saga**: they split the work into local transactions and give each a compensating one, so that if the booking fails, the payment is refunded. Between the steps the world is visibly half done, so the design has to say what a customer sees in that moment. [Sagas](#distributed/saga) is the home of that pattern.'),
    H2('Practice', 'practice'),
    CHECK('dbtx-check', 'Check your understanding',
          Q('The server said “committed” and lost power a millisecond later. Where is the change after the restart?', [('Recovered from the write-ahead log', True), ('Gone, unless the pages were written', False)], 'The commit record was on disk before the answer was sent. Recovery repeats the change from the log.'),
          Q('Why does a long, idle transaction make a PostgreSQL database grow?', [('Old row versions it might still read cannot be removed', True), ('It writes to the log all the time', False)], 'Its snapshot keeps them alive.'),
          Q('Two transactions deadlock and one is cancelled. What should the program do?', [('Run the whole transaction again', True), ('Repeat only the last statement', False), ('Ignore the error', False)], 'Everything it did was rolled back, and the values it read may have changed.'),
          Q('What makes `UPDATE … SET free = free - 1 WHERE free > 0` safe?', [('Reading and writing are one step inside the database', True), ('UPDATE is faster than SELECT', False)], 'No other transaction can slip between the check and the change.')),
    PROJECT('dbtx-project', 'Break it, then fix it', 'intermediate', 60, ['transactions', 'concurrency', 'testing'],
            H3('Sell the same seat twice'), P('Write a Python script with `sqlite3` and `threading`: 50 threads, 10 seats, each thread reads the number of seats, sleeps a millisecond and writes the new number. Count confirmations. You should sell far more than ten.'),
            H3('Fix it three times'), P('Repeat with a conditional update, with a version column, and with `BEGIN IMMEDIATE`. Record confirmations, errors and running time for each.'),
            H3('Write the test you wish had existed'), P('Turn the first script into a test that fails for the broken version and passes for the others, twenty times in a row.')),
    H2('See it for real: two terminals', 'real'),
    P('SQLite allows one writer at a time. Open the same file in two terminal windows and watch the second one meet the lock of the first.'),
    TERM('''
    # window 1
    $ sqlite3 seats.db "CREATE TABLE IF NOT EXISTS seats(id INTEGER PRIMARY KEY, free INT); INSERT OR REPLACE INTO seats VALUES (7, 1);"
    $ sqlite3 seats.db
    sqlite> BEGIN IMMEDIATE;
    sqlite> UPDATE seats SET free = free - 1 WHERE id = 7;

    # window 2
    $ sqlite3 seats.db "UPDATE seats SET free = free - 1 WHERE id = 7;"
    Error: stepping, database is locked (5)

    # window 1 again
    sqlite> COMMIT;
    '''),
    P('Set `PRAGMA busy_timeout = 5000;` and the second window waits for up to five seconds instead of failing at once. Set `PRAGMA journal_mode = WAL;` and readers no longer wait for the writer. For most small applications these two lines are the whole configuration. The PostgreSQL manual’s chapter on [transaction isolation](https://www.postgresql.org/docs/current/transaction-iso.html) shows every anomaly with an example you can repeat in two `psql` windows.'),
    H2('Key terms and what comes next', 'glossary-and-next-steps'),
    P('Next: [Data Science](#datascience). The tables are safe and fast. What do they say?'),
]

CHAPTER = chapter('db-tx', 'Transactions, Locks and Recovery',
                  'Sell the last seat exactly once, even when two people click together and the power fails.', 'db-engine', 65,
                  ['Recognise a lost update', 'Explain what a write-ahead log guarantees', 'Choose between a conditional update, a version number and a lock', 'Handle deadlocks and refused transactions'],
                  blocks, [('transaction', 'a group of changes that happens completely or not at all'),
                           ('write-ahead log', 'a file in which every change is recorded before the data pages are written'),
                           ('snapshot (database)', 'the versions a transaction is allowed to see. Under snapshot isolation that is the state when the transaction began; under PostgreSQL’s default Read committed, each statement takes a new snapshot'),
                           ('MVCC', 'keeping several versions of a row so that readers and writers do not wait for each other'),
                           ('optimistic concurrency', 'working without locks and checking a version number when writing'),
                           ('serializable', 'having the same effect as running one after the other'),
                           ],
                  part='data', file='28.023-transactions.gm',
                  needs=['sql', 'db-engine', 'os-internals'],
                  summary=[
                      'A lost update happens when two programs each write a value computed from an old reading. Running them one after the other would have been right.',
                      'A transaction is atomic, consistent with the schema rules, isolated from competing work, and durable after commit.',
                      'The write-ahead log records each change and the commit before the program hears “done”, so recovery can finish or undo the work.',
                      'MVCC keeps old versions so that readers need not wait for writers. Isolation levels decide which mixed-up orders are still allowed.',
                      'Sell the last seat with a conditional update, a version number, or a lock. After a deadlock, run the whole transaction again.',
                  ])
