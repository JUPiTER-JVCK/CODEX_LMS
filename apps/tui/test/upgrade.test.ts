// Progress saved by v1.5.1 and v2.4.6 must still open in the terminal reader.

import assert from "node:assert/strict";
import { execFileSync } from "node:child_process";
import fs from "node:fs";
import os from "node:os";
import path from "node:path";
import { test } from "node:test";
import { fileURLToPath } from "node:url";
import { itemIds, parseBook, redirected } from "../src/book.ts";
import { Store } from "../src/state.ts";

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "../../..");
const book = parseBook(fs.readFileSync(path.join(root, "dist/index.html"), "utf8"));

function ensureTag(tag: string) {
  // CI checks out one commit, so the release tag is not there until it is fetched.
  try {
    execFileSync("git", ["rev-parse", "--verify", "--quiet", `${tag}^{commit}`], { cwd: root, stdio: "ignore" });
  } catch {
    execFileSync("git", ["fetch", "--depth=1", "origin", `refs/tags/${tag}:refs/tags/${tag}`], { cwd: root, stdio: "inherit" });
  }
}

function oldBook(tag: string) {
  ensureTag(tag);
  const html = execFileSync("git", ["show", `${tag}:dist/index.html`], { cwd: root, encoding: "utf8", maxBuffer: 64 * 1024 * 1024 });
  return parseBook(html);
}

function currentIds(): Set<string> {
  return new Set(book.chapters.map((chapter) => chapter.id));
}

function redirects(): Record<string, string> {
  return JSON.parse(fs.readFileSync(path.join(root, "data/redirects.json"), "utf8"));
}

function lastPlace(tag: string): { last: string; dest: string } {
  const here = currentIds();
  const moved = redirects();
  const old = oldBook(tag);
  if (tag === "v1.5.1") {
    for (const chapter of old.chapters) {
      const target = moved[chapter.id];
      if (target && !here.has(chapter.id)) return { last: chapter.id, dest: target.split("#")[0].split("/")[0] };
    }
    throw new Error("v1.5.1 has no chapter that later moved");
  }
  for (const chapter of old.chapters) {
    if (here.has(chapter.id) && chapter.id !== "welcome") return { last: chapter.id, dest: chapter.id };
  }
  throw new Error(tag + " has no chapter that is still in the book");
}

function oldIds(tag: string): string[] {
  const ids: string[] = [];
  for (const chapter of oldBook(tag).chapters) ids.push(...itemIds(chapter));
  return ids;
}

function load(tag: string, last: string) {
  const dir = fs.mkdtempSync(path.join(os.tmpdir(), "codex-upgrade-"));
  const file = path.join(dir, "state.json");
  const done: Record<string, number> = {};
  for (const id of oldIds(tag)) done[id] = 1;
  const save: Record<string, unknown> = { vals: { host: "10.0.0.8" }, done, theme: "dark", last };
  if (tag === "v2.4.6") save.open = ["start"];
  fs.writeFileSync(file, JSON.stringify(save));
  return { store: new Store(file), file, done };
}

test("v1.5.1 progress stays marked in the terminal reader", () => {
  const place = lastPlace("v1.5.1");
  const { store, file, done } = load("v1.5.1", place.last);
  const missing = Object.keys(done).filter((id) => !store.isDone(id) && !(id === "rfdev-layers-ex-ad" && store.isDone("ble-ex-ad")));
  assert.deepEqual(missing, []);
  assert.equal(store.vals.host, "10.0.0.8");
  assert.equal(store.theme, "dark");
  assert.equal(redirected(book, store.last).split("#")[0], place.dest);
  assert.deepEqual(store.completed, {});
  store.theme = "light";
  store.flush();
  const again = new Store(file);
  assert.equal(again.vals.host, "10.0.0.8");
  const sample = Object.keys(done).find((id) => id.startsWith(place.last + "-"));
  assert.ok(sample && again.isDone(sample), sample);
  assert.ok(again.isDone("ble-ex-ad"));
});

test("v2.4.6 progress stays marked in the terminal reader", () => {
  const place = lastPlace("v2.4.6");
  const { store, file, done } = load("v2.4.6", place.last);
  const missing = Object.keys(done).filter((id) => !store.isDone(id));
  assert.deepEqual(missing, []);
  assert.equal(store.vals.host, "10.0.0.8");
  assert.equal(redirected(book, store.last).split("#")[0], place.dest);
  store.flush();
  const saved = JSON.parse(fs.readFileSync(file, "utf8"));
  assert.equal(saved.vals.host, "10.0.0.8");
  assert.equal(saved.done.dns ? true : Object.keys(saved.done).length > 0, true);
  const again = new Store(file);
  for (const id of Object.keys(done)) assert.ok(again.isDone(id), id);
});
