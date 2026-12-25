from lib import *
from itp import *

# Projects part, section "Field Projects (iTERMiNAL)": the introduction. Chapter file 43p-4-itp-00-intro.gm, after "Defending Your Mac and Servers".
# Facts about iTERMiNAL are checked against its source (docs/itp-facts.md). Lab: itpmap (src/ws-9-itp-a.js).

REPORT = '''# <Project>: <the question, in one line>

Date:      2026-12-07 14:05 (UTC)
Analyst:   <you>
Scope:     <what you were allowed to touch, and what you were not>

## Answer
<Two or three sentences a colleague can act on without reading further.>

## Findings (most urgent first)
| # | What | Evidence | Risk, in one sentence | Fix |
|---|------|----------|-----------------------|-----|
| 1 |      |          |                       |     |

## What was fine

## What I could not check, and why

## Evidence
<file names, SHA-256 of each original, commands run with their times>
'''

blocks = [
    P('''[Defence and Reporting](#hack-blue) ended by turning a finding into a report a colleague can act on. The chapters before this part taught one subject each: file formats, certificates, packets, SSH, the shell. Real work does not arrive sorted like that. It arrives as a question: *what is on this USB stick?*, *why does this site fail in one browser?*, *was this Mac tampered with?*
    Answering it takes three or four subjects at once, a way of working that keeps you honest, and a tool that puts the evidence in front of you. This part’s thirteen **Field Projects** are thirteen such questions, each with a small, safe lab you build yourself, and each ending in the same thing a working technician hands over: a one-page report. Two Web Studio chapters come first, because most of the network questions use that tool.'''),
    about('the #HEX panel and the Bytes panel for files', 'Web Studio for certificates and sites', 'the Containers panel and Remote ports for what is running', 'SSH jump hosts, forwards and the VNC viewer for remote machines',
          'the local API and Automations for scripting', 'the Environment panel and Analyze Log… for incident work'),
    danger('Each project says, before you start, exactly what its lab is and where it lives. Some of them deliberately contain something weak or something hostile, made harmless, so that you can find it; each says what, and how to take it down again.'),

    H2('The thirteen projects', 'map'),
    P('''Each project is one chapter: a question, a short explanation of the ideas you need, labs on the page that model the tool’s rules, and the project itself as numbered steps you tick off. The order is a suggestion: P01 needs nothing but files, and P07 needs Docker. Choosing which project to open first is **triage**: deciding quickly what needs attention first, before a full examination. Pick a project to see its question, or a feature to see where it comes up.'''),
    WIDGET('itpmap'),
    TABLE(['Project', 'Level', 'Time', 'You need', 'Comes after'], [
        ['[P01 What is really on this USB stick?](#itp-magic)', 'intermediate', '90 min', 'the project files', '[File Formats](#formats)'],
        ['[P02 Why does this HTTPS connection fail?](#itp-cert)', 'intermediate', '90 min', 'the project files, `openssl`, Python 3', '[TLS: Encryption in Transit](#tls)'],
        ['[P03 What happened on the wire?](#itp-pcap)', 'intermediate', '75 min', 'the project files; Wireshark optional', '[Wireshark Packet Analysis](#wireshark)'],
        ['[P04 What will this program load and do?](#itp-binary)', 'intermediate', '90 min', 'the project files, Xcode command line tools', '[The Software Supply Chain](#sec-supply)'],
        ['[P05 What does this phishing kit hide?](#itp-decode)', 'intermediate', '90 min', 'the project files', "[DNS Through an Attacker's Eyes](#hack-dns)"],
        ['[P06 What is listening, and who can reach it?](#itp-inventory)', 'intermediate', '90 min', 'your Mac; Docker optional; Proxmox optional', '[Defending Your Mac and Servers](#defend)'],
        ['[P07 How Do I Reach the Machine I Cannot Reach?](#itp-tunnels)', 'intermediate', '90 min', 'Docker (the `itp-lab` compose project)', '[Remote Access with SSH](#ssh)'],
        ['[P08 Make the Terminal Do the Boring Part](#itp-api)', 'advanced', '120 min', 'iTERMiNAL, Python 3', '[Web APIs](#apis)'],
        ['[P09 Get the Data Out of the Page](#itp-extract)', 'intermediate', '90 min', 'the project files, Python 3', '[XML and Friends](#xml)'],
        ['[P10 Something Is Wrong on This Machine](#itp-triage)', 'intermediate', '120 min', 'the project files, your own lab account; Ollama optional', '[Privilege Escalation: Machines, Containers and Cloud](#hack-priv)'],
        ['[P11 Who changed this website, and what?](#itp-site)', 'intermediate', '120 min', 'the project files', '[Defending Your Mac and Servers](#defend)'],
        ['[P12 What does this phone still remember?](#itp-phone)', 'intermediate', '120 min', 'the project files, `sqlite3` (part of macOS)', '[Transactions, Locks and Recovery](#db-tx)'],
        ['[P13 Why is this page so slow?](#itp-slow)', 'core', '90 min', 'the project files, Python 3, `curl`', '[Reliability: Keep Small Problems Small](#reliability)'],
    ], title='At a glance'),
    P('“Comes after” names the chapter that completes what a project needs. The finder below knows how long each one takes and which ones you have finished.'),
    WIDGET('projfinder', part='field'),

    H2('One loop for every project', 'loop'),
    P('''Every project follows the same five steps. They are not a ritual: each one prevents a specific, common mistake.'''),
    TABLE(['Step', 'What you do', 'The mistake it prevents'], [
        ['**Question**', 'Write the question in one line and the scope in two: what you may touch, and what you may not.', 'Wandering: an afternoon of interesting findings that answer nothing.'],
        ['**Collect**', 'Copy the evidence and record a SHA-256 of each original before you open anything.', 'Changing the evidence by looking at it, then being unable to show what it was.'],
        ['**Inspect**', 'Read it with the right lens: structure, bytes, fields, log lines. Write down what you see as you see it.', 'Trusting the name, the icon, the summary or the AI instead of the bytes.'],
        ['**Explain**', 'For each finding, say what it means and point at the evidence.', 'A list of facts nobody can act on.'],
        ['**Report**', 'One page: the answer, the findings in order, what was fine, what you could not check.', 'A report that sounds more certain than the work was.'],
    ]),
    CALLOUT('why', 'Why “what I could not check” is in every report',
            'A report that says what it did not do is more trustworthy than one that does not, because the reader knows where the edges are. “I did not verify the signature chain because the root was not available” tells your colleague exactly what to do next. Silence tells them nothing, and they may assume you checked.'),

    H2('Set up the lab folder', 'setup'),
    P('''All the projects live under one folder, so they are easy to find and easy to delete. Each chapter has a **Project files** box: download its `.zip` and unzip it here.'''),
    SH('mkdir -p ~/lab/itp && cd ~/lab/itp'),
    SH('find ~/Downloads -maxdepth 1 -name "p[01][0-9]-*.zip"'),
    SH('find ~/Downloads -maxdepth 1 -name "p[01][0-9]-*.zip" -exec unzip -n {} -d ~/lab/itp \\;'),
    P('''Each zip unpacks into its own folder (`p01-usb`, `p02-pki`, …). Before you open anything in a project, record what you received:'''),
    SH('cd ~/lab/itp/p01-usb && shasum -a 256 * .DS_Store > ../p01-received.sha256'),
    P('''Later, `shasum -a 256 -c ../p01-received.sha256` tells you whether anything changed. The hash, and the notes of who handled the files, begin a **chain of custody**: the record of who had a piece of evidence, when, and what they did with it. The files are made by `tools/make_itp_samples.py` in the book’s repository, which writes identical bytes every time, so your hashes match the ones shown on each page.'''),
    CALLOUT('tip', 'Keep a notes file open',
            'Start each project with `date -u >> notes.md` and write one line per thing you do: the command, the time, what it showed. It feels slow for ten minutes and saves an hour when you write the report.'),

    H2('The report', 'report'),
    P('''Every project ends with this page. Copy it into the project folder as `report.md` at the start, fill in the question and scope, and grow it as you go. What makes one finding useful, with a title, evidence, impact and a fix, is in [Writing it up](#wltest/report). Here the work is the form that holds those findings.'''),
    FILE('report.md', REPORT),
    P('''The **Answer** is two or three sentences, written last. The **Findings** table is ordered by what to fix first, not by when you found it. **Evidence** is enough for someone else to repeat your work: the file hashes, the commands and their times.'''),

    H2('iTERMiNAL panels: how the tool is used here', 'tool'),
    P('''iTERMiNAL is a macOS terminal with panels for bytes, HTTP, containers and remote machines built in. The projects use it because it puts each kind of evidence one shortcut away, but every step also gives the ordinary command (`xxd`, `file`, `openssl`, `tshark`, `otool`, `lsof`, `ssh`, `curl`) that does the same job. If you are on Linux, or prefer the command line, you lose speed, not the project. Web Studio itself is taught in [Web Studio: Requests](#httpclient) and [Web Studio: Extract, Site Explorer and Host Lookup](#httpclient-explore).'''),
    TABLE(['Panel', 'Open with', 'Used in'], [
        ['#HEX (bytes of a file: Structure, Map, Files, Find, Strings, Compare, Inspector, Evidence…)', 'View → Toggle #HEX Panel, ⌥⌘Y', 'P01, P03, P04, P11, P12'],
        ['Bytes (33 small tools: converters, ASN.1/DER, JWT, XOR, URL Anatomy, Timestamps)', 'View → Toggle Bytes Panel, ⌥⌘K', 'P01, P02, P03, P04, P05, P12'],
        ['Web Studio (Requests, Site Explorer and Network): [Requests](#httpclient), [Extract, Site Explorer and Host Lookup](#httpclient-explore)', '⌥⌘R', 'P02, P06, P09, P13'],
        ['Containers, Remote ports', 'the panel bar', 'P06'],
        ['SSH hosts, tunnels, VNC', 'Settings → Connections; the host list', 'P07'],
        ['Local API, Automations', 'Settings → Security; Settings → Automations', 'P08'],
        ['Environment, Analyze Log…', 'the shell menu; the Files panel', 'P10'],
    ], title='Panels'),
    P("To find your way: there are 15 side panels, and seven of them are pinned from the start (Tasks, Browser, Files, Notes, Web Studio, #HEX and Command Studio). Settings has 14 pages in three groups, Workspace, Panels and System. In Web Studio, **Network** alone has 13 pages in four groups: Summary, Diagnostics, Local Network and Infrastructure. **Command Studio** is about commands themselves: look one up offline, build it, have it explained and checked, practise it, and find it again later."),
    CALLOUT('note', 'The labs on these pages are models',
            'Each lab runs in this page, on the project’s own files, and follows the tool’s rules as they are written in its source. A model can be wrong where the program is right, so when you do a project, do it in the real tool (or with the real command) and use the lab to understand what you see.'),

    H2('Practice', 'practice'),
    CHECK('itp-intro-check', 'Before you start',
          Q('You are given a laptop’s disk image to examine. What is the first thing you do with it?',
            [('Open it and look for anything suspicious', False), ('Record its SHA-256 and work on a copy', True), ('Run an antivirus scan over it', False), ('Ask an AI assistant to summarise it', False)],
            'Collect before you inspect. A hash of the original proves later that you did not change it, and working on a copy means a mistake costs you a copy, not the evidence.'),
          Q('Which belongs in the report’s “could not check” section?',
            [('Nothing: leave it out so the report looks complete', False), ('A finding you think is minor', False), ('“The server’s firewall rules: I had no access to the router”', True), ('Your guesses about who the attacker is', False)],
            'It names an edge of the work and why. Minor findings still go in the table (at the bottom); guesses go nowhere unless they are marked as guesses.'),
          Q('Why do the projects give the ordinary command beside each iTERMiNAL feature?',
            [('Because the app might be removed', False), ('So the skill carries over to any machine and any tool', True), ('Because the commands are faster', False), ('Because the app cannot do every step', False)],
            'The ideas are the point. A feature saves time; knowing what it does saves you when it is not there.')),

    H2('Key terms and what comes next', 'next'),
    P('''You have the loop. Before the first case, learn one instrument well. Next: [Web Studio: Requests](#httpclient) and [Web Studio: Extract, Site Explorer and Host Lookup](#httpclient-explore) show requests, certificates, sites and names in one window. Then start with [P01: What is really on this USB stick?](#itp-magic). It needs nothing but the project files and teaches the habit every later project depends on: believe the bytes, not the name.'''),
]

terms = [
    ('evidence', 'the files, captures, logs and notes a finding rests on, kept unchanged and identified by their hashes'),
    ('chain of custody', 'the record of who had a piece of evidence, when, and what they did with it'),
    ('triage', 'deciding quickly what needs attention first, before a full examination'),
]

CHAPTER = chapter('itp-intro', 'Field Projects: How They Work',
                  'Thirteen real questions, each with a safe lab you build yourself, worked with one loop (question, collect, inspect, explain, report) and handed over as a one-page report',
                  'hack-blue', 30,
                  ['Say what each of the thirteen Field Projects asks and what it needs',
                   'Follow the five-step loop and say which mistake each step prevents',
                   'Set up the lab folder, record the hashes of what you received, and keep notes as you work',
                   'Write a one-page report with findings in order, what was fine and what you could not check'],
                  blocks, terms, level='core', part='proj', file='43p-4-itp-00-intro.gm', section=SECTION,
                  needs=['hack-rules', 'formats', 'zsh-basics'],
                  summary=[
                      'A Field Project starts from a question, not from a tool. The thirteen projects of this part each end in a one-page report.',
                      'The loop is question, collect, inspect, explain, report. Each step prevents a specific mistake, from wandering to a report that sounds more certain than the work was.',
                      'Every project lives under `~/lab/itp`. Record a SHA-256 of each original before you open anything, and keep notes as you work.',
                      'The report form has the answer, the findings in the order to fix them, what was fine, and what you could not check.',
                      'iTERMiNAL puts each kind of evidence one shortcut away. Every step also gives the ordinary command that does the same job. Next come the two Web Studio chapters, then P01.',
                  ])
