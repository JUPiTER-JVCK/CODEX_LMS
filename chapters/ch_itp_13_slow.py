from lib import *
from itp import *
import json

# Field Projects P13. Chapter file 43p-4-itp-13-slow.gm. Files: labs/itp/p13-slow. Labs: itpkit (a), itpslow (src/ws-9-itp-d.js).
# Facts: docs/itp-facts.md (Web Studio: Connection tab, timing DNS, Connect, TLS, Request, Waiting, Download).

PJ = 'p13-slow'
M = json.loads(text(PJ, 'measured.json'))


def mid(name):
    t = sorted(x['total'] for x in M[name])
    return t[len(t) // 2]


def row(x):
    return (f"redirects {x['redirects']} ({x['redirected']:7.1f} ms)  connect {x['connect']:6.1f}  wait {x['wait']:7.1f}  load {x['load']:7.1f}  total {x['total']:7.1f} ms  {x['bytes']:,} bytes")


SEARCH = sorted(x['total'] for x in M['search'])
AVERAGE = sum(SEARCH) / len(SEARCH)
TEN = sorted(x['total'] for x in M['till10'])
PARTS = sum(x['total'] for x in M['parts'])

blocks = [
    P('''[P12](#itp-phone) asked what a phone still remembered. This last Field Project asks where time goes when a page feels slow.
    “The website is slow.” Hardly any report is as frequent, and hardly any is as useless. Is it slow for everybody? Always? The first time only? Which page? And above all: **where** does the time go? There are at least six different illnesses with the same symptom, and the treatment for one makes another worse. In this project you get a ward with six patients. You examine each, make a diagnosis, and only then think about the treatment.'''),
    about('Web Studio → Requests → Connection (DNS, Connect, TLS, Request, Waiting, Download)', 'Web Studio → Requests: sending the same request again and comparing', 'the terminal beside it for `measure.py`'),
    danger('**Measure your own servers.** `slow.py` runs on your computer and is reachable only from there. A single request to a foreign website is a visit. Hundreds in parallel are an attack, whatever you meant by them.'),

    kit(PJ, 'The ward, a measuring tool, a chart to fill in, and the measurements that the lab on this page uses.'),
    toolbox([
        ['Split one request into its phases', 'Web Studio → Requests → Send → Connection: DNS, Connect, TLS, Request, Waiting, Download', "`curl -w '…%{time_starttransfer}…'`"],
        ['See the redirects', 'the same tab: one bar for every hop, with its status and address', '`curl -sIL URL`'],
        ['See all files of a page', 'the browser’s Network pane (see [DevTools](#devtools))', 'the browser’s Network pane'],
        ['Measure many times', '—', '`measure.py URL -n 40`'],
        ['Measure with several at the same time', '—', '`measure.py URL -n 10 -p 10`, `hey`, `k6`'],
    ]),

    H2('The five request phases: name, connect, TLS, waiting, loading', 'phases'),
    TABLE(['Phase', 'What happens', 'If it is long, look at'], [
        ['Name', 'the DNS question', 'the DNS server; the second time it should be gone'],
        ['Connect', 'one round trip', 'the distance, the Wi-Fi'],
        ['TLS', 'one or two round trips', 'the distance, old versions of TLS'],
        ['**Waiting**', 'the round trip to the server, then the work of the server', 'the distance, the program and its database'],
        ['**Loading**', 'the bytes arrive', 'the size and the line'],
    ]),
    P('''The first three depend on the way, Waiting depends on the distance and on the server, and Loading depends on the amount. That is why the first measurement already excludes most suspects. [HTTP and TLS](#http/timing) is the home of these phases. `curl` measures all of them. The numbers are counted from the start, so the length of a phase is the difference between two of them:'''),
    SH('''
    curl -so /dev/null https://example.com -w 'name    %{time_namelookup}\\nconnect %{time_connect}\\ntls     %{time_appconnect}\\nfirst   %{time_starttransfer}\\ntotal   %{time_total}\\nbytes   %{size_download}\\n'
    '''),

    H2('Measure the healthy page and three slow ones: the ward', 'ward'),
    SH('''
    cd ~/lab/itp/p13-slow
    python3 slow.py &                                            # http://127.0.0.1:8076/
    python3 measure.py http://127.0.0.1:8076/ok -n 3             # the healthy one, for comparison
    python3 measure.py http://127.0.0.1:8076/report -n 3
    '''),
    TEXT('\n'.join(f'    /{n:7} {row(M[n][1])}' for n in ('ok', 'report', 'photo', 'old'))),
    P('''Three patients, each a little over a second. Whoever looks only at the total sees three equal cases. Look at the columns: the first waits, the second loads, the third is sent from door to door. These are three different illnesses.'''),
    WIDGET('itpslow', project=PJ),

    H2('Tail latency and load: Two that hide', 'hidden'),
    P(f'''The last two patients are healthy, as long as you measure **once**. `/search` answers in {SEARCH[len(SEARCH) // 2]:.0f} ms. Whoever measures five times is satisfied. Of {len(SEARCH)} measurements, however, {sum(t > 1000 for t in SEARCH)} took {SEARCH[-1] / 1000:.1f} seconds. The average is {AVERAGE:.0f} ms, a value that **nobody** ever experienced. That is why you state the middle and the slow end, never the average alone. See [Reliability](#reliability/tail).'''),
    TERM(f'''
    $ python3 measure.py http://127.0.0.1:8076/search -n {len(SEARCH)}
    {len(SEARCH)} runs: middle {SEARCH[len(SEARCH) // 2]:.0f} ms, 95% below {SEARCH[min(len(SEARCH) - 1, int(len(SEARCH) * .95))]:.0f} ms, slowest {SEARCH[-1]:.0f} ms
    $ python3 measure.py http://127.0.0.1:8076/till -n 10 -p 10
    10 runs: middle {TEN[5]:.0f} ms, 95% below {TEN[-1]:.0f} ms, slowest {TEN[-1]:.0f} ms
    '''),
    P(f'''`/till` needs {mid('till'):.0f} ms, every time. But if ten customers come at once, the last one waits {TEN[-1] / 1000:.1f} seconds, because only one is served at a time. During development nobody notices, because the developer is alone. On the first busy day everybody notices. The stairs in the picture are the sign: each one waits a little longer than the one before.'''),
    CALLOUT('tip', 'Three questions before every measurement',
            '**Once or often?** A single value says nothing about the bad days. **Alone or in company?** Some illnesses appear only under load. **First or second time?** The second time names, connections and files are in some cache. Measure both, and write down which one it was.'),

    H2('The treatment', 'treatment'),
    TABLE(['Diagnosis', 'Helps', 'Does not help'], [
        ['the server thinks too long', 'compute in advance, an index in the database, keep the result', 'a faster line, smaller pictures'],
        ['too many bytes', 'compress, smaller pictures, a server close by', 'a faster database'],
        ['redirects', 'correct the link', 'everything else'],
        ['many files one after the other', 'announce them at the start, bundle them, HTTP/2', 'making each file a little smaller'],
        ['rarely, but then terribly', 'find out what is different in these cases', 'looking at averages'],
        ['one at a time', 'remove the lock, more connections to the database', 'optimising the single request'],
    ]),
    P(f'''The right-hand column is the more important one. In the fourth case each of the 20 files takes {PARTS / 20:.0f} ms, and together they need {PARTS / 1000:.1f} seconds. If you made each a tenth faster, you would save a tenth. If they are fetched side by side, you save nine tenths.'''),
    H2('Practice', 'practice'),
    EX('itp-slow-ex1', 'From points in time to phases', 'py',
       '`t` contains the values of `curl` in seconds since the start: `namelookup`, `connect`, `appconnect` (0 without TLS), `starttransfer`, `total`. Write `phases(t)`, which returns a dictionary with the **length** of `name`, `connect`, `tls`, `waiting` and `loading` in whole milliseconds, and `longest(t)`, which returns the name of the longest phase.',
       '''
       def phases(t):
           secured = t["appconnect"] or t["connect"]
           points = {"name": (0, t["namelookup"]), "connect": (t["namelookup"], t["connect"]), "tls": (t["connect"], secured),
                     "waiting": (secured, t["starttransfer"]), "loading": (t["starttransfer"], t["total"])}
           return {name: round((b - a) * 1000) for name, (a, b) in points.items()}

       def longest(t):
           p = phases(t)
           return max(p, key=p.get)
       ''',
       hints=['Each value contains all those before it.', 'Without TLS `appconnect` is 0. Then waiting begins at `connect`.'],
       starter='def phases(t):\n    return {"name": round(t["namelookup"] * 1000), "connect": round(t["connect"] * 1000), "tls": round(t["appconnect"] * 1000), "waiting": round(t["starttransfer"] * 1000), "loading": round(t["total"] * 1000)}\n\ndef longest(t):\n    p = phases(t)\n    return max(p, key=p.get)',
       check='a = dict(namelookup=0.012, connect=0.047, appconnect=0.121, starttransfer=1.325, total=1.331)\nassert phases(a) == {"name": 12, "connect": 35, "tls": 74, "waiting": 1204, "loading": 6}, phases(a)\nassert longest(a) == "waiting"\nb = dict(namelookup=0.001, connect=0.002, appconnect=0, starttransfer=0.004, total=1.319)\nassert phases(b)["tls"] == 0 and phases(b)["waiting"] == 2 and longest(b) == "loading"',
       why='“total” is always the largest number and says nothing. The differences say everything.'),

    PROJECT('itp-slow-pr', 'Six patients, six diagnoses', 'intermediate', 90, ['HTTP', 'performance', 'measurement', 'diagnosis'],
            H3('1. Question and scope'), P('''For each patient: where does the time go, why, and what would help? Scope: the server on your own computer.'''),
            H3('2. The healthy one first'), P('''Measure `/ok` ten times. That is your ruler: how fast is this computer when nothing is wrong?'''),
            H3('3. Examine'), P('''Each page five times. Fill in the first three columns of `chart.txt`. Do not write a diagnosis yet.'''),
            H3('4. Examine again'), P('''Those that seem healthy: forty times one after the other, then ten at the same time.'''),
            H3('5. Diagnosis'), P('''One sentence for each patient, with the numbers that support it. Then look into `slow.py`. Were you right?'''),
            H3('6. Treat one'), P('''Copy `slow.py` and cure one page. Measure before and after, in the same way. State the improvement for the middle **and** for the slow end.'''),
            H3('7. A real case'), P('''Take a page of your own that seems slow to you. Go through the same steps. Write a report of half a page: symptom, measurement, diagnosis, proposal, and what you could not measure.''')),

    CHECK('itp-slow-check', 'Check your understanding',
          Q('Connect 20 ms, waiting 30 ms, loading 4,000 ms. What do you propose?', [('Make the transferred data smaller', True), ('Speed up the database', False), ('Use another DNS server', False)], 'The server has long been finished. The bytes are on their way.'),
          Q('Users complain, but your own test always shows 40 ms. What do you do next?', [('Measure often, and with several at the same time', True), ('Tell them that it is quick', False)], 'Two of the six illnesses are invisible in a single measurement.'),
          Q('A page redirects five times. The round trip is 150 ms. What does that cost?', [('At least 750 ms before the page even begins', True), ('Nothing, redirects have no content', False)], 'Every stop is a complete request.'),
          Q('What is wrong with “the average is 160 ms”?', [('It hides that most are at 40 ms and a few at 1,500 ms', True), ('Nothing, if it was measured often enough', False)], 'State the middle and the slow end.')),


    H2('See it for real', 'real'),
    SH('''
    # ten measurements of your own page: waiting time and total
    for i in $(seq 10); do curl -so /dev/null -w '%{time_starttransfer} %{time_total}\\n' https://YOUR-PAGE.example/; done | sort -n
    '''),

    H2('Key terms and what comes next', 'next'),
    P('''That is the last Field Project. In these projects you investigated. Next: [Projects: Find Yours](#pr-map) turns this round: now you build. If you want to know before your users do that a page has become slow, choose [Watch Your Own Systems](#pr-watch) there. The [map of all thirteen](#itp-intro) shows which Field Projects you skipped, and later the [capstone](#capstone) puts the tools of the whole book into one program of your own.'''),]

terms = [
    ('median', 'the middle value: half of all measurements are quicker, half slower'),
    ('contention', 'waiting for something that only one can use at a time'),
]

CHAPTER = chapter('itp-slow', 'P13: Why Is This Page So Slow?',
                  'Six pages with the same symptom and six different illnesses: split each request into its phases, measure often enough, and find the treatment that fits',
                  'itp-phone', 90,
                  ['Split a request into name, connect, TLS, waiting and loading',
                   'Tell six causes of slowness apart',
                   'Recognise problems that appear only rarely or only under load',
                   'Propose a treatment that fits the diagnosis, and prove that it helped'],
                  blocks, terms, level='intermediate', part='proj', file='43p-4-itp-13-slow.gm', section=SECTION,
                  needs=['http', 'reliability', 'stats'],
                  summary=[
                      'Split a request into name, connect, TLS, waiting and loading. The length of a phase is the difference between two curl times.',
                      'Six illnesses share the same symptom. The treatment for one makes another worse.',
                      'A single measurement hides the rare slow case and the case that appears only under load.',
                      'State the middle and the slow end, never the average alone.',
                      'Treat one cause, measure before and after, and write what you could not measure.',
                  ])
