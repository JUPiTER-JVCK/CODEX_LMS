"""hunt.py: puts the logs of Zeek into two tables, asks every question in rules/, and writes a report.

    zeek -C -r ../day.pcap LogAscii::use_json=T          (in the folder logs/)
    python3 hunt.py                                      needs duckdb
"""
import pathlib
import sys

import duckdb

HERE = pathlib.Path(__file__).resolve().parent
TABLES = """
CREATE TABLE conn AS
  SELECT ts % 86400 AS ts, "id.orig_h" AS orig, "id.resp_h" AS resp, "id.resp_p" AS port, proto, coalesce(duration, 0) AS seconds,
         coalesce(orig_bytes, 0) AS sent, coalesce(resp_bytes, 0) AS received, conn_state AS state
  FROM read_json('{logs}/conn.log', format = 'newline_delimited');
CREATE TABLE dns AS
  SELECT ts % 86400 AS ts, "id.orig_h" AS who, lower(query) AS name, regexp_extract(lower(query), '[^.]+\\.[^.]+$') AS zone,
         qtype_name AS type, rcode_name AS answer
  FROM read_json('{logs}/dns.log', format = 'newline_delimited');
"""


def load(logs=HERE / "logs"):
    db = duckdb.connect()
    db.execute(TABLES.format(logs=logs))
    return db


def read_rule(path):
    text = path.read_text()
    about = dict(line[3:].split(": ", 1) for line in text.splitlines() if line.startswith("-- "))
    return {"id": path.stem, "sql": text, **about}


def hunt(db, rules=HERE / "rules"):
    """Every rule with its findings, as a list of (rule, columns, rows)."""
    out = []
    for path in sorted(rules.glob("*.sql")):
        rule = read_rule(path)
        result = db.execute(rule["sql"])
        out.append((rule, [c[0] for c in result.description], result.fetchall()))
    return out


def report(findings):
    lines = ["# What stood out", ""]
    for rule, columns, rows in findings:
        if rows:
            lines += [f"## {rule['title']} ({rule['severity']})", "", rule["why"], "", "| " + " | ".join(columns) + " |", "|" + "---|" * len(columns)]
            lines += ["| " + " | ".join(map(str, row)) + " |" for row in rows]
            lines += ["", "**What now?** " + rule["do"], ""]
    quiet = [rule["title"] for rule, _, rows in findings if not rows]
    return "\n".join(lines + (["Checked without a finding: " + "; ".join(quiet) + "."] if quiet else []))


if __name__ == "__main__":
    text = report(hunt(load(*map(pathlib.Path, sys.argv[1:2]))))
    (HERE / "report.md").write_text(text + "\n")
    print(text)
