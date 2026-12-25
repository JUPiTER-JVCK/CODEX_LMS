# Projects

The part Build Projects and Capstones begins with Projects: Find Yours (`#pr-map`). Its finder filters by part, level, time and words in the title or the skills. Two kinds of project follow it. The Field Projects are the part before this one: they start with a question and end in a one-page report. See [Field Projects and iTERMiNAL](Field-Projects-and-iTERMiNAL.md).

- **Build projects** end in a program you keep: a backup, a game, a DNS server, a search engine, a database, an assistant. Every one has working code, tests and a kit you can download from its page.
- **Capstones** (`#capstone`, `#web-capstone`) pull the Python and the web half of the book together. Where to Go From Here (`#next`) follows them.

| Project | Route | Code and tests |
| --- | --- | --- |
| B01: A Backup You Have Tested | `#pr-backup` | [labs/projects/backup](../../labs/projects/backup) |
| B02: A Game in the Browser | `#pr-game` | [labs/projects/game](../../labs/projects/game) |
| B03: A DNS Server That Says No | `#pr-dns` | [labs/projects/dns](../../labs/projects/dns) |
| B04: A Search Engine for Your Notes | `#pr-search` | [labs/projects/search](../../labs/projects/search) |
| B05: One Question, Real Data | `#pr-climate` | [labs/projects/climate](../../labs/projects/climate) |
| B06: A Database That Survives the Plug | `#pr-kv` | [labs/projects/kv](../../labs/projects/kv) |
| B07: Teach a Page to Read Digits | `#pr-digits` | [labs/projects/digits](../../labs/projects/digits) |
| B08: An Assistant on a Leash | `#pr-agent` | [labs/projects/agent](../../labs/projects/agent) |
| B09: Watch Your Own Systems | `#pr-watch` | [labs/projects/watch](../../labs/projects/watch) |
| B10: Two Services That Trust Nobody | `#pr-ca` | [labs/projects/ca](../../labs/projects/ca) |
| B11: A Detective’s Desk | `#pr-siem` | [labs/projects/siem](../../labs/projects/siem) |
| B12: Draw a File | `#pr-poster` | [labs/projects/poster](../../labs/projects/poster) |
| B13: Chat from Scratch | `#pr-chat` | [labs/projects/chat](../../labs/projects/chat) |
| B14: Ship It | `#pr-ship` | [labs/projects/ship](../../labs/projects/ship) |

## Run the tests

```sh
python3 test/projects.py            # all projects, several at a time
python3 test/projects.py kv chat    # only these
```

The tests need nothing but Python 3 and Node, with four exceptions: `backup` needs `restic`, `zsh` and `jq`, `climate` needs `duckdb`, `ca` needs `cryptography`, and the browser checks need Playwright. A test says so and is skipped if a tool is missing.
