from lib import *
from itp import *
import re

# Field Projects P11. Chapter file 43p-4-itp-11-site.gm. Files: labs/itp/p11-site. Labs: itpkit (a), itpshop, itpzone (src/ws-9-itp-d.js).
# Facts: docs/itp-facts.md (#HEX panel: Compare, Evidence Packages); Panels/EvidenceSheet.swift, Bytes/Evidence/EvidenceTimeline.swift.

PJ = 'p11-site'
_web = text(PJ, 'logs/web.log').splitlines()
_js = len(raw(PJ, 'live/js/cart.js'))
_orders = [l for l in _web if 'POST /order' in l]
_bad_ips = {l.split()[1] for l in _web if re.search(r'"GET /js/cart\.js" 200 %d$' % _js, l)}
AFFECTED = sum(e['affected'] for e in MANIFEST[PJ] if 'affected' in e)
assert AFFECTED == sum(l.split()[1] in _bad_ips for l in _orders), 'the size of cart.js in web.log must lead to the same number'
ORDERS, LINES = len(_orders), len(_web)
SAME = len(raw(PJ, 'release/js/cart.js'))

blocks = [
    P('''Saturday morning, twenty to eleven. The bank calls the small bookshop Harbour Books: four cards that were used there last night have turned up in fraud abroad. The shop’s pages look as they always do. The owner has closed the shop and copied everything from the web server. Your question: **what was changed, when, by whom, and which customers have to be told?**'''),
    P('''In P10 a machine had been broken into. Here it is a website, and it still works perfectly. That is what makes this kind of theft successful: customers notice nothing, the owner notices nothing, only the bank does, weeks later. The tools are simple. You compare what **should** be there with what **is** there, and put three logs into one order.'''),
    about('#HEX → Compare', '#HEX → Evidence… (Capture Original…, Verify Copy and Record, Correlate Logs…)', '#HEX → Files and Strings'),
    danger('**The changed files are inert.** The script in `live/js/cart.js` returns at once unless a lab sets a variable that nothing sets, and the address in it ends in `.example`, which does not exist. The two PHP fragments stop immediately. Open the files as text or bytes all the same, and not in a browser. That is the habit you want.',
           '**Never look for this on somebody else’s shop.** Comparing files on your own server is maintenance. Trying a file such as `.cache.php` on a foreign one is a break-in.'),
    weak('The shop allowed uploads by FTP, with a password shared with an agency. FTP sends it in the clear, nobody can say who used it, and it never expires.',
         'Real fixes: deliver only from the build machine, with a key per person or none at all; make the web folder read-only for the web server; have a script compare the fingerprints every night.'),

    kit(PJ, 'Release 41 as it was delivered, the files as they were on the server this morning, the fingerprints written by the build machine, and three logs.'),
    toolbox([
        ['Keep the original provably unchanged', '#HEX → Evidence… → Capture Original…: a read-only copy with SHA-256, file times and a chained record of who did what', '`shasum -a 256 FILE`, a read-only copy (`chmod 400`), a written note'],
        ['Check many files against a list', 'one after the other: #HEX → select all → hashes', '`shasum -a 256 -c release.sha256`'],
        ['See where two files differ', '#HEX → Compare: next and previous difference, up to 100,000 runs', '`cmp -l`, `diff`, `git diff --no-index`'],
        ['Look for texts in any file', '#HEX → Strings (ASCII, UTF-8, UTF-16)', '`strings -n 8`, `grep -a`'],
        ['Put logs into one order', '#HEX → Evidence… → Correlate Logs… (up to 8 files with ISO times)', '`sort`, after you have brought all times into one zone'],
    ]),

    H2('Preserve: fingerprints before you look', 'preserve'),
    P('''Before you open anything, make fingerprints of everything and put the copies out of reach. [Field Projects: How They Work](#itp-intro/loop) already asked for that loop. The list protects you later against the question “did **you** change that?”.'''),
    SH('''
    cd ~/lab/itp/p11-site
    find . -type f -exec shasum -a 256 {} + | sort -k2 > ../p11-before.sha256
    chmod -R a-w live release logs
    '''),
    CALLOUT('mac', 'The same in iTERMiNAL',
            'Open a file in #HEX, choose **Evidence…**, and type your name under *Actor name*. *Capture Original…* copies the file into a folder `….iterminal-evidence`, reads it twice to verify the SHA-256, makes the copy read-only, and records the file’s times, owner and extended attributes. Every later step (*Verify Copy and Record*, *Record Transfer*) is added to a chained log. The window itself says what this proves: “SHA-256 checks byte integrity. Authenticity and chain of custody require independent evidence.”'),

    H2('Compare with the release: what is different?', 'compare'),
    P('''The build machine wrote down the fingerprints of all eight files when it delivered release 41. This file is your measuring rod. It is worth something only because it did **not** lie on the web server. Whoever changes a page could otherwise have changed the list as well.'''),
    TERM('''
    $ cd live && shasum -a 256 -c ../release.sha256
    checkout.html: OK
    css/site.css: FAILED
    img/banner.png: OK
    img/logo.png: FAILED
    index.html: OK
    js/cart.js: FAILED
    js/menu.js: OK
    robots.txt: OK
    shasum: WARNING: 3 computed checksums did NOT match
    $ find . -type f | sed 's|^\\./||' | sort | comm -13 <(cut -c67- ../release.sha256 | sort) -
    img/.cache.php
    '''),
    P('''Three files are different, and one is there that nobody ever delivered. The first command would never have mentioned it. A list of fingerprints finds changes to known files and is silent about new ones, so you need the second question.'''),
    WIDGET('itpshop', project=PJ),
    TABLE(['File', 'What was changed', 'Verdict'], [
        ['`css/site.css`', 'two numbers, larger buttons', 'harmless: `deploy.log` mentions the hotfix with a ticket number'],
        ['`js/cart.js`', f'{SAME} bytes as delivered, then one more line of {_js - SAME} bytes', '**the theft**'],
        ['`img/logo.png`', 'a complete picture, and behind its end `<?php …`', 'a program in disguise, see [P01](#itp-magic), [File Formats](#formats/polyglots) and [Strange Files](#sec-files)'],
        ['`img/.cache.php`', 'new, hidden by the dot at the beginning', '**a back door**'],
    ]),
    P('''Notice the first line of the table. Not everything that is different is evil. If you simply restored release 41, the buttons would be small again and the team would be annoyed. Each difference needs an explanation, and only what has none is suspicious.'''),
    P('''The added line in `cart.js` begins with a comment that looks like a well-known library. Such disguise is typical. In it stands a text in Base64. Decode it, as you learned in [P05](#itp-decode):'''),
    RUN('''
    import base64
    print(base64.b64decode("aHR0cHM6Ly9zdGF0cy5iYXNrZXQtbWV0cmljcy5leGFtcGxlL3AuZ2lmP2Q9").decode())
    '''),
    P('''The script waits until the form is sent, takes the card number and the expiry date, and appends them to the address of a picture one pixel in size. The browser asks for the picture, and the thief reads their own web log. The order itself works normally. This is a **card skimmer**, and the best protection against it is a [Content Security Policy](#sec-web/csp): with `img-src 'self'` the browser would not have asked.'''),

    H2('Time zones: when did the change happen?', 'zone'),
    P('''File times do not help. The upload log shows why: after the upload somebody sent `MFMT 20260312140211`, “set the time of this file to 12 March, 14:02:11”. That is exactly the moment of the release. In the Finder the changed `cart.js` looks as old as all the others. A file’s time is a claim that anybody with write access can make.'''),
    P('''So the logs have to answer. There are three, and they do not speak the same language. `deploy.log` writes UTC with a `Z`. `web.log` writes local time with `+01:00`. `ftp.log` writes `2026-03-14 02:12:31`, and nothing else. In which zone? Nobody remembers.'''),
    P('''If you guess UTC, the uploads fall between 02:11 and 02:13, exactly into the nightly backup. “Ah, that was our own job.” The case would be closed, and wrongly. Try the possibilities, and look for one that contradicts itself.'''),
    WIDGET('itpzone', project=PJ),
    P('''That is the strongest kind of evidence: not “probably local time”, but “every other assumption leads to something impossible”. A page cannot be delivered before it exists. The request for `/img/.cache.php` that failed and the one that succeeded hold the upload between them like a pair of tongs.'''),
    CALLOUT('gotcha', 'Correlate Logs… leaves such lines out of the order',
            'iTERMiNAL’s *Correlate Logs…* sorts lines that begin with an ISO time and a zone. A line without a zone is listed after them, with the words “Time zone unknown”, because the program does not guess. That is the right behaviour. First find out the zone, then make a **copy** of the log with `+01:00` added, note that you did it and why, and correlate the copy.'),

    H2('Affected customers: who has to be told?', 'affected'),
    P(f'''Now the question that matters most to the owner. `web.log` has {LINES} lines and {ORDERS} orders. Which customers had the changed script in their browser? The log contains the answer, because it notes the **size** of every answer. The delivered `cart.js` has {SAME} bytes, the changed one {_js}. Whoever received {_js} bytes and then sent an order has to be told.'''),
    P(f'''The number is **{AFFECTED}**. Not all {ORDERS}, and not “some”. In the European Union the supervisory authority must be informed within 72 hours of the discovery, the affected people without delay if there is a high risk to them, and with card data there is. So write down when you learned of it: 10:41 local time on 14 March.'''),
    H2('Practice', 'practice'),
    EX('itp-site-ex1', 'Bring them into one order', 'py',
       'The lines of three logs are given as `(name, line)`. Those from `ftp` have no zone: they are local time, one hour ahead of UTC. Print all lines in the right order as `HH:MM:SS name rest`, in UTC.',
       '''
       from datetime import datetime, timedelta, timezone

       lines = [("deploy", "2026-03-14T02:10:02Z backup started"),
                ("ftp", "2026-03-14 02:12:31 STOR /js/cart.js"),
                ("ftp", "2026-03-14 02:13:02 STOR /img/.cache.php"),
                ("web", "2026-03-14T02:09:48+01:00 GET /img/.cache.php 404"),
                ("web", "2026-03-14T02:14:10+01:00 GET /img/.cache.php 200")]

       events = []
       for name, line in lines:
           if name == "ftp":
               stamp, rest = line[:19], line[20:]
               t = datetime.fromisoformat(stamp).replace(tzinfo=timezone(timedelta(hours=1)))
           else:
               stamp, rest = line.split(" ", 1)
               t = datetime.fromisoformat(stamp)
           events.append((t.astimezone(timezone.utc), name, rest))
       for t, name, rest in sorted(events):
           print(f"{t:%H:%M:%S} {name} {rest}")
       ''',
       hints=['`datetime.fromisoformat` understands `Z` and `+01:00`.', '`replace(tzinfo=…)` says which zone a time without one is in. `astimezone` converts it.', 'A list of tuples is sorted by the first element.'],
       starter='''
       from datetime import datetime, timedelta, timezone

       lines = [("deploy", "2026-03-14T02:10:02Z backup started"),
                ("ftp", "2026-03-14 02:12:31 STOR /js/cart.js"),
                ("ftp", "2026-03-14 02:13:02 STOR /img/.cache.php"),
                ("web", "2026-03-14T02:09:48+01:00 GET /img/.cache.php 404"),
                ("web", "2026-03-14T02:14:10+01:00 GET /img/.cache.php 200")]

       # sorts the text and not the time
       for name, line in sorted(lines, key=lambda x: x[1]):
           print(line[11:19], name, line[20:])
       ''',
       check='''
       want = ["01:09:48 web", "01:12:31 ftp", "01:13:02 ftp", "01:14:10 web", "02:10:02 deploy"]
       got = [" ".join(l.split()[:2]) for l in out.strip().splitlines()]
       assert got == want, got
       ''',
       why='Three lines of code, and the backup is no longer a suspect.'),
    EX('itp-site-ex2', 'Count the affected orders', 'terminal',
       f'In `logs/web.log`, find the addresses that received `/js/cart.js` with {_js} bytes, and count the orders (`POST /order`) of these addresses.',
       f"""grep 'cart.js" 200 {_js}$' logs/web.log | awk '{{print $2}}' | sort -u > /tmp/got-it; grep 'POST /order' logs/web.log | grep -cFf /tmp/got-it""",
       hints=['The address is the second field.', '`grep -F -f FILE` looks for all lines of a file, literally. `-c` counts.'],
       why=f'{AFFECTED} of {ORDERS}. “All customers of the last week” would have been a frightening message to many who were never affected, “a few” an empty one.'),

    PROJECT('itp-site-pr', 'What was changed on this website?', 'intermediate', 120, ['integrity', 'file comparison', 'logs', 'time zones', 'evidence', 'reporting'],
            H3('1. Question and scope'), P('''Write down the four questions: what, when, by whom, who is affected. Scope: the copies in the kit. The server itself stays switched off.'''),
            H3('2. Preserve'), P('''Fingerprints of all files, copies read-only. Capture `live/js/cart.js` and `ftp.log` as evidence packages, or note by hand what the package would record.'''),
            H3('3. Compare'), P('''Which files are different, which are new, is any missing? For each difference find an explanation in `deploy.log`, or note that there is none.'''),
            H3('4. Understand the changes'), P('''What does the added line do, step by step? Where would the data go? What is behind the end of the logo? Why did the attacker need a second file?'''),
            H3('5. The order of events'), P('''Determine the zone of `ftp.log` and give your reason in one sentence. Then a timeline in UTC from the first request for `.cache.php` to the closing of the shop.'''),
            H3('6. The affected'), P(f'''How many orders, from when to when? Do you find the same number, {AFFECTED}, if you go by the time of the upload instead of the size of the file?'''),
            H3('7. Clean up'), P('''What do you restore, and from where? Which passwords have to be changed? Why is it not enough to delete `.cache.php`? What do you do about the hotfix of 13 March?'''),
            H3('8. Report'), P('''One page for the owner, in plain words, with the timeline, the number, the measures, and “could not check”: for example whether the back door was used for more than one request, and how the agency’s password got out.''')),

    CHECK('itp-site-check', 'Check your understanding',
          Q('Why must the list of fingerprints not lie on the web server?', [('Whoever can change the pages could change the list as well', True), ('It would take up too much space', False)], 'A measuring rod in the hands of the suspect is no measuring rod.'),
          Q('`shasum -c` reports no difference. Is the website unchanged?', [('Not necessarily: it says nothing about new files', True), ('Yes', False)], 'Compare the list of names too.'),
          Q('The Finder shows 12 March for `cart.js`. What does that prove?', [('Nothing, the time can be set', True), ('That it is as old as the release', False)], 'The upload log even shows who set it.'),
          Q('How did you find out the zone of the upload log?', [('Every other assumption leads to a contradiction with the web log', True), ('From the settings of my own Mac', False)], 'The failed and the successful request enclose the upload.')),


    H2('See it for real', 'real'),
    SH("tail -c 330 live/js/cart.js; echo; strings -n 8 live/img/logo.png | tail -1"),
    SH("cmp release/img/logo.png live/img/logo.png"),
    SH('''
    # on your own server, every night: is everything still as it was delivered?
    ( cd /srv/www && shasum -a 256 -c --quiet /root/release.sha256 && diff <(cut -c67- /root/release.sha256 | sort) <(find . -type f | sed 's|^\\./||' | sort) ) || echo "the website was changed"
    '''),

    H2('Key terms and what comes next', 'next'),
    P('''The attack in this project has a name, *Magecart*, after a group that stole cards in this way from thousands of shops from 2015 on, among them British Airways in 2018. The shop’s server forgot nothing that the logs recorded. Next: [P12: What does this phone still remember?](#itp-phone) asks what a phone still holds after its owner thinks it is gone.'''),]

terms = [
    ('integrity check', 'comparing files with fingerprints that were made when they were known to be good'),
    ('card skimmer', 'code on a payment page that sends the entered card data to somebody else as well'),
    ('web shell', 'a small file on a web server through which an attacker runs commands with ordinary requests'),
    ('timestomping', 'setting the time of a file to a false value'),
    ('correlation', 'putting events from several logs into one order'),
]

CHAPTER = chapter('itp-site', 'P11: Who Changed This Website, and What?',
                  'A shop that works perfectly and steals cards: compare it with its release, find the time zone nobody remembers, and count exactly who has to be told',
                  'itp-triage', 120,
                  ['Compare a live site with its release, and find new files as well as changed ones',
                   'Separate legitimate changes from the attack',
                   'Bring logs with different time zones into one order, and justify it',
                   'Determine exactly who was affected'],
                  blocks, terms, part='proj', file='43p-4-itp-11-site.gm', section=SECTION,
                  needs=['defend', 'sec-web', 'itp-decode'],
                  summary=[
                      'Compare the live site with the release, and look for new files as well as changed ones.',
                      'Not every difference is the attack. Each one needs an explanation.',
                      'A file’s time is a claim. Logs with different zones have to be brought into one order, and the zone is found by contradiction.',
                      'Count exactly who received the changed script. “All customers” and “a few” are both the wrong message.',
                  ])
