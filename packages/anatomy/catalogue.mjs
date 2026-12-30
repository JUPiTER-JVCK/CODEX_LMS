// Write formats.json: everything the 96 File Anatomy pages say about a format, in English, read from vendor/ without running it.
//
// usage: node catalogue.mjs [--check]         (--check: exit 1 if formats.json is out of date)
//        node catalogue.mjs --refs INDEX.csv WEB.csv   (once: take the topic folders and web links from Gotti's reading folder into refs.json)
import { createHash } from "node:crypto";
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { constant, here, parse, ts, value } from "./english.mjs";
import { references } from "./references.mjs";

const root = path.dirname(fileURLToPath(import.meta.url));
const read = (f) => fs.readFileSync(path.join(root, f), "utf8");
const json = (f) => JSON.parse(read(f));
const source = (f) => parse(f, read("vendor/src/formats/" + f));

function csv(file) {
  const rows = [[""]];
  let quoted = false;
  const text = fs.readFileSync(file, "utf8").replace(/^\ufeff/, "");
  for (let i = 0; i < text.length; i++) {
    const c = text[i], row = rows.at(-1);
    if (quoted) { if (c !== '"') row[row.length - 1] += c; else if (text[i + 1] === '"') { row[row.length - 1] += c; i++; } else quoted = false; }
    else if (c === '"') quoted = true;
    else if (c === ",") row.push("");
    else if (c === "\n") rows.push([""]);
    else if (c !== "\r") row[row.length - 1] += c;
  }
  const [head, ...body] = rows.filter((r) => r.length > 1);
  return body.map((r) => Object.fromEntries(head.map((h, i) => [h, r[i]])));
}

const kinds = () => constant(source("kinds.ts"), "KINDS").elements.map((c) => c.arguments.slice(0, 3).map((a) => a.text));
const specs = read("vendor/SPEC.md");

function refs(index, web) {
  const topic = {};
  for (const r of csv(index)) {
    const m = /^material\/fileanatomy-main\/samples\/(\w+)\//.exec(r["Original path"]);
    if (m) topic[m[1]] = r.Category + "/" + r.Subject;
  }
  Object.assign(topic, json("extra.json").topic);
  const links = {};
  for (const r of csv(web)) (links[r.Topic] ??= []).push([r["Reference or source file"], r["Web address"]]);
  const out = {};
  for (const [key] of kinds()) {
    const t = topic[key] ?? null, seen = new Set();
    out[key] = { topic: t, links: (t ? links[t.split("/")[1]] ?? [] : []).filter(([, url]) => /^https?:\/\//.test(url) && !seen.has(url) && seen.add(url)) };
  }
  fs.writeFileSync(path.join(root, "refs.json"), JSON.stringify(out, null, 1) + "\n");
  console.log(Object.values(out).filter((x) => x.topic).length + " formats found in the reading folder, " + Object.values(out).reduce((n, x) => n + x.links.length, 0) + " web links");
}

/** Drop sentences that refer to the standalone app's Contents tab (not present in this shelf widget). */
function stripContentsTab(text) {
  if (!text || !/\bContents tab\b/i.test(text)) return text;
  return text
    .split(/(?<=\.)\s+/)
    .filter((sent) => !/\bContents tab\b/i.test(sent))
    .join(" ")
    .trim();
}

function mdLinks(body) {
  const out = [];
  const re = /\[([^\]]+)\]\((https?:)/g;
  let m;
  while ((m = re.exec(body))) {
    let i = m.index + m[0].length, depth = 1;
    while (i < body.length && depth > 0 && !/\s/.test(body[i])) {
      if (body[i] === "(") depth++;
      else if (body[i] === ")") depth--;
      i++;
    }
    if (depth === 0) out.push([m[1], m[2] + body.slice(m.index + m[0].length, i - 1)]);
  }
  return out;
}

/** The section of SPEC.md: which specification, what the parser maps, what it leaves out. */
function spec(name) {
  const at = specs.search(new RegExp(`^### ${name.replace(/[.*+?^${}()|[\]\\]/g, "\\$&")}(?=[ \\n])`, "m"));
  if (at < 0) throw new Error("SPEC.md has no section " + name);
  const lines = specs.slice(at).split("\n").slice(1);
  const end = lines.findIndex((l) => /^##/.test(l));
  const body = here(lines.slice(0, end < 0 ? undefined : end).join("\n").trim());
  const [before, limits = ""] = body.split(/\n?^Limits:?[ \t]*/m);
  const items = (s) => s.split("\n").filter((l) => /^- /.test(l)).map((l) => l.slice(2));
  const intro = before.split("\n").filter((l) => l.trim() && !/^- /.test(l) && !/^Mapped structures:$/.test(l));
  return { intro, mapped: items(before), limits: items(limits).length ? items(limits) : limits.trim() ? [limits.trim()] : [], links: mdLinks(body) };
}

export function catalogue() {
  const index = source("index.ts"), about = value(constant(index, "ABOUT")), faqs = value(constant(source("faq/index.ts"), faqTable()));
  const from = {};
  for (const [file, dir] of [["index.ts", ""], ["faq/index.ts", "faq/"]]) for (const s of source(file).statements)
    if (ts.isImportDeclaration(s) && s.importClause?.namedBindings?.elements) for (const e of s.importClause.namedBindings.elements) from[dir + e.name.text] = [dir + s.moduleSpecifier.text.slice(2), (e.propertyName ?? e.name).text];
  const place = json("placement.json"), extra = json("extra.json"), links = json("refs.json");
  const titles = json("reference-titles.json");
  const shelf = Object.fromEntries(Object.entries(place).flatMap(([c, { groups }]) => Object.values(groups).flat().map((f) => [f, c])));
  const imhex = json("imhex.json");
  const posts = fs.readdirSync(path.join(root, "vendor/content/blog")).sort().map((slug) => {
    const text = read(`vendor/content/blog/${slug}/en.md`), field = (k) => new RegExp(`^${k}:\\s*(.+)$`, "m").exec(text)?.[1].trim() ?? "";
    return { slug, title: field("title").replace(/^["']|["']$/g, ""), formats: field("formats").split(/,\s*/) };
  });
  const headingSlug = (s) => s.toLowerCase().replace(/[^a-z0-9 -]/g, "").replace(/ /g, "-");
  const slugToKey = Object.fromEntries(kinds().map(([key, name]) => [headingSlug(name), key]));
  const rewriteSpecLinks = (text) => text.replace(/\[([^\]]+)\]\((#[^)]+)\)/g, (_, label, hash) => {
    const target = slugToKey[hash.slice(1)];
    if (!target) throw new Error(`SPEC.md internal link ${hash} matches no format heading`);
    return `[${label}](anatomy:${target})`;
  });
  const out = {};
  for (const [key, name, category] of kinds()) {
    const a = about[key], samples = json(`vendor/samples/${key}/presets.json`);
    const faqFile = from["faq/" + faqs[key].ref];
    const fields = spec(name === "MP4" ? "MP4 / ISO base media" : name);
    if (Array.isArray(fields.intro)) fields.intro = fields.intro.map(line => rewriteSpecLinks(line.replace(/;\s*Contents tab\.$/i, ".")));
    fields.mapped = fields.mapped
      .filter(line => !/^Contents tab:/i.test(line))
      .map(line => rewriteSpecLinks(line
        .replace(/, and for a compressed one when it is opened from the Contents tab\b/i, "")
        .replace(/, and the reading tour and the Contents tab use the file list in it\b/i, ", and the reading tour uses the file list in it")
        .replace(/;\s*Open in its Contents tab shows the NBT inside\b/i, "")));
    fields.limits = fields.limits.map(line => rewriteSpecLinks(stripContentsTab(extra.limits[key]?.[line] ?? line))).filter(Boolean);
    const topics = extra.articles;
    // General articles (supplementary) live once in file-reference ("Reading for all formats"), not on single-format sheets.
    const articles = posts.filter(({ slug, formats }) =>
      formats.includes(key) && !topics.supplementary.includes(slug) && !topics.omit[slug]?.includes(key));
    const isRelated = ({ slug }) => topics.related[slug]?.includes(key);
    articles.sort((left, right) => Number(Boolean(isRelated(left))) - Number(Boolean(isRelated(right))));
    out[key] = {
      name, category, shelf: shelf[key] ?? null, topic: links[key].topic, exts: a.exts, mime: a.mime,
      summary: extra.summary[key] ?? a.summary, sampleNote: a.sampleNote,
      parser: from[a.parser.ref],
      samples: samples.map((s) => { const b = fs.readFileSync(path.join(root, "vendor/samples", key, s.file)); const note = extra.sampleNotes?.[key]?.[s.id] ?? (s.note_en ? stripContentsTab(here(s.note_en)) : null); return { id: s.id, file: s.file, label: here(s.en), ...(note ? { note } : {}), bytes: b.length, sha256: createHash("sha256").update(b).digest("hex") }; }),
      spec: fields,
      faq: value(constant(source(faqFile[0] + ".ts"), faqFile[1])).map(({ q, a }) => ({ q: rewriteSpecLinks(q), a: rewriteSpecLinks(extra.faq?.[key]?.[q] ?? stripContentsTab(a)) })).filter(({ a }) => a),
      articles: articles.map(({ slug, title }) => ({ slug, title })),
      patterns: [`samples/${key}/${key}.ksy`, `samples/${key}/${key}.hexpat`],
      imhex: imhex[links[key].topic] ?? [],
      links: references(links[key].links, titles), posters: extra.posters[key] ?? [], home: extra.home[key] ?? [],
    };
  }
  return out;
}
/** The const in faq/index.ts that maps a format to its questions. */
function faqTable() {
  for (const s of source("faq/index.ts").statements) if (ts.isVariableStatement(s)) for (const d of s.declarationList.declarations) if (d.initializer && ts.isObjectLiteralExpression(d.initializer)) return d.name.getText();
  throw new Error("faq/index.ts has no table");
}

if (process.argv[1] && path.resolve(process.argv[1]) === fileURLToPath(import.meta.url)) {
  if (process.argv[2] === "--refs") refs(process.argv[3], process.argv[4]);
  else {
    const text = JSON.stringify(catalogue(), null, 1) + "\n", file = path.join(root, "formats.json"), old = fs.existsSync(file) ? fs.readFileSync(file, "utf8") : "";
    if (process.argv[2] === "--check") { if (old !== text) { console.error("formats.json is out of date: node packages/anatomy/catalogue.mjs"); process.exit(1); } }
    else fs.writeFileSync(file, text);
    const all = Object.values(JSON.parse(text));
    console.log(`${all.length} formats, ${all.reduce((n, f) => n + f.samples.length, 0)} samples, ${all.reduce((n, f) => n + f.faq.length, 0)} questions, ${all.reduce((n, f) => n + f.links.length, 0)} links`);
  }
}
