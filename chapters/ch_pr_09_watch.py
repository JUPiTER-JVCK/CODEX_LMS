from buildkit import *

blocks = [
    P('“Since when has the website been down?” – “Since Tuesday, a customer says.” Such conversations end with this project. You build a system that looks at everything every fifteen seconds, remembers it for three months, draws curves, and calls you when something is wrong. The last part is the difficult one. A system that calls too often is soon switched off. So you will **test** your alarms like any other program.'),
    TERM('''
    $ docker compose up -d
    $ docker compose logs -f bell
    ALARM  [page] https://example.com has not answered for two minutes
           Open it yourself. If it is really down: docker compose logs, then restart.
    OVER   [page] https://example.com has not answered for two minutes
           Open it yourself. If it is really down: docker compose logs, then restart.
    '''),
    SHOT('watch', 'dashboard.avif', 1300, 722, 'A dark dashboard: two pages, one of them red, the age of the backup, free disk space, and curves for processor, memory, response time and network', 'The dashboard of this project after ten minutes, on the machine on which this book was written. One of the two pages really could not be reached, and a language model was keeping the processor busy.'),
    TABLE(['You need', 'Details'], [
        ['Time', 'an afternoon, then ten minutes a week'],
        ['Chapters', '[Containers](#containers), [Reliability](#reliability); helpful: [Server Basics](#servers)'],
        ['Tools', 'Docker, about 1.5 GB of images; best on a machine that is always on'],
        ['You practise', 'Prometheus, Grafana, writing an exporter, testing alarms'],
    ]),
    KIT('watch', 'Unzip, <code>docker compose up -d</code>, open <code>http://127.0.0.1:3000</code>.', 'Monitoring'),
    H2('Who does what?', 'parts'),
    ASCII('''
       node ─────────┐  processor, memory, disk
       own  ─────────┤  backup, folders          every 15 s        ┌──▶ Grafana ──▶ your eyes
       blackbox ─────┤  "does the page answer?"  ───────▶ Prometheus
                     │                                  figures     └──▶ rules ──▶ Alertmanager ──▶ bell
       any program ──┘  with a page /metrics            for 90 days
    '''),
    P('**Prometheus** fetches. Nobody has to send anything. Each source offers a simple text page with its current figures, and Prometheus calls at every address in turn. That has a pleasant side effect: if a source does not answer, that is noticed as well.'),
    TEXT('''
    # HELP home_backup_last_success_timestamp_seconds Time of the last complete backup.
    # TYPE home_backup_last_success_timestamp_seconds gauge
    home_backup_last_success_timestamp_seconds 1797921188
    # HELP home_folder_bytes Size of a folder.
    # TYPE home_folder_bytes gauge
    home_folder_bytes{folder="/watched"} 3642
    '''),
    P('Name, labels in curly brackets, number. That is the entire format, and that is why there are hundreds of ready-made sources, from the washing machine to the database.'),
    H2('Your own figures', 'exporter'),
    P('The processor load is measured by everybody. The interesting question is what matters to **you**. Did the backup from [B01](#pr-backup) run? It writes the time of its last success into a file. We turn that into a figure. If that file is missing, because B01 has not been built, the exporter reports 0. After ten minutes the alarm BackupTooOld fires, with severity ticket.'),
    SRC('watch', 'exporter.py', 'def metric', '        return 0', 'exporter.py (part)'),
    CALLOUT('tip', 'Report the time, not the age', '“The last success was at 1797921188” is better than “the backup is 5 hours old”. If your program hangs, the age stays at five hours for ever and looks healthy. The time does not change either, but the rule compares it with the clock, and the age grows by itself.'),
    EX('prwatch-ex-metric', 'Write the format', 'py',
       'Write `line(name, labels, value)` for a single figure. Without labels: `name value`. With labels, in the order given: `name{a="x",b="y"} value`. In the label values, a backslash becomes `\\\\`, a quotation mark `\\"`, and a line break `\\n`. Raise `ValueError` if the name does not consist only of letters, digits, `_` and `:`, or begins with a digit.',
       '''
       import re

       def line(name, labels, value):
           if not re.fullmatch(r"[a-zA-Z_:][a-zA-Z0-9_:]*", name):
               raise ValueError(name)
           escape = lambda v: str(v).replace("\\\\", r"\\\\").replace('"', r"\\"").replace("\\n", r"\\n")
           inside = ",".join(f'{k}="{escape(v)}"' for k, v in labels.items())
           return f"{name}{{{inside}}} {value}" if labels else f"{name} {value}"
       ''',
       hints=['Replace the backslash first. Otherwise you replace those you have just inserted.', 'In an f-string you get a curly bracket by doubling it.'],
       starter='def line(name, labels, value):\n    return f"{name} {value}"',
       check='''
       assert line("up", {}, 1) == "up 1"
       assert line("disk_free", {"disk": "a", "host": "nas"}, 0.5) == 'disk_free{disk="a",host="nas"} 0.5'
       assert line("x", {"p": 'C:\\\\new "one"\\n'}, 3) == 'x{p="C:' + chr(92) * 2 + 'new ' + chr(92) + '"one' + chr(92) + '"' + chr(92) + 'n"} 3'
       for bad in ["", "9lives", "a-b", "a b"]:
           try:
               line(bad, {}, 1)
           except ValueError:
               continue
           raise AssertionError(bad)
       ''',
       why='One line of text per figure, readable by people and programs. The order in the three replacements matters: the backslash first, otherwise the ones that you have just added would be doubled again.'),
    H2('Ask questions', 'questions'),
    P('Open `http://127.0.0.1:9090` and type. The language is called **PromQL**. It works with whole series of figures at once.'),
    TABLE(['Question', 'PromQL'], [
        ['Who is not answering?', '`up == 0`'],
        ['How busy is the processor?', '`1 - avg(rate(node_cpu_seconds_total{mode="idle"}[2m]))`'],
        ['How many megabytes per second come in?', '`sum(rate(node_network_receive_bytes_total[2m])) / 1e6`'],
        ['How full is the disk in three days if things go on like this?', '`predict_linear(node_filesystem_avail_bytes{mountpoint="/"}[6h], 3 * 86400)`'],
        ['How old is the backup, in hours?', '`(time() - home_backup_last_success_timestamp_seconds) / 3600`'],
    ]),
    P('`rate` is the most important function. Many figures only ever grow, like the mileage of a car. `rate` turns them into a speed, and it notices when a counter starts again at zero after a restart.'),
    H2('Alarms that deserve the name', 'alarms'),
    P('For each alarm answer three questions before you write it. Does a **person** have to do something? Now, or tomorrow? And what? If you have no answer to the last one, it is not an alarm but a curve.'),
    SRC('watch', 'rules.yml', '      - alert: PageDown', '        annotations: {summary: "The last good backup', 'rules.yml (part)'),
    UL('`for: 2m` means: only if it has been like that for two minutes. This one line removes most false alarms.',
       '`severity` separates “get up” from “look at it tomorrow”. Only one of the five rules may wake somebody.',
       '`do` is the instruction. At three in the morning you will be glad to read it.',
       'The last rule watches the watchers. Whoever does not report cannot report anything bad either.'),
    P('Between rule and bell stands the **Alertmanager**. It bundles. If a cable breaks and twenty pages are gone, you want one message, not twenty.'),
    H3('Test them'),
    P('Will the alarm really ring? You could pull a plug and wait. Or you write down a course of events and let `promtool` play it through, four days in a tenth of a second.'),
    SRC('watch', 'rules_test.yml', '  - name: a page', '            exp_annotations'),
    P('Read the values from left to right as minutes: there, there, gone, there, gone, gone, gone. The short interruption at minute 2 must not ring. The long one, from minute 4 on, must ring at minute 6 and not at minute 5.'),
    H2('One picture for the wall', 'dashboard'),
    P('Grafana draws. The dashboard is a file in the project, and it is loaded at the start. That is better than clicking it together, because it is in git, and after a crash it is back within a minute. If you change something in the browser, export it and save the file.'),
    P('Arrange it by questions, from top to bottom: *Is everything all right?* The top row shows it in green and red. *Since when, and what else changed?* That is what the curves below are for. A dashboard with fifty curves answers nothing.'),
    H2('Build it', 'build'),
    PROJECT('prwatch-project', 'Know before the customers do', 'intermediate', 150, ['Prometheus', 'Grafana', 'alerting', 'Docker Compose'],
            H3('Start it'), P('Start the whole project and look at `http://127.0.0.1:9090/targets`. Everything should be green. Find a curve that moves when you compile something.'),
            H3('Your pages'), P('Enter your own addresses in `prometheus.yml`: a website, the router, the DNS server from [B03](#pr-dns).'),
            H3('Your figures'), P('Extend `exporter.py` by one figure that only you care about: the number of unread mails, the temperature in the cellar, the days until the next exam.'),
            H3('A bell that rings'), P('Replace `ring` in `bell.py`. The free service [ntfy](https://ntfy.sh/) turns a single web request into a message on your phone.'),
            H3('One rule, with a test'), P('Write a rule of your own, and its test first.'),
            H3('Pull the plug'), P('Stop a container with `docker compose stop own`. How long until the bell? Is the message enough for somebody who does not know the system?'),
            H3('After a week'), P('Count the alarms. Which ones led to somebody doing something? Delete or change the others.')),
    CALLOUT('mac', 'On a Mac', 'Docker runs in a small Linux machine, and `node` measures **that** one. For the figures of the Mac itself run `brew install node_exporter && brew services start node_exporter`, and enter `host.docker.internal:9100` as the target.'),
    H2('Make it yours', 'yours'),
    UL('**Something longer**: how much electricity does the house use? Many meters and smart plugs already have an exporter.',
       '**Logs too**: Grafana Loki stores text lines in a similar way. Then you can jump from the curve to the message.',
       '**Who watches the watcher?** If the whole machine is off, nothing rings. A free service such as healthchecks.io expects a sign of life every few minutes and calls if it does not come.'),
    H2('Practice', 'practice'),
    CHECK('prwatch-check', 'Check your understanding',
          Q('Why does Prometheus fetch the figures instead of having them sent?', [('So it also notices when a source no longer answers', True), ('Because sending is not encrypted', False)], '`up == 0` comes for free.'),
          Q('An alarm rings every night at three and is over at five past. What do you do?', [('Find out what happens at three, and lengthen `for` or change the rule', True), ('Get used to it', False)], 'Whoever gets used to alarms overlooks the real one.'),
          Q('What belongs in every alarm?', [('What the person should do', True), ('All figures of the last hour', False)], 'Otherwise it is a curve.')),
    H2('Key terms and what comes next', 'glossary-and-next-steps'),
    P('The [documentation of Prometheus](https://prometheus.io/docs/introduction/overview/) is good, above all the pages on alerting and on naming. Rob Ewaschuk’s short text [My Philosophy on Alerting](https://docs.google.com/document/d/199PqyG3UsyXlwieHaqbGiWVa8eMWi8zzAn0YfcApr8Q/) is what the rules in this chapter come from. Next project: [Two Services That Trust Nobody](#pr-ca).'),
]

CHAPTER = chapter('pr-watch', 'B09: Watch Your Own Systems',
                  'Prometheus, Grafana, an exporter of your own, and alarms that are tested before they wake anybody.', 'pr-agent', 150,
                  ['Collect figures from machines, pages and your own programs', 'Ask questions in PromQL', 'Write alarms that lead to an action', 'Test alarms without waiting for a failure'],
                  blocks, [('exporter', 'a small program that offers figures for Prometheus to fetch'),
                           ('time series', 'one figure with its values over time'),
                           ('PromQL', 'the query language of Prometheus'),
                           ('gauge and counter', 'a figure that goes up and down, and one that only grows'),
                           ('dashboard', 'a page of pictures arranged so that it answers questions')],
                  part='proj', file='43p-1-09-watch.gm', section=SECTION,
                  needs=['containers', 'reliability'],
                  summary=[
                      'Prometheus fetches figures from every source. If a source does not answer, that is noticed as well.',
                      'An exporter of your own turns a fact that matters to you, such as the time of the last backup, into a figure.',
                      'PromQL asks questions of whole series of figures. rate turns a counter that only grows into a speed.',
                      'An alarm is for a person who has to do something, now or tomorrow. for: 2m removes most false alarms, and do says what to do.',
                      'Alarms are tested like a program: promtool plays a course of events through without waiting for a failure.',
                  ])
