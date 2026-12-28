// The book as the page sees it: chapters, parts, placeholder values, a search index. Read from the built page.

export interface Block { t: string; [k: string]: any }
export interface Term { term: string; def: string }
export interface RfcEntry { title: string; replacedBy?: number | number[] }
export interface Chapter {
  id: string; title: string; sub: string; part: string; num: number; time: number; level: string;
  goals: string[]; blocks: Block[]; terms: Term[]; file: string; section?: string;
  /** Up to three earlier chapters ("Before this chapter"), and the sentences of "In short". */
  needs?: string[]; summary?: string[];
  /** A second part that lists the chapter too. Its home stays `part`: numbers, counts and previous/next follow that. */
  also?: { part: string; group: string };
  /** RFC numbers cited or attached to this chapter. */
  rfcs?: number[];
}
export interface VarDef { g?: string; label: string; default: string; desc?: string }
export interface Book {
  chapters: Chapter[];
  byId: Map<string, Chapter>;
  parts: { id: string; title: string }[];
  vars: Record<string, VarDef>;
  groups: { id: string; label: string }[];
  missions: any[];
  /** The opening text of each part (data/part_openers.json). */
  openers: Record<string, string>;
  /** Old places and where their content stands now (data/redirects.json), both written "chapter" or "chapter/section". */
  redirects: Record<string, string>;
  /** RFC catalogue keyed by RFC number string. */
  rfcs: Record<string, RfcEntry>;
}

const DEFAULT_PARTS: [string, string][] = [
  ["start", "Start here"], ["zsh", "Computers and the Command Line"], ["code", "Programming"],
  ["algo", "Data Representation and Algorithms"], ["found", "Hardware and Operating Systems"], ["net", "Networking"],
  ["data", "Databases and Data Analysis"], ["web", "Web Development"], ["srv", "Servers and Cloud"],
  ["mlearn", "Machine Learning"], ["ai", "AI Engineering"], ["cry", "Cryptography"],
  ["sec", "Defensive Security"], ["rf", "Wireless and Radio"], ["hack", "Ethical Hacking"],
  ["field", "Field Projects (iTERMiNAL)"], ["proj", "Build Projects and Capstones"], ["ref", "Reference"],
];

export const slug = (s: string) => String(s).toLowerCase().replace(/[^a-z0-9]+/g, "-").replace(/^-|-$/g, "");

/** Anchor id of a block, the same rule the page uses for its links. */
export function anchorOf(b: Block): string | undefined {
  if (b.t === "h") return b.id;
  if (b.t === "cmd") return b.id ? "cmd-" + b.id : "cmd-" + slug(b.name);
  if (b.t === "exercise" || b.t === "checkpoint" || b.t === "project") return b.id;
  return undefined;
}

/** Ids that progress is stored under (same as itemIds() in the page engine). */
export function itemIds(c: Chapter): string[] {
  const ids: string[] = [];
  for (const b of c.blocks) {
    if (b.t === "exercise" || b.t === "checkpoint") ids.push(b.id);
    else if (b.t === "project") {
      const n = (b.blocks as Block[]).filter((x) => x.t === "h" && x.level === 3).length;
      for (let i = 0; i < n; i++) ids.push(b.id + "#" + i);
    }
  }
  return ids;
}

/** Read the built page or a legacy HTML export, or accept plain book JSON. */
export function parseBook(source: string): Book {
  let raw: any;
  let parts = DEFAULT_PARTS;
  const head = source.trimStart()[0];
  if (head === "{") raw = JSON.parse(source);
  else {
    const payload = /<script id="book-data" type="application\/json">([\s\S]*?)<\/script>/.exec(source)
      ?? /window\.__BOOK\s*=\s*(\{[\s\S]*?\});<\/script>/.exec(source);
    if (!payload) throw new Error("this file does not contain the book (no book-data or window.__BOOK)");
    raw = JSON.parse(payload[1]);
    const currentParts = /window\.__PARTS\s*=\s*(\[\[.*?\]\]);/.exec(source);
    const legacyParts = currentParts ? null : /var PARTS = (\[\[.*?\]\]);/.exec(source);
    if (currentParts) parts = JSON.parse(currentParts[1]);
    else if (legacyParts) { try { parts = JSON.parse(legacyParts[1].replace(/'/g, '"')); } catch { /* keep defaults */ } }
  }
  const order = new Map(parts.map(([id], index) => [id, index]));
  const chapters: Chapter[] = [...raw.chapters];
  chapters.sort((a, b) => {
    const partA = order.get(a.part || "found") ?? parts.length;
    const partB = order.get(b.part || "found") ?? parts.length;
    const fileA = a.file || "", fileB = b.file || "";
    return (partA - partB) || (fileA < fileB ? -1 : fileA > fileB ? 1 : 0);
  });
  chapters.forEach((c, i) => { c.num = i; c.terms = c.terms || []; c.goals = c.goals || []; });
  const vars: Record<string, VarDef> = { ...(raw.vars?.vars || {}) };
  for (const c of chapters) for (const b of c.blocks) if (b.t === "var" && !vars[b.key]) vars[b.key] = { label: b.key, default: b.default || "", desc: b.desc || "" };
  return {
    chapters, byId: new Map(chapters.map((c) => [c.id, c])),
    parts: parts.map(([id, title]) => ({ id, title })), vars, groups: raw.vars?.groups || [], missions: raw.missions || [],
    redirects: raw.redirects || {}, openers: raw.openers || {}, rfcs: raw.rfcs || {},
  };
}

/** What a chapter's page shows besides its own blocks: the chapters before it, and the opening of its part if it is the first there. */
export function aidsOf(book: Book, c: Chapter): { needs: { id: string; title: string }[]; opener?: { title: string; text: string } } {
  const needs = (c.needs || []).flatMap((id) => { const x = book.byId.get(id); return x ? [{ id, title: x.title }] : []; });
  const text = book.openers[c.part];
  const first = book.chapters.find((x) => x.part === c.part)?.id === c.id;
  const title = book.parts.find((p) => p.id === c.part)?.title || "";
  return { needs, opener: first && text ? { title, text } : undefined };
}

/** Where a route ("chapter" or "chapter#anchor") leads today: the whole address is looked up first, then its chapter, keeping the anchor. */
export function redirected(book: Book, route: string): string {
  const [id, anchor] = route.split("#");
  const to = (key: string) => (Object.hasOwn(book.redirects, key) ? book.redirects[key].replace("/", "#") : undefined);
  const whole = to(anchor ? id + "/" + anchor : id);
  if (whole !== undefined) return whole;
  const chapter = to(id)?.split("#")[0];
  return chapter && anchor ? chapter + "#" + anchor : route;
}

// ---------- search ----------

export interface Entry {
  kind: "chapter" | "section" | "cmd" | "term" | "exercise" | "checkpoint" | "project";
  title: string; detail: string; route: string; chapter: string; hay: string; weight: number;
}

export function buildIndex(book: Book): Entry[] {
  const out: Entry[] = [];
  const add = (kind: Entry["kind"], title: string, detail: string, route: string, chapter: string, weight: number, extra = "") =>
    out.push({ kind, title, detail, route, chapter, weight, hay: (title + " " + detail + " " + extra).toLowerCase() });
  for (const c of book.chapters) {
    add("chapter", c.title, c.sub, c.id, c.id, 40, c.goals.join(" "));
    for (const b of c.blocks) {
      if (b.t === "h" && (b.level === 2 || b.level === 3)) add("section", b.text, c.title, c.id + "#" + b.id, c.id, b.level === 2 ? 25 : 12);
      else if (b.t === "cmd") add("cmd", b.name, b.sum || "", c.id + "#" + anchorOf(b), c.id, 18, (b.syntax || "") + " " + (b.tags || []).join(" ") + " " + (b.cat || ""));
      else if (b.t === "exercise" || b.t === "checkpoint" || b.t === "project") add(b.t, b.title, c.title, c.id + "#" + b.id, c.id, 8);
    }
    for (const t of c.terms) add("term", t.term, t.def, c.id, c.id, 10);
  }
  return out;
}

/** All words must appear; titles that start with or contain the words rank first. */
export function search(index: Entry[], query: string, limit = 80): Entry[] {
  const toks = query.toLowerCase().split(/\s+/).filter(Boolean);
  if (!toks.length) return [];
  const scored: [number, Entry][] = [];
  for (const e of index) {
    let s = e.weight;
    let ok = true;
    const t = e.title.toLowerCase();
    for (const k of toks) {
      if (t.startsWith(k)) s += 100;
      else if (new RegExp("\\b" + k.replace(/[.*+?^${}()|[\]\\]/g, "\\$&")).test(t)) s += 70;
      else if (t.includes(k)) s += 50;
      else if (e.hay.includes(k)) s += 12;
      else { ok = false; break; }
    }
    if (!ok && toks.length === 1 && toks[0].length >= 3) { // loose fallback: letters in order inside the title
      let i = 0;
      for (const ch of t) if (ch === toks[0][i]) i++;
      if (i === toks[0].length) { ok = true; s = e.weight; }
    }
    if (ok) scored.push([s - Math.min(20, e.title.length / 4), e]);
  }
  scored.sort((a, b) => b[0] - a[0]);
  return scored.slice(0, limit).map((x) => x[1]);
}
