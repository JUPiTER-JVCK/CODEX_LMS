from lib import *

# Ethical Hacking, chapter 10 of 10 (final). No new lab fixtures; this chapter is synthesis,
# reporting practice, and the course capstone.

blocks = [
    P('''[Privilege Escalation: Machines, Containers and Cloud](#hack-priv) asked what you can reach once you are on a machine. This last chapter of the part asks how you would notice, and how you write it down so someone can act. Every chapter in this course has ended the same way: here is the attack, and here is what it leaves for the defender to see. First, a single table that turns the headline exercises of this part into a detection inventory, because scattered
    knowledge is not the same as a plan. Then the complete test report: [Wireless Security Testing](#wltest/report) taught you to write one finding, and [the RF capstone](#rf-capstone/sample) showed a whole report; here you write one for a whole engagement, since a finding nobody can act on changes nothing. Finally, a capstone that asks you to run a small version of the whole course, end to end, on your own lab, and report on it.'''),

    WIDGET('hkhero', ch='blue'),
    H2('From finding to detection: closing the loop', 'detect'),
    P('''[Rules, Law and Your Lab](#hack-rules) introduced MITRE ATT&CK as a shared vocabulary for attacker techniques. Used well, it is also a planning tool for defence: for every technique your organisation (or your lab) is exposed to, there should be a named answer to "how would we notice?" Below are the
    main detections this course built, read as exactly that kind of inventory (the coverage map under the table can add three smaller ones from earlier chapters). IDs are current as published; ATT&CK is revised over time, so treat a specific number as a pointer to look up, not an immutable fact.'''),
    TABLE(['What you built', 'Chapter', 'ATT&CK technique (illustrative)', 'What it watches for'], [
        ['DNS tunnel detector (length, uniqueness, parent domain)', '[DNS](#hack-dns)', 'T1071.004, Application Layer Protocol: DNS', 'C2 or exfiltration riding on DNS queries'],
        ['Brute-force vs. spray classifier; success-after-failure rule', '[SSH](#hack-ssh)', 'T1110, Brute Force', 'credential guessing against any login service, not only SSH'],
        ['ARP snapshot and history change detector', '[Spoofing](#hack-spoof)', 'T1557, Adversary-in-the-Middle', 'a device claiming an identity that was not previously its own'],
        ['SQLi-pattern detector; IDOR/BOLA mismatch finder', '[Web and API](#hack-web)', 'T1190, Exploit Public-Facing Application', 'web requests that try to change structure or reach another user\'s data'],
        ['SUID/SGID baseline diff; PATH hijack-point finder', '[Privilege Escalation: Machines, Containers and Cloud](#hack-priv)', 'T1548 / T1574, Abuse Elevation Control Mechanism / Hijack Execution Flow', 'new privileged binaries, or a search order an attacker could exploit'],
        ['IAM wildcard-grant audit; container config audit', '[Privilege Escalation: Machines, Containers and Cloud](#hack-priv/iam)', 'T1078.004 / T1611, Valid Accounts: Cloud Accounts / Escape to Host', 'an over-broad cloud identity, a container built to escape'],
        ['Strict redirect-URI check', '[Authorisation and Sessions](#sec-access/redirect-uri)', 'T1528, Steal Application Access Token', 'a token delivered to the wrong place'],
    ], 'This course\'s detections, as an inventory'),
    P('''Read the third column as a question, not a label: *does something in my own environment actually generate the log, metric or event this detector needs?* A detection you cannot run is a line in a slide deck, not a control. Every row above was built from data the course gave you directly
    (a saved log, a snapshot, a configuration); a real environment\'s version of the same row needs you to first confirm the underlying visibility exists at all.'''),
    WIDGET('hkcov'),
    P('''When something does go wrong for real, [Defending Your Mac and Servers](#defend/ir) gives the routine: prepare, detect and analyse, contain, eradicate, recover, learn. This course has added the *analyse* half of that phase, chapter by chapter; it has nothing to add to the rest,
    so go back to that section rather than have it repeated here.'''),

    H2('Severity: how bad is this, really?', 'severity'),
    P('''A list of findings with no ranking is not useful: a reader needs to know what to fix **first**. [Wireless Security Testing](#wltest/severity) asked four questions behind a judgement, and the rule that **severity belongs to the use, not to the protocol**. Full CVSS scoring (the industry-standard Common Vulnerability Scoring System) weighs eight or more factors and is worth learning for formal work, but a defensible rubric for most reports needs
    only two honest estimates: **how hard is this to exploit**, and **how bad is it if someone does**.'''),
    TABLE(['Impact \\ Likelihood', 'Low', 'Medium', 'High'], [
        ['**High** (full compromise, data breach, root/admin)', 'Medium', 'High', 'Critical'],
        ['**Medium** (one account, limited data, a service disrupted)', 'Low', 'Medium', 'High'],
        ['**Low** (information only, no direct access gained)', 'Low', 'Low', 'Medium'],
    ], 'A simple severity matrix'),
    RUN('''
        MATRIX = {
            ("high", "low"): "Medium", ("high", "medium"): "High", ("high", "high"): "Critical",
            ("medium", "low"): "Low", ("medium", "medium"): "Medium", ("medium", "high"): "High",
            ("low", "low"): "Low", ("low", "medium"): "Low", ("low", "high"): "Medium",
        }

        def severity(impact, likelihood):
            return MATRIX[(impact, likelihood)]

        findings = [
            ("Over-broad IAM policy (cloud)", "high", "medium"),
            ("DNS tunnelling detected (DNS)", "high", "low"),
            ("Missing security headers (web)", "low", "high"),
        ]
        for title, impact, likelihood in findings:
            print(f"{severity(impact, likelihood):8} {title}")
        '''),
    WIDGET('hkrisk'),
    P('''In this run, likelihood means how hard the finding is to exploit. "DNS tunnelling detected" is what this lab observed. The low likelihood is about how hard that tunnel is to exploit, and says nothing about whether the detection happened.'''),
    P('''Apply this, honestly, to findings from your own course projects rather than to invent new ones: the report exercise under [Practice](#hack-blue/practice) formats exactly that kind of finding.'''),

    H2('Writing it up: the report is the deliverable', 'report'),
    P('''A test that finds real problems and produces no usable report has, for the client, found nothing: nobody can act on what they were not told clearly. A professional report has a consistent shape, and the shape matters more than any particular template, because a reader under time pressure
    needs to find the same information in the same place every time.'''),
    TABLE(['Section', 'Audience', 'Contains'], [
        ['Executive summary', 'management, often non-technical', 'what was tested, the overall risk in plain language, the handful of findings that matter most, one paragraph each'],
        ['Scope and methodology', 'anyone verifying the test was real and bounded', 'exactly what [Rules, Law and Your Lab](#hack-rules) asked you to write down before you started: targets, dates, techniques, exclusions'],
        ['Findings', 'the engineers who will fix them', 'one entry per finding: title, severity, affected target, evidence, business impact, and a specific, actionable fix'],
        ['Appendix', 'anyone who needs to reproduce or verify a finding later', 'full raw output, request/response pairs, scan results'],
    ], 'The shape of a report'),
    P('''A finding earns its place by answering four questions: what did you find, how do you know, why it matters to this organisation, and what should change. [Wireless Security Testing](#wltest/report) listed the parts of a single finding, and the table above is the home of the complete report those findings sit in. A fix
    that says "harden the server" is not a fix; "set `PasswordAuthentication no` in `/etc/ssh/sshd_config` on web01 and restart sshd" is.'''),
    CALLOUT('tip', 'Hash your evidence when you collect it',
            '''Record a **SHA-256** of every file you keep as evidence (captures, logs, screenshots, disk images) at the moment you collect it, in your notes and in the report's appendix: `shasum -a 256 evidence/* > evidence/SHA256SUMS`. From the parent folder, anyone can later run `shasum -a 256 -c evidence/SHA256SUMS` to show nothing changed. Do not rely on MD5 or SHA-1 alone, even though older forensic tools still print them:
            two different files can share an MD5 or SHA-1 ([Hash Collisions](#crypto-collisions)), and one file can be several formats at once ([File Formats](#formats)), so a digest proves sameness only when the hash is still collision-resistant.'''),
    WIDGET('hkfinding'),
    CALLOUT('tip', 'Three habits that separate a useful report from a long one',
            '**Lead with impact, not mechanism**: "an attacker could read every customer order" lands before "the endpoint does not check object ownership", not after. **One finding, one entry**: do not bury three unrelated problems in one paragraph because they happened to be found on the same host. '
            '**Write the fix you would actually accept**: a vague "improve input validation" tells an engineer nothing to do on Monday morning; the exact header, the exact config line, or the exact code change does.'),

    H2('The capstone: run the whole course once, end to end', 'capstone'),
    P('''The map below is the course you have just finished. The project under [Practice](#hack-blue/practice) is that run: one scoped lab, two attack classes, detection, and a written report in the shape of the previous section.'''),
    WIDGET('hkmap', cur='hack-blue'),

    H2('Practice', 'practice'),
    EX('hack-blue-ex-coverage', 'Which techniques have you actually covered?', 'py',
       '''`DETECTIONS` lists `(technique, has_data_source)` pairs: whether your own environment currently produces the log or event a detection needs. Write `gaps(detections)`, returning the sorted list of techniques where `has_data_source` is `False`. Print each one prefixed with `"GAP: "`.''',
       '''
       DETECTIONS = [
           ("T1110 Brute Force",                    True),
           ("T1071.004 DNS",                         True),
           ("T1557 Adversary-in-the-Middle",         False),
           ("T1190 Exploit Public-Facing Application", True),
           ("T1548 Abuse Elevation Control Mechanism", False),
           ("T1611 Escape to Host",                  False),
       ]

       def gaps(detections):
           return sorted(name for name, has_source in detections if not has_source)

       for g in gaps(DETECTIONS):
           print("GAP:", g)
       ''',
       hints=['A generator expression inside `sorted(...)` can filter and extract in one line.'],
       why='''This is deliberately the simplest exercise in the course: the lesson is not the code, it is the habit of listing what you cannot yet detect as plainly as what you can. A short, honest gap list, reviewed on a schedule, is worth more than an impressive-looking dashboard of detections nobody checked still receive data.''',
       starter='''
       DETECTIONS = [
           ("T1110 Brute Force",                    True),
           ("T1071.004 DNS",                         True),
           ("T1557 Adversary-in-the-Middle",         False),
           ("T1190 Exploit Public-Facing Application", True),
           ("T1548 Abuse Elevation Control Mechanism", False),
           ("T1611 Escape to Host",                  False),
       ]

       def gaps(detections):
           return []

       for g in gaps(DETECTIONS):
           print("GAP:", g)
       ''',
       check='''
       assert gaps(DETECTIONS) == ["T1548 Abuse Elevation Control Mechanism", "T1557 Adversary-in-the-Middle", "T1611 Escape to Host"], gaps(DETECTIONS)
       assert out.strip().split("\\n") == ["GAP: T1548 Abuse Elevation Control Mechanism", "GAP: T1557 Adversary-in-the-Middle", "GAP: T1611 Escape to Host"], repr(out)
       '''),
    EX('hack-blue-ex-report', 'Format and order a findings table', 'py',
       '''`FINDINGS` is a list of dicts with `title`, `severity` (one of `"Critical"`, `"High"`, `"Medium"`, `"Low"`), `evidence`, `impact` and `fix`. Write `format_finding(f)`, returning a single string in the exact form
       `f"### {title} [{severity}]\\nEvidence: {evidence}\\nImpact: {impact}\\nFix: {fix}"`. The impact is why the finding matters to this specific organisation. Write `report(findings)`, returning the formatted findings **joined with a blank line between them**, ordered most severe first (`Critical` > `High` > `Medium` > `Low`); findings of equal severity keep their original relative order.
       Print the result.''',
       '''
       RANK = {"Critical": 0, "High": 1, "Medium": 2, "Low": 3}

       FINDINGS = [
           {"title": "Weak sudo rule on web01", "severity": "High", "evidence": "sudo -l shows NOPASSWD: /usr/bin/vim as root", "impact": "Anyone who can log in as this user can become root on web01", "fix": "Remove the rule; use a narrowly scoped script instead"},
           {"title": "Public S3 bucket app-uploads-dev", "severity": "Critical", "evidence": "aws s3 ls s3://app-uploads-dev --no-sign-request succeeded", "impact": "Anyone on the internet can list and read the uploads this organisation stores there", "fix": "Set the bucket to private; enable Block Public Access account-wide"},
           {"title": "Missing Content-Security-Policy", "severity": "Low", "evidence": "curl -sI shows no CSP header on any response", "impact": "A script injected into this organisation's pages would run in every visitor's browser", "fix": "Add a Content-Security-Policy header starting with script-src 'self'"},
       ]

       def format_finding(f):
           return f"### {f['title']} [{f['severity']}]\\nEvidence: {f['evidence']}\\nImpact: {f['impact']}\\nFix: {f['fix']}"

       def report(findings):
           ordered = sorted(findings, key=lambda f: RANK[f["severity"]])
           return "\\n\\n".join(format_finding(f) for f in ordered)

       print(report(FINDINGS))
       ''',
       hints=['`sorted` is stable: equal keys keep their original order, which is exactly what "findings of equal severity keep their relative order" means.', 'A dictionary mapping severity names to numbers turns the custom order into something `sorted`\'s `key` can use directly.'],
       why='''This is the same technique as every ranking you have done this course, from busiest IP address to riskiest open port: turn the thing you want to sort by into a number, and let `sorted` do the rest. A report with the critical bucket finding first, ahead of a missing header, is not a stylistic
       choice; it is the one piece of structure that makes sure a reader who stops after the first finding still saw the thing that matters most.''',
       starter='''
       RANK = {"Critical": 0, "High": 1, "Medium": 2, "Low": 3}

       FINDINGS = [
           {"title": "Weak sudo rule on web01", "severity": "High", "evidence": "sudo -l shows NOPASSWD: /usr/bin/vim as root", "impact": "Anyone who can log in as this user can become root on web01", "fix": "Remove the rule; use a narrowly scoped script instead"},
           {"title": "Public S3 bucket app-uploads-dev", "severity": "Critical", "evidence": "aws s3 ls s3://app-uploads-dev --no-sign-request succeeded", "impact": "Anyone on the internet can list and read the uploads this organisation stores there", "fix": "Set the bucket to private; enable Block Public Access account-wide"},
           {"title": "Missing Content-Security-Policy", "severity": "Low", "evidence": "curl -sI shows no CSP header on any response", "impact": "A script injected into this organisation's pages would run in every visitor's browser", "fix": "Add a Content-Security-Policy header starting with script-src 'self'"},
       ]

       def format_finding(f):
           return ""

       def report(findings):
           return ""

       print(report(FINDINGS))
       ''',
       check='''
       assert format_finding(FINDINGS[0]) == "### Weak sudo rule on web01 [High]\\nEvidence: sudo -l shows NOPASSWD: /usr/bin/vim as root\\nImpact: Anyone who can log in as this user can become root on web01\\nFix: Remove the rule; use a narrowly scoped script instead"
       out_lines = report(FINDINGS)
       assert out_lines.startswith("### Public S3 bucket"), "Critical must be first"
       assert out_lines.index("Critical") < out_lines.index("High") < out_lines.index("Low")
       assert out.strip().split("\\n")[0] == "### Public S3 bucket app-uploads-dev [Critical]", repr(out)
       '''),
    PROJECT('hack-blue-pr-capstone', 'A complete, reported engagement against your own lab', 'advanced', 180,
            ['scoping', 'reconnaissance', 'enumeration', 'at least one exploitation technique', 'detection', 'reporting'],
            P('''This is the course, run once from the beginning, on a scale small enough to finish and a scope narrow enough to be safe: the lab you built in [Rules, Law and Your Lab](#hack-rules) (Juice Shop, and any VM you added since). Produce one deliverable: a written report, in the shape this chapter
            just described, that a stranger could read and understand without having taken this course.'''),
            H3('1. Scope and rules of engagement'),
            P('''Write (or reuse and update) your scope document and rules of engagement from [Rules, Law and Your Lab](#hack-rules). Name every target explicitly.'''),
            H3('2. Reconnaissance and enumeration'),
            P('''Collect what [OSINT](#hack-osint), [DNS](#hack-dns) and [Active Reconnaissance](#hack-enum) taught you to collect, even against a lab target: certificate names if any exist, open ports and services, directories and endpoints. Save every command's output.'''),
            H3('3. Pick two attack classes and follow them through'),
            P('''Choose two different chapters' techniques (for example: a web/API weakness from [Web and API Attacks](#hack-web), and either an access-control audit from [SSH](#hack-ssh) or [privilege escalation](#hack-priv) on a VM, or a cloud/container misconfiguration you deliberately introduced, of the
            kind [Privilege Escalation: Machines, Containers and Cloud](#hack-priv/containers) audits). For each, show the finding, your evidence, and what an attacker could actually do with it, not just that a flag was technically true.'''),
            H3('4. Detect your own attack'),
            P('''For at least one of your two findings, build or reuse a detector from this course (the SQLi pattern check, the IDOR finder, the IAM auditor, or one of your own) and show it firing on the evidence you just produced. This is the loop the whole course has been building towards: '''
              '''attack, then prove the defender could have noticed.'''),
            H3('5. Write the report'),
            P('''Executive summary, scope and methodology, every finding formatted the way this chapter's exercise formatted one, ranked by the severity rubric, and an appendix with your raw command output. Have someone who has not taken this course read the executive summary alone and tell you '''
              '''whether they understood what was wrong and why it mattered.'''),
            H3('6. Clean up'),
            P('''Remove anything you added on purpose for step 3 (an over-permissive rule, a test account, a deliberately risky container setting), and note in the report that you did.''')),
    H2("See it for real: what your Mac already logs", "real"),
    P("Defence starts with reading logs. These ask macOS what it recorded."),
    SH("last | head"),
    SH("log show --last 1h --predicate 'process == \"sudo\"' --style compact | tail -20"),
    SH("log show --last 1h --predicate 'process BEGINSWITH \"sshd\"' --style compact | tail -20"),
    P("Recent logins, every use of `sudo` and every SSH event in the last hour. `BEGINSWITH` catches both `sshd` and `sshd-session`. Decide which lines are normal for you: that baseline is what makes the abnormal visible."),
    CALLOUT("warn", "Your own systems only", "Everything here only reads. Run it on your own Mac, your own network or a lab target you built, never on a system you do not have written permission to test."),

    H2('Key terms and what comes next', 'next'),
    P('''That is the course: scope and law, reconnaissance, DNS, enumeration, physical and local access, SSH, spoofing, web and API attacks, privilege escalation on a machine, in containers and in the cloud, and, in this chapter, turning all of it into detections and a report anyone can act on. Every chapter pointed back to an
    earlier one on purpose: the same handful of ideas (an unauthenticated first answer, a scope checked by prefix instead of exactly, a privilege granted a little too widely, a credential that outlives its usefulness) kept reappearing in new clothing, because that repetition **is** the actual skill,
    more than any single tool\'s flags.'''),
    P('''Next in the book are the [Field Projects](#itp-intro). They put the tools and the defender\'s routine of this course to work on thirteen real questions. After them, [the map](#pr-map) helps you choose among fourteen build projects, and two capstones bring the whole book together. [Wireshark](#wireshark), [Nmap](#nmap) and [Defending Your Mac and Servers](#defend) go deep on the tools this course leaned on. From here: the book\'s own [Where to Go From Here](#next) chapter has a general routine for continuing past any one topic. For this course specifically, hosted ranges (TryHackMe, Hack The Box, PortSwigger's Web Security Academy, OverTheWire) let you keep practising legally and for free;
    a recognised certification (CompTIA Security+ as a broad foundation, then eJPT or PNPT as an entry practical test, then OSCP for a demanding hands-on standard) gives the self-study above a structure and, eventually, a credential; and a bug-bounty programme on HackerOne or Bugcrowd, read as carefully
    as the scope documents in [Rules, Law and Your Lab](#hack-rules) taught you to, is real authorised practice against real systems, with real consequences for getting the authorisation step wrong. Whichever you choose next, the habit this whole course asked for stays the same: understand the design, find where it
    trusts too much, and leave the defender better off than you found them.'''),
]

terms = [
    ('detection engineering', 'deliberately building and maintaining a named, testable answer to "how would we notice this technique?"'),
    ('data source', 'the log, metric or event a detection actually depends on; a detection with no data source is not running'),
    ('CVSS', 'the Common Vulnerability Scoring System: an industry-standard, multi-factor severity score'),
    ('severity rubric', 'a simpler, two-factor (impact x likelihood) stand-in for full CVSS scoring, good enough for most reports'),
    ('executive summary', 'the plain-language, risk-focused opening section of a report, written for a non-technical reader'),
    ('remediation', 'the specific, actionable change that resolves a finding'),
]

CHAPTER = chapter('hack-blue', 'Defence and Reporting',
                  'A detection inventory for everything this course built, a simple severity rubric, how to write a finding anyone can act on, and a capstone that runs the whole course once end to end',
                  'hack-priv', 60,
                  ['Map a detection you built in this course to the ATT&CK technique it watches for, and say what data source it needs',
                   'Rate a finding\'s severity from impact and likelihood using a simple, defensible rubric',
                   'Write a finding that states evidence, business impact and a specific fix, and order a report by severity',
                   'Run reconnaissance, at least two attack techniques, detection and reporting together on one scoped target',
                   'Name a concrete next step (a hosted range, a certification, a bug-bounty programme) for continuing past this course'],
                  blocks, terms, level='advanced', part='hack', file='43h-12-blue.gm',
                  needs=['hack-rules', 'hack-priv', 'wltest'],
                  summary=[
                      'A detection without the log, metric or event it needs is not running. Map each detector you built to the technique it watches for.',
                      'Rank findings by how hard they are to exploit and how bad the harm is. Severity belongs to the use, not to the protocol.',
                      'A complete test report has a fixed shape: executive summary, scope, findings, appendix. The parts of a single finding were taught in Wireless Security Testing.',
                      'The capstone runs the course once on your own lab: scope, two attack classes, detection, and a written report a stranger can read.',
                  ])
