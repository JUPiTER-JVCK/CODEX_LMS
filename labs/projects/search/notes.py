"""notes.py: a search engine for a folder of text files.

    python3 notes.py ~/notes sourdough too sour          search from the command line
    python3 notes.py ~/notes --serve                     a page on http://127.0.0.1:8070/
"""
import argparse
import collections
import functools
import heapq
import html
import http.server
import json
import math
import pathlib
import re
import unicodedata
import urllib.parse

WORD = re.compile(r"[^\W_]+(?:'[^\W_]+)?")
STOP = set("a an and are as at be but by for from has have how i if in into is it its my not of on or so that the then there this to was what when which with you".split())
SUFFIXES = ("ingly", "edly", "ing", "ies", "ed", "es", "ly", "s")


@functools.cache
def stem(word):
    """Cut off common English endings, so that "baking" finds "baked". Crude, short, and good enough."""
    for suffix in SUFFIXES:
        if word.endswith(suffix) and len(word) - len(suffix) >= 3:
            word = word[:-len(suffix)] + ("i" if suffix == "ies" else "")
            break
    if len(word) > 3 and word[-1] == word[-2] and word[-1] not in "ls":
        word = word[:-1]                                             # running -> runn -> run
    return word[:-1] + "i" if word.endswith("y") and len(word) > 3 else word.removesuffix("e") if len(word) > 3 else word


def plain(text):
    """Lower case, without accents: "Café" -> "cafe". Works letter by letter, so that positions stay the same."""
    return "".join(unicodedata.normalize("NFD", ch)[0] for ch in text.lower())


def words(text):
    """(stem, start, end) of every word that is worth indexing."""
    for m in WORD.finditer(plain(text)):
        if m.group() not in STOP:
            yield stem(m.group()), m.start(), m.end()


class Index:
    K, B, TITLE = 1.2, 0.75, 3                                       # BM25: saturation, length, how much a word in the title counts

    def __init__(self):
        self.docs = {}                                               # name -> (title, text, number of words)
        self.found = collections.defaultdict(dict)                   # stem -> {name: how often}
        self.spelling = collections.Counter()                        # words as written, for suggestions
        self.times = {}

    def add(self, name, text):
        self.remove(name)
        title = next((line.lstrip("# ").strip() for line in text.splitlines() if line.strip()), name)
        counts = collections.Counter(w for w, _, _ in words(text))
        for w, _, _ in words(title):
            counts[w] += self.TITLE - 1                              # the title is part of the text and was counted once
        self.docs[name] = title, text, counts.total()
        for w, n in counts.items():
            self.found[w][name] = n
        self.spelling.update(m.group() for m in WORD.finditer(plain(text)))

    def remove(self, name):
        if name in self.docs:
            self.spelling.subtract(m.group() for m in WORD.finditer(plain(self.docs.pop(name)[1])))
            for w in [w for w, names in self.found.items() if names.pop(name, None) and not names]:
                del self.found[w]

    def refresh(self, folder):
        """Read what is new or changed, forget what is gone. Returns the number of changes."""
        seen, changes = set(), 0
        for path in pathlib.Path(folder).rglob("*"):
            if path.suffix not in (".md", ".txt") or any(p.startswith(".") for p in path.relative_to(folder).parts):
                continue
            name = str(path.relative_to(folder))
            seen.add(name)
            if self.times.get(name) != (time := path.stat().st_mtime_ns):
                self.add(name, path.read_text(encoding="utf-8", errors="replace"))
                self.times[name] = time
                changes += 1
        for name in self.docs.keys() - seen:
            self.remove(name)
            self.times.pop(name, None)
            changes += 1
        return changes

    def search(self, query, limit=10):
        """The best notes for a query: [(score, name)], best first."""
        average = sum(n for _, _, n in self.docs.values()) / len(self.docs) if self.docs else 1
        scores = collections.Counter()
        for w in {w for w, _, _ in words(query)}:
            names = self.found.get(w, {})
            rare = math.log(1 + (len(self.docs) - len(names) + 0.5) / (len(names) + 0.5))
            for name, n in names.items():
                length = self.docs[name][2] / average
                scores[name] += rare * n * (self.K + 1) / (n + self.K * (1 - self.B + self.B * length))
        return heapq.nsmallest(limit, ((s, n) for n, s in scores.items()), key=lambda x: (-x[0], x[1]))

    def snippet(self, name, query, width=160):
        """The stretch of text with the most different query words, as [(text, is it a hit?)]."""
        text, wanted = " ".join(self.docs[name][1].split()), {w for w, _, _ in words(query)}
        hits = [(s, e, w) for w, s, e in words(text) if w in wanted]
        if not hits:
            return [(text[:width], False)]
        start = max(hits, key=lambda h: len({w for s, _, w in hits if h[0] <= s < h[0] + width}))[0]
        start = max(0, text.rfind(" ", 0, max(0, start - 30)) + 1)
        parts, at, end = [], start, start + width
        for s, e, _ in hits:
            if at <= s and e <= end:
                parts += [(text[at:s], False), (text[s:e], True)]
                at = e
        return [p for p in parts + [(text[at:end], False)] if p[0]]

    def suggest(self, query):
        """Another spelling for words that occur nowhere, or None."""
        better = []
        for m in WORD.finditer(plain(query)):
            word = m.group()
            if word in STOP or stem(word) in self.found:
                better.append(word)
                continue
            near = [(distance(word, w), -n, w) for w, n in self.spelling.items() if n > 0 and abs(len(w) - len(word)) <= 2 and w[0] == word[0]]
            best = min(near, default=(9,))
            better.append(best[2] if best[0] <= max(1, len(word) // 4) else word)
        text = " ".join(better)
        return text if text != " ".join(m.group() for m in WORD.finditer(plain(query))) else None


def distance(a, b):
    """How many letters have to be changed, added or left out?"""
    row = list(range(len(b) + 1))
    for i, x in enumerate(a, 1):
        last, row = row, [i]
        for j, y in enumerate(b, 1):
            row.append(min(last[j] + 1, row[-1] + 1, last[j - 1] + (x != y)))
    return row[-1]


PAGE = """<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>Notes</title>
<style>body{max-width:44rem;margin:2rem auto;padding:0 1rem;font:17px/1.5 system-ui}input{width:100%;font:inherit;padding:.6rem;box-sizing:border-box}
li{margin:1rem 0}small{color:#667}mark{background:#ffe08a}:root{color-scheme:light dark}</style>
<input id="q" type="search" autofocus placeholder="Search your notes" aria-label="Search"><p id="say" role="status"></p><ol id="out"></ol><script>
const q = document.querySelector("#q"), out = document.querySelector("#out"), say = document.querySelector("#say");
let last = 0;
q.oninput = async () => {
  const mine = ++last, answer = await (await fetch("/search?q=" + encodeURIComponent(q.value))).json();
  if (mine !== last) return;                                   // an older question whose answer came late
  say.textContent = q.value ? `${answer.hits.length} notes` + (answer.suggest ? `. Did you mean "${answer.suggest}"?` : "") : "";
  out.replaceChildren(...answer.hits.map((hit) => {
    const li = document.createElement("li"), title = document.createElement("strong"), text = document.createElement("div"), file = document.createElement("small");
    title.textContent = hit.title;
    file.textContent = `${hit.name}, ${hit.score.toFixed(1)}`;
    for (const [part, found] of hit.snippet) {
      const piece = found ? document.createElement("mark") : document.createElement("span");
      piece.textContent = part;                                // textContent, never innerHTML: notes may contain anything
      text.append(piece);
    }
    li.append(title, text, file);
    return li;
  }));
};
</script></html>"""


def serve(index, folder, port):
    class Handler(http.server.BaseHTTPRequestHandler):
        def do_GET(self):
            url = urllib.parse.urlsplit(self.path)
            if url.path == "/search":
                index.refresh(folder)
                query = urllib.parse.parse_qs(url.query).get("q", [""])[0][:200]
                hits = [{"name": n, "title": index.docs[n][0], "score": s, "snippet": index.snippet(n, query)} for s, n in index.search(query)]
                self.answer("application/json", json.dumps({"hits": hits, "suggest": None if hits else index.suggest(query)}))
            elif url.path == "/":
                self.answer("text/html; charset=utf-8", PAGE)
            else:
                self.send_error(404)

        def answer(self, kind, text):
            body = text.encode()
            self.send_response(200)
            self.send_header("Content-Type", kind)
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def log_message(self, *_):
            pass

    print(f"{len(index.docs)} notes on http://127.0.0.1:{port}/", flush=True)
    http.server.HTTPServer(("127.0.0.1", port), Handler).serve_forever()


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("folder")
    p.add_argument("query", nargs="*")
    p.add_argument("--serve", action="store_true")
    p.add_argument("--port", type=int, default=8070)
    a = p.parse_args()
    index = Index()
    index.refresh(a.folder)
    if a.serve:
        serve(index, a.folder, a.port)
    query = " ".join(a.query)
    hits = index.search(query, 5)
    for score, name in hits:
        print(f"{score:5.1f}  \033[1m{index.docs[name][0]}\033[0m  ({name})")
        print("       " + "".join(f"\033[33m{t}\033[0m" if hit else t for t, hit in index.snippet(name, query)))
    if not hits:
        other = index.suggest(query)
        print("nothing found." + (f" Did you mean: {other}?" if other else ""))
