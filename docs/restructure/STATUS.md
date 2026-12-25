# Where the restructure stands

25 December 2026. Update this file at every gate, and delete it at the release.

- **Done:** Phases 0, 1 and 2, the redirects (Task 3.1) and the pilot G01 (Task 3.2). Gotti approved the pilot at Gate 3 on 23 December 2026.
- **Done:** all the merges of Task 3.3, each group read a second time by another agent. Waves 1 and 2 are merged.
- **Done:** wave 3 (G07, G08, G12, G14, G15, G19, G20) and the warning boxes Gotti approved. PR 64 is merged. That ends Task 3.3.
- **Done:** the pilot of Phase 4 (Task 4.1 and Task 4.3: `files`, `code-hello`, `code-vars`). Gotti approved it at Gate 4 on 24 December 2026, with no corrections to `STYLE.md`. PR 67 is merged. CI checks for loss at phase 4 from this pilot on.
- **Done:** Task 4.4, wave 1 (U01 to U04). PR 69 is merged into `restructure/v2` at `963f544`.
- **Done:** Task 4.4, wave 2 (U05a, U05b, U06, U07, U08). Gotti merged PR 70 into `restructure/v2` at `e0e9e31` on 24 December 2026. The merge was not an answer to the wave 2 questions. Gotti answered those questions on 24 December 2026. The answers are in their own commit on the wave 3 branch.
- **Done:** Task 4.4, wave 3 (U09, U10a, U10b, U11, U12: 22 chapters). Gotti merged PR 72 into `restructure/v2` at `c0ab3a4` on 24 December 2026. `css` stays one chapter of 205 minutes. A split is proposed and was not done.
- **Done:** the three follow-ups from the wave 2 answers. Gotti merged PR 73 into `restructure/v2` at `8181d72`.
- **Done:** the clean-up before wave 4. Gotti merged PR 74 into `restructure/v2` at `ec8d8f4` on 24 December 2026.
- **Done:** Task 4.4, wave 4 (U13a, U13b, U14a, U14b, U15, U16: 25 chapters). Gotti merged PR 75 into `restructure/v2` at `e6280e1` on 25 December 2026. `node` is titled Node.js Fundamentals. `containers` says how to install Docker and builds `hello:1`. A Linux runner built `hello:1`. Mac Docker setup is still untested. `xml` stays one chapter of 190 minutes. `dom` stays one chapter, and its stated time is 205 minutes, matching the formula.
- **Done:** Task 4.4, wave 5 (U17, U18, U19, U20: 37 chapters). Gotti merged PR 76 into `restructure/v2` at `a943c12` on 25 December 2026. Gotti decided that `sec-privacy` keeps the title Private Messages and Hidden Paths. Welcome says about 255 hours of reading and practice, and another 70 for the projects.
- **Done:** Task 4.4, waves 6 and 7 (U21 to U26). Gotti merged that pull request into `restructure/v2`.
- **Done:** Phase 5. Gotti merged pull request 80 into `restructure/v2` at `20d561f` on 25 December 2026.
- **Done:** Phase 6. Gotti merged pull request 81 into `restructure/v2` at `3e0533a` on 25 December 2026.
- **Now:** before Gate 5, a draft pull request into `restructure/v2` applies Gotti's answers on E415, E185 and E295. Stop at Gate 5. Do not merge into `main`. Task 6.3 waits for that merge.
- **Next:** Gate 5. Gotti approves the merge into `main`. That merge publishes the wiki and a prerelease.

## Wave 2 answers, 24 December 2026

Gotti answered the open Phase 4 wave 2 questions on 24 December 2026. These changes are in their own commit on the wave 3 branch.

- Locked box `93881d6dde7b` in `py-files`: "as shown in the cards below" is now "as shown in the command reference".
- E038: the exercise title is "One Python file, three ways". The id and the task stay.
- E101: the 8 ms DNS step is the case where the resolver already has the answer; a miss at the resolver takes longer. 8, 30 and 20 stay.
- E105: browsers may use the macOS proxy settings; curl takes its proxy from its own options, config file or environment variables. E130 is fixed in the follow-ups below.
- E113: closed. The old `-r` claim appears nowhere in the live book. Apple's manual: `-r` uses the RIPE database, and `-Q` does not follow referrals.
- E127: the curl card has a small table of exit statuses 0, 6, 7, 22, 28, 35 and 60. The curl card still names exit status 28.
- E412 and the site-check sample: re-recorded on 24 December 2026. Certificate dates will differ.
- Choice: `422 Unprocessable Content` is in the 4xx row of the `http` status-code table.
- Choice: rule 8 exception. Single read-only lookups to `example.com`, `api.github.com`, `cloudflare.com` and `github.com` are allowed as examples. No scanning or load testing of them. Practice exercises stay on `badssl.com` and `toscrape.com`. Chapters were not rewritten to add new lookups. `CLAUDE.md` and `PLAN.md` were not changed.
- Choice: British spelling applies to card warnings too. No card warning needed a change.
- algorithms: the merge-sort picture did not match the chapter. Gotti later said to replace it. See the follow-ups below.
- pr-search: the box already says the page needs The DOM. `data/placements.json` was not edited.
- os-internals: the project still needs Linux. Before the project, the chapter says how to get a Linux machine, using only methods the book already names.
- Study times, formula rounded to the nearest five: py-files 145, py-errors 175, py-modules 140, py-oop 170.

## Wave 2 follow-ups, 24 December 2026

Gotti answered the three open items on 24 December 2026. These changes are in their own commit.

- TLS transcript: recorded again on a direct connection, with `https_proxy`, `HTTPS_PROXY`, `ALL_PROXY` and `no_proxy` unset. The machine connected without the proxy. The sentence about the environment proxy is gone. The output was not edited by hand.
- algorithms opener: the chapter teaches breadth-first search. The picture and its caption now show a breadth-first search spreading across a small graph.
- E130: curl takes its proxy from its own options, config file or environment variables, not from System Settings. Safari uses System Settings. A system proxy or PAC file can break Safari while curl still works. A split-DNS entry is not the cause, because curl uses the same macOS resolver as Safari. dig asks a nameserver itself. The checkpoint explanation says that. The right option no longer names per-domain resolvers.

## Clean-up before wave 4, 24 December 2026

- PR 72 projects: the last attempt of the projects job passed, from 21:08 to 21:10 ET. The first attempt hung in `sudo apt-get update` and was cancelled. classic-site and projects now stop that update after 180 seconds and try it once more.
- Every blank or open row in `errata.md` has an answer. On 24 December 2026 Gotti answered the rows that were waiting. Those answers are applied in the clean-up pull request.
- Mac checks on macOS 26.6.2 (25G83). E048: `/usr/bin/zcat log.gz` looked for `log.gz.Z` and failed; `gzcat log.gz` printed the file. The gzip card now says `gzcat`. E002: INT printed `backup: interrupted`, status 130; TERM printed `backup: terminated`, status 143. E003: INT and TERM both printed `removed`, status 130. E408: `pgrep -x Finder` printed a PID; `pgrep -x sshd` printed nothing. E409: `pgrep -lf` printed `none`; `pgrep -a -lf` printed the script.
- The practice terminal applies redirections left to right. `node test/sim_redir.js` checks that. The `pipes` paragraph says so, and says the terminal does not know MULTIOS.
- K7 is closed. Gotti said to keep the sqlite3 card in cookies/forensics. The stretch goal still opens the Firefox store with sqlite3 and points at the forensics section.
- Answers applied on 24 December 2026: E007 issues a new root after a stolen daily key, and every service needs the new root. E014 keeps the locked words, splits the practice-site table, and moves the box above the sites whose rules allow attacks. E016 puts the full log in the starter. E022 checks `evidence/SHA256SUMS` from the parent folder. E025 keeps DHCP at 10.0.0.10 and has that server hand out DNS. E126 drops both exact rates. E143 uses one meaning of TTFB, from the start of the request to the first byte. E155 leaves the locked box, says a default Chrome HAR leaves out Cookie, Set-Cookie and Authorization, and tells the stretch goal how to export a HAR with sensitive data and to delete it afterwards. E177 says 1958 and gives no hardware date. E187 keeps -32601 for an unknown method and uses -32602 for a missing tool. E217 adds table rows for amplification and hash length extension. E237 says a USB device can present as a keyboard. E242 and E303 change the locked boxes with Gotti's yes. E255 says a DNS query goes to a resolver, so it is not purely passive. E258 says fetching robots.txt and curl -I are requests to the target. E265 makes the exercise agree that push does not fully resist real-time phishing. E282 says likelihood here means how hard the tunnel is to exploit. E351 uses toscrape.com and a local fallback. `http://badssl.com/` redirects to HTTPS, so it cannot show the plain-HTTP capture.
- Phase 6, 25 December 2026: E129, E185 and E295 were not reproduced, and the sentences were not changed. The Safari check of the cookie presets was not run. E415 still waits for Gotti. The wireless chapters now note the tshark version. The printed transcripts stay.
- Before Gate 5, 25 December 2026: Gotti answered E415, E185 and E295. The BadUSB glossary uses his sentence. `search.py` counts ranks from 1, and the printed scores follow from the ranks the old scores determine. The loopback sentences say that `127.0.0.1` does not guarantee containers cannot reach the service. E129, the Safari cookie check and the Stanford link stay open. The repository description is unchanged. Gotti approved changing only its counts to 18 parts and 190 chapters, in Task 6.3.

## Open

On 24 December 2026 Gotti asked for the best option for quality on every open decision. What was decided, and done on the wave 3 branch:

- `github` now says how a project gets onto GitHub (`github/own-repository`).
- `welcome` keeps the 75 minutes of the formula. Ten would not be true: it has six exercises and a checkpoint.
- The lab `aigguf` is back in `ai-inference`, beside `llmfit`, so that nothing of it is lost. It has a 4-billion setting now (E362).
- E094, E333 and E334 are fixed.
- The new errata of wave 2 are numbered E349 to E355, because PR 55 uses E340 to E348. New errors of wave 3 start at E360.
- `pr-ca` links to the authorisation half of the old identity chapter, and `crypto-pki` links back to the short version in `networks/web`.
- Kept as they are: the titles of `sec-identity`, `sec-access` and `ai-systems`; "medium" in `wltest`; `wltest` as a chapter of its own; `word-weighting` as a subsection; the sentences E238, E240 and E241 left out.

For Phase 4: rename `node` to "Node.js Fundamentals". Say how to install Docker before `containers` first needs it, and add a step there that builds the image `hello:1` (both were so in the old book).

Questions of Phase 4, wave 1 (details in `errata.md` and `locked-changes.md`):

- Both locked boxes are answered and changed: "Comments and pasted text" in `welcome` (E034) and a link title in `setup`.
- `files`: Gotti let E370, E403, E410 and E411 be corrected after Gate 4. Nothing else in the chapter changed.
- `github-project` has a zsh test and a workflow of its own now (E400).
- ⌘D (E369) and the two points on the `pgrep` card (E408, E409) are fixed after Apple's documentation; Gotti left the choice to Claude. Tried on macOS 26.6.2: see the clean-up below.
- Gotti approved the wording of the checkpoint option in `code-funcs` (E348).
- `text` stays one chapter of 130 minutes, as Gotti decided on 24 December 2026.
- The practice terminal (`src/sim.js`) now applies redirections left to right. The text of `pipes` says so. Other gaps of the simulator stay in `later.md`.

For the next waves:

- The old branch `claude/phase4-wave1` is ported as far as it still applied. Nothing more is to be taken from it.
- New errata start at E414. E413 is the `db-tx` glossary entry for a database snapshot, left open in wave 3. E412 was answered on 24 December 2026.
- Carried items of wave 4 are merged: `node` is titled Node.js Fundamentals, and `containers` says how to install Docker and builds `hello:1`. A Linux runner built `hello:1`. Mac Docker setup is still untested.
- Gotti decided on 25 December 2026 that `sec-privacy` keeps the title Private Messages and Hidden Paths. The audit had recommended Encrypted Messengers and Tor: Private Messages and Hidden Paths.
- Wave 2 questions were answered by Gotti on 24 December 2026. The merge of PR 70 did not answer them. The three follow-ups are recorded above. PR 72, PR 73 and PR 74 are merged.
- A Bit chapter ends with "Where this goes next", an older chapter with "Key terms and what comes next". Cards that left the text stand in a section with the ID `reference`, in groups `ref-SECTION`.
- After the merge of the units the lead runs `tools/add_v3_updates.py` before the build: it writes the hours in `welcome`, and they need a ledger row.

Still open:

- `tools/restructure.py check` does not notice a checkpoint question lost from a chapter that is split, so compare the questions by their text.
- `docs/restructure/websites-before.txt` is written from a separate worktree of `backup/pre-restructure` at `2cefb87`. Nothing was committed to that branch. Stanford and picoctf did not open on this machine and are not recorded as dead.
- `check --terms` sees only entries with the very same name. The second reader of Task 3.5 found the same thing under two spellings; those have one entry now, with the other spelling in its name. More may turn up in the edit of Phase 4.
- K7 is closed. The `sqlite3` card stays in `cookies/forensics`.
- Phase 6 left E129 unreproduced. The Safari cookie check was not run. The Stanford link did not open on this Mac and is not recorded as dead. Gotti said those three can wait. E185, E295 and E415 are answered. The printed tshark transcripts stay on the 4.2 output. The wireless chapters say what tshark 5.0 prints differently.

## Where Phase 2 differs from the text of the plan

- The order is the table in section 2 of the blueprint: `datascience` stays before `stats`. The chapters marked § do not exist before Phase 3.
- Task 2.4: the box for B01 stands in `system`, the one for P11 in `defend`. B05 stays in `stats`. P07 has to name Docker. (Section 4 of the blueprint.)
- The groups of Task 3.3 have to be sorted again before Phase 3.
- Phase 2 came in one pull request, not two.
