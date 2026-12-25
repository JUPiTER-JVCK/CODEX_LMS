from more import *

blocks = [
    P('[Distributed Systems](#distributed) showed what several machines can still promise when messages, clocks and machines fail. At ten in the morning everything is fine. At five past ten the shop is down, although no machine has failed. A single service had become slow, the requests piled up in front of it, the callers ran out of threads, their callers too, and in the end everybody was waiting for everybody. Most large failures look like this: not a bang but a traffic jam. This chapter shows how to measure reliability, how to keep a small problem small, and how to find the cause when you have forty services and one slow page.'),
    H2('SLOs and error budgets: how reliable, exactly?', 'slo'),
    P('“Always” is not a goal. It is not achievable, and nobody would notice the difference between 99.99% and 100%, because their own Wi-Fi fails more often. So agree on a number. An **SLO** (service level objective) says: this share of requests should be good. What is missing from 100% is not a disgrace but a **budget**. You may spend it, on new versions, experiments and bad luck.'),
    LAB('slo', 'Choose a target and look at the minutes per month. Then raise the current error rate and see how quickly the budget melts.'),
    EX('rel-ex-budget', 'Spend the budget', 'py',
       'Write `budget(target, days)`: how many minutes of complete failure does a target such as 0.999 allow in so many days? Then write `burn(errors, requests, target)`: how many times faster than planned is the budget being spent? A value of 1 means that it lasts exactly to the end of the period. And `alert(burn_1h, burn_5m)`: return `"page"` if both are at least 14.4, `"ticket"` if both are at least 3, otherwise `"ok"`.',
       '''
       def budget(target, days):
           return (1 - target) * days * 24 * 60

       def burn(errors, requests, target):
           return errors / requests / (1 - target) if requests else 0.0

       def alert(burn_1h, burn_5m):
           slower = min(burn_1h, burn_5m)
           return "page" if slower >= 14.4 else "ticket" if slower >= 3 else "ok"
       ''',
       hints=['A target of 99.9% allows an error rate of 0.1%. An actual rate of 1% is ten times as much.', 'Both windows have to be over the limit: the long one shows that it matters, the short one that it is still going on.'],
       starter='def budget(target, days):\n    return target * days * 24 * 60\n\ndef burn(errors, requests, target):\n    return errors / requests\n\ndef alert(burn_1h, burn_5m):\n    return "page" if burn_1h > 1 else "ok"',
       check='assert abs(budget(0.999, 30) - 43.2) < 1e-6 and abs(budget(0.99, 7) - 100.8) < 1e-6\nassert abs(burn(10, 1000, 0.999) - 10) < 1e-6 and burn(0, 0, 0.999) == 0\nassert alert(20, 20) == "page" and alert(20, 5) == "ticket" and alert(20, 0) == "ok" and alert(0.5, 30) == "ok"',
       why='Two windows, because each alone misleads. The long one proves that it is serious, the short one that it is **still** going on. An alarm that also rings when everything is over will be ignored next time.'),
    P('Why 14.4? At this rate 2% of a monthly budget is gone within an hour. The advantage of such an alarm over “CPU above 80%” is that it asks what matters: are **customers** suffering, and quickly enough that somebody has to get up?'),
    H2('Percentiles: the average lies', 'tail'),
    P('“Our average response time is 80 ms.” Nobody experiences the average. Out of a hundred visitors, ninety-nine may wait 50 ms and one three seconds. So you state **percentiles**: p50 is the middle, p99 the value that 99 of 100 stay below.'),
    LAB('taillatency', 'Send one request to one server, then to a hundred. What was rare for one becomes the normal case for the page.'),
    RUN('''
    # one page asks many services at the same time and waits for the slowest
    for parts in [1, 10, 50, 100]:
        print(f"{parts:3} parts: {1 - 0.99 ** parts:4.0%} of all pages contain at least one answer from the slowest hundredth")
    '''),
    P('Never average percentiles. The p99 of two machines is not the mean of the two values. Add up the distributions (histograms) and read the percentile off the sum. You have seen the tools for that in [Streams and Sketches](#data-stream).'),
    H2('Overload and rate limits: traffic jams', 'overload'),
    P('A service can deal with 100 requests per second and receives 120. The queue grows by 20 every second. After a minute, everybody waits twelve seconds. By then the first have given up and pressed “reload”. The server works on answers nobody is waiting for any more, and the useful work falls to nearly nothing. The way out sounds impolite: **refuse some immediately**, so that the others are served.'),
    LAB('loadshed', 'Raise the load above the limit and compare the useful work of both servers.'),
    RUN('''
    from collections import deque

    def server(limit, arrivals=120, capacity=100, patience=5, seconds=60):
        """Useful answers per second at the end. Whoever has waited longer than `patience` is gone, but the server does not know."""
        queue, useful = deque(), 0
        for now in range(seconds):
            for _ in range(arrivals):
                if limit is None or len(queue) < limit:
                    queue.append(now)
            useful = sum(now - queue.popleft() <= patience for _ in range(min(capacity, len(queue))))
        return useful

    print("endless queue:       ", server(None), "useful answers per second")
    print("at most 200 waiting: ", server(200), "useful answers per second")
    '''),
    P('The refusal is `503 Service Unavailable` with a `Retry-After` header. If one single customer is the cause, limit that one customer. The usual method hands out tokens at a fixed rate and allows a small stock. [Web APIs](#apis/limits) already showed the token bucket from the client’s side; here the server writes the bucket and refuses the extra work.'),
    LAB('ratelimit', 'Use up the bucket with a burst, then send at exactly the refill rate.'),
    EX('rel-ex-bucket', 'Limit fairly', 'py',
       'Write a class `Bucket(rate, size)`: `rate` tokens per second, at most `size` in stock, full at the beginning. `allow(now)` returns `True` and takes a token if at least one is there. Do not use a clock that ticks. Calculate at each call how many have been added since the last one.',
       '''
       class Bucket:
           def __init__(self, rate, size):
               self.rate, self.size, self.tokens, self.last = rate, size, size, None

           def allow(self, now):
               if self.last is not None:
                   self.tokens = min(self.size, self.tokens + (now - self.last) * self.rate)
               self.last = now
               if self.tokens >= 1:
                   self.tokens -= 1
                   return True
               return False
       ''',
       hints=['Tokens may be fractions.', 'Remember the time of every call, also of the refused ones.'],
       starter='class Bucket:\n    def __init__(self, rate, size):\n        self.rate, self.size, self.used = rate, size, 0\n\n    def allow(self, now):\n        self.used += 1\n        return self.used <= self.size',
       check='b = Bucket(2, 5)\nassert [b.allow(0) for _ in range(6)] == [True] * 5 + [False]\nassert b.allow(0.25) is False and b.allow(0.5) is True and b.allow(0.5) is False\nassert [b.allow(100) for _ in range(6)] == [True] * 5 + [False], "the stock must not grow beyond its size"',
       why='The bucket allows a short burst and limits the average, which is how people behave. Calculating the refill at each call instead of with a timer means that a million buckets cost nothing as long as nobody asks.'),
    H3('Trying again, but properly'),
    P('If something fails, clients repeat. If a thousand clients repeat at the same instant, the service that is just getting up is knocked down again. Three rules: wait **longer** after each attempt, wait a **random** time, and give up at some point. [Web APIs](#apis/limits) already taught that backoff with jitter from the client’s side.'),
    RUN('''
    import random
    from collections import Counter
    random.seed(8)

    def wave(jitter):
        """1,000 clients fail at time 0 and try again after 1, 2, 4, 8 seconds. How many arrive in the busiest tenth of a second?"""
        arrivals = Counter()
        for _ in range(1000):
            t = 0
            for attempt in range(4):
                pause = 2 ** attempt
                t += random.uniform(0, pause) if jitter else pause
                arrivals[int(t * 10)] += 1
        return max(arrivals.values())

    print("all at the same time:", wave(False), "  with random waiting:", wave(True))
    '''),
    H2('Bulkheads and circuit breakers: watertight compartments', 'bulkheads'),
    P('A ship has bulkheads so that one hole does not sink it. If your shop asks for recommendations and that service hangs, the shop must still be able to sell. So every dependency gets its own small supply of threads or connections, a **pool**, a **time-out**, and an answer for the case that it does not answer.'),
    LAB('bulkhead', 'Slow one dependency down and compare: with a common supply all functions stop, with separate ones only the sick one.'),
    P('A **circuit breaker** goes further. After a few failures it does not even try for a while. That saves waiting and gives the other side a chance to recover. Then it lets a single request through as a test. The lab for the circuit breaker is in [Web APIs](#apis/limits).'),
    LAB('retry', 'Compare a thousand clients that all retry after one second with the same clients using random delays. Then trip the circuit breaker and watch it test the water before closing.'),
    P('And one more jam: a popular entry in the cache expires, and in the same instant a thousand requests compute it again.'),
    LAB('singleflight', 'Let a hundred requests arrive at the same moment. One works, ninety-nine wait for the result.'),
    H2('Caches and CDNs: keep the work away', 'cache'),
    P('The fastest request is the one that never reaches you. A **CDN** keeps copies of your files close to the visitors, in hundreds of cities.'),
    LAB('cdn', 'Make the first request and the second. Wait until the copy is too old and see that only a short question goes to the origin.'),
    P('Which copies may be kept where is decided by the header `Cache-Control`. The mistake that hurts most: a page with personal data that is cached publicly, so that the next visitor sees somebody else’s account. For such pages use `private, no-store`.'),
    H2('Metrics and tracing: where does the time go?', 'tracing'),
    P('A page needs two seconds, and twelve services took part. The logs of each say “everything normal”. For that you give each request a number at the entrance, and everybody passes it on. The result is a drawing of who waited for whom.'),
    LAB('tracing', 'Look for the bar that is long **and** has no longer bar beneath it. There the time is really spent.'),
    TABLE(['Signal', 'Answers', 'Tool'], [
        ['Metrics', '“is something wrong, and since when?”', 'Prometheus'],
        ['Traces', '“where?”', 'Jaeger, Tempo'],
        ['Logs', '“what exactly?”', 'Loki, OpenSearch'],
        ['Profiles', '“which line of code?”', 'py-spy, Pyroscope'],
    ]),
    P('**OpenTelemetry** is the common language for all of them. It is supported by nearly every language and product, so you are not tied to one vendor. For a start four figures per service are enough: requests, errors, duration, and how full it is. You build a complete monitoring yourself in the [project on watching](#pr-watch).'),
    H2('Feature flags: put it out without switching it on', 'flags'),
    P('A new function can be in the program for a long time before anybody sees it. A **feature flag** separates delivering from activating. First you, then your colleagues, then one in a hundred customers. If something is wrong, you turn it off, in seconds, without a new version.'),
    LAB('featureflags', 'Raise the share and see that those who already had it keep it. Then press the kill switch.'),
    EX('rel-ex-flag', 'The same people every time', 'py',
       'Write `enabled(flag, user, percent)`. The decision must be random across users and the same at each call. Compute SHA-256 of `f"{flag}:{user}"`, take the first four bytes as a number, modulo 10,000, and compare with `percent * 100`. Whoever is in at 10% must also be in at 20%.',
       '''
       import hashlib

       def enabled(flag, user, percent):
           number = int.from_bytes(hashlib.sha256(f"{flag}:{user}".encode()).digest()[:4], "big") % 10_000
           return number < percent * 100
       ''',
       hints=['The name of the flag belongs in the hash. Otherwise the same people would be the guinea pigs every time.'],
       starter='import random\n\ndef enabled(flag, user, percent):\n    return random.random() * 100 < percent',
       check='U = [f"u{i}" for i in range(5000)]\ndef on(flag, p): return {u for u in U if enabled(flag, u, p)}\nassert on("new", 10) == on("new", 10) and on("new", 10) <= on("new", 20)\nassert 400 < len(on("new", 10)) < 600 and on("new", 0) == set() and len(on("new", 100)) == 5000\nassert len(on("a", 10) & on("b", 10)) < 120, "different flags must hit different people"',
       why='Nothing has to be stored, and everybody gets the same answer on every server. Because the name of the flag is part of the hash, it is not always the same unlucky ten per cent who try out the new things.'),
    P('Remove flags once they have done their work. Each doubles the number of possible states of your program.'),
    H2('Chaos engineering: break it yourself', 'chaos'),
    P('You do not know whether the emergency plan works until you need it, or until you try it. Netflix lets a program switch off random servers during working hours. Then somebody is there who can repair it, and mistakes become visible while they are small.'),
    LAB('chaos', 'Kill a service and count who falls with it. Switch on the protection and repeat.'),
    OL('Say beforehand what you expect. “If the recommendations are gone, the shop sells as before.”',
       'Start small: a test system, then one server, a few minutes.',
       'Have the off switch in your hand.',
       'Repair what did not behave as expected, and repeat.'),
    H2('Post-mortems: after the fire', 'after'),
    P('Somebody deleted the wrong database. Who was it? That is the wrong question. Whoever is punished for mistakes conceals the next one. Ask instead: why was it possible with a single command? Why was there no question? Why did it take us two hours to notice? A good **post-mortem** has a timeline, the causes, what went well, and three things that somebody will change by a certain date. It names roles, not culprits.'),
    H2('Practice', 'practice'),
    CHECK('rel-check', 'Check your understanding',
          Q('Your SLO is 99.9% per month. How much complete downtime does it allow?', [('About 43 minutes', True), ('About 4 minutes', False), ('About 7 hours', False)], '0.1% of 43,200 minutes.'),
          Q('A page asks 100 services, and each is slow in 1% of cases. How many pages are slow?', [('About 63%', True), ('1%', False)], '1 − 0.99¹⁰⁰.'),
          Q('A service is overloaded. What helps the most customers?', [('Refusing some immediately', True), ('A longer queue', False), ('Longer time-outs', False)], 'In a long queue nobody is served in time.'),
          Q('Why is a random pause needed when repeating?', [('So that not all come back at the same moment', True), ('To confuse attackers', False)], 'Otherwise the wave hits again after exactly the same time.')),
    PROJECT('rel-project', 'Overload something on purpose', 'advanced', 90, ['load testing', 'metrics', 'resilience'],
            H3('Build a victim'), P('Write a small server that needs 50 ms of computing time per request, with four workers. Its limit is thus 80 requests per second.'),
            H3('Load it'), P('Install a load tester: `k6` or `hey`. The next section installs `hey` with Homebrew. Raise the load from 10 to 200 per second, and draw p50, p99 and the number of successful answers. Where does the curve bend?'),
            H3('Protect it'), P('Add a queue of limited length and quick refusals. Repeat the measurement. How many useful answers are there at 200 per second, before and after?')),
    H2('See it for real: a load test', 'real'),
    SH('''
    brew install hey
    python3 -m http.server 8000 --bind 127.0.0.1 --directory /tmp &
    hey -z 10s -c 50 http://127.0.0.1:8000/                  # 10 seconds with 50 clients at a time
    kill %1                                                  # stop the server; without --bind it listens on every interface
    '''),
    P('Look at the histogram and at the line for 99%, not at the average. Only test systems that belong to you: a load test against somebody else’s server is an attack. Google’s [Site Reliability Engineering](https://sre.google/books/) books are free to read. The chapters on overload and on alerting are the best that has been written about them. AWS explains [timeouts, retries and backoff with jitter](https://aws.amazon.com/builders-library/timeouts-retries-and-backoff-with-jitter/) from experience.'),
    H2('Key terms and what comes next', 'glossary-and-next-steps'),
    P('This part ran a service, packed it, rented the machines, described them as code, and kept the copies agreeing. In this chapter you chose every limit and every alarm yourself. The figures you collected are examples. Next: [Machine Learning Fundamentals](#ml) lets a program find its rule in examples, and then asks how far you can trust it.'),
]

CHAPTER = chapter('reliability', 'Reliability: Keep Small Problems Small',
                  'Error budgets, percentiles, overload, retries, traces and planned accidents.', 'distributed', 110,
                  ['Turn “reliable” into a number and an alarm', 'Protect a service against overload and slow neighbours', 'Repeat requests without making things worse', 'Find the slow part of a request that crosses many services'],
                  blocks, [('SLO', 'the agreed share of requests that should be good'),
                           ('error budget', 'the share of failures that the target allows'),
                           ('load shedding', 'refusing some requests quickly so that the rest can be served'),
                           ('backoff with jitter', 'waiting longer and at random before every further attempt'),
                           ('circuit breaker', 'a switch that stops calls to a failing service for a while'),
                           ('trace', 'the record of one request across all services it passes through'),
                           ('feature flag', 'a switch that activates code that has already been delivered'),
                           ('post-mortem', 'a written review of a failure that looks for causes, not culprits')],
                  part='srv', file='40a7-reliability.gm',
                  needs=['apis', 'distributed', 'data-stream'],
                  summary=['An SLO is the agreed share of requests that should be good. The rest is an error budget you may spend. An alarm watches how fast that budget burns.',
                           'The average hides the slow requests. Percentiles cannot be averaged; add the distributions and read the percentile off the sum.',
                           'When a service is overloaded, refuse some requests at once so the rest can be served. Retry with a longer, random pause, and give up.',
                           'A pool, a time-out and a circuit breaker keep one slow neighbour from taking the whole service down. A CDN keeps copies of files near the visitors.',
                           'A trace shows where one request spent its time. A post-mortem looks for causes, not culprits.'])
