#!/usr/bin/env python3
"""Check the README and the wiki pages against the generated book: counts, ranges, links, lab names and the terms of the AI guide."""
import json
import re
from pathlib import Path
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[1]
WIKI = ROOT / "docs/wiki"


def read(path):
    return (ROOT / path).read_text(encoding="utf-8")


def widgets(value):
    if isinstance(value, dict):
        if value.get("t") == "widget":
            yield value["name"]
        for item in value.values():
            yield from widgets(item)
    elif isinstance(value, list):
        for item in value:
            yield from widgets(item)


def main():
    toc = json.loads(read("dist/toc.json"))
    book = json.loads(re.search(r'<script id="book-data"[^>]*>(.*?)</script>',
                                read("dist/index.html"), re.S)[1])
    readme = read("README.md")
    assert not re.search(r"\*\*v\d", readme), "the version is the number of the CI run; the README links to the releases instead"
    parts, chapters = toc["parts"], toc["chapters"]
    cards = sum(len(chapter["cards"]) for chapter in chapters)
    for count, label in [(len(parts), "parts"), (len(chapters), "chapters"), (cards, "command cards")]:
        assert f"**{count} {label}**" in readme

    expected_parts = []
    for part in parts:
        numbers = [c["num"] for c in chapters if c["part"] == part["id"]]
        expected_parts.append((part["title"], f"{numbers[0]:03}–{numbers[-1]:03}", str(len(numbers))))
    readme_parts = re.findall(r"^\| (.*?) \| (\d{3}–\d{3}) \| (\d+) \|", readme, re.M)
    assert readme_parts == expected_parts, "README part ranges or counts differ from the TOC"

    welcome = next(c for c in book["chapters"] if c["id"] == "welcome")["blocks"]
    map_index = next(i for i, block in enumerate(welcome) if block.get("id") == "map")
    welcome_table = welcome[map_index + 3]["rows"]
    assert [(title, route.split()[0]) for title, route, _ in welcome_table] == [
        (title, span) for title, span, _ in expected_parts
    ], "Welcome map ranges differ from the TOC"

    curriculum = read("docs/wiki/Curriculum-and-Book-Map.md")
    wiki_chapters = re.findall(r"^\| (\d+) \| (.*?) \| `#([\w-]+)` \|$", curriculum, re.M)
    assert wiki_chapters == [(f"{c['num']:03}", c["title"], c["id"]) for c in chapters]
    part_order = {part["id"]: index for index, part in enumerate(parts)}
    book_chapters = sorted(book["chapters"], key=lambda c: (part_order[c["part"]], c.get("file") or ""))
    assert [c["id"] for c in book_chapters] == [c["id"] for c in chapters]
    routes = {entry["id"] for entry in chapters + toc["special"]}
    link_count = 0
    for doc in [ROOT / "README.md", *sorted(WIKI.glob("*.md"))]:
        content = doc.read_text(encoding="utf-8")
        for route in re.findall(r"`#([\w-]+)`", content):
            assert route in routes, (doc.name, route)
        for target in re.findall(r"\]\(([^)]+)\)", content):
            url = urlsplit(target)
            if not url.scheme and url.path:
                assert (doc.parent / unquote(url.path)).exists(), (doc.name, target)
                link_count += 1

    lab_index = read("docs/wiki/Learn-to-Code-and-Interactive-Labs.md")
    actual_widgets = {
        cid: re.findall(r"`([\w-]+)`", names)
        for cid, names in re.findall(r"^\| [^|]+ \| `#([\w-]+)` \| (.+) \|$", lab_index, re.M)
    }
    expected_widgets = {c["id"]: list(dict.fromkeys(widgets(c["blocks"]))) for c in book_chapters}
    assert list(actual_widgets.items()) == [(cid, names) for cid, names in expected_widgets.items() if names]

    ai_guide = read("docs/wiki/AI-Engineering-and-Agents.md")
    concept_rows = re.findall(r"^\| (?!Chapter \||---)(.*?) \| (.*?) \|$", ai_guide, re.M)
    ai_chapters = [c for c in book_chapters if c["part"] == "ai"]
    assert len(concept_rows) == len(ai_chapters), "The AI guide needs one row for each AI chapter"
    concepts, unknown = set(), []
    for chapter, (title, group) in zip(ai_chapters, concept_rows):
        assert chapter["title"].startswith(title), (chapter["title"], title)
        text = json.dumps(chapter, ensure_ascii=False).casefold()
        for term in group.casefold().split(", "):
            if term not in text:
                unknown.append((chapter["id"], term))
            concepts.add(term)
    assert not unknown, f"Terms that their chapter never uses: {unknown}"

    pin_paths = [ROOT / path for path in (
        "README.md", "docs/wiki/Field-Projects-and-iTERMiNAL.md", "chapters/itp.py",
        "docs/itp-facts.md", "chapters/ch_http_client.py", "chapters/ch_http_explore.py", "src/ws-9-httpclient-engine.js",
        "src/ws-9-itp-engine.js", "tools/make_itp_samples.py")]
    for path in pin_paths:
        text = path.read_text(encoding="utf-8")
        assert "7.3.3" in text and "108f351" in text, path
    for path in pin_paths + list((ROOT / "src").glob("ws-9-itp*.js")) + list((ROOT / "src").glob("ws-9-httpclient*.js")):
        assert not re.search(r"6\.2\.3|1b734af", path.read_text(encoding="utf-8")), path
    print(f"Verified {len(parts)} parts, {len(chapters)} chapters, {cards} command cards, "
          f"{len(actual_widgets)} widget-bearing chapters, {len(concepts)} AI concepts, "
          f"{link_count} documentation links, and the iTERMiNAL pin.")


if __name__ == "__main__":
    main()
