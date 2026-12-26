import assert from "node:assert/strict";
import fs from "node:fs";
import os from "node:os";
import path from "node:path";
import { test } from "node:test";
import { Store } from "../src/state.ts";

test("old saves without completed still open", () => {
  const dir = fs.mkdtempSync(path.join(os.tmpdir(), "codex-state-"));
  const file = path.join(dir, "state.json");
  fs.writeFileSync(file, JSON.stringify({ vals: { host: "1.2.3.4" }, done: { "ex-a": 1 }, theme: "dark", last: "dns" }));
  const store = new Store(file);
  assert.deepEqual(store.completed, {});
  assert.equal(store.theme, "dark");
  assert.ok(store.isDone("ex-a"));
  assert.deepEqual(store.completed, {});
  store.flush();
  const again = JSON.parse(fs.readFileSync(file, "utf8"));
  assert.deepEqual(again.completed, {});
});

test("marking done records the first completion date; unmarking keeps it", () => {
  const store = new Store(null);
  store.mark("ex-1", true);
  const first = store.completed["ex-1"];
  assert.match(first, /^\d{4}-\d{2}-\d{2}$/);
  store.mark("ex-1", true);
  assert.equal(store.completed["ex-1"], first);
  store.mark("ex-1", false);
  assert.ok(!store.isDone("ex-1"));
  assert.equal(store.completed["ex-1"], first);
});

test("completed and unknown fields survive a round trip", () => {
  const dir = fs.mkdtempSync(path.join(os.tmpdir(), "codex-state-"));
  const file = path.join(dir, "state.json");
  fs.writeFileSync(
    file,
    JSON.stringify({
      vals: {},
      done: { a: 1 },
      completed: { a: "2024-06-01" },
      theme: "",
      last: "welcome",
      future: { n: 2 },
    }),
  );
  const store = new Store(file);
  assert.equal(store.completed.a, "2024-06-01");
  store.theme = "light";
  store.flush();
  const saved = JSON.parse(fs.readFileSync(file, "utf8"));
  assert.equal(saved.completed.a, "2024-06-01");
  assert.equal(saved.future.n, 2);
  assert.equal(saved.theme, "light");
});

test("old saves without notes or bookmarks still open", () => {
  const dir = fs.mkdtempSync(path.join(os.tmpdir(), "codex-state-"));
  const file = path.join(dir, "state.json");
  fs.writeFileSync(file, JSON.stringify({ vals: { host: "1.2.3.4" }, done: { "ex-a": 1 }, theme: "dark", last: "dns" }));
  const store = new Store(file);
  assert.deepEqual(store.notes, {});
  assert.deepEqual(store.bookmarks, []);
  store.flush();
  const again = JSON.parse(fs.readFileSync(file, "utf8"));
  assert.equal(again.notes, undefined);
  assert.equal(again.bookmarks, undefined);
});

test("notes and bookmarks survive a round trip", () => {
  const dir = fs.mkdtempSync(path.join(os.tmpdir(), "codex-state-"));
  const file = path.join(dir, "state.json");
  fs.writeFileSync(
    file,
    JSON.stringify({
      vals: {},
      done: {},
      notes: { dns: { text: "Read the resolver twice.", updated: "2026-03-01" } },
      bookmarks: [{ href: "dns/practice", title: "Practice" }],
      theme: "",
      last: "dns",
    }),
  );
  const store = new Store(file);
  assert.equal(store.notes.dns.text, "Read the resolver twice.");
  assert.equal(store.bookmarks[0].href, "dns/practice");
  store.theme = "light";
  store.flush();
  const saved = JSON.parse(fs.readFileSync(file, "utf8"));
  assert.equal(saved.notes.dns.updated, "2026-03-01");
  assert.equal(saved.bookmarks[0].title, "Practice");
  assert.equal(saved.theme, "light");
});

test("a file with an unknown field and a format number keeps both", () => {
  const dir = fs.mkdtempSync(path.join(os.tmpdir(), "codex-state-"));
  const file = path.join(dir, "state.json");
  fs.writeFileSync(file, JSON.stringify({ done: { a: 1 }, format: 1, futureNote: "keep-me" }));
  const store = new Store(file);
  assert.ok(store.isDone("a"));
  assert.deepEqual(store.completed, {});
  store.theme = "dark";
  store.flush();
  const saved = JSON.parse(fs.readFileSync(file, "utf8"));
  assert.equal(saved.futureNote, "keep-me");
  assert.equal(saved.format, 1);
  assert.equal(saved.completed.a, undefined);
});