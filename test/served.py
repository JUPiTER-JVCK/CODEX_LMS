"""Where the browser tests find the book: ORIGIN and BASE.

Serve dist/ first:  python3 -m http.server --directory dist 8765
Another port:       CODEX_PORT=8766 in front of both commands, as the port and for the test

Importing this module stops the test if nothing answers, or if the server shows another book than dist/ of this checkout. That
happens when two checkouts test at the same time on one port.
"""
import os, sys, urllib.request

PORT = int(os.environ.get('CODEX_PORT', '8765'))
ORIGIN = 'http://localhost:%d/' % PORT
BASE = ORIGIN + 'index.html#'
DIST = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'dist')


def same_book():
    direct = urllib.request.build_opener(urllib.request.ProxyHandler({}))
    # two versions of one chapter can have the same contents page, so the page itself is compared as well
    for name in ('toc.json', 'index.html'):
        try:
            with direct.open(ORIGIN + name, timeout=20) as answer:
                theirs = answer.read()
        except OSError as e:
            sys.exit('%s%s does not answer (%s). Start a server: python3 -m http.server --directory dist %d' % (ORIGIN, name, e, PORT))
        with open(os.path.join(DIST, name), 'rb') as f:
            if f.read() != theirs:
                sys.exit('The server on port %d shows another %s than this checkout (%s). Serve this dist/ on a port of its own and set CODEX_PORT.' % (PORT, name, DIST))


same_book()
