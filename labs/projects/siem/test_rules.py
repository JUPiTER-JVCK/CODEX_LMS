"""python3 -m unittest: every rule must find its attacker in this day, and nobody else. Needs duckdb."""
import json
import unittest

try:
    import hunt
except ImportError:
    hunt = None


@unittest.skipIf(hunt is None, "duckdb is not installed")
class Rules(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.db = hunt.load()
        cls.found = {rule["id"]: (rule, columns, rows) for rule, columns, rows in hunt.hunt(cls.db)}
        cls.truth = json.loads((hunt.HERE / "truth.json").read_text())

    def test_every_rule_finds_its_attacker_and_nobody_else(self):
        for name, who in self.truth.items():
            _, columns, rows = self.found[name]
            self.assertEqual({row[columns.index("who")] for row in rows}, {who}, name)

    def test_every_rule_says_why_and_what_to_do(self):
        for rule, _, _ in self.found.values():
            for part in ("title", "severity", "why", "do"):
                self.assertTrue(rule.get(part), f"{rule['id']} has no {part}")

    def test_a_quiet_day(self):
        quiet = hunt.duckdb.connect()
        quiet.execute(hunt.TABLES.format(logs=hunt.HERE / "logs"))
        quiet.execute("DELETE FROM conn WHERE orig = '10.0.0.22' AND state = 'REJ' OR resp = '198.51.100.77'")
        quiet.execute("DELETE FROM dns WHERE zone = 'sync-cdn.example'")
        findings = hunt.hunt(quiet)
        self.assertEqual([rows for _, _, rows in findings], [[], [], []])
        self.assertIn("Checked without a finding", hunt.report(findings))


if __name__ == "__main__":
    unittest.main()
