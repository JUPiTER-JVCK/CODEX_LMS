// Saved progress. Same file and same fields as the Mac app (state.json), so they share your place.

import fs from "node:fs";
import os from "node:os";
import path from "node:path";

export function statePath(env: NodeJS.ProcessEnv = process.env): string {
  if (env.CODEX_LMS_STATE) return env.CODEX_LMS_STATE;
  const home = os.homedir();
  if (process.platform === "darwin") return path.join(home, "Library", "Application Support", "CODEX_LMS", "state.json");
  return path.join(env.XDG_DATA_HOME || path.join(home, ".local", "share"), "CODEX_LMS", "state.json");
}

function todayISO(d = new Date()): string {
  return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, "0")}-${String(d.getDate()).padStart(2, "0")}`;
}

function readNotes(v: unknown): Record<string, { text: string; updated: string }> {
  if (!v || typeof v !== "object" || Array.isArray(v)) return {};
  const out: Record<string, { text: string; updated: string }> = {};
  for (const [href, n] of Object.entries(v as Record<string, unknown>)) {
    if (!n || typeof n !== "object" || Array.isArray(n)) continue;
    const rec = n as { text?: unknown; updated?: unknown };
    if (typeof rec.text !== "string" || typeof rec.updated !== "string") continue;
    out[href] = { text: rec.text, updated: rec.updated };
  }
  return out;
}

function readBookmarks(v: unknown): { href: string; title: string }[] {
  if (!Array.isArray(v)) return [];
  const out: { href: string; title: string }[] = [];
  const seen = new Set<string>();
  for (const b of v) {
    if (!b || typeof b !== "object" || Array.isArray(b)) continue;
    const rec = b as { href?: unknown; title?: unknown };
    if (typeof rec.href !== "string" || !rec.href || typeof rec.title !== "string") continue;
    if (seen.has(rec.href)) continue;
    seen.add(rec.href);
    out.push({ href: rec.href, title: rec.title });
  }
  return out;
}

export class Store {
  vals: Record<string, any> = {};
  done: Record<string, any> = {};
  /** Practice id → date first marked done (YYYY-MM-DD). Unmarking leaves the date. */
  completed: Record<string, string> = {};
  /** Chapter or section address → { text, updated }. Empty means none. */
  notes: Record<string, { text: string; updated: string }> = {};
  /** Saved chapter or section addresses. Empty means none. */
  bookmarks: { href: string; title: string }[] = [];
  theme = "";
  last = "";
  private raw: Record<string, any> = {};
  private timer: ReturnType<typeof setTimeout> | null = null;
  readonly file: string | null;

  /** `file` null keeps everything in memory (tests, read-only media). */
  constructor(file: string | null = statePath()) {
    this.file = file;
    if (!file) return;
    try {
      const j = JSON.parse(fs.readFileSync(file, "utf8"));
      if (j && typeof j === "object") {
        this.raw = j;
        this.vals = j.vals && typeof j.vals === "object" ? j.vals : {};
        this.done = j.done && typeof j.done === "object" ? j.done : {};
        this.completed =
          j.completed && typeof j.completed === "object" && !Array.isArray(j.completed) ? { ...j.completed } : {};
        this.notes = readNotes(j.notes);
        this.bookmarks = readBookmarks(j.bookmarks);
        if (this.done["rfdev-layers-ex-ad"] && (this.done["ble-ex-ad"] === undefined || this.done["ble-ex-ad"] === false)) this.done["ble-ex-ad"] = this.done["rfdev-layers-ex-ad"];
        this.theme = typeof j.theme === "string" ? j.theme : "";
        this.last = typeof j.last === "string" ? j.last : "";
      }
    } catch { /* first run, or unreadable: start fresh */ }
  }

  isDone(id: string) { return this.done[id] !== undefined && this.done[id] !== false; }

  mark(id: string, on: boolean) {
    if (on) {
      this.done[id] = 1;
      if (!this.completed[id]) this.completed[id] = todayISO();
    } else delete this.done[id];
    this.save();
  }

  setVal(key: string, v: string, dflt: string) {
    if (v === "" || v === dflt) delete this.vals[key]; else this.vals[key] = v;
    this.save();
  }

  isBookmarked(href: string) {
    return this.bookmarks.some((b) => b.href === href);
  }

  toggleBookmark(href: string, title: string) {
    const i = this.bookmarks.findIndex((b) => b.href === href);
    if (i >= 0) this.bookmarks.splice(i, 1);
    else this.bookmarks.push({ href, title });
    this.save();
    return i < 0;
  }

  setNote(href: string, text: string) {
    const t = text.trim();
    if (!t) delete this.notes[href];
    else this.notes[href] = { text, updated: todayISO() };
    this.save();
  }

  /** Debounced write; unknown fields written by other versions are kept. */
  save() {
    if (!this.file) return;
    if (this.timer) clearTimeout(this.timer);
    this.timer = setTimeout(() => this.flush(), 250);
    this.timer.unref?.();
  }

  flush() {
    if (!this.file) return;
    if (this.timer) { clearTimeout(this.timer); this.timer = null; }
    const data: Record<string, any> = { ...this.raw, vals: this.vals, done: this.done, completed: this.completed, theme: this.theme, last: this.last };
    if (Object.keys(this.notes).length) data.notes = this.notes; else delete data.notes;
    if (this.bookmarks.length) data.bookmarks = this.bookmarks; else delete data.bookmarks;
    try {
      fs.mkdirSync(path.dirname(this.file), { recursive: true });
      const tmp = this.file + "." + process.pid + ".tmp";
      fs.writeFileSync(tmp, JSON.stringify(data));
      fs.renameSync(tmp, this.file);
    } catch (e) {
      process.stderr.write(`codex-lms: could not save progress (${(e as Error).message})\n`);
    }
  }
}
