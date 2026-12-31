# CODEX_LMS: next update plan

> **Status:** finished, except for section 8, released in v3.6.7 (PR #120) on 28 December 2026. The state of all plans is in [docs/README.md](../README.md).
> Boxes were not all ticked during the work; the release is the record.

**For:** the coding agent. **Owner:** Gotti. **Repo:** `JUPiTER-JVCK/CODEX_LMS`, checked at `main` = `1e9ed9f` (v3.5.2, 27 December 2026).

This replaces `UI-POLISH-PLAN.md`. That plan is finished and released.

## 1. The order

```
Batch A  Fixes that need no Mac ........... PR A, merge when CI is green
Batch B  Mac title bar + pinned heading ... PR B, GATE: Gotti tries the app
Batch C  Clean-up and RFC extras .......... PR C, GATE: Gotti's answers in section 7
Batch D  Full style review ................ report first, GATE: Gotti picks
```

Work alone, one batch at a time, each on its own branch from the newest `main`: `ui/fixes`, `ui/pinned-heading`, `ui/cleanup`, `ui/style`.

## 2. Rules

- Read `CLAUDE.md` first. IDs are permanent. Warning boxes are locked.
- Use the existing tokens and button styles. No new libraries.
- No edits to single chapters or single labs, except where a task names the file.
- Never delete or weaken a test to make it pass.
- If a task takes more than 20 minutes longer than it should, leave it out and say why.
- `dist/` depends on the zlib version. On a clean `main`, build first and check that `git diff --exit-code -- dist` is empty. If not, do not commit your local `dist/`.
- Merging to `main` publishes a prerelease. Merge only where this plan or Gotti says so.
- Say plainly what you did not run or could not see on a Mac.

## 3. What was found in v3.5.2

| # | Problem | Evidence | Batch |
| --- | --- | --- | --- |
| 1 | **The Paste button covers Run or Reset** in code editors | Checked 368 fields in every fourth chapter. It covers one of the two in 151. See `paste-covers-run.png`. | A |
| 2 | Paste joins lines: `pwd` + `ls -la` becomes `pwdls -la` | A normal paste gives `pwd ls -la` | A |
| 3 | Quick-jump titles are cut off with "…" | 458 titles in 160 chapters are wider than the 260 px label | A |
| 4 | The last section's line never lights up | 51 chapters, for example `hdmi`, `sql`, `react`, `docker` | A |
| 5 | In a very low window the lines slide under the top bar | `cheats` at 300 px height | A |
| 6 | Outdated text | See A6 | A |
| 7 | **Text probably runs behind the chapter name** in a normal-size Mac window | Mockup `small-window-before-after.png`. Not yet seen on a Mac. | B |
| 8 | The section heading should stay in the title bar | Asked for by Gotti, see `pinned-heading.png` | B |

## 4. Batch A: fixes that need no Mac

### A1. Paste must never cover another control

**File:** `src/ws-0-paste.js`, `position()`.

- [ ] One-line fields at least 160 px wide: no change, inside the right edge.
- [ ] `textarea`: inside the field, bottom right corner, 8 px from the right edge and clear of the resize handle. If the field is taller than the window, use its visible part.
- [ ] Smaller one-line fields: directly to the right of the field. If that covers a control or leaves the window, directly below it.
- [ ] Look for controls in the same shadow root too, for the Apex labs.

**Test:** in every fourth chapter, focus each eligible field. The button overlaps no other `button`, `a`, `select`, `input` or `label`. Run and Reset can be clicked while the editor has focus.

### A2. Paste keeps lines apart

- [ ] In one-line fields replace each run of line breaks with one space, as browsers do. Text areas keep their line breaks.

**Test:** `pwd\nls -la` in the practice terminal gives `pwd ls -la`. The same text in a code editor stays on two lines.

### A3. Quick-jump titles in full

**Files:** `src/rail.add.css`, `src/ws-0-rail.js`.

- [ ] Remove the 260 px limit. The label may be as wide as the reading column allows, wraps to a second line if needed, and never uses "…".
- [ ] Keep it inside the window at the top and bottom of the rail.

**Test:** in `scripting`, every label shows its whole title. The longest title in the book (86 characters) is not cut at 1440 px or in app mode at 950 px.

### A4. The right line lights up

- [ ] At the end of the page the last section is current.
- [ ] After a click or a jump, the target stays current until the reader scrolls.

**Test:** scroll `sql` and `react` to the end: the last line is lit. Click the second to last line in `react`: that line is lit.

### A5. Low windows

- [ ] Hide the rail when it does not fit between the top bar and the bottom of the window with 12 px to spare.

### A6. Outdated text

- [ ] `src/head.html`: "15-part" becomes "18-part".
- [ ] `CLAUDE.md` and `docs/expand/PLAN.md`: `expand/v3`, `expand/v4` and `restructure/v2` no longer exist. Say that the expansion and the first UI plan are finished, and that work now starts from `main` on a new branch.
- [ ] `data/rfcs.json`: RFC 822 points to 2822, which has been replaced itself. Point to the newest one, 5322. Check the other four `replacedBy` entries against the RFC index the same way.
- [ ] Wiki: one or two sentences each on the quick-jump lines, the Paste button and the RFC list in `Learn-to-Code-and-Interactive-Labs.md`, and on the title bar in `Apple-App-macOS-and-iOS.md`.
- [ ] Save this plan as `docs/ui/PLAN.md`.

### Finish A

- [ ] Rebuild `dist/`. Run `uipolish`, `navviz`, `reader`, `theme`, `links` and `consistency.py`. Run `links.py --outside` once if the network allows it, for the RFC links.
- [ ] Open PR A with before and after pictures of a code editor and of a long quick-jump title.
- [ ] Wait for all 16 CI jobs.

## 5. Batch B: Mac title bar and pinned heading

Mac app only. The web page, iPhone and iPad do not change. Start from `main` after PR A is merged.

### B1. Nothing runs behind the chapter name

**File:** `apple/App/ContentView.swift`, an overlay on the web view.

- [ ] Draw a strip as high as the title bar, over the full width, in the page background colour (`--bg`, light and dark), with a short fade at its lower edge.
- [ ] Show it whenever the toolbar background is hidden.

### B2. The section heading stays in the title bar

**Page side:** `src/ws-0-bar.js`, only when `window.__app` is set.

- [ ] Current section = the last `h2.s` that has scrolled up behind the title bar. None at the top of a chapter, on special pages, or before the first heading gets there.
- [ ] Send `{ type:'section', title, left }` only when a value changes. `title` is without the `#` anchor. `left` is the left edge of the text in CSS px. Send again on resize, zoom and page change.
- [ ] Do **not** make the real headings `position:sticky`. It was tested: jumping back to an earlier section then stops working.
- [ ] Do not assume that `y = 0` in the page is the top of the window, because WebKit may already inset the page. Compare `innerHeight × pageZoom` with the height of the web view.

**App side:**

- [ ] Draw the title on the strip: about 21 pt semibold, one line, cut with "…", centred on the height of the chapter title.
- [ ] Left edge = the larger of (`left × pageZoom`) and (end of the chapter title + 24 pt). Measure title and subtitle with the title bar font. Allow for Back and Forward when they show, and for the window buttons when the sidebar is hidden.
- [ ] Stop before the buttons on the right. With less than 120 pt left, hide the title and keep the strip.
- [ ] Keep it in both scroll directions. When the buttons return, the strip and the title stay, and the toolbar background stays hidden.
- [ ] No hit testing, hidden from VoiceOver. With Reduce Transparency or VoiceOver on, keep today's behaviour.
- [ ] A click in the sidebar or on the rail leaves the real heading fully visible below the strip.

**Tests in `uipolish.py`, app mode:** no section at the top. The right title after scrolling into sections 2 and 3. The earlier one after scrolling back. None on `#contents`. A new `left` after a resize. Nothing sent on the web.

> **GATE B.** Open PR B, wait for CI, send the link to the run and **stop**. Gotti downloads the Mac app and checks:
> 1. Scroll through three sections and back. Does the name change at the right moment both ways?
> 2. Make the window small. Is there any text behind the chapter name? Do the two names stay apart?
> 3. Click a section in the sidebar. Is its heading fully visible?
> 4. Hide the sidebar. Does anything overlap?
> 5. Repeat 2 in light mode, and once with the text size at 150%.

## 6. Batch C and D, after B is released

### C1. Old branches

23 are left. Nothing is deleted before Gotti answers question 1.

| Group | Count | Proposal |
| --- | --- | --- |
| Replaced work: `unit/G02 G03 G17 U02 U02b U02c U02d U03 U03b U03c`, `claude/phase4-wave1`, `codex/restructure-continuation`, `phase4-pilot`, `cursor/step3-{forensics,remal,winad}-f98c` | 16 | Delete |
| Only copy of capture scripts: `cursor/step3-captures-f98c`, `cursor/step4-captures-f98c`, `cursor/foundry-capture-fc86`, `cursor/docker-linux-check-3f50` | 4 | Tag as `archive/NAME`, then delete |
| Pictures used in pull requests: `cursor/wave2-screenshots-fc86`, `cursor/wave2-cleanup-screenshots` | 2 | Tag, check that the pictures still load, then delete |
| Old icon attempt: `claude/sharp-brahmagupta-cii00z` | 1 | Tag, then delete |

- [ ] First save every name with its commit in the report.

### C2. Leftover files from the restructure

- [ ] If Gotti agrees: remove the 10 files in `.claude/agents/` and the 199 files in `docs/restructure/audit`, `changes` and `notes`, with the `audit` command in `tools/restructure.py` that reads them. Tag the commit before as `archive/restructure-notes`.
- [ ] Keep `baseline.json`, `phase3.json`, `ledger.csv`, `later.md` and `STYLE.md`.

### C3. RFC extras

- [ ] Add core standards that a chapter does not cite, from the table below. Check each against the RFC index.
- [ ] Show the same list in the terminal reader after a chapter's terms (`apps/tui/src/blocks.ts`).

| Chapter | Add | Chapter | Add |
| --- | --- | --- | --- |
| `networks` | 8200 | `ports` | 768, 6335 |
| `addressing` | 4291, 4632 | `tcp` | 2018, 5681, 7323 |
| `net-local` | 826, 2131, 4861 | `ssh` | 4252, 4253, 4254 |
| `net-reach` | 792, 4443 | `routing` | 2328, 4271 |
| `dns` | 1034, 1035, 7858, 8484 | `ipsec` | 4301, 4303 |
| `http` | 6265, 9111 | `crypto-pki` | 5280, 6960 |
| `webproto` | 7541, 9114, 9204 | `apis` | 6749 |
| | | `sec-identity` | 4226 |

> **GATE C.** Open PR C, show the branch list and the file list, and stop.

### D. Style review of the whole book

- [ ] Pictures of all 202 chapters and the 6 special pages, light and dark, at 390, 768 and 1440 px. Flag sideways overflow, contrast below 4.5:1 and missing focus rings. Look at one chapter of each of the 18 parts by eye.
- [ ] `docs/ui/REVIEW.md`: one table with place, problem, picture and *fix now*, *ask Gotti* or *leave*.
- [ ] `docs/ui/STYLE.md`: one page with the rules the book already follows.
- [ ] `tools/ui_style.py --check` in CI, so that new code cannot add more off-style values. Starting point in v3.4.7: 101 loose colours, 28 corner sizes, 37 font sizes, 10 breakpoints.

> **GATE D.** Show `REVIEW.md` and stop. Fix only what Gotti picks.

## 7. Questions for Gotti

Batches A and B need no answers. These are for C and D.

1. **23 old branches:** follow the table in C1? *Suggested: yes.*
2. **209 leftover restructure files:** remove them, with a tag as backup? *Suggested: yes.*
3. **Core RFCs** that a chapter does not cite: add them? *Suggested: yes. 36 chapters get a list instead of 32.*
4. **Terminal reader:** add the RFC list there too? *Suggested: yes.*
5. **Full style review:** do it now, later or not at all? *Suggested: later, it is the longest part.*

## 8. For Gotti himself

- [ ] Repo description: 190 chapters becomes 202. Gear next to **About** on the repo page.
- [ ] After batch B: mark that build as the latest release. "Download the latest release" in the README still leads to v1.5.1.
- [ ] Safari and iPhone checks S1 to S9, if they are not done yet.
- [x] The text of the Hardware chapter (released in v3.9.4).
