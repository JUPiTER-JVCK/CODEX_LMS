"""python3 check.py site: looks for what visitors would find first. Ends with an error if anything is wrong, so that nothing broken is published."""
import html.parser
import pathlib
import re
import sys
import urllib.parse

VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "source", "track", "wbr"}
OPTIONAL = {"li", "p", "td", "th", "tr", "dt", "dd", "option", "thead", "tbody", "html", "head", "body"}      # may be left open
HEAVY = 500_000


class Page(html.parser.HTMLParser):
    def __init__(self, text):
        super().__init__(convert_charrefs=True)
        self.links, self.ids, self.problems, self.open, self.words, self.lang = [], set(), [], [], {"title": ""}, None
        self.feed(text)
        self.close()
        self.problems += [f"<{tag}> is never closed" for tag in self.open if tag not in OPTIONAL]

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag not in VOID:
            self.open.append(tag)
        if tag == "html":
            self.lang = a.get("lang")
        if a.get("id"):
            if a["id"] in self.ids:
                self.problems.append(f'id "{a["id"]}" occurs twice')
            self.ids.add(a["id"])
        for name in ("href", "src"):
            if a.get(name) and not (tag == "link" and a.get("rel") == "canonical"):
                self.links.append(a[name])
        if tag == "img" and "alt" not in a:
            self.problems.append(f"picture without alt: {a.get('src')}")
        if tag in ("button", "a") and not a.get("aria-label"):
            self.words[f"{tag} on line {self.getpos()[0]}"] = ""
        if tag == "meta" and a.get("name"):
            self.words[a["name"]] = a.get("content", "")

    def handle_endtag(self, tag):
        if tag in self.open:
            while (top := self.open.pop()) != tag:
                if top not in OPTIONAL:
                    self.problems.append(f"<{top}> is closed too late")
        elif tag not in OPTIONAL:
            self.problems.append(f"</{tag}> without a beginning")

    def handle_data(self, text):
        if self.open:
            key = "title" if self.open[-1] == "title" else next((k for k in reversed(self.words) if k.split(" on line ")[0] in self.open), None)
            if key:
                self.words[key] += text


def check(root):
    """A list of lines "file: what is wrong"."""
    root = pathlib.Path(root).resolve()
    pages = {p: Page(p.read_text(encoding="utf-8")) for p in sorted(root.rglob("*.html"))}
    found = [] if root / "index.html" in pages else ["index.html: is missing"]
    for path, page in pages.items():
        name, wrong = path.relative_to(root), list(page.problems)
        wrong += [f"no {what}" for what, there in {"title": page.words["title"].strip(), "language (html lang)": page.lang, "viewport": page.words.get("viewport")}.items() if not there]
        wrong += [f"{key} has no text" for key, text in page.words.items() if " on line " in key and not text.strip()]
        for link in page.links:
            url = urllib.parse.urlsplit(link)
            if url.scheme == "http":
                wrong.append(f"unencrypted: {link}")
            if url.scheme or url.netloc:
                continue
            target = (path.parent / urllib.parse.unquote(url.path)).resolve() if url.path else path
            if url.path.startswith("/"):
                wrong.append(f"starts with a slash and will break in a subfolder: {link}")
            elif not target.is_relative_to(root):
                wrong.append(f"leads out of the site: {link}")
            else:
                target = target / "index.html" if target.is_dir() else target
                if not target.is_file():
                    wrong.append(f"leads nowhere: {link}")
                elif url.fragment and target in pages and url.fragment not in pages[target].ids:
                    wrong.append(f"no such place on the page: {link}")
        found += [f"{name}: {w}" for w in wrong]
    for path in sorted(root.rglob("*")):
        if path.is_file():
            if path.stat().st_size > HEAVY:
                found.append(f"{path.relative_to(root)}: {path.stat().st_size // 1000} KB, too heavy")
            if path.suffix in (".js", ".json", ".html", ".css", ".txt") and re.search(r"-----BEGIN [A-Z ]*PRIVATE KEY-----|\bghp_[A-Za-z0-9]{30,}|\bsk-[A-Za-z0-9_-]{20,}", path.read_text(encoding="utf-8", errors="replace")):
                found.append(f"{path.relative_to(root)}: looks as if it contained a secret key")
    return found


if __name__ == "__main__":
    problems = check(sys.argv[1] if len(sys.argv) > 1 else "site")
    print("\n".join(problems) or "nothing to complain about")
    sys.exit(bool(problems))
