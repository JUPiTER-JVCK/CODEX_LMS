from more import *

blocks = [
    P('A web shop writes 200,000 log lines a second. Its owner asks four simple questions. How many different people visited today? Which pages are most popular? What is the slowest one percent of requests? Has this address been seen before? On a file you would sort and count. Here the data never stop, and nobody can keep it all. [Data Mining](#datamining) searched a log that still fitted in memory; this chapter answers such questions in one pass with a few kilobytes of memory, and says what you give up for it: a little accuracy, by an amount you choose.'),
    H2('Events, not tables', 'events'),
    P('A **stream** is a table that never ends. You see each row once, in the order in which it arrives, and you keep only a small summary. Programs that do this read from a **log**: a file to which writers append and from which every reader reads at its own pace, remembering its own position.'),
    LAB('kafkalog', 'Send records with the same key and see that they stay in order. A partition is one ordered slice of the log. Add a fourth reader to three partitions. Then crash a reader after it has read and before it has said so.'),
    P('The crash shows a rule that shapes all such systems. After a failure you either risk losing a record or risk handling it twice. Most choose twice, called **at least once**, and make the handling **idempotent**: repeating it has the same effect as doing it once. [HTTP methods](#http/methods) used that word for a request. “Set the balance to 40” may be repeated, “subtract 10” may not.'),
    H2('Event time and watermarks: it happened then and arrived now', 'time'),
    P('Phones go through tunnels. An event from 10:03 may arrive at 10:09. If you count events per five minutes by arrival, your chart shows network trouble as customer behaviour. Count by the time of the event, and a new problem appears: when is the window from 10:00 to 10:05 complete?'),
    LAB('watermark', 'Step through the arrivals and look for the late one. Increase the allowed lateness until it is counted, and see how much longer every result now takes.'),
    P('The **watermark** is a statement: “I do not expect anything older than this”. It is a guess. Generous guesses give late results, tight guesses drop data. Good systems publish an early number, correct it when stragglers come in, and count what they had to throw away.'),
    RUN('''
    # (minute of the event, minute of arrival)
    events = [(1, 1), (2, 2), (4, 4), (3, 6), (6, 6), (7, 8), (4, 11), (11, 12), (12, 12)]

    def windows(events, size, lateness):
        open_, done, dropped, newest = {}, {}, 0, 0
        for happened, arrived in events:
            newest = max(newest, happened)
            start = happened // size * size
            if start in done:
                dropped += 1
                continue
            open_[start] = open_.get(start, 0) + 1
            for s in [s for s in open_ if s + size <= newest - lateness]:
                done[s] = open_.pop(s)
        return {**done, **open_}, dropped

    for lateness in [0, 2, 5]:
        print("wait", lateness, "minutes:", *windows(events, 5, lateness))
    '''),
    H2('Bloom filters: have I seen this before?', 'membership'),
    P('A browser checks every address against a list of millions of dangerous ones. Sending every address to a server would be slow and would tell the server everything. A **Bloom filter** fits the list into a few megabytes by not storing it. It sets a few bits for every member and later asks whether all of them are set.'),
    LAB('bloom', 'Add ten words and ask for one you never added. Sooner or later the filter says “probably”. It never says “no” to something that is in it.'),
    RUN('''
    import hashlib

    class Bloom:
        def __init__(self, bits, hashes):
            self.bits, self.hashes, self.data = bits, hashes, bytearray(bits // 8 + 1)
        def places(self, item):
            for i in range(self.hashes):
                h = hashlib.blake2b(item.encode(), digest_size=8, salt=bytes([i])).digest()
                yield int.from_bytes(h, "big") % self.bits
        def add(self, item):
            for p in self.places(item):
                self.data[p // 8] |= 1 << p % 8
        def __contains__(self, item):
            return all(self.data[p // 8] >> p % 8 & 1 for p in self.places(item))

    f = Bloom(bits=100_000, hashes=7)
    for i in range(10_000):
        f.add(f"bad-{i}.example")
    missed = sum(f"bad-{i}.example" not in f for i in range(10_000))
    wrong = sum(f"good-{i}.example" in f for i in range(10_000))
    print(len(f.data), "bytes, missed", missed, ", false alarms", wrong, "of 10000")
    '''),
    P('Ten bits per entry and about one percent false alarms, whatever the length of the entries. Every five extra bits divide the error by roughly ten. When the filter says “probably”, look in the real list. Most of the time you will not have to. One thing is impossible: removing an entry, because its bits may belong to others too. Cuckoo filters can.'),
    LAB('cuckoofilter', 'Insert, query and delete. Then fill it above 95% and watch an insertion push others from place to place until it gives up.'),
    H2('HyperLogLog: how many different ones?', 'distinct'),
    P('Counting distinct visitors exactly means remembering all of them. **HyperLogLog** remembers something else: the longest run of zeros at the start of any hash it has seen. A run of ten zeros happens once in a thousand hashes, so if you have seen one, you have probably seen about a thousand different items. Repeats give the same hash and change nothing.'),
    LAB('hll', 'Add a thousand different items, then the same thousand again. The estimate stays where it was.'),
    P('One such guess is wild. Average many of them, one per “register”, and it becomes tame: 1.5 KB give an error of about two percent for billions of items. Two sketches from two servers can be combined by taking the larger value of each register, and the result is as if one server had seen everything. That property, being **mergeable**, is what makes sketches so useful.'),
    H2('Count-Min sketch: which ones are most frequent?', 'frequent'),
    LAB('countmin', 'Add items and compare the estimate with the truth. The estimate can be too high, when others share all its cells. It is never too low.'),
    P('A Count-Min sketch answers “how often did X occur?” for any X. To keep a list of the most frequent pages, combine it with a small list of candidates: whenever a page’s estimate exceeds the smallest one on the list, it takes that place. Rare items may be badly overestimated. Heavy ones hardly at all, and those are the ones you asked about.'),
    H2('Percentile sketches: the slowest one percent', 'quantiles'),
    P('An average response time of 80 ms can hide a second-long wait for one customer in a hundred. Percentiles show it, and they cannot be averaged: the p99 of two servers is not the mean of their p99s. Sketches for percentiles count values in buckets whose width grows with the value, so that the answer is always within, say, one percent of the true one.'),
    LAB('ddsketch', 'Turn the accuracy up and see how many buckets it costs. The relative error stays under the limit for microseconds and for minutes alike.'),
    H2('MinHash and reservoir sampling: similar, and a fair sample', 'similar'),
    P('Are two pages nearly the same? Comparing millions of pages with one another is hopeless. **MinHash** gives every page a signature of a few numbers, made so that the share of equal numbers estimates the share of common words.'),
    LAB('minhash', 'Edit one of the two texts slightly, then heavily, and compare the estimate with the truth. Use a longer signature and watch the estimate calm down.'),
    P('And when nothing else fits, keep a sample. The difficulty is that you do not know how long the stream will be, so you cannot decide in advance to keep “every thousandth”. **Reservoir sampling** solves this in four lines, and every element has the same chance of ending up in the sample.'),
    LAB('reservoir', 'Step the stream through the reservoir. The 100th element gets in with probability k/100, and that is exactly enough to make up for being late.'),
    EX('stream-ex-reservoir', 'A fair sample of an endless stream', 'py',
       'Write `reservoir(stream, k, rng)`. Go through the stream once. Put the first k elements into a list. For element number n (starting at 1) after that, choose a random position from 0 to n − 1 with `rng.randrange(n)`. If the position is below k, replace the element there. Return the list. `stream` may be a generator, so you cannot ask for its length.',
       '''
       def reservoir(stream, k, rng):
           kept = []
           for n, item in enumerate(stream, 1):
               if len(kept) < k:
                   kept.append(item)
               else:
                   place = rng.randrange(n)
                   if place < k:
                       kept[place] = item
           return kept
       ''',
       hints=['`enumerate(stream, 1)` counts from 1.', 'Most late elements are not chosen. That is right.'],
       starter='def reservoir(stream, k, rng):\n    return list(stream)[:k]',
       check='''
       import random
       from collections import Counter
       r = random.Random(5)
       assert reservoir((x for x in range(3)), 5, r) == [0, 1, 2]
       counts = Counter()
       for _ in range(4000):
           s = reservoir((x for x in range(20)), 5, r)
           assert len(s) == 5 and len(set(s)) == 5
           counts.update(s)
       assert min(counts[i] for i in range(20)) > 850 and max(counts.values()) < 1150, "every element should appear about 1000 times"
       ''',
       why='Element number n enters with probability k/n. Those already inside survive this step with probability 1 − 1/n, and the product of all these steps is again k/n for each. So the sample is fair at **every** moment, without knowing how much is still to come.'),
    H2('Time-series compression: storing what must be kept', 'timeseries'),
    P('Measurements are kept too, only packed well. Readings come at regular intervals and change little, so a time-series database stores differences of differences. A point that would need 16 bytes shrinks to little more than one.'),
    LAB('gorilla', 'Compare a flat line, a slow curve and pure noise. Compression is prediction: what can be predicted costs almost nothing.'),
    H2('Differential privacy: publish numbers without publishing people', 'privacy'),
    P('“The average salary of the seven people in this office” and, next month, after one has left, “of the six”. Two harmless averages, one exact salary. Removing names does not help against this. **Differential privacy** adds random noise of a carefully chosen size to every answer, so that nobody can tell whether any one person was in the data.'),
    LAB('diffpriv', 'Move ε down until the two curves lie on top of each other. At that point nobody can tell the two data sets apart, and the published number has become quite wrong. Find a compromise.'),
    P('Every published answer uses up some of the privacy budget, and the budgets add up. This is why a careful office answers a hundred good questions and refuses the hundred-and-first.'),
    H2('Practice', 'practice'),
    TABLE(['Question about a stream', 'Tool', 'Error you accept'], [
        ['Seen before?', 'Bloom or cuckoo filter', 'some false “yes”'],
        ['How many different?', 'HyperLogLog', 'a few percent either way'],
        ['How often did X occur?', 'Count-Min sketch', 'too high, never too low'],
        ['p95, p99?', 'DDSketch, t-digest', 'a fixed relative error'],
        ['Nearly the same?', 'MinHash', 'shrinks with signature length'],
        ['Anything, later', 'reservoir sample', 'that of any sample'],
    ]),
    EX('stream-ex-merge', 'Merge two servers', 'py',
       'Each server keeps a HyperLogLog as a list of registers and a Count-Min sketch as a list of rows of counts. Write `merge_hll(a, b)` and `merge_cm(a, b)`, which return the sketch one server would have if it had seen both streams.',
       '''
       def merge_hll(a, b):
           return [max(x, y) for x, y in zip(a, b)]

       def merge_cm(a, b):
           return [[x + y for x, y in zip(r, s)] for r, s in zip(a, b)]
       ''',
       hints=['HyperLogLog merging is mergeable, as the distinct-count section describes.', 'The Count-Min sketch section says how two partial sketches combine.'],
       starter='def merge_hll(a, b):\n    return [x + y for x, y in zip(a, b)]\n\ndef merge_cm(a, b):\n    return a',
       check='assert merge_hll([3,0,5],[1,4,5]) == [3,4,5]\nassert merge_cm([[1,2],[0,3]],[[4,0],[1,1]]) == [[5,2],[1,4]]',
       why='Both sketches give the same result whether the data were seen in one go or in parts. That is what makes them useful: a thousand servers count on their own, and only a few kilobytes travel. Counting distinct visitors with ordinary numbers could not be added up like that.'),
    EX('stream-ex-bloom', 'Set and test the bits', 'py',
       'A Bloom filter stores bits in a `bytearray` and uses `places(item)` to return bit positions. Write `bloom_add(bits, places, item)` to set them, and `bloom_contains(bits, places, item)` to return whether all are set.',
       '''
       def bloom_add(bits, places, item):
           for position in places(item):
               bits[position // 8] |= 1 << position % 8

       def bloom_contains(bits, places, item):
           return all(bits[p // 8] >> p % 8 & 1 for p in places(item))
       ''',
       hints=['Each bit position lies in one byte of the array; set every position that `places` returns.', '`bloom_contains` should succeed only when every one of those bits is on.'],
       starter='def bloom_add(bits, places, item):\n    pass\n\ndef bloom_contains(bits, places, item):\n    return False',
       check='bits = bytearray(2)\ndef places(s):\n    return [0, 7] if s == "a" else [7, 15]\nbloom_add(bits, places, "a")\nassert bloom_contains(bits, places, "a")\nassert not bloom_contains(bits, places, "b")\nbloom_add(bits, places, "b")\nassert bloom_contains(bits, places, "b")',
       why='The filter never says “no” to a member because every bit was set at insert time. A “probably” means every bit is on, which may be a coincidence.'),
    EX('stream-ex-watermark', 'Close event-time windows', 'py',
       'Events are `(minute_of_event, minute_of_arrival)` pairs. Write `windows(events, size, lateness)`: tally event-time windows as in the watermark section and lab, respect the allowed lateness when closing them, count late events as dropped, and return `(counts_dict, dropped)`.',
       '''
       def windows(events, size, lateness):
           open_, done, dropped, newest = {}, {}, 0, 0
           for happened, arrived in events:
               newest = max(newest, happened)
               start = happened // size * size
               if start in done:
                   dropped += 1
                   continue
               open_[start] = open_.get(start, 0) + 1
               for s in [s for s in open_ if s + size <= newest - lateness]:
                   done[s] = open_.pop(s)
           return {**done, **open_}, dropped
       ''',
       hints=['Track the largest event time seen so far; arrival time does not define the window.', 'Once a window is closed, a belated event for that window belongs in `dropped`.'],
       starter='def windows(events, size, lateness):\n    return {}, 0',
       check='events = [(1,1),(2,2),(4,4),(3,6),(6,6),(7,8),(4,11),(11,12),(12,12)]\nassert windows(events, 5, 0) == ({0: 4, 5: 2, 10: 2}, 1)\nassert windows(events, 5, 5) == ({0: 5, 5: 2, 10: 2}, 0)\nlate = [(0, 10), (1, 1), (2, 2), (3, 3), (4, 4), (5, 5)]\nassert windows(late, 5, 0) == ({0: 5, 5: 1}, 0)',
       why='Late events reopen nothing that was already closed unless you widen lateness. Every result waits for that trade-off.'),
    EX('stream-ex-idempotent', 'Make handling safe to repeat', 'py',
       'Under at-least-once delivery the same `(id, delta)` event may arrive twice. State is `(balance, seen)` with `seen` holding ids already applied. Write `apply(state, event)` so repeating an id is harmless, as the chapter describes for idempotent handling.',
       '''
       def apply(state, event):
           balance, seen = state
           event_id, delta = event
           if event_id in seen:
               return state
           seen = set(seen)
           seen.add(event_id)
           return balance + delta, frozenset(seen)
       ''',
       hints=['Copy `seen` before you add to it if the caller may reuse the old set.', 'Idempotent handling, in the events section, means a second delivery changes nothing.'],
       starter='def apply(state, event):\n    balance, seen = state\n    event_id, delta = event\n    return balance + delta, seen',
       check='s = (10, frozenset())\ns = apply(s, (1, 5))\nassert s == (15, frozenset({1}))\ns2 = apply(s, (1, 5))\nassert s2 == s and s == (15, frozenset({1}))',
       why='At-least-once delivery may run the same event twice. Updating the balance only once makes a repeat harmless.'),
    CHECK('stream-check', 'Check your understanding',
          Q('A Bloom filter says “not in the set”. How sure is that?', [('Certain', True), ('Probably right', False)], 'Adding an item sets all of its bits. One zero proves it was never added.'),
          Q('Server A has a p99 of 200 ms and server B of 400 ms. What is the p99 of both together?', [('It cannot be computed from these two numbers', True), ('300 ms', False)], 'It depends on how much traffic each had and on the whole distribution. Merge sketches, not percentiles.'),
          Q('Why do many systems process some events twice?', [('After a crash they repeat what may not have been finished', True), ('To check the result', False)], 'The alternative is to lose events. Make handling safe to repeat.'),
          Q('What does a watermark trade?', [('Waiting time against completeness', True), ('Memory against speed', False)], 'Waiting longer catches more late events and delays every result.')),
    H2('See it for real: sketches in tools you have', 'real'),
    P('DuckDB, and most analytical databases, have these built in: `approx_count_distinct(x)` is a HyperLogLog, `approx_quantile(x, 0.99)` a percentile sketch. Redis has `PFADD` and `PFCOUNT` for distinct counts, and Bloom filters too. Try the first two on any large file and compare with the exact answer and its running time.'),
    CODE('sql', '''
    SELECT count(DISTINCT user_id) AS exact,
           approx_count_distinct(user_id) AS estimate,
           quantile_cont(bytes, 0.99) AS p99,
           approx_quantile(bytes, 0.99) AS p99_estimate
    FROM 'events.csv';
    '''),
    P('To see a real log with partitions and readers on your Mac, start Redpanda or Kafka in a container, an isolated Linux environment that [Containers](#containers) builds, and use `rpk` or `kcat`. The [Apache Kafka introduction](https://kafka.apache.org/intro) explains the words, and the [DataSketches documentation](https://datasketches.apache.org/) the mathematics.'),
    H2('Key terms and what comes next', 'glossary-and-next-steps'),
    P('You can store data, question it and count it while it rushes past. So far you are the only one who sees the answers, in a terminal. Next: [How the Web Works](#web-intro) puts them in front of other people. Later, [Machine Learning Fundamentals](#ml) turns examples into predictions.'),
]

CHAPTER = chapter('data-stream', 'Streams and Sketches: Too Much to Keep',
                  'Answer questions about endless data in one pass, with a few kilobytes and a known error.', 'datamining', 135,
                  ['Tell event time from arrival time', 'Choose a sketch for a question and name its error', 'Merge summaries from several machines', 'Publish statistics without exposing people'],
                  blocks, [('stream (data)', 'data that arrive without end and are seen once'),
                           ('watermark', 'a stream processor’s statement that nothing older is expected'),
                           ('sketch', 'a small summary that answers one kind of question approximately'),
                           ('Bloom filter', 'a bit array that can say “certainly not” or “probably” about membership'),
                           ('HyperLogLog', 'a sketch that estimates how many different items were seen'),
                           ('reservoir sampling', 'keeping a fair sample of a stream of unknown length'),
                           ('at-least-once', 'a delivery promise under which an event may be handled twice but not lost'),
                           ('differential privacy', 'adding noise so that no answer reveals whether one person is in the data')],
                  part='data', file='28.041-stream.gm',
                  needs=['structures', 'datascience', 'py-modules'],
                  summary=[
                      'A stream is a table that never ends. After a crash you either lose a record or handle it twice; make the handling idempotent.',
                      'Count by event time, not arrival time. A watermark is a guess that nothing older will still arrive.',
                      'A Bloom filter can say “certainly not” or “probably”. HyperLogLog estimates how many different items were seen, and two sketches can be merged.',
                      'A Count-Min sketch may overestimate a count and never underestimates it. Percentiles from several machines cannot be averaged; merge the sketches.',
                      'Differential privacy adds noise so that no published number reveals whether one person was in the data. Each answer spends some of the budget.',
                  ])
