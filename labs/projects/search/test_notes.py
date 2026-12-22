"""python3 -m unittest"""
import pathlib
import tempfile
import unittest

import notes


def index(**docs):
    i = notes.Index()
    for name, text in docs.items():
        i.add(name, text)
    return i


class Words(unittest.TestCase):
    def test_stems(self):
        for group in (["bake", "baking", "baked", "bakes"], ["run", "running", "runs"], ["berry", "berries"], ["plant", "plants", "planted"]):
            self.assertEqual(len({notes.stem(w) for w in group}), 1, [notes.stem(w) for w in group])
        self.assertNotEqual(notes.stem("sing"), notes.stem("s"))

    def test_accents_keep_their_place(self):
        text = "Le Café de l'Été"
        self.assertEqual(notes.plain(text), "le cafe de l'ete")
        self.assertEqual([text[s:e] for _, s, e in notes.words(text)], ["Le", "Café", "de", "l'Été"])


class Search(unittest.TestCase):
    def test_rare_words_count_more(self):
        i = index(a="water water water water", b="water and granite", c="water", d="water")
        self.assertEqual(i.search("water granite")[0][1], "b")

    def test_long_texts_have_no_advantage(self):
        i = index(short="granite wall", long="granite " + "something else entirely " * 50)
        self.assertEqual(i.search("granite")[0][1], "short")

    def test_title(self):
        i = index(a="# Granite\nA stone.", b="# Stones\nGranite is one.")
        self.assertEqual(i.search("granite")[0][1], "a")

    def test_replace_and_remove(self):
        i = index(a="granite", b="slate")
        i.add("a", "marble")
        self.assertEqual((i.search("granite"), [n for _, n in i.search("marble")]), ([], ["a"]))
        i.remove("a")
        self.assertEqual((i.search("marble"), i.suggest("marbel")), ([], None))
        self.assertNotIn("marbl", i.found)

    def test_empty(self):
        self.assertEqual(notes.Index().search("anything"), [])
        self.assertEqual(index(a="x").search("the and"), [])

    def test_snippet(self):
        i = index(a="# Title\n" + "filler " * 40 + "red granite and grey slate " + "filler " * 40)
        parts = i.snippet("a", "slate granite")
        self.assertEqual([t for t, hit in parts if hit], ["granite", "slate"])
        self.assertLess(len("".join(t for t, _ in parts)), 200)

    def test_suggestion(self):
        self.assertEqual(index(a="sourdough bread").suggest("sourdugh bred"), "sourdough bread")
        self.assertIsNone(index(a="sourdough").suggest("sourdough"))


class Folder(unittest.TestCase):
    def test_changes_are_noticed(self):
        with tempfile.TemporaryDirectory() as d:
            folder, i = pathlib.Path(d), notes.Index()
            (folder / "a.md").write_text("granite")
            (folder / ".hidden").mkdir()
            (folder / ".hidden" / "b.md").write_text("granite")
            self.assertEqual((i.refresh(folder), i.refresh(folder), len(i.docs)), (1, 0, 1))
            (folder / "a.md").unlink()
            (folder / "c.txt").write_text("slate")
            self.assertEqual((i.refresh(folder), [n for _, n in i.search("slate")]), (2, ["c.txt"]))

    def test_the_twenty_questions(self):
        i = notes.Index()
        i.refresh(pathlib.Path(__file__).parent / "notes")
        lines = [q.split("\t") for q in (pathlib.Path(__file__).parent / "questions.tsv").read_text().splitlines()]
        self.assertGreaterEqual(sum(i.search(q)[0][1] == right for q, right in lines), 19)


if __name__ == "__main__":
    unittest.main()
