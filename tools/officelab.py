#!/usr/bin/env python3
"""The practice database `office` (data/sqllab/office.sql): the Zeek logs of labs/projects/siem as two small tables.

usage: python3 tools/officelab.py [--check]      then python3 tools/sqllab.py, which packs every database for the page
Times are seconds since midnight, like in hunt.py, so that the rules of the project run unchanged in DuckDB and in the page.
"""
import json, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LOGS, OUT = os.path.join(ROOT, 'labs/projects/siem/logs'), os.path.join(ROOT, 'data/sqllab/office.sql')


def rows(name):
    with open(os.path.join(LOGS, name + '.log'), encoding='utf-8') as f:
        return [json.loads(line) for line in f]


def sql(v):
    return "'" + v.replace("'", "''") + "'" if isinstance(v, str) else repr(v)


def insert(table, records):
    out = []
    for i in range(0, len(records), 400):
        out.append('INSERT INTO %s VALUES\n' % table + ',\n'.join('(' + ','.join(map(sql, r)) + ')' for r in records[i:i + 400]) + ';\n')
    return ''.join(out)


def main():
    conn = [(round(r['ts'] % 86400, 1), r['id.orig_h'], r['id.resp_h'], r['id.resp_p'], r['proto'], round(r.get('duration', 0), 2), r.get('orig_bytes', 0), r.get('resp_bytes', 0), r['conn_state']) for r in rows('conn')]
    dns = [(round(r['ts'] % 86400, 1), r['id.orig_h'], r['query'].lower(), '.'.join(r['query'].lower().split('.')[-2:]), r['qtype_name'], r.get('rcode_name', '')) for r in rows('dns')]
    text = ("-- Eight hours in a small office, seen by Zeek (labs/projects/siem). ts: seconds since midnight.\n"
            "CREATE TABLE conn (ts REAL, orig TEXT, resp TEXT, port INTEGER, proto TEXT, seconds REAL, sent INTEGER, received INTEGER, state TEXT);\n"
            "CREATE TABLE dns (ts REAL, who TEXT, name TEXT, zone TEXT, type TEXT, answer TEXT);\n" + insert('conn', conn) + insert('dns', dns))
    if '--check' in sys.argv:
        if not os.path.exists(OUT) or open(OUT, encoding='utf-8').read() != text:
            sys.exit('data/sqllab/office.sql is not up to date: run python3 tools/officelab.py')
        print('office.sql is up to date')
        return
    with open(OUT, 'w', encoding='utf-8') as f:
        f.write(text)
    print(len(conn), 'connections,', len(dns), 'questions,', len(text) // 1024, 'KB')


if __name__ == '__main__':
    main()
