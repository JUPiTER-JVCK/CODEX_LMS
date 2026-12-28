// Terminal-specific behaviour: small windows, dialogs and the contents drawer sitting on top of the page,
// keys that belong to a text field, and what the footer keeps when it runs out of room.

import test from "node:test";
import assert from "node:assert/strict";
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { itemIds, parseBook, type Chapter } from "../src/book.ts";
import { App, MIN_COLS, MIN_ROWS } from "../src/app.ts";
import { dumpChapter } from "../src/cli.ts";
import { flowLabels, layoutChapter, newUi, PROSE_W } from "../src/blocks.ts";
import { aidsOf } from "../src/book.ts";
import { InputParser, type InputEvent } from "../src/input.ts";
import { A_DIM, A_INV } from "../src/screen.ts";
import { Store } from "../src/state.ts";
import { editFieldEx, field } from "../src/textedit.ts";
import { ellipsize, spansWidth, strWidth } from "../src/text.ts";

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "../../..");
const book = parseBook(fs.readFileSync(path.join(root, "dist/index.html"), "utf8"));

function mk(o: { cols?: number; rows?: number } = {}) {
  const host = { quit: false };
  const app = new App(book, new Store(null), { copy() {}, quit: () => { host.quit = true; } }, { cols: o.cols ?? 130, rows: o.rows ?? 40, splash: false, theme: "dark" });
  const p = new InputParser();
  const send = (raw: string) => { for (const e of [...p.feed(raw), ...p.flushPending()] as InputEvent[]) app.handle(e); }; // flushPending: a lone ESC is the Escape key once the 25 ms pause has passed
  const screen = () => app.render().toText();
  const find = (s: string) => { const rows = screen().split("\n"); for (let y = 0; y < rows.length; y++) { const x = rows[y].indexOf(s); if (x >= 0) return { x, y }; } return null; };
  const click = (x: number, y: number) => { app.render(); send(`\x1b[<0;${x + 1};${y + 1}M`); send(`\x1b[<0;${x + 1};${y + 1}m`); };
  const ids = () => { app.render(); return app.hits.regions.map((r) => r.id); };
  const priv = app as any;
  return { app, host, send, screen, find, click, ids, priv };
}

const lastRow = (s: string) => s.split("\n").at(-1)!;

// ---------- small windows ----------

test("below the minimum size the app says so instead of drawing a broken page", () => {
  const { app } = mk({ cols: MIN_COLS - 1, rows: 24 });
  assert.match(app.render().toText(), /Window too small/);
  const short = mk({ cols: 100, rows: MIN_ROWS - 1 });
  assert.match(short.screen(), /Window too small/);
  assert.doesNotMatch(mk({ cols: MIN_COLS, rows: MIN_ROWS }).screen(), /Window too small/);
});

test("no line of any chapter, header included, is wider than the page, down to the smallest supported window", () => {
  for (const width of [24, 30, 45]) {
    for (const c of book.chapters) {
      const doc = layoutChapter(c, { width, vars: (k) => k, ui: newUi(), isDone: () => false, labRows: () => undefined, partTitle: book.parts.find((p) => p.id === c.part)?.title, alsoTitle: book.parts.find((p) => p.id === c.also?.part)?.title });
      doc.lines.forEach((l, i) => { if (!l.pre) assert.ok(spansWidth(l.spans) <= Math.max(24, width), `${c.id}@${width} line ${i} is ${spansWidth(l.spans)} wide`); });
    }
  }
});

test("the chapter meta line breaks between labels, never inside one", () => {
  const labels = ["CHAPTER 04", "ADDRESSING AND SUBNETTING", "25 MIN", "INTERMEDIATE"];
  const lines = flowLabels(labels, 30, " · ");
  assert.ok(lines.length > 1);
  for (const l of lines) assert.ok(strWidth(l) <= 30, l);
  assert.equal(lines.join(" ").replace(/ · /g, " ").replace(/\s+/g, " "), labels.join(" "));
  assert.deepEqual(flowLabels(labels, 200, " · "), [labels.join(" · ")]);
  assert.equal(flowLabels(["x".repeat(50)], 20, " · ")[0].length, 20, "a label longer than the line is cut with an ellipsis");
});

test("prose stays at a readable line length in a wide window, while code and tables keep the full width", () => {
  const c: Chapter = {
    id: "t", title: "T", sub: "", part: "x", num: 1, time: 1, level: "", goals: [], terms: [], file: "",
    blocks: [{ t: "p", text: "word ".repeat(80) } as any, { t: "ul", items: ["item ".repeat(60)] } as any, { t: "code", lang: "sh", attrs: {}, code: "x".repeat(100) } as any],
  };
  const doc = layoutChapter(c, { width: 110, vars: (k) => k, ui: newUi(), isDone: () => false, labRows: () => undefined });
  const widths = doc.lines.map((l) => spansWidth(l.spans));
  const prose = doc.lines.filter((l) => /^(word |•|\s+item|item )/.test(l.spans.map((s) => s.t).join("")));
  assert.ok(prose.length > 6);
  for (const l of prose) assert.ok(spansWidth(l.spans) <= PROSE_W, `prose line is ${spansWidth(l.spans)} wide`);
  assert.ok(Math.max(...widths) > PROSE_W, "the code block still uses the width");
});

test("an ellipsis never follows a space", () => {
  assert.equal(ellipsize("Welcome: How This Book Works", 24), "Welcome: How This Book…");
  assert.equal(ellipsize("short", 24), "short");
});

// ---------- footer ----------

test("the footer gives up the least important hints first, and keeps help and quit", () => {
  for (const cols of [30, 36, 48, 64, 80, 110]) {
    const row = lastRow(mk({ cols, rows: 24 }).screen());
    assert.match(row, /\? help/, `${cols} cols: ${row}`);
    assert.match(row, /q quit/, `${cols} cols: ${row}`);
  }
  assert.match(lastRow(mk({ cols: 130, rows: 24 }).screen()), /t theme.*b sidebar/, "everything shows when there is room");
});

test("a long message in the footer is cut to fit and never covers the scroll position", () => {
  const { app, screen } = mk({ cols: 50, rows: 24 });
  app.toast("x".repeat(200));
  const row = lastRow(screen());
  assert.match(row, /…/);
  assert.match(row, /\d+%\s*$/);
});

// ---------- dialogs and the contents drawer sit on a scrim ----------

test("while a dialog is open nothing behind it can be pressed, and a click outside closes it", () => {
  const { app, send, find, click, ids } = mk();
  const row = find("How Computers Work")!;
  send("?");
  const open = ids();
  assert.ok(open.every((id) => id === "scrim" || id === "ov"), `only the scrim and the dialog are live, got ${open.filter((i) => i !== "scrim" && i !== "ov").join(",")}`);
  click(row.x + 2, row.y); // where the sidebar entry is, outside the dialog
  assert.equal(app.overlay, null, "the click closed the dialog");
  assert.equal(app.chapterId, "welcome", "and did not also open the chapter hiding behind it");
  send("/");
  assert.ok(ids().every((id) => id === "scrim" || id === "ov" || id.startsWith("pal:")));
});

test("the wheel does not scroll the page behind a dialog", () => {
  const { app, send } = mk();
  send("?");
  send("\x1b[<65;60;20M");
  assert.equal(app.scroll, 0);
});

test("a prompt is not dismissed by a stray click (the text typed so far is kept)", () => {
  const { app, send, click } = mk();
  send("/"); (app as any).overlay = { kind: "prompt", f: field("abc"), label: "L", desc: "", hint: "", submit() {} };
  click(2, 20);
  assert.equal(app.overlay?.kind, "prompt");
});

test("narrow window: the contents list is a drawer that owns the keyboard, closes with esc, a click outside, or a choice", () => {
  const { app, send, click, ids, priv } = mk({ cols: 80, rows: 24 });
  assert.equal(priv.sbOpen, false, "closed to begin with when it cannot dock");
  send("b");
  assert.equal(priv.sbOpen, true);
  assert.equal(priv.sbFocus, true, "opening it hands it the keyboard");
  const open = ids();
  assert.ok(!open.some((id) => id.startsWith("a:")), "no link or button of the page behind it is live");
  assert.ok(open.includes("scrim"));
  send("j"); send("j");
  assert.equal(app.scroll, 0, "arrow keys move in the list, not in the page behind it");
  send("\x1b");
  assert.equal(priv.sbOpen, false, "esc closes it");
  send("b"); click(70, 12);
  assert.equal(priv.sbOpen, false, "a click on the dimmed page closes it");
  send("b");
  while (priv.sbRows()[priv.sbCur].id === "welcome") send("j"); // down to another chapter
  send("\r");
  assert.equal(priv.sbOpen, false, "choosing something closes it");
  assert.notEqual(app.chapterId, "welcome", "and it went there");
  send("b"); click(priv.sbW - 5, 1); // the ✕ in the drawer's header
  assert.equal(priv.sbOpen, false, "the ✕ closes it for mouse users");
});

test("the contents list that was docked closes when the window narrows and comes back when it widens", () => {
  const { app, priv } = mk({ cols: 130, rows: 30 });
  assert.equal(priv.sbOpen, true);
  app.resize(90, 30);
  assert.equal(priv.sbOpen, false, "it does not turn into a drawer covering the page");
  app.resize(130, 30);
  assert.equal(priv.sbOpen, true, "and returns");
  priv.toggleSidebar(); // the reader hides it on purpose
  app.resize(90, 30); app.resize(130, 30);
  assert.equal(priv.sbOpen, false, "a list closed on purpose stays closed");
});

test("the sidebar widens with the window so titles are not cut, and a drawer never takes the whole window", () => {
  const w = (cols: number) => (mk({ cols, rows: 30 }).priv.sbW as number);
  assert.ok(w(100) >= 30 && w(200) <= 40 && w(200) > w(100));
  const d = mk({ cols: 40, rows: 30 });
  d.send("b");
  assert.ok(d.priv.sbW <= 40 - 10);
});

test("keyboard cursor and current page look different in the contents list", () => {
  const { app, send, screen } = mk({ cols: 130, rows: 30 });
  send("s"); send("j"); send("j"); send("j");
  const rows = screen().split("\n");
  assert.ok(rows.some((r) => r.startsWith("›")), "the keyboard cursor has its own mark");
  assert.ok(rows.some((r) => r.startsWith("▌")), "the current chapter keeps its bar");
  assert.equal(app.chapterId, "welcome");
});

// ---------- keys that belong to a text field ----------

test("a text field owns its editing keys even when they change nothing", () => {
  const f = field("ab");
  assert.deepEqual(editFieldEx(f, { type: "key", key: "end", ctrl: false, alt: false, shift: false }), { handled: true, changed: false });
  assert.deepEqual(editFieldEx(f, { type: "key", key: "right", ctrl: false, alt: false, shift: false }), { handled: true, changed: false });
  f.cur = 0;
  assert.deepEqual(editFieldEx(f, { type: "key", key: "backspace", ctrl: false, alt: false, shift: false }), { handled: true, changed: false });
  assert.equal(editFieldEx(f, { type: "key", key: "up", ctrl: false, alt: false, shift: false }).handled, false, "arrows up and down are the page's");
  assert.equal(editFieldEx(f, { type: "key", key: "x", ctrl: false, alt: false, shift: false, text: "x" }).changed, true);
});

test("backspace, arrows and delete step over a whole emoji, not half of it", () => {
  const key = (k: string) => ({ type: "key", key: k, ctrl: false, alt: false, shift: false }) as InputEvent;
  const f = field("a😀b");
  f.cur = 3; // after the emoji
  editFieldEx(f, key("backspace"));
  assert.equal(f.text, "ab");
  const g = field("😀");
  editFieldEx(g, key("left")); assert.equal(g.cur, 0);
  editFieldEx(g, key("right")); assert.equal(g.cur, 2);
  g.cur = 0; editFieldEx(g, key("delete")); assert.equal(g.text, "");
});

test("End and Home inside a focused text lab stay in the field instead of jumping the page", () => {
  const { app, send, priv } = mk({ cols: 140, rows: 50 });
  const c = book.chapters.find((c) => c.blocks.some((b) => b.t === "widget" && b.name === "utf8"))!;
  app.go(c.id);
  const line = app.doc.lines.findIndex((l) => l.widget?.name === "utf8");
  app.scroll = Math.max(0, line - 2);
  app.render();
  send("\r");
  assert.ok(priv.labFocus, "the lab has the keyboard");
  const at = app.scroll;
  send("\x1b[F"); send("\x1b[F"); send("\x1b[H"); send("\x1b[H");
  assert.equal(app.scroll, at, "End/Home did not scroll the page");
});

test("Enter only grabs a lab that is on screen, and a lab scrolled out of sight lets go of the keys", () => {
  const { app, send, priv } = mk({ cols: 140, rows: 50 });
  app.go("computers");
  const line = app.doc.lines.findIndex((l) => l.widget?.name === "bitswitches");
  assert.ok(line > app.rows, "the lab starts below the first screen");
  app.scroll = 0; app.render();
  send("\r");
  assert.equal(priv.labFocus, null, "nothing on screen to enter");
  app.scroll = Math.max(0, line - 2); app.render();
  send("\r");
  assert.ok(priv.labFocus);
  app.scroll = 0; app.render();
  send("x");
  assert.equal(priv.labFocus, null, "it let go once it was out of sight");
});

// ---------- help, palette, prompt ----------

test("the help dialog fits any window: it keeps both bars visible and scrolls when it is too tall", () => {
  const { app, send, screen } = mk({ cols: 100, rows: 14 });
  send("?");
  const s = screen().split("\n");
  assert.match(s[0], /CODEX_LMS/, "the top bar is not covered");
  assert.match(s[13], /\? help/, "the footer is not covered");
  const first = s.find((r) => /scroll\b/.test(r) && /│/.test(r));
  assert.ok(first, "starts at the top of the list");
  send("j"); send("j"); send("j");
  assert.equal(app.overlay?.kind, "help", "j scrolls instead of closing");
  assert.notEqual(screen(), s.join("\n"));
  send("\x1b");
  assert.equal(app.overlay, null);
  const tall = mk({ cols: 100, rows: 40 });
  tall.send("?"); tall.send("j");
  assert.equal(tall.app.overlay, null, "when everything fits, any key closes it as before");
});

test("search results line up: titles share a column and descriptions start together", () => {
  const { send, screen } = mk({ cols: 110, rows: 30 });
  send("/"); for (const ch of "dns") send(ch);
  const rows = screen().split("\n").filter((r) => /│\s*[▌ ]\s*(CH|\$|Aa| §)/.test(r));
  assert.ok(rows.length >= 4);
  const starts = rows.map((r) => { const m = /(CH|\$|Aa| §)\s{1,2}(.*?)\s{2,}(\S)/.exec(r); return m ? r.indexOf(m[3], r.indexOf(m[2]) + m[2].length) : -1; });
  assert.ok(starts.every((x) => x > 0), rows.join("\n"));
  assert.equal(new Set(starts).size, 1, "one description column: " + starts.join(","));
  assert.match(screen(), /1 of \d+ results/);
});

test("a long answer in a prompt scrolls inside its box with the cursor kept in view", () => {
  const { app, send, screen } = mk({ cols: 60, rows: 24 });
  (app as any).overlay = { kind: "prompt", f: field("x".repeat(200)), label: "L", desc: "d", hint: "h", submit() {} };
  const s = screen().split("\n");
  const row = s.find((r) => /│\s+x{10}/.test(r))!;
  assert.ok(row, "the field is drawn");
  assert.ok(strWidth(row) <= 60);
  void send;
});

// ---------- cheap frames ----------

test("handle() says whether a frame is needed: a pointer drifting over empty space needs none", () => {
  const { app, find } = mk();
  const move = (x: number, y: number): InputEvent => ({ type: "mouse", action: "move", button: -1, x, y, ctrl: false, alt: false, shift: false });
  app.render();
  assert.equal(app.handle(move(60, 1)), false, "empty reader margin: nothing changes");
  assert.equal(app.handle(move(61, 1)), false);
  const link = find("Search")!;
  assert.equal(app.handle(move(link.x + 2, link.y)), true, "the search button lights up");
  assert.equal(app.handle(move(link.x + 3, link.y)), false, "still the same button");
  assert.equal(app.handle({ type: "focus", focused: true }), false);
});

test("a key press clears a stale hover highlight", () => {
  const { app, find, send, priv } = mk();
  const b = find("Search")!;
  app.handle({ type: "mouse", action: "move", button: -1, x: b.x + 2, y: b.y, ctrl: false, alt: false, shift: false });
  assert.ok(priv.hoverId);
  send("j");
  assert.equal(priv.hoverId, null);
});

test("shift-space and ctrl-b page back, ctrl-f pages forward", () => {
  const { app, send } = mk();
  send("\x06"); const down = app.scroll;
  assert.ok(down > 10);
  send("\x06");
  send("\x1b[32;2u"); // shift+space (kitty protocol)
  assert.ok(app.scroll < down * 2 && app.scroll >= down);
  send("\x02");
  assert.ok(app.scroll < down * 2);
});

// ---------- terminals without colour ----------

test("with no colour, the page behind a dialog is dimmed by attribute and a text cursor is inverse video", () => {
  const draw = (mode: "none" | "truecolor", dialog: boolean) => {
    const app = new App(book, new Store(null), { copy() {}, quit() {} }, { cols: 100, rows: 30, splash: false, theme: "dark", colorMode: mode });
    const p = new InputParser();
    if (dialog) for (const ch of "/dns") for (const e of p.feed(ch)) app.handle(e);
    return app.render();
  };
  const none = draw("none", true);
  const behind = 28 * none.w + 60; // reader area, far from the dialog
  assert.ok(none.at[behind] & A_DIM, "dim attribute where colours cannot be dimmed");
  const cur = Array.from(none.at).findIndex((a) => a & A_INV);
  assert.ok(cur >= 0, "the cursor is an inverse cell, so it shows without colour");
  assert.equal(none.ch[cur - 1], "s", "right after what was typed");
  assert.equal(Array.from(none.at).filter((a) => a & A_INV).length, 1, "and nothing else is inverse");
  const withDialog = draw("truecolor", true), without = draw("truecolor", false);
  assert.equal(withDialog.at[behind] & A_DIM, 0, "with colour the dimming is done with colour, not an attribute");
  assert.equal(withDialog.ch[behind], without.ch[behind], "the same text is there");
  assert.notEqual(withDialog.fg[behind], without.fg[behind], "but its colour has moved toward the background");
});

test("a lab the terminal cannot run still shows what it holds: the query and its result, the messages, the title and the text", () => {
  const text = (id: string) => layoutChapter(book.chapters.find((c) => c.id === id)!, { width: 100, vars: (k) => k, ui: newUi(), isDone: () => false, labRows: () => undefined, partTitle: "" })
    .lines.map((l) => l.spans.map((s) => s.t).join("")).join("\n");
  const sql = text("sql");
  assert.match(sql, /Six questions about the campus/);
  assert.match(sql, /SELECT \* FROM inspections;/);
  assert.match(sql, /Your turn/);
  assert.match(text("sec-access"), /Logging in with another service/);
  assert.match(text("tcp"), /⚙ Lab {2}[A-Z]/);
});

test("the reading aids: what comes before, the chapter in short before the practice, the opening of its part", () => {
  const c = book.chapters.find((x) => x.id === "files")!;
  const lines = layoutChapter({ ...c, summary: ["First point of the summary.", "Second point of the summary."] }, {
    width: 100, vars: (k) => k, ui: newUi(), isDone: () => false, labRows: () => undefined, partTitle: "",
    needs: [{ id: "zsh-basics", title: "zsh Fundamentals" }], opener: { title: "Computers and the Command Line", text: "What actually happens when you press Return?" },
  }).lines;
  const rows = lines.map((l) => l.spans.map((s) => s.t).join(""));
  const at = (re: RegExp) => rows.findIndex((r) => re.test(r));
  assert.ok(at(/What actually happens/) >= 0 && at(/What actually happens/) < at(/Files, Folders/), "the opening stands above the title");
  assert.ok(at(/Before this chapter/) > at(/Files, Folders/));
  assert.ok(lines.some((l) => l.spans.some((s) => s.act === "go:zsh-basics" && /zsh Fundamentals/.test(s.t))), "the earlier chapter is a link");
  assert.ok(at(/In short/) >= 0 && at(/Second point of the summary/) > at(/In short/));
  const practice = rows.findIndex((r) => /^\W*Practice/.test(r));
  assert.ok(practice < 0 || at(/Second point of the summary/) < practice, "before the practice");
});

test("the page carries the opening of every part, and the reader knows which chapter shows it", () => {
  assert.equal(Object.keys(book.openers).length, book.parts.length);
  assert.ok(aidsOf(book, book.byId.get("computers")!).opener);
  assert.equal(aidsOf(book, book.byId.get("files")!).opener, undefined);
});

test("standards list renders after a chapter's terms when present", () => {
  const render = (id: string) => layoutChapter(book.byId.get(id)!, {
    width: 100, vars: (k) => k, ui: newUi(), isDone: () => false, labRows: () => undefined, partTitle: "", rfcs: book.rfcs,
  }).lines.map((l) => l.spans.map((s) => s.t).join(""));
  const tcp = render("tcp");
  const termsAt = tcp.findIndex((r) => /Terms in this chapter/.test(r));
  const rfcsAt = tcp.findIndex((r) => /Standards in this chapter/.test(r));
  assert.ok(termsAt >= 0 && rfcsAt > termsAt, "standards stand after the chapter's terms");
  const tcpText = tcp.join("\n");
  assert.match(tcpText, /RFC 1323.*replaced by RFC 7323/);
  assert.match(tcpText, /RFC 7323\s+TCP Extensions for High Performance/);
  assert.match(tcpText, /RFC 9293\s+Transmission Control Protocol \(TCP\)/);
  const netText = render("networks").join("\n");
  assert.match(netText, /RFC 8200\s+Internet Protocol, Version 6 \(IPv6\) Specification/);
  assert.doesNotMatch(render("html").join("\n"), /Standards in this chapter/);
});

// ---------- chapters listed in a second part ----------

const listed = book.chapters.filter((c) => c.also);
const sbRows = (priv: any): any[] => priv.sbRows();
/** The rows under one part's header, up to the next part. */
function partRows(priv: any, part: string): any[] {
  const rows = sbRows(priv), from = rows.findIndex((r) => r.kind === "part" && r.id === part);
  const to = rows.findIndex((r, i) => i > from && (r.kind === "part" || r.kind === "head"));
  return rows.slice(from + 1, to);
}
const rowOf = (priv: any, id: string, also: boolean) => sbRows(priv).findIndex((r) => r.kind === "chapter" && r.id === id && !!r.also === also);
/** Scroll the contents list so that row `i` is on screen, and click it. */
function clickRow(t: ReturnType<typeof mk>, i: number) {
  t.priv.sbTop = Math.max(0, i - 5);
  t.app.render();
  t.click(8, 2 + i - t.priv.sbTop);
}

test("a listed chapter follows its second part's own chapters, under its heading, with its real number", () => {
  const { priv } = mk();
  assert.ok(listed.length > 0);
  for (const part of new Set(listed.map((c) => c.also!.part))) {
    const rows = partRows(priv, part), first = rows.findIndex((r) => r.also);
    assert.ok(first > 0, part);
    assert.ok(rows.slice(first).every((r) => r.kind === "group" || r.also), `${part}: own chapters come first`);
    let group = "";
    const got: string[] = [], want = listed.filter((c) => c.also!.part === part);
    for (const r of rows.slice(first - 1)) {
      if (r.kind === "group") group = r.text;
      else if (r.also) {
        const c = book.byId.get(r.id)!;
        assert.equal(group, c.also!.group, c.id);
        assert.equal(r.num, c.num);
        got.push(c.id);
      }
    }
    assert.deepEqual(got.sort(), want.map((c) => c.id).sort(), part);
    const headings = rows.slice(first - 1).filter((r) => r.kind === "group" && want.some((c) => c.also!.group === r.text)).map((r) => r.text);
    assert.equal(headings.length, new Set(want.map((c) => c.also!.group)).size, `${part}: each heading once`);
  }
});

test("the listing adds no chapter, number or practice item: those follow the home part", () => {
  const { app, priv } = mk();
  const home = sbRows(priv).filter((r) => r.kind === "chapter" && !r.also).map((r) => r.id);
  assert.deepEqual(home, book.chapters.map((c) => c.id));
  assert.equal(priv.totalProgress()[1], book.chapters.reduce((n, c) => n + itemIds(c).length, 0));
  app.go("wifi");
  app.handle({ type: "key", key: "n", ctrl: false, alt: false, shift: false, text: "n" });
  assert.equal(app.chapterId, book.chapters[book.byId.get("wifi")!.num + 1].id, "next is the next chapter of the home part");
});

test("both rows open the same page and show the same progress; the outline is under the home row only", () => {
  const t = mk();
  const c = book.byId.get("wifi")!;
  t.app.store.mark(itemIds(c)[0], true);
  for (const also of [true, false]) {
    t.app.go("welcome");
    clickRow(t, rowOf(t.priv, "wifi", also));
    assert.equal(t.app.chapterId, "wifi");
    const rows = sbRows(t.priv), sections = rows.map((r, i) => ({ r, i })).filter((x) => x.r.kind === "section");
    assert.ok(sections.length > 0);
    assert.equal(sections[0].i, rowOf(t.priv, "wifi", false) + 1);
    assert.equal(rows[rowOf(t.priv, "wifi", true) + 1].kind === "section", false);
  }
  const line = (also: boolean) => {
    t.priv.sbTop = rowOf(t.priv, "wifi", also);
    return t.screen().split("\n")[2].slice(0, 30);
  };
  assert.equal(line(true), line(false), "same mark, progress glyph, number and title");
  assert.match(line(true), /▌ ◐/);
});

test("opening the second row leaves the contents list where it was", () => {
  const t = mk();
  t.app.go("tls"); // its outline sits above the Networking list or below it; either way the row must stay under the pointer
  const i = rowOf(t.priv, "wifi", true);
  t.priv.sbTop = i - 5;
  t.app.render();
  t.click(8, 2 + 5);
  assert.equal(t.app.chapterId, "wifi");
  assert.equal(t.priv.sbCur, rowOf(t.priv, "wifi", true));
  assert.equal(t.priv.sbCur - t.priv.sbTop, 5);
});

test("the keyboard opens the second row too", () => {
  const { app, send, priv } = mk();
  send("s");
  priv.sbCur = rowOf(priv, "pr-backup", true);
  send("\r");
  assert.equal(app.chapterId, "pr-backup");
  assert.equal(priv.sbFocus, false);
});

test("opening a chapter from elsewhere puts the cursor on its home row", () => {
  const { app, priv } = mk();
  for (const id of ["wifi", "pr-backup", "capstone"]) {
    app.go(id);
    assert.equal(priv.sbCur, rowOf(priv, id, false), id);
  }
});

test("with the home part collapsed, the contents list does not jump to the second listing", () => {
  const { app, priv, screen } = mk();
  priv.collapsed.add("rf");
  app.go("welcome");
  const before = [priv.sbCur, priv.sbTop];
  app.go("wifi");
  assert.deepEqual([priv.sbCur, priv.sbTop], before);
  assert.ok(sbRows(priv).every((r) => r.kind !== "section"), "no outline under the second row");
  priv.sbTop = rowOf(priv, "wifi", true);
  assert.match(screen().split("\n")[2], /^▌/, "the second row still says where you are");
});

test("collapsing the second part hides its listing and keeps the home rows", () => {
  const { priv } = mk();
  priv.collapsed.add("net");
  assert.equal(rowOf(priv, "wifi", true), -1);
  assert.ok(rowOf(priv, "wifi", false) >= 0);
});

test("the chapter header names the other part", () => {
  const { app, screen } = mk();
  app.go("wifi");
  assert.match(screen(), /WIRELESS AND RADIO +· +ALSO IN NETWORKING/);
  app.go("welcome");
  assert.doesNotMatch(screen(), /ALSO IN/);
  assert.match(dumpChapter(book, "wifi", 100), /ALSO IN NETWORKING/);
});

// ---------- places that have moved ----------

test("an old address opens the place its content has now", () => {
  const { app } = mk();
  const real = book.redirects;
  book.redirects = { old: "ssh", "old/part": "dns/practice", "dns/moved": "ssh/practice" };
  try {
    const at = (route: string) => { app.go("welcome"); app.go(route); return [app.chapterId, app.scroll > 0]; };
    assert.deepEqual(at("old"), ["ssh", false], "an absorbed chapter");
    assert.deepEqual(at("old#practice"), ["ssh", true], "a section that kept its name in the new chapter");
    assert.deepEqual(at("old#part"), ["dns", true], "a section with a redirect of its own");
    assert.deepEqual(at("dns#moved"), ["ssh", true], "a section that left a chapter which is still there");
    assert.deepEqual(at("dns#practice"), ["dns", true], "a live place stays");
    app.go("welcome"); app.go("nowhere");
    assert.equal(app.chapterId, "welcome", "an unknown page opens nothing");
    const store = new Store(null); store.last = "old";
    const again = new App(book, store, { copy() {}, quit() {} }, { cols: 130, rows: 40, splash: false });
    assert.equal(again.chapterId, "ssh", "a saved last page that is gone");
    assert.equal(store.last, "ssh");
    assert.equal(dumpChapter(book, "old", 80), dumpChapter(book, "ssh", 80), "--dump follows too");
    assert.equal(dumpChapter(book, "old/part", 80), dumpChapter(book, "dns", 80), "--dump follows an old section address");
    assert.equal(dumpChapter(book, "dns/moved", 80), dumpChapter(book, "ssh", 80), "--dump follows a section that left its chapter");
    assert.equal(dumpChapter(book, "dns/practice", 80), dumpChapter(book, "dns", 80), "--dump of a live section prints its chapter");
  } finally { book.redirects = real; }
});

test("--dump follows a sample of old section addresses in the book", () => {
  const sections = Object.keys(book.redirects).filter((key) => key.includes("/"));
  const live = new Set(book.chapters.map((c) => c.id));
  const retired = sections.filter((key) => !live.has(key.split("/")[0]));
  const sample = [...new Set([
    ...retired.filter((_, i) => i % Math.max(1, Math.floor(retired.length / 6)) === 0).slice(0, 6),
    ...sections.filter((_, i) => i % 40 === 0),
    sections.find((key) => book.redirects[key] === "sec-access/fixation")!,
  ])];
  assert.ok(sample.length >= 8, "the sample has several old section addresses");
  assert.ok(sample.some((key) => !live.has(key.split("/")[0])), "the sample includes a retired chapter");
  for (const old of sample) {
    const dest = book.redirects[old];
    assert.ok(dest, old + " is a redirect");
    const chapter = dest.split("/")[0];
    assert.equal(dumpChapter(book, old, 80), dumpChapter(book, chapter, 80), old + " dumps " + chapter);
  }
});
