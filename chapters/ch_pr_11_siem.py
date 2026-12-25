from buildkit import *


def rule(name):
    return '\n'.join(line for line in read('siem', f'rules/{name}.sql').splitlines() if not line.startswith('--'))


blocks = [
    P('Monday morning. The provider writes that somebody in your office network behaves “noticeably”. More they do not say. You have a recording of eight hours: six thousand packets, nine machines, ordinary people who read the news and print invoices. Three machines among them are doing something they should not. In this project you find them. In the end you have a desk that will find the next ones by itself: a sensor, a database, a handful of rules, a report.'),
    P('You can start here on the page. The database below contains the real logs of that day.'),
    TABLE(['You need', 'Details'], [
        ['Time', 'an evening for the hunt, a second one for the desk'],
        ['Chapters', '[Detection](#sec-detect), [SQL for Analysis](#sql-analytics), [Packet Capture with tcpdump](#capture)'],
        ['Tools', '`python3 -m pip install duckdb`; for your own recordings Zeek and Suricata'],
        ['You practise', 'getting an overview, forming a suspicion, turning it into a rule, testing the rule'],
    ]),
    KIT('siem', 'The recording, the logs, the rules and the tests. The file truth.json contains the solution.', 'Detective’s desk'),
    H2('Get an overview', 'overview'),
    P('**Zeek** reads the recording and writes a line for every conversation: who with whom, when, how long, how much. From six thousand packets it makes a table with 1,244 rows, and you can question that. `ts` is the time in seconds since midnight, `state` says how it ended: `SF` normally, `REJ` refused, `S0` no answer.'),
    SQL('SELECT orig, count(*) AS connections, count(DISTINCT resp) AS partners,\n       sum(sent) AS bytes_out, sum(state = \'REJ\') AS refused\nFROM conn\nGROUP BY orig\nORDER BY connections DESC;',
        'Who talks how much?', 'Real logs of one day. Change the query, or solve the tasks.', db='office', tasks=[
            ('Which five ports are used most often, and how often each? Columns: port, connections.', 'SELECT port, count(*) AS connections FROM conn GROUP BY port ORDER BY connections DESC, port LIMIT 5;', 'GROUP BY port, then ORDER BY and LIMIT.', True),
            ('How many connections were there in each hour of the day? Columns: hour (as a whole number), connections.', 'SELECT CAST(ts / 3600 AS INTEGER) AS hour, count(*) AS connections FROM conn GROUP BY hour ORDER BY hour;', 'ts / 3600 is the hour. CAST(… AS INTEGER) cuts off the rest.', True),
            ('Which addresses outside the office (not beginning with 10.) were contacted, and by how many different machines? Columns: resp, machines.', "SELECT resp, count(DISTINCT orig) AS machines FROM conn WHERE resp NOT LIKE '10.%' GROUP BY resp;", 'count(DISTINCT orig)', False)]),
    P('Do not look for evil yet. Get to know what is **normal**. The printer is at .8, the server at .5. The machine at .9 is the monitoring, it asks the server something every quarter of an hour. Look at the last task: one address outside is contacted by a single machine only. Rare things are interesting. Remember it.'),
    H2('First case: who knocks on every door?', 'scan'),
    P('Whoever enters a strange house first looks at what doors there are. In a network that means trying ports. Most are closed, and every closed one leaves a line with `REJ`.'),
    SQL("SELECT orig, count(DISTINCT resp || ':' || port) AS doors, count(*) AS attempts\nFROM conn\nWHERE state IN ('REJ', 'S0')\nGROUP BY orig;",
        'Closed doors', 'Two machines have knocked on closed doors. Which one is harmless, and how do you see that?', db='office', tasks=[
            ('At what second did the machine 10.0.0.22 begin, and how many seconds did it take? Columns: first, seconds.', "SELECT min(ts) AS first, max(ts) - min(ts) AS seconds FROM conn WHERE orig = '10.0.0.22' AND state = 'REJ';", 'min and max of ts.', False),
            ('Which doors did 10.0.0.22 find **open** on the machines 10.0.0.5 and 10.0.0.8 during that time (between second 51000 and 52000)? Columns: resp, port.', "SELECT DISTINCT resp, port FROM conn WHERE orig = '10.0.0.22' AND state = 'SF' AND resp IN ('10.0.0.5', '10.0.0.8') AND ts BETWEEN 51000 AND 52000;", 'state = \'SF\'', False)]),
    P('Counting attempts leads astray: the monitoring has more of them. What distinguishes the two is the number of **different** doors. The monitoring always knocks on the same three. The other one tried 58 within four minutes. So the rule counts doors and not attempts.'),
    CODE('sql', rule('scan')),
    H2('Second case: like a clock', 'beacon'),
    P('Malicious software calls home and asks whether there is something to do. It does so at fixed intervals. People do nothing at fixed intervals. So compute for each pair of machines the gaps between calls, and how much they vary.'),
    SQL('''
        WITH gaps AS (
          SELECT orig, resp, port, ts - lag(ts) OVER (PARTITION BY orig, resp, port ORDER BY ts) AS gap
          FROM conn
        )
        SELECT orig, resp, port, count(*) + 1 AS times, round(avg(gap)) AS every,
               round(sqrt(avg(gap * gap) - avg(gap) * avg(gap)) / avg(gap), 3) AS irregularity
        FROM gaps
        WHERE gap IS NOT NULL
        GROUP BY orig, resp, port
        HAVING count(*) >= 20 AND irregularity < 0.2
        ORDER BY irregularity;''',
        'Regular callers', 'Fifteen pairs. Fourteen are harmless. Which condition removes them without removing the fifteenth?', db='office', tasks=[
            ('Leave out calls that stay inside the office (resp beginning with 10.) and the clock (port 123). Show only orig, resp and times.', "WITH gaps AS (SELECT orig, resp, port, ts - lag(ts) OVER (PARTITION BY orig, resp, port ORDER BY ts) AS gap FROM conn WHERE resp NOT LIKE '10.%' AND port <> 123) SELECT orig, resp, count(*) + 1 AS times FROM gaps WHERE gap IS NOT NULL GROUP BY orig, resp, port HAVING count(*) >= 20 AND sqrt(avg(gap * gap) - avg(gap) * avg(gap)) / avg(gap) < 0.2;", 'A WHERE in the inner query is enough.', False),
            ('How many bytes has that machine sent to that address in all? Column: total.', "SELECT sum(sent) AS total FROM conn WHERE orig = '10.0.0.31' AND resp = '198.51.100.77';", 'sum(sent)', False)]),
    P('This is the everyday life of a detective. The idea was right, and nevertheless fourteen of fifteen findings are harmless: the monitoring, and six clocks that ask a time server every 1,024 seconds. Every computer does that. It is not enough to have an idea. You have to know your network well enough to name the exceptions, and each exception is also a **gap**. If the attacker’s program used port 123, we would now overlook it.'),
    H2('Third case: carried out in names', 'tunnel'),
    P('The firewall blocks everything except web and DNS. So somebody writes the stolen data into the **names** that are looked up: `4f1c…a9.0a3.t.sync-cdn.example`. The name server of the attacker receives every question, and with it the data.'),
    SQL('SELECT who, zone, count(DISTINCT name) AS names, round(avg(length(name))) AS average_length\nFROM dns\nGROUP BY who, zone\nORDER BY names DESC\nLIMIT 8;',
        'Names', 'zone is the end of the name. One line stands out. But look at the second one too: long random names can be harmless.', db='office', tasks=[
            ('Show three of the suspicious names in the order in which they were asked. Column: name.', "SELECT name FROM dns WHERE zone = 'sync-cdn.example' ORDER BY ts LIMIT 3;", 'ORDER BY ts', True),
            ('Each name carries 30 bytes. Estimate for zone sync-cdn.example how many bytes per second were carried out, rounded to whole bytes. Column: rate.', "SELECT round(count(*) * 30 / (max(ts) - min(ts))) AS rate FROM dns WHERE zone = 'sync-cdn.example';", 'Number of names times 30, divided by the duration.', False)]),
    P('Delivery networks for pictures also use random names. The difference is in the number and in the length: a few dozen with 32 characters there, 260 with over 80 here. Twenty bytes per second sounds like nothing. But in a night that is more than half a megabyte, and a list of customers is not larger. The attack itself is in [DNS tunnelling](#hack-dns/tunnel).'),
    H2('From finding to rule', 'rules'),
    P('What you have found by hand once, the desk should do by itself every night. Each rule is a file: the question in SQL, and above it in words why it is suspicious and what to do. `hunt.py` loads the logs into DuckDB, runs every rule and writes a report that a colleague can understand without having seen the data.'),
    SRC('siem', 'rules/tunnel.sql', None, None, 'rules/tunnel.sql'),
    SRC('siem', 'hunt.py', 'def read_rule', '    return out', 'hunt.py (part)'),
    P('And every rule needs a test: it must find **its** attacker in the recorded day, and nobody else. Without that, somebody will improve the rule next year, and nobody will notice that it no longer finds anything. Silence looks the same in both cases.'),
    SRC('siem', 'test_rules.py', '    def test_every_rule_finds', 'self.assertEqual({row'),
    H2('For comparison: known evil', 'signatures'),
    P('**Suricata** works differently. It compares every packet with a list of what is already known. Three of our own signatures on the same recording:'),
    TERM('''
    $ suricata -r day.pcap -S local.rules -k none -l out/
    $ jq -r 'select(.event_type=="alert") | [.alert.signature, .src_ip] | @tsv' out/eve.json | sort | uniq -c
         94 Known bad address         10.0.0.31
        260 Known bad domain          10.0.0.42
          1 Many refused connections  10.0.0.22
          3 Many refused connections  10.0.0.9
    '''),
    P('All three found, for 358 alarms, three of them false. The first two were found only because the address and the name were already in the list. If the attacker takes another domain tomorrow, the signature is silent, and your rule about names finds it all the same. In return, signatures are quick, precise, and others maintain tens of thousands of them for you. Use both.'),
    H2('Build it', 'build'),
    PROJECT('prsiem-project', 'Your own desk', 'intermediate', 180, ['Zeek', 'DuckDB', 'detection', 'reporting'],
            H3('Solve the case'), P('Work through the tasks above without opening `truth.json`. Write for each machine one sentence that you could defend before its owner.'),
            H3('Run the desk'), P('Unzip the files, run `python3 hunt.py` and read the report. Then the tests.'),
            H3('A fourth rule'), P('Write a rule for “a machine sends out more than ten times its usual amount”. Is there one in this day? If not, extend `make_day.py` by a thief.'),
            H3('Your own traffic'), P('Record an hour of your own network, only your own: `sudo tcpdump -i en0 -w mine.pcap`. Run Zeek over it: `zeek -C -r ../mine.pcap LogAscii::use_json=T`. Which harmless devices trigger your rules?'),
            H3('Write the exceptions down'), P('Every exception gets a reason, a date and a name. In a year somebody will ask.'),
            H3('Every night'), P('Let it run by itself, and have the report sent to you only if there is something in it, plus a short sign of life every Monday.')),
    CALLOUT('warn', 'Other people’s traffic', 'A recording shows who does what and when. Record only networks that belong to you, tell those who live or work in them, and delete the recordings after a short time. In companies this needs the agreement of the people responsible, in many countries of the works council too.'),
    H2('Make it yours', 'yours'),
    UL('**Sigma**: translate the three rules into the common format, so that others can use them.',
       '**A map**: draw machines as dots and conversations as lines. Do the three stand out to the eye as well?',
       '**An opponent**: let a friend change `make_day.py` so that your rules find nothing. Improve the rules. Swap roles.'),
    H2('Practice', 'practice'),
    CHECK('prsiem-check', 'Check your understanding',
          Q('Why does the rule for scans count different doors and not attempts?', [('Because the monitoring makes many attempts on few doors', True), ('Because attempts are not recorded', False)], 'You saw both next to each other.'),
          Q('You exclude port 123 from the rule for regular callers. What is the price?', [('An attacker who uses this port is not noticed', True), ('None', False)], 'So write down the exception, and check from time to time who uses it.'),
          Q('A rule has raised no alarm for six months. What does that mean?', [('Nothing, as long as you do not test it', True), ('The network is safe', False)], 'Perhaps the logs have not arrived since April.')),
    H2('Key terms and what comes next', 'glossary-and-next-steps'),
    P('The [documentation of Zeek](https://docs.zeek.org/) explains every column, above all `conn_state` and `history`. Recordings of real infections for practice are collected at [malware-traffic-analysis.net](https://www.malware-traffic-analysis.net/), with exercises and solutions. Next project: [Draw a File](#pr-poster).'),
]

CHAPTER = chapter('pr-siem', 'B11: A Detective’s Desk',
                  'Eight hours of traffic, three intruders: find them with SQL, then build the desk that finds the next ones.', 'pr-ca', 180,
                  ['Get an overview of unknown traffic', 'Turn a suspicion into a query and a query into a rule', 'Recognise harmless regularity', 'Test detection rules'],
                  blocks, [('network sensor', 'a program that turns packets into a log of conversations'),
                           ('beaconing', 'regular calls of malicious software to its operator'),
                           ('DNS tunnel', 'data hidden in the names of DNS questions'),
                           ('detection as code', 'keeping rules as tested files under version control')],
                  part='proj', file='43p-1-11-siem.gm', section=SECTION,
                  needs=['sec-detect', 'sql-analytics', 'capture'],
                  summary=[
                      'Zeek turns a recording of packets into a table of conversations. Get to know what is normal before you look for evil.',
                      'A scan is found by the number of different doors, not by the number of attempts. The monitoring knocks often on the same three.',
                      'Malicious software that calls home at fixed intervals stands out by how little the gaps vary. Harmless clocks do the same, so the exceptions have to be named.',
                      'Data hidden in DNS names show as many long random names. A rule that found something by hand should find it again every night, and a test should prove that.',
                      'Signatures find known evil quickly. A rule about names still finds the attacker when the domain changes. Use both.',
                  ])
