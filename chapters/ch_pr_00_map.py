from buildkit import *

blocks = [
    P('Reading about swimming does not teach you to swim. The Field Projects that come before this part asked you to investigate. Here you build. Almost every chapter of this book ends with something to do, and in this part the tasks become projects: things that you will still be using in a year. This page helps you to find the right one, and to carry it to the end, which is harder than starting.'),
    WIDGET('projfinder'),
    H2('The build projects, B01 to B14', 'large'),
    P('Each **build project** (B01 to B14) leads to a finished program. The complete code is included, tested, and explained piece by piece. That is not cheating. Read how somebody else solved it, close the page, and write it yourself. Where you get stuck, look again.'),
    TABLE(['', 'Project', 'You get', 'Uses above all', 'Comes after'], [
        ['B01', '[A Backup You Have Tested](#pr-backup)', 'your files in two places, every day, and proof that they come back', 'the shell', '[System, Processes & macOS Tools](#system)'],
        ['B02', '[A Game in the Browser](#pr-game)', 'a game with sound that runs on a phone', 'JavaScript', '[The DOM](#dom)'],
        ['B03', '[A DNS Server That Says No](#pr-dns)', 'a home without advertising trackers', 'networking, Python', '[Python for Networking](#py-net)'],
        ['B04', '[A Search Engine for Your Notes](#pr-search)', 'an answer to “I wrote that down somewhere”', 'Python, data structures', '[Algorithms: Eight Ideas That Keep Coming Back](#algorithms)'],
        ['B05', '[One Question, Real Data](#pr-climate)', 'two hundred years of weather in one picture', 'SQL, statistics', '[Probability and Statistics You Can Watch](#stats)'],
        ['B06', '[A Database That Survives the Plug](#pr-kv)', 'your own key–value store that loses nothing', 'files, databases', '[Streams and Sketches: Too Much to Keep](#data-stream)'],
        ['B07', '[Teach a Page to Read Digits](#pr-digits)', 'a page that reads handwriting, trained by you', 'machine learning, JavaScript', '[Neural Networks from Scratch](#ml-neural)'],
        ['B08', '[An Assistant on a Leash](#pr-agent)', 'a helper on your own computer that has to ask first', 'AI agents', '[Attacking and Defending AI Systems](#ai-security)'],
        ['B09', '[Watch Your Own Systems](#pr-watch)', 'a dashboard and an alarm that wakes you only for good reasons', 'servers, containers', '[Reliability: Keep Small Problems Small](#reliability)'],
        ['B10', '[Two Services That Trust Nobody](#pr-ca)', 'certificates that renew themselves', 'cryptography, TLS', '[TLS: Encryption in Transit](#tls)'],
        ['B11', '[A Detective’s Desk](#pr-siem)', 'three attackers found in one recording', 'detection, SQL', '[Detection: Notice in Time](#sec-detect)'],
        ['B12', '[Draw a File](#pr-poster)', 'a poster of any file, byte by byte', 'file formats, SVG', '[File Formats](#formats)'],
        ['B13', '[Chat from Scratch](#pr-chat)', 'a chat for your home, down to the last bit', 'WebSocket, asyncio', '[The DOM](#dom)'],
        ['B14', '[Ship It](#pr-ship)', 'any of these on the internet, checked with every change', 'git, CI', '[Server Basics](#servers)'],
    ]),
    P('The [Field Projects](#itp-intro), the part before this one, are of a different kind. There you do not build, you **investigate**: a strange USB stick, a failing connection, a hacked machine. And the capstones are larger tasks with more instructions than the build projects: the source of `netkit` stands in [Capstone: netkit](#capstone), and the source of the LAN dashboard stands in [Capstone: a LAN Dashboard](#web-capstone).'),
    H2('Which one first?', 'first'),
    TABLE(['You are', 'Begin with', 'Then'], [
        ['new to all of this', 'B01', 'B02, B04, B14'],
        ['interested in networks', 'B03', 'B13, B09, [P03](#itp-pcap)'],
        ['interested in data and AI', 'B05', 'B07, B04, B08'],
        ['interested in security', 'B12', 'B10, B11, [P05](#itp-decode)'],
        ['a programmer who wants to know what is underneath', 'B06', 'B13, B03, B10'],
    ]),
    H2('How to get to the end', 'finish'),
    OL('**Write one sentence** about what it does when it is finished. “I type three words and see the right note.” Everything else can wait.',
       '**Build a poor version first**, from one end to the other. A search without ranking, a game with one rock. Then improve what hurts most.',
       '**Commit after every step that works.** Then you can try things without fear. See [Version control](#github/git).',
       '**Write a test for every mistake** you find, before you repair it.',
       '**Stop when the sentence is true.** Write new ideas on a list. Do not let them in.',
       '**Show it to somebody.** Only then do you notice what is missing.'),
    P('And if you are stuck? Explain the problem aloud to a rubber duck, in full sentences. Make it smaller until it works, then larger again until it breaks. After an hour without progress, sleep on it. That is not a joke but the most reliable method known.'),
    H2('A page about it', 'readme'),
    P('A project without a description does not exist for others, and in half a year not for you either. One page is enough.'),
    FILE('README.md', '''
    # notes: a search engine for my notes

    Type three words, get the right note. One Python file, nothing to install.

    ![A search for "bread too sour"](screenshot.png)

    ## Try it
        python3 notes.py ~/notes bread too sour

    ## How it works
    An inverted index, ranked with BM25. Twenty test questions, 19 of them with the right note in first place.

    ## What it cannot do
    PDF files, phrases in quotation marks, other languages than English.
    '''),
    P('The last section is the most valuable one. It shows that you know the limits of your work. If you apply for a job with a project, somebody will ask about exactly that.'),
    H2('Practice', 'practice'),
    CHECK('prmap-check', 'Before you start',
          Q('What do you build first?', [('A poor version that works from one end to the other', True), ('The most difficult part, to perfection', False)], 'Then you always have something that runs, and you see what is really missing.'),
          Q('In the middle of the project you have a wonderful new idea. What now?', [('Onto the list, and continue with the sentence from the beginning', True), ('Build it in at once', False)], 'Most unfinished projects died of good ideas.'),
          Q('Which part of a README do readers trust most?', [('What it cannot do', True), ('The list of features', False)], 'It shows that somebody tried it out.')),
    H2('Key terms and what comes next', 'glossary-and-next-steps'),
    P('Choose one, now, and write its sentence on a piece of paper. If you cannot decide, take the first, [A Backup You Have Tested](#pr-backup): it is the one you will be most grateful for.'),
]

CHAPTER = chapter('pr-map', 'Projects: Find Yours',
                  'Every project in the book in one place, fourteen large ones, and how to bring one to the end.', 'itp-slow', 25,
                  ['Choose a project that suits you', 'Cut it into steps that each work', 'Describe it so that others can use it'],
                  blocks, [('minimum version', 'the smallest thing that does the job from beginning to end'),
                           ('scope (project)', 'what belongs to the project, and above all what does not'),
                           ('README', 'the page that says what a project does, how to try it, and what it cannot do')],
                  level='basics', part='proj', file='43p-1-00-map.gm', section=SECTION,
                  summary=[
                      'This page lists the fourteen build projects and helps you choose one by interest and by the chapter it comes after.',
                      'A build project is a finished program. The complete code is included, tested, and explained piece by piece. Read it, close the page, and write it yourself.',
                      'Write one sentence about what the project does when it is finished. Build a poor version first, from one end to the other, and stop when that sentence is true.',
                      'Commit after every step that works, and write a test for every mistake before you repair it.',
                      'One page of README is enough. The last section, what the project cannot do, is the one readers trust most.',
                  ])
