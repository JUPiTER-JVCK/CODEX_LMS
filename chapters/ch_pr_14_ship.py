from buildkit import *

blocks = [
    P('[B13: Chat from Scratch](#pr-chat) left a server that listens on this computer until it is started with `--listen 0.0.0.0`, and that chapter warns that the chat has no passwords. Your game is in the same place: it runs on your computer, and so far you are its only player. This project puts a finished page on the internet, together with the other projects you have built, under an address that you can send to anybody. Nothing broken ever gets there: with every change a machine builds the page, looks for mistakes, opens it in a real browser, and publishes it only if everything is right. If you came from the project box in [Server Basics](#servers), later build projects still lie ahead; this line publishes whatever you have finished.'),
    TERM('''
    $ python3 build.py && python3 check.py site
    built site
    drift/index.html: leads nowhere: gane.js
    $ echo $?
    1
    '''),
    P('One letter exchanged, and nobody would have noticed until the first visitor did.'),
    TABLE(['You need', 'Details'], [
        ['Time', 'an afternoon'],
        ['Chapters', '[Git and GitHub](#github), [HTML](#html), and [B02: A Game in the Browser](#pr-game); at least one finished project'],
        ['Tools', 'git, a GitHub account, Python; Playwright for the test in the browser'],
        ['You practise', 'building, checking and publishing automatically, with as few rights as possible'],
    ]),
    KIT('ship', 'The whole assembly line. The sample projects.json expects the folders of B02 and B07 next to it. If B07 is not finished, take the digits entry out, or build.py stops. Change projects.json for your own.', 'Assembly line'),
    H2('An assembly line', 'line'),
    ASCII('''
      you push ──▶ test the tools ──▶ build ──▶ check ──▶ open in a browser ──▶ publish
                          │              │         │              │                │
                          └──────────────┴─────────┴──────────────┘                └─ only from the main branch
                                 one mistake, and it stops here
    '''),
    P('Each station is a small program that you can also start by hand. That is important. A line that only works on somebody else’s computer cannot be repaired. If it fails there, run the same command here.'),
    H2('Build', 'build-step'),
    P('What is published should not be what happens to lie around in your folder, but a clean copy: only what visitors need. No tests, no notes, no files beginning with a dot. The front page comes from a list, so that a new project is a single entry.'),
    SRC('ship', 'build.py', 'def build', '    return out'),
    P('All titles go through `html.escape`, although you wrote them yourself. The day will come when a title contains `&` or `<`.'),
    H2('Check', 'check'),
    P('The first station that finds mistakes needs no browser. It reads the pages as text and looks for what visitors would stumble over first.'),
    TABLE(['It complains if', 'Because'], [
        ['a link leads nowhere', 'nothing makes a page look more neglected'],
        ['a link begins with `/`', 'at home your page is at the top, on GitHub Pages in a subfolder. This is the most frequent reason for “but it works at my place”.'],
        ['the language or the title is missing', 'screen readers and search engines need them'],
        ['a picture has no `alt`, a button no text', 'somebody who does not see the page then hears “button”'],
        ['a file weighs more than 500 KB', 'visitors are on trains'],
        ['something looks like a secret key', 'because it happens to everybody once'],
    ]),
    SRC('ship', 'check.py', '        for link in page.links:', '                    wrong.append(f"no such place', 'check.py (part): where do the links lead?'),
    EX('prship-ex-links', 'Where does it lead?', 'py',
       'Write `resolve(page, link)`. `page` is the path of a page within the site, for example `"blog/first.html"`. Return the path of the file to which the link leads, without a leading slash: relative to the folder of the page, with `.` and `..` resolved, a trailing `/` or an empty rest completed by `index.html`, without `?…` and `#…`. Return `None` for addresses with a scheme such as `https:` or `mailto:` and those that begin with `//`. Raise `ValueError` if the link begins with `/` or leads out of the site.',
       '''
       import posixpath
       from urllib.parse import urlsplit

       def resolve(page, link):
           url = urlsplit(link)
           if url.scheme or url.netloc:
               return None
           if url.path.startswith("/"):
               raise ValueError("begins with a slash")
           if not url.path:
               return page
           path = posixpath.normpath(posixpath.join(posixpath.dirname(page), url.path))
           if path == ".." or path.startswith("../"):
               raise ValueError("leads out of the site")
           if url.path.endswith("/") or path == "." or url.path.split("/")[-1] in (".", ".."):
               path = posixpath.normpath(posixpath.join(path, "index.html"))
           return path
       ''',
       hints=['`urlsplit` takes the address apart. A link such as `#top` has an empty path and means the page itself.', '`posixpath.normpath("a/b/../c")` is `"a/c"`.'],
       starter='def resolve(page, link):\n    if link.startswith("http"):\n        return None\n    return link',
       check='''
       for page, link, want in [("index.html", "game/", "game/index.html"), ("blog/first.html", "second.html", "blog/second.html"), ("blog/first.html", "../index.html#top", "index.html"),
                                ("blog/first.html", "#end", "blog/first.html"), ("blog/first.html", "..", "index.html"), ("a/b/c.html", "../x.css?v=2", "a/x.css"), ("blog/first.html", "./", "blog/index.html"),
                                ("index.html", "https://example.com/x", None), ("index.html", "mailto:a@example.com", None), ("index.html", "//cdn.example/x.js", None)]:
           assert resolve(page, link) == want, (page, link, resolve(page, link))
       for page, link in [("index.html", "/style.css"), ("index.html", "../secret.txt"), ("blog/first.html", "../../x")]:
           try:
               resolve(page, link)
           except ValueError:
               continue
           raise AssertionError((page, link))
       ''',
       why='A page that begins its links with `/` works on your computer and breaks as soon as the site lies in a subfolder, as it does on GitHub Pages. The check finds this before a visitor does.'),
    H2('Open it in a browser', 'smoke'),
    P('Text cannot show whether a page **works**. So the second station opens the front page and the pages it links to, in a real browser without a window, and listens: does a program report an error, is a file missing, does the page stick out at the side? Engineers call this a **smoke test**. You switch the device on and look whether smoke comes out.'),
    SRC('ship', 'smoke.py', 'def main(home)', '    return failed'),
    P('With an address as argument it tests the published page. Run it once after publishing. Then you know that not only the copy on your disk is all right.'),
    H2('GitHub Actions: every time, by itself', 'workflow'),
    SRC('ship', '.github/workflows/site.yml'),
    TABLE(['Line', 'Meaning'], [
        ['`permissions: contents: read`', 'All jobs may only read. What a robot is not allowed to do cannot be abused.'],
        ['`pull_request`', 'Proposals are checked too, but never published.'],
        ['`needs: check`', 'Without a green check there is no publishing.'],
        ['`pages: write, id-token: write`', 'Only this one job gets these two rights. It identifies itself with a token that lives for minutes. No password is stored anywhere.'],
        ['`upload-pages-artifact`', 'What was checked is packed and published unchanged. It is not built a second time.'],
    ]),
    P('Before the first run: in the repository choose Settings, Pages, and as source “GitHub Actions”.'),
    CALLOUT('tip', 'Pin the building blocks', 'Entries such as `actions/checkout@v7` point to a mark that its owner can move. Whoever wants to be certain replaces it by the full hash of the commit, and lets Dependabot propose updates. The reason is told in [The Software Supply Chain](#sec-supply).'),
    H2('Build it', 'build'),
    PROJECT('prship-project', 'Your page in the world', 'intermediate', 120, ['git', 'GitHub Actions', 'testing', 'web'],
            H3('A folder with everything'), P('Create a public repository named `projects`; GitHub Free publishes Pages only from a public repository. Put in the assembly line and at least one project. Enter your address in `projects.json`. If you have not finished B07, remove the `digits` entry: `build.py` copies every folder named there, and stops if one is missing.'),
            H3('By hand'), P('Run `build.py`, `check.py` and `smoke.py`. Repair what they find. They will find something.'),
            H3('Break it'), P('Mistype a link. Remove an `alt`. Throw an error in a script. Does each station find what it should?'),
            H3('Up it goes'), P('Push, switch on Pages, and watch the run in the Actions tab. Open the address on your phone.'),
            H3('Protect the main branch'), P('Settings, Rules: changes to `main` only by pull request and only with a green check. Try to push past it.'),
            H3('A README'), P('Write one as described in [Projects: Find Yours](#pr-map/readme), with a picture and the address.'),
            H3('Tell somebody'), P('Send the address to three people. Ask what they did first and where they got stuck.')),
    H2('Make it yours', 'yours'),
    UL('**Your own name**: a domain costs about ten euros a year. Enter it under Settings, Pages. For www, set a CNAME; for the bare domain, set an ALIAS, ANAME, or A record, as in [DNS](#dns).',
       '**New every month**: `on: schedule` runs the line at fixed times. Then the page from [B05](#pr-climate) draws itself anew.',
       '**A strict policy**: add a `<meta http-equiv="Content-Security-Policy" …>` to your pages, and let `check.py` demand it. [The Browser’s Defences](#sec-web) explains Content-Security-Policy. If you came from the project box in [Server Basics](#servers), that chapter is still ahead.',
       '**See the difference**: let `smoke.py` take a picture of every page and compare it with the last one.'),
    H2('Practice', 'practice'),
    CHECK('prship-check', 'Check your understanding',
          Q('At home the page works, on GitHub Pages the style sheet is missing. What do you suspect?', [('A link that begins with `/`', True), ('GitHub does not support style sheets', False)], 'The page is in a subfolder there.'),
          Q('Why does only one job get the right to publish?', [('So that a compromised building block in the other job cannot do any harm', True), ('Because it is faster', False)], 'As few rights as possible, for as short a time as possible.'),
          Q('Why is the checked folder uploaded instead of building again for publishing?', [('Otherwise something other than what was checked might be published', True), ('To save electricity', False)], 'Between two builds something can change.')),
    H2('Key terms and what comes next', 'glossary-and-next-steps'),
    P('GitHub describes publishing with your own workflow [here](https://docs.github.com/en/pages/getting-started-with-github-pages/using-custom-workflows-with-github-pages), and the [documentation of Playwright](https://playwright.dev/python/docs/intro) shows what else a test in the browser can do. That was the last build project of this part. What is left is to join the tools of several chapters into one. Next: [Capstone: netkit](#capstone) makes a single command of them, tested and ready to install. If you arrived from the project box in [Server Basics](#servers), the capstone is a different kind of build, and the later build projects of this part are still open.'),
]

CHAPTER = chapter('pr-ship', 'B14: Ship It',
                  'Build, check, open in a browser, publish: an assembly line that puts your projects on the internet and lets nothing broken through.', 'pr-chat', 120,
                  ['Publish a site from a clean build', 'Check pages automatically for what visitors stumble over', 'Test in a real browser without a window', 'Give a workflow only the rights it needs'],
                  blocks, [('build', 'producing the files that are published from the files you work on'),
                           ('artifact', 'a packed result that is passed from one job to the next'),
                           ('continuous deployment', 'publishing every checked change automatically')],
                  level='intermediate', part='proj', file='43p-1-14-ship.gm', section=SECTION,
                  needs=['github', 'html', 'pr-game'],
                  summary=[
                      'A published site is a clean copy of what visitors need. The build writes that copy from a list of projects, and leaves out `__pycache__`, files whose names begin with a dot, and the names in `leave_out`.',
                      'A check that reads the pages as text finds a link that leads nowhere, a link that begins with `/`, a missing language or title, a missing `alt` or button text, a heavy file and anything that looks like a secret key.',
                      'A smoke test opens the front page and the pages it links to in a real browser without a window, and listens for an error, a missing file or a page that sticks out at the side.',
                      'GitHub Actions runs that line on a push to `main` and on every pull request. A push to another branch does not run it. Only the publish job may write Pages, and only from `main` after a green check.',
                      'What was checked is packed and published unchanged. The checked folder is not built a second time.',
                  ])
