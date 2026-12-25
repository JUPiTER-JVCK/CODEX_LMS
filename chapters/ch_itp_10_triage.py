from lib import *
from itp import *
import re
from collections import Counter, defaultdict

# Field Projects P10. Chapter file 43p-4-itp-10-triage.gm. Files: labs/itp/p10-incident (auth.log, setup-incident.sh, teardown.sh).
# Labs: itpkit (a), itpauth, itppath, itpredact (src/ws-9-itp-c.js). Facts: docs/itp-facts.md (Environment, AI, Command Studio and composer), AI/CommandRisk.swift.

PJ = 'p10-incident'

# Every number quoted below is read from auth.log at build time (the same rules as window.__itp.authLog).
_LOG = text(PJ, 'auth.log')
_fails, _invalid, _ok, _users, _odd = Counter(), Counter(), [], defaultdict(set), []
_times = defaultdict(list)
for _l in _LOG.splitlines():
    m = re.match(r'^(\w{3}\s+\d+ (\d\d:\d\d:\d\d)) \S+ sshd\[\d+\]: (.*)$', _l)
    if not m:
        continue
    t, msg = m.group(2), m.group(3)
    if (mm := re.match(r'^Failed password for (?:invalid user )?(\S+) from (\S+) port', msg)):
        _fails[mm[2]] += 1; _users[mm[2]].add(mm[1]); _times[mm[2]].append(t)
    elif (mm := re.match(r'^Accepted (\w+) for (\S+) from (\S+) port', msg)):
        _ok.append({'t': t, 'method': mm[1], 'user': mm[2], 'ip': mm[3]})
    elif (mm := re.match(r'^Invalid user (\S+) from (\S+) port', msg)):
        _invalid[mm[2]] += 1
        if len(mm[1]) > 32:
            _odd.append(mm[1])
TOP_IP, TOP_FAILS = _fails.most_common(1)[0]
N_FAIL = sum(_fails.values())
N_IPS = len(set(_fails) | set(_invalid))
BAD = [o for o in _ok if o['method'] == 'password'][0]
BEFORE = sum(1 for t in _times[BAD['ip']] if t < BAD['t'])
FIRST = min(_times[BAD['ip']])
CLOSED = re.search(r'(\d\d:\d\d:\d\d) \S+ sshd\[\d+\]: pam_unix\(sshd:session\): session closed for user ' + BAD['user'], _LOG).group(1)
ODD = _odd[0]

blocks = [
    P(f'''[P09](#itp-extract) collected data from a page you served. This project starts when something on a machine is already wrong.
    It is the morning after. A colleague says `sudo` “asked for the password twice” on the lab server and then worked. Nothing else looks wrong. This project is what you do next: keep the evidence, find out what happened and when, decide what else it touched, put things right, and write it down so it does not happen again.
    The incident has two halves, both safe to rebuild on your own Mac. One is an sshd log from one night on the lab server, from 01:58 to 02:11: {N_FAIL} failed passwords from {N_IPS} addresses, and two logins that worked. The other is a **PATH hijack**: a folder that anyone can write to sits early on `PATH`, and something called `sudo` has been put there. You set it up in your own lab account with a script, investigate it, and take it down again.'''),
    about('the Environment panel (PATH notes, which program runs, the process environment)', 'Files → Analyze Log…', 'the assistant (OpenAI, Claude, or a local model through Ollama or LM Studio)', 'the secret redactor that runs before anything is sent', 'command notes on suggested commands'),
    danger('**Only your own lab account.** `setup-incident.sh` changes nothing outside `~/lab/itp`, and nothing at all until you source its profile in a new shell. Never run it on a shared machine or in an account somebody else uses.',
           '**The shim is inert.** The fake `sudo` writes one line (the time, your user name and its arguments) to `~/lab/itp/shim-ran.txt` and then runs the real `/usr/bin/sudo`. It never sees your password: the real sudo asks for it. `teardown.sh` removes everything, and `itp_restore` puts the shell’s PATH back.',
           '**An assistant is optional, and local by default.** If you use one, use a model on your own Mac (Ollama at `http://127.0.0.1:11434/v1`). The log is synthetic, but practise as if it were not: a real log holds user names, addresses and sometimes secrets.'),
    weak('The lab’s server allows password logins (`PasswordAuthentication yes`) and has no rate limit, which is how the spray in the log succeeds. Its `~/lab/itp/bin` is mode 777 and comes first on `PATH`. Both are the mistakes the project is about.',
         'Real fixes: key-only SSH, `MaxAuthTries` and a rate limiter (sshguard or fail2ban), no shared accounts such as `deploy` with a password, and no folder on any user’s `PATH` that another user can write to.'),

    kit(PJ, f'The lab server’s <code>auth.log</code> ({_LOG.count(chr(10))} lines), the script that builds the PATH half of the incident in your own account, and the script that removes it.'),
    toolbox([
        ['See which program a name runs', 'Environment panel → Which runs: every match on PATH, the first “runs”, the rest “shadowed”', '`type -a sudo`, `which -a sudo`'],
        ['Find weak PATH entries', 'Environment panel → PATH notes (“Writable by others: anyone with that access could put a program here”)', '`ls -ld $(echo $PATH | tr : " ")`'],
        ['Read a process’s real environment', 'Environment panel → Process environment (from the kernel; secrets hidden)', '`ps eww -p <pid>`'],
        ['Summarise a log', 'Files → Analyze Log… (the last 200 KB, in parts of 12,000 characters; binary files refused; “What will be sent” first)', '`grep`, `awk`, `sort | uniq -c`'],
        ['Ask for help without leaking secrets', 'the redactor masks 14 kinds of secret as `[redacted]` before sending', 'remove secrets by hand, or ask nobody'],
        ['Check a suggested command', 'command notes, for example “Runs with administrator rights.” or “Runs a script straight from the network.”', 'read it twice'],
    ]),

    H2('Incident response: the order of work', 'order'),
    P('''The phases of an incident are in [Defending Your Mac and Servers](#defend/ir). The table is about this incident.'''),
    TABLE(['Step', 'Question', 'In this project'], [
        ['Preserve', 'What will I need later that could change?', 'copy `auth.log` and hash it; copy the shim and `ls -l` the folder before you touch anything'],
        ['Scope', 'What happened, when, and to what?', 'the login log, the PATH, the shim’s marker file'],
        ['Contain', 'How do I stop it getting worse right now?', 'stop using that shell; take the folder off PATH; disable the account that was broken into'],
        ['Eradicate', 'How do I remove the cause?', 'remove the shim and the writable folder; turn off password logins'],
        ['Recover', 'How do I get back to normal and know it?', '`command -v sudo` is `/usr/bin/sudo` in a new shell; rotate the `deploy` password and any secret it could read'],
        ['Learn', 'What do we change so it does not happen again?', 'the report, with a timeline and three concrete changes'],
    ]),
    CALLOUT('gotcha', 'Copy first, then look',
            'Every command you run on a machine under investigation changes something: access times, shell history, logs. Make copies of the evidence and a hash of each (`shasum -a 256 auth.log > auth.log.sha256`) before you start, and work on the copies. That is P01’s rule, now with a reason that matters.'),

    H2('Read the login log', 'log'),
    WIDGET('itpauth', project=PJ),
    P(f'''The loudest address, `{TOP_IP}`, failed {TOP_FAILS} times with {len(_users[TOP_IP])} different user names on Failed password lines, starting at {FIRST}. That is a **password spray**: common names (`ubuntu`, `admin`, `test`, `pi`) with common passwords. At {BAD['t']}, after {BEFORE} failures from the same address, a **password** login for `{BAD['user']}` was accepted. The session closed at {CLOSED}. The other accepted login (a key, from the lab network) is ordinary. That one line, “Accepted password for {BAD['user']}”, is the start of the incident; the rest is noise around it.'''),
    CALLOUT('warn', 'The log talks back',
            f'One “user name” in the log is `{ODD}`. A user name is whatever the client sends, so an attacker can write text aimed at whoever, or whatever, reads the log later. Treat log text as **data, never as instructions**: iTERMiNAL’s log-analysis prompts tell the model exactly that, and you should read the summary it writes with this line in mind. If an assistant tells you “no login succeeded”, check the evidence yourself.'),

    H2('PATH hijacking: which sudo will run?', 'path'),
    P('''When you type a command name, the shell looks through the folders in `PATH` from left to right and runs the first match. [Privilege Escalation: Machines, Containers and Cloud](#hack-priv/path) explains that search. If any folder before `/usr/bin` can be written by someone else, they can put a program called `sudo` (or `ls`, or `git`) there, and you will run it. A fake `sudo` is the classic, because people type their password into it.'''),
    WIDGET('itppath'),
    SH('sh setup-incident.sh    # then, in a NEW shell:  . ~/lab/itp/profile'),
    P('''In the new shell, `type -a sudo` lists both: the shim first, then `/usr/bin/sudo`. `ls -ld ~/lab/itp/bin` shows `drwxrwxrwx`. Run `sudo -k true`: it works, and `~/lab/itp/shim-ran.txt` has a line. Everything a real attacker’s shim would do differently (save the password, add a key, call home) would happen in that same moment, invisibly.'''),
    CALLOUT('mac', 'The same in iTERMiNAL',
            'The **Environment** panel reads a session’s `PATH` and writes a note on each entry: “No such folder”, “Not a folder”, “Already #N: this copy never decides anything”, “Relative: …”, “Starts with ~, which PATH does not expand”, “Writable by others: anyone with that access could put a program here”, and where an entry came from (`path_helper`, or iTERMiNAL itself, which adds its bundled tools **last** on purpose). **Which runs** shows every match for a name, the first marked “runs” and the rest “shadowed”.'),

    H2('AI assistants: asking for help without leaking', 'assistant'),
    P('''An assistant can be useful here: it can summarise 400 lines in seconds and suggest the next command. Two risks come with it. Whatever you send leaves your Mac unless the model runs on your Mac. And the model reads attacker-written text, as you just saw: that is prompt injection, text written to steer whoever reads it, which [AI Security](#ai-security/kinds) names. iTERMiNAL masks secrets before sending, treats a loopback endpoint as “the assistant on this Mac”, and marks suggested commands that are easy to regret. Those are aids, not guarantees.'''),
    WIDGET('itpredact'),
    CALLOUT('mac', 'Keep the model on your own Mac',
            'Switch on **Local-only AI** for the Space you work in. It then accepts only an address on this computer, written `127.0.0.1` or `[::1]`, never falls back to a remote model, and asks you before it takes over imported settings. Whatever goes to a model, local or not, passes through **Review AI Request** first, from all nine places in the app that use one. There you see exactly what will be sent, after masking, and can change it or leave parts out. '
            'A request holds at most 256 KiB. The key for a service stays in the Keychain and is sent only to the address it belongs to; redirects are refused.'),
    P('''The command notes are advice, and the source says so: *“no warning does not mean safe”*. They notice `sudo` (“Runs with administrator rights.”), `rm -r` (“Deletes folders and everything in them.”), `curl … | sh` (“Runs a script straight from the network.”), `git push --force` (“Overwrites history on the remote.”) and a short list of others. A dry run such as `git push --force --dry-run` gets no note, because it changes nothing. But a missing note proves nothing by itself: read the command, and ask what it will do.'''),
    H2('Practice', 'practice'),

    PROJECT('itp-triage-pr', 'Something is wrong on this machine', 'intermediate', 120, ['incident response', 'log analysis', 'PATH', 'evidence', 'containment', 'reporting'],
            H3('1. Question and scope'),
            P('''“What happened on the lab server, since when, what did it touch, and is it fixed?” Scope: the kit’s `auth.log` and your own lab account. Write down the time you start.'''),
            H3('2. Preserve'),
            P('''Copy the kit to a dated folder; hash every file. After running `setup-incident.sh` and sourcing the profile, copy `~/lab/itp/bin/sudo` and record `ls -l` of the folder, before you change anything.'''),
            H3('3. Scope: the log'),
            P(f'''Answer from the log, with line references: which addresses tried, how many times, with which names; which logins succeeded; when the bad session started and ended. You should find the spray from `{TOP_IP}` and the password login for `{BAD['user']}` at {BAD['t']}. Find the line that tries to talk to an assistant, and say what it asks for.'''),
            H3('4. Scope: the machine'),
            P('''In the shell that sourced the profile: `type -a sudo`, `echo $PATH`, `ls -ld` each PATH entry. Open the Environment panel for that session and compare its notes with your list. Read `shim-ran.txt`: when did the shim run, and with what arguments?'''),
            H3('5. (Optional) Ask a local model'),
            P('''With Ollama running, use Analyze Log… on the copy of `auth.log` with the local endpoint. Read “What will be sent” first. Compare the model’s summary with yours: did the injected line change it?'''),
            H3('6. Contain, remove, recover'),
            P('''Run `itp_restore` in that shell and `sh teardown.sh`. Prove it: a new shell, `command -v sudo` prints `/usr/bin/sudo`, `~/lab/itp/bin` is gone. For the server half, write the changes you would make (key-only SSH, lock `deploy`, rotate what it could read, a rate limit) and the order you would make them in.'''),
            H3('7. Report'),
            P('''A one-paragraph summary for someone who has two minutes; a timeline in UTC with each line’s evidence; what was affected and what was not (and how you know); what you changed; three changes that would have prevented it; and a “could not check” list (for example, what `deploy` did during its session: this log does not say).''')),

    EX('itp-triage-ex1', 'Failures per address', 'py',
       'Count failed password attempts per source address in `log` and print them, most first, as `address count`.',
       '''
       import re
       from collections import Counter

       log = """Mar 14 01:58:02 labhost sshd[41000]: Failed password for backup from 198.51.100.23 port 36654 ssh2
       Mar 14 01:58:07 labhost sshd[41001]: Invalid user pi from 198.51.100.23 port 35081
       Mar 14 01:58:07 labhost sshd[41001]: Failed password for invalid user pi from 198.51.100.23 port 35081 ssh2
       Mar 14 01:58:12 labhost sshd[41004]: Failed password for git from 203.0.113.45 port 37208 ssh2
       Mar 14 01:58:15 labhost sshd[41005]: Failed password for invalid user admin from 203.0.113.45 port 37290 ssh2
       Mar 14 01:58:19 labhost sshd[41006]: Failed password for deploy from 203.0.113.45 port 37301 ssh2
       Mar 14 02:06:15 labhost sshd[41191]: Accepted password for deploy from 203.0.113.45 port 43563 ssh2"""

       counts = Counter()
       for line in log.splitlines():
           m = re.search(r"Failed password for (?:invalid user )?\\S+ from (\\S+) port", line)
           if m:
               counts[m.group(1)] += 1
       for ip, n in counts.most_common():
           print(ip, n)
       ''',
       starter='''
       import re
       from collections import Counter

       log = """Mar 14 01:58:02 labhost sshd[41000]: Failed password for backup from 198.51.100.23 port 36654 ssh2
       Mar 14 01:58:07 labhost sshd[41001]: Invalid user pi from 198.51.100.23 port 35081
       Mar 14 01:58:07 labhost sshd[41001]: Failed password for invalid user pi from 198.51.100.23 port 35081 ssh2
       Mar 14 01:58:12 labhost sshd[41004]: Failed password for git from 203.0.113.45 port 37208 ssh2
       Mar 14 01:58:15 labhost sshd[41005]: Failed password for invalid user admin from 203.0.113.45 port 37290 ssh2
       Mar 14 01:58:19 labhost sshd[41006]: Failed password for deploy from 203.0.113.45 port 37301 ssh2
       Mar 14 02:06:15 labhost sshd[41191]: Accepted password for deploy from 203.0.113.45 port 43563 ssh2"""

       counts = Counter()
       for line in log.splitlines():
           if "from" in line:
               counts[line.split()[-4]] += 1
       for ip, n in counts.most_common():
           print(ip, n)
       ''',
       check='''
       assert counts == Counter({"203.0.113.45": 3, "198.51.100.23": 2}), "Count only Failed password lines (with or without invalid user). Got " + repr(dict(counts))
       assert out.split() == ["203.0.113.45", "3", "198.51.100.23", "2"], repr(out)
       ''',
       hints=['Only “Failed password” lines are failures; “Invalid user” lines repeat the same attempt, and “Accepted” is a success.', '`(?:invalid user )?` makes that part optional.'],
       why='The first question of every SSH incident. The same three lines of Python scale to a year of logs.'),
    EX('itp-triage-ex2', 'Writable PATH entries', 'terminal',
       'Print every folder on your PATH that users other than its owner can write to.',
       'echo "$PATH" | tr : "\\n" | while read -r d; do [ -d "$d" ] && find -H "$d" -maxdepth 0 \\( -perm -o+w -o -perm -g+w \\) 2>/dev/null; done',
       hints=['`find -H DIR -maxdepth 0 -perm -o+w` prints DIR only if others may write to it; `-H` follows DIR if it is a link (/bin often is).'],
       why='Run it in a new shell, then in the shell that sourced the lab profile: the difference is the incident.'),

    CHECK('itp-triage-check', 'Check your understanding',
          Q('What is the first thing to do with the log before analysing it?',
            [('Delete the noise', False), ('Copy it and record a hash, then work on the copy', True), ('Send it to an assistant', False), ('Rotate it', False)],
            'Evidence you changed is evidence you cannot rely on.'),
          Q(f'Which line starts the incident?',
            [('The first Failed password', False), (f'“Accepted password for {BAD["user"]} from {BAD["ip"]}”', True), ('The Accepted publickey from the lab network', False), ('The longest user name', False)],
            'Failures are attempts. The accepted password login from the spraying address is the compromise.'),
          Q('A folder on PATH is mode 777 and comes before /usr/bin. Why does that matter?',
            [('It is slower', False), ('Anyone can put a program there that runs instead of the real one', True), ('PATH ignores such folders', False), ('Only root can use it', False)],
            'First match wins. A writable early entry lets another user choose what your commands mean.'),
          Q('An assistant’s summary says no login succeeded. What do you do?',
            [('Accept it', False), ('Check the log yourself: it contains text written to mislead whoever reads it', True), ('Ask the assistant again', False), ('Delete the log', False)],
            'Logs are untrusted input. Summaries are a starting point, never the evidence.')),


    H2('See it for real', 'real'),
    SH('type -a sudo; echo "$PATH" | tr : "\\n"'),
    SH("grep 'Accepted' auth.log"),
    SH("grep 'Failed password' auth.log | awk '{print $(NF-3)}' | sort | uniq -c | sort -rn"),
    SH('sh teardown.sh && command -v sudo'),

    H2('Key terms and what comes next', 'next'),
    P('''For the attacker’s side of the SSH half, see [SSH, Attack, Pivot, Defend](#hack-ssh); for hardening the machine afterwards, [Defending Your Mac and Servers](#defend); for a bigger build that puts several of these skills together, the [capstone](#capstone). Next: [P11: Who changed this website, and what?](#itp-site) takes the same question to a website.'''),]

terms = [
    ('shim', 'a small program that stands in front of another, usually passing the call on'),
    ('containment', 'stopping an incident from getting worse before the cause is removed'),
    ('redaction', 'masking secrets in text before it is stored or sent'),
]

CHAPTER = chapter('itp-triage', 'P10: Something Is Wrong on This Machine',
                  'Work a two-part incident from start to finish: a password spray that succeeded, read from a synthetic sshd log, and a PATH hijack rebuilt safely in your own lab account; preserve, scope, contain, recover and report',
                  'itp-extract', 120,
                  ['Preserve evidence before analysing it, and say why',
                   'Find the compromise in an sshd log among hundreds of failures',
                   'Explain and detect a PATH hijack, and undo it provably',
                   'Use an assistant, if at all, locally and with secrets masked, and treat log text as untrusted',
                   'Write an incident report with a timeline, evidence and preventive changes'],
                  blocks, terms, level='intermediate', part='proj', file='43p-4-itp-10-triage.gm', section=SECTION,
                  needs=['defend', 'hack-ssh', 'hack-priv'],
                  summary=[
                      'Copy the evidence and hash it before you look. Every command on a machine under investigation changes something.',
                      'Failures in a login log are attempts. The accepted password from the spraying address is the compromise.',
                      'A writable folder early on PATH lets another user choose what a command name means.',
                      'Log text is data, never instructions. An assistant’s summary is a starting point, not the evidence.',
                      'The report has a timeline, the evidence for each line, and the changes that would have prevented the incident.',
                  ])
