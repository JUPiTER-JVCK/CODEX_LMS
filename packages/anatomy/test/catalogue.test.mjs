// Checks that need nothing from vendor/ to run: the catalogue is complete, placed once, and in English.
import assert from "node:assert/strict";
import fs from "node:fs";
import path from "node:path";
import { test } from "node:test";
import { fileURLToPath } from "node:url";
import { article, english, here } from "../english.mjs";

const root = path.join(path.dirname(fileURLToPath(import.meta.url)), "..");
const json = (f) => JSON.parse(fs.readFileSync(path.join(root, f), "utf8"));
const formats = json("formats.json"), placement = json("placement.json"), used = json("used.json");

test("96 formats, each with samples, questions, a specification and an article", () => {
  assert.equal(Object.keys(formats).length, 96);
  for (const [id, f] of Object.entries(formats)) {
    assert.ok(f.samples.length >= 3, id + " samples");
    assert.equal(f.samples[0].id, "sample", id + " opens on its main sample");
    assert.equal(new Set(f.samples.map((s) => s.id)).size, f.samples.length, id + " sample ids");
    assert.ok(f.faq.length >= 4, id + " questions");
    assert.ok(f.spec.links.length && f.spec.intro.length, id + " specification");
    assert.ok(f.articles.length, id + " article");
  }
});

test("every format stands on exactly one shelf", () => {
  const all = Object.values(placement).flatMap((s) => Object.values(s.groups).flat());
  assert.deepEqual([...all].sort(), Object.keys(formats).sort());
  assert.equal(new Set(all).size, all.length);
  for (const id of used) assert.ok(formats[id], id);
});

test("every ImHex pattern named for a topic is there", () => {
  for (const list of Object.values(json("imhex.json"))) for (const f of list) assert.ok(fs.existsSync(path.join(root, "imhex", f)), f);
});

test("no Turkish and no website is left in what the reader sees", () => {
  const seen = JSON.stringify(Object.values(formats).map(({ samples, summary, sampleNote, spec, faq }) => [summary, sampleNote, spec.intro, spec.mapped, spec.limits, faq, samples.map((s) => [s.label, s.note])]));
  assert.doesNotMatch(seen.replaceAll("ş.txt", ""), /[ığşĞŞİ]/);      // a file name in one sample, chosen for its letter
  assert.doesNotMatch(seen, /\b[Tt]his (web)?site\b|\bthis project\b/);
});

test("articles read without the website", () => {
  const blog = path.join(root, "vendor/content/blog"), slugs = fs.readdirSync(blog);
  for (const s of slugs) {
    const text = article(fs.readFileSync(path.join(blog, s, "en.md"), "utf8"), formats);
    assert.doesNotMatch(text, /\]\(\/|^---/, s + " has no link into the website");
    assert.doesNotMatch(text, /\b[Tt]his site\b/, s);
    for (const [, k] of text.matchAll(/\(anatomy:([\w-]+)\)/g)) assert.ok(formats[k], s + " links to " + k);
    for (const [, k] of text.matchAll(/\(anatomy-article:([\w-]+)\)/g)) assert.ok(slugs.includes(k), s + " links to " + k);
  }
  assert.equal(article("---\na: b\n---\n\nSee [ZIP](/zip/) and [padding](/glossary/padding/).", formats), "See [ZIP](anatomy:zip) and padding.");
});

test("t(en, tr) becomes its English half, nested templates included", () => {
  assert.equal(english("a.ts", "x(t('Width', 'Genişlik'), 1)"), "x(('Width'), 1)");
  assert.equal(english("a.ts", "t(`${n} of ${t('a', 'b')}`, `${n}`)"), "(`${n} of ${('a')}`)");
  assert.equal(here("In this site’s sample byte 2 is 5C"), "In the sample here byte 2 is 5C");
  assert.equal(here("How can I inspect my own DLL on this site?"), "How can I inspect my own DLL in this lab?");
});
