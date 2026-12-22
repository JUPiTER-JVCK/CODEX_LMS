"""python3 -m unittest"""
import json
import pathlib
import tempfile
import unittest

import build
import check

GOOD = '<!doctype html><html lang="en"><meta name="viewport" content="width=device-width"><title>T</title><p id="a">Text <a href="#a">up</a><br><ul><li>one<li>two</ul></html>'


class Check(unittest.TestCase):
    def site(self, **files):
        d = tempfile.TemporaryDirectory()
        self.addCleanup(d.cleanup)
        for name, text in {"index.html": GOOD, **files}.items():
            path = pathlib.Path(d.name) / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text)
        return check.check(d.name)

    def test_good(self):
        self.assertEqual(self.site(), [])

    def test_every_kind_of_mistake(self):
        for change, message in {
            ("up</a>", 'up</a><a href="gone.html">x</a>'): "leads nowhere: gone.html",
            ("#a", "#b"): "no such place",
            ("#a", "/x.html"): "starts with a slash",
            ("#a", "../../etc/passwd"): "leads out of the site",
            ("#a", "http://example.com"): "unencrypted",
            ("<br>", '<img src="index.html">'): "picture without alt",
            (' lang="en"', ""): "no language",
            ("<title>T</title>", ""): "no title",
            (">up<", "> <"): "has no text",
            ("<br>", '<b id="a">x</b>'): "occurs twice",
            ("<br>", "<div>"): "<div> is closed too late",
            ("</html>", "<div>"): "<div> is never closed",
            ("<br>", "</section>"): "</section> without a beginning",
            ("<br>", "<b>x</p></b>"): "closed too late",
        }.items():
            page = GOOD.replace(*change)
            self.assertNotEqual(page, GOOD, change)
            self.assertTrue(any(message in line for line in self.site(**{"index.html": page})), (change, self.site(**{"index.html": page})))

    def test_other_files(self):
        self.assertIn("too heavy", " ".join(self.site(**{"a.bin": "x" * 600_000})))
        self.assertIn("secret key", " ".join(self.site(**{"js/a.js": "const k = 'ghp_" + "a" * 36 + "'"})))

    def test_build(self):
        with tempfile.TemporaryDirectory() as d:
            d = pathlib.Path(d)
            (d / "game").mkdir()
            (d / "game" / "index.html").write_text(GOOD)
            (d / "game" / "notes.txt").write_text("private")
            (d / "p.json").write_text(json.dumps({"title": "A & B", "about": "x", "url": "https://example.com/", "projects": [{"folder": "game", "name": "g", "title": "<G>", "about": "y", "leave_out": ["notes.txt"]}]}))
            out = build.build(d / "p.json", d / "site")
            self.assertEqual(check.check(out), [])
            self.assertIn("&lt;G&gt;", (out / "index.html").read_text())
            self.assertFalse((out / "g" / "notes.txt").exists())


if __name__ == "__main__":
    unittest.main()
