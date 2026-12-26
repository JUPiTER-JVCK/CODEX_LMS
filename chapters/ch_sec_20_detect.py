from more import *

blocks = [
    P('[Strange Files](#sec-files) ended with a check that can miss something, and one day will. Every wall is climbed one day. What matters then is how long it takes until somebody notices. An intruder who is discovered after an hour has copied a few files. One who is discovered after six months knows the company better than its directors do. **Detection** is the craft of noticing in time, without calling the fire brigade for every candle. Nine out of ten beginners’ rules fail at the second half of that sentence.'),
    H2('Log sources: notice what?', 'sources'),
    P('You can only find what was written down. Before any rule comes the question which events are recorded, where they go, and whether an intruder could delete them. Send logs to another machine at once. The first thing many attackers do is clean up.'),
    TABLE(['Source', 'Tells you', 'Typical finding'], [
        ['Logins', 'who, from where, success or not', 'an account in two countries within an hour'],
        ['Process starts', 'which program started which', 'Word starts a shell'],
        ['DNS questions', 'which names were looked up', 'thousands of long, random names under one domain'],
        ['Network flows', 'who talked to whom, how much', 'the printer sends 4 GB to an unknown address'],
        ['Changes to accounts and rights', 'who gave whom which power', 'a new administrator on Sunday night'],
        ['Cloud audit log', 'every call to the provider', 'logging was switched off'],
    ]),
    P('And set the clocks. If two machines disagree by three minutes, you will put cause after effect.'),
    H2('Signatures, anomalies and behaviour', 'ids'),
    P('You know signatures and anomalies from [Network Security Fundamentals](#netsec/ids). A **signature** describes something known, such as a byte sequence or a file hash, and is precise and blind to anything new; **anomaly detection** learns what is normal and reports the rest: the new, and also the colleague who works late for the first time.'),
    LAB('ids', 'Let both look at the same traffic. Count what each misses and how often each cries wolf.'),
    P('Between the two lies the most useful kind, and it asks about **behaviour**. Not “is this the program Mimikatz?”, which an attacker renames in a second, but “did a process read the memory in which Windows keeps passwords?”. The more a rule describes what the attacker **has to** do, the harder it is to avoid.'),
    ASCII('''
      hard to change     ▲   how they work: steps and habits
      for the attacker   │   their tools
                         │   traces of a tool: a named pipe (a named channel two programs use to talk), a header
                         │   domain names
                         │   IP addresses
      changed in a       │   file hashes
      second             ┴
    '''),
    P('David Bianco called this the **pyramid of pain** in 2013: the higher up your rules sit, the more it hurts the attacker.'),
    H2('SIEM and correlation: one event means nothing, twenty mean something', 'correlation'),
    P('A failed login is somebody with cold fingers. Two hundred in a minute are a machine. A **SIEM** collects events from all systems and looks for such combinations.'),
    LAB('siem', 'Find the threshold and the time window that catch the burst and leave the typing mistakes alone.'),
    H2('Tuning a detection rule: a whole day', 'tune'),
    P('Now a more realistic exercise. This day contains three different attacks. The loud one is easy. The other two are hidden exactly where a simple rule does not look.'),
    WIDGET('detectlab'),
    TABLE(['Step', 'What to look at'], [
        ['Start with the settings as they are', 'How many alarms are worth reading? Where do most false ones come from?'],
        ['Ignore the monitoring host', 'What if an attacker takes over exactly that machine?'],
        ['Raise the threshold until the office is quiet', 'Which attack disappears from view?'],
        ['Widen the window', 'Which one comes back?'],
        ['Think about the stolen password', 'It consists of one mistake and one success. No counting rule will ever find it. What does?'],
    ]),
    P('There is a setting that catches all three without a false alarm. Find it before you read on. It counts failures from one source over two hours, starts at eight, ignores the monitoring host, and in addition reports the first login from a new outside address. That last part is a second rule with a different idea. Good detection is a set of simple rules, not one clever one.'),
    P('The box under the lab shows the rule in **Sigma**, a format that can be translated for many different systems. Rules in text files can be reviewed, tested and shared like code.'),
    H2('False alarms: what an alarm costs', 'cost'),
    P('A rule with 99% accuracy sounds excellent. Precision is the share of alerts that were real; recall is the share of attacks that were found. [Machine Learning Fundamentals](#ml) uses the same two numbers. You have seen in [Statistics](#stats/bayes) what happens when the thing you look for is rare.'),
    RUN('''
    def shift(events, attacks, catches, false_rate, minutes=10, people=3):
        real = attacks * catches
        false = (events - attacks) * false_rate
        hours = (real + false) * minutes / 60
        return real, false, hours, hours / (people * 7)

    for false_rate in [0.01, 0.001, 0.00001]:
        real, false, hours, load = shift(events=2_000_000, attacks=3, catches=0.99, false_rate=false_rate)
        print(f"wrong once in {1 / false_rate:>9,.0f}: {false:>8,.0f} false alarms a day, {hours:>7,.1f} hours of work, {load:>7.0%} of a team of three")
    '''),
    P('People who see a thousand false alarms stop looking. The alarm about the break-in at the American retailer Target in 2013 was raised, and nobody acted on it. So every rule needs an owner, a note saying what to do when it fires, and a date on which somebody asks whether it still earns its place.'),
    EX('secdet-ex-score', 'Judge a rule', 'py',
       'Write `score(alerts, attacks)`. `alerts` is a list of the names of the attacks that each alert points to, with `None` for a false alarm. `attacks` is the set of attacks that really happened. Return `(precision, recall)`: the share of alerts that were real, and the share of attacks that were found. Several alerts for one attack count as one attack found. If there are no alerts, precision is 1.0.',
       '''
       def score(alerts, attacks):
           real = [a for a in alerts if a is not None]
           precision = len(real) / len(alerts) if alerts else 1.0
           recall = len(set(real) & attacks) / len(attacks) if attacks else 1.0
           return precision, recall
       ''',
       hints=['Precision counts alerts, recall counts attacks.', 'A rule that never fires has perfect precision. That is why you need both numbers.'],
       starter='def score(alerts, attacks):\n    return 1.0, 1.0',
       check='assert score(["spray", None, "spray", None], {"spray", "stolen"}) == (0.5, 0.5)\nassert score([], {"x"}) == (1.0, 0.0)\nassert score(["a", "b"], {"a", "b"}) == (1.0, 1.0)\nassert score([None], set()) == (0.0, 1.0)',
       why='A rule that always rings finds everything and has a precision near zero. One that never rings is never wrong. Only both numbers together say something, and which matters more depends on how many alarms your people can examine per day.'),
    H2('Honeypots: a door nobody should open', 'honeypot'),
    P('Imagine a rule without false alarms. It exists. Put something into your network that nobody has any reason to touch: a server that is on no list, a file called `passwords-2026.xlsx`, a key that opens nothing. Whoever touches it is lost, curious or an intruder.'),
    LAB('honeypot', 'Compare the two detectors on the same traffic. Then make the trap less convincing and see the attacker walk past it.'),
    P('Small traps are free. The site canarytokens.org makes documents, web addresses and cloud keys that send you a mail when somebody uses them. Put one into every place where a thief would look first.'),
    H2('Port knocking: doors that do not look like doors', 'knocking'),
    P('**Port knocking** keeps a port closed until a client sends a secret sequence of packets to other ports.'),
    LAB('portknock', 'Knock in the right order and the door opens. Then listen on the wire and ask how secret the sequence is.'),
    P('Port knocking keeps the noise out of your logs, and it is not a lock. A service that is reachable only through a [VPN](#vpn) is a better solution with the same effect.'),
    H2('From an alarm to an answer', 'triage'),
    P('An alarm is not yet an answer. Look at the raw events, not only at the alarm text, and write down what you see and when. If it is real, lock the account, disconnect the machine from the network, and do not switch it off, because memory is evidence. The next chapter is [Memory and Disk Forensics](#forensics). The whole routine, from the first hour to the clean restore, is in [Defending Your Mac and Servers](#defend/ir), after that. When it is over, write the rule that was missing. That last step closes the circle. The attack exercises in [Ethical Hacking](#hack-blue), later in the book, end the same way: every successful attack becomes a detection that would have caught it.'),
    H2('Practice', 'practice'),
    CHECK('secdet-check', 'Check your understanding',
          Q('Which detail costs an attacker the most to change?', [('The way they work', True), ('The IP address', False), ('The hash of their tool', False)], 'Addresses and hashes change in seconds, habits do not.'),
          Q('A rule finds all attacks and raises 5,000 false alarms a day. Is it good?', [('No, nobody will read its alarms', True), ('Yes, because it misses nothing', False)], 'An alarm that nobody reads is not a detection.'),
          Q('Why does a honeypot have almost no false alarms?', [('Nobody has a legitimate reason to touch it', True), ('It is very fast', False)], 'Every contact is suspicious by definition.'),
          Q('You find an infected laptop. What do you do first?', [('Disconnect it from the network and leave it running', True), ('Switch it off', False), ('Reinstall it', False)], 'Isolation stops the damage and keeps the evidence.')),
    PROJECT('secdet-project', 'Three rules for your own logs', 'intermediate', 75, ['detection', 'logs', 'Sigma'],
            H3('Collect a day'), P('Export the authentication log of a server you run, or of a virtual machine you use for a day. Note what you did, so that you know the truth.'),
            H3('Attack yourself'), P('Only on your own machine: try ten wrong passwords in a row, one wrong password for each of ten accounts over an hour, and a login from another address.'),
            H3('Write and measure'), P('Write three rules, in Python, SQL or Sigma. Report precision and recall for each. Improve the worst one, and write one sentence on what whoever sees the alarm should do.')),
    H2('See it for real: Zeek, Suricata and your Mac', 'real'),
    P('**Suricata** compares network traffic with signatures. **Zeek** writes a neat log of every connection, name question, certificate and file, and leaves the judging to you. Both read recorded traffic, so you can practise with the captures from this book.'),
    SH('''
    brew install zeek suricata
    mkdir -p ~/lab/zeek && cd ~/lab/zeek
    zeek -C -r ~/lab/trace.pcap                         # after the capture chapter has written trace.pcap; writes conn.log, dns.log, http.log, ssl.log …
    cat dns.log | zeek-cut query | sort | uniq -c | sort -rn | head
    '''),
    P('On a Mac, `log show --last 1h --predicate \'process == "sshd-session" OR process == "loginwindow"\'` shows logins. The rules of the [Sigma project](https://github.com/SigmaHQ/sigma) are worth reading even if you never run them. Each is a short lesson on what an attack looks like from the inside. [MITRE ATT&CK](https://attack.mitre.org/) lists for every technique how it can be noticed.'),
    H2('Key terms and what comes next', 'glossary-and-next-steps'),
    P('Next: [Memory and Disk Forensics](#forensics) reads what a disk image and a memory capture can still show.'),
]

CHAPTER = chapter('sec-detect', 'Detection: Notice in Time',
                  'Write rules that find three hidden attackers in an ordinary day without crying wolf.', 'sec-files', 50,
                  ['Choose the right log for a question', 'Tune a rule for precision and recall', 'Explain why behaviour beats signatures', 'Set a trap that has no false alarms'],
                  blocks, [('detection rule', 'a description of events that should raise an alarm'),
                           ('SIEM', 'a system that collects events from many machines and searches for combinations'),
                           ('Sigma', 'an open text format for detection rules'),
                           ('password spraying', 'trying one or a few common passwords on many accounts, to stay under lockout limits'),
                           ('honeypot', 'a decoy that nobody has a legitimate reason to touch'),
                           ('pyramid of pain', 'a ranking of traces by how much it costs an attacker to change them')],
                  part='sec', file='42.12-detect.gm',
                  needs=['netsec', 'stats', 'ml'],
                  summary=[
                      'Detection is the craft of noticing in time. You can only find what was written down, and logs belong on another machine.',
                      'A signature describes something known. Anomaly detection learns what is normal. Behaviour asks what the attacker has to do.',
                      'A SIEM collects events from many machines. One failed login is a person; two hundred in a minute are a machine.',
                      'Precision and recall together say whether a rule is worth reading. A honeypot has almost no false alarms, because nobody has a legitimate reason to touch it.',
                      'An alarm is not yet an answer. If a laptop is infected, disconnect it and leave it running, because memory is evidence.',
                  ])
