// Checks that need nothing from vendor/ to run: the catalogue is complete, placed once, and in English.
import assert from "node:assert/strict";
import fs from "node:fs";
import path from "node:path";
import { test } from "node:test";
import { fileURLToPath } from "node:url";
import { article, english, here } from "../english.mjs";
import { referenceKey } from "../references.mjs";

const root = path.join(path.dirname(fileURLToPath(import.meta.url)), "..");
const json = (f) => JSON.parse(fs.readFileSync(path.join(root, f), "utf8"));
const formats = json("formats.json"), placement = json("placement.json"), used = json("used.json"), extra = json("extra.json");

test("96 formats, each with samples, questions and a specification", () => {
  assert.equal(Object.keys(formats).length, 96);
  for (const [id, f] of Object.entries(formats)) {
    assert.ok(f.samples.length >= 3, id + " samples");
    assert.equal(f.samples[0].id, "sample", id + " opens on its main sample");
    assert.equal(new Set(f.samples.map((s) => s.id)).size, f.samples.length, id + " sample ids");
    assert.ok(f.faq.length >= 4, id + " questions");
    assert.ok(f.spec.links.length && f.spec.intro.length, id + " specification");
    assert.ok(Array.isArray(f.articles), id + " articles list");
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

test("every reference has a readable title, its site and a unique page", () => {
  for (const [id, format] of Object.entries(formats)) {
    const keys = new Set();
    for (const [title, url, site] of format.links) {
      assert.ok(title && site, id);
      assert.doesNotMatch(title, /\.(?:hexpat|ksy|md|txt|hx|cs|h|c|cpp)`?$/i, id);
      assert.equal(site, new URL(url).hostname.replace(/^www\./, ""));
      const key = referenceKey(url);
      assert.ok(!keys.has(key), id + " repeats " + key);
      keys.add(key);
    }
  }
  assert.equal(formats.aac.links.length, 4);
  assert.ok(formats.aac.links.some(([t, u]) => u.includes("juejin.cn") && t.includes("(in Chinese)")));
  assert.ok(formats.rar.links.some(([t, u]) => u.includes("old-dos.ru") && t.includes("(in Russian)")));
  assert.equal(referenceKey("https://wiki.multimedia.cx/index.php?title=ADTS"),
    referenceKey("https://wiki.multimedia.cx/index.php/ADTS#Header"));
  assert.equal(referenceKey("http://www.rfc-editor.org/rfc/rfc7845/#section-5.1"),
    referenceKey("https://rfc-editor.org/rfc/rfc7845?utm_source=example#section-5.2"));
  assert.notEqual(referenceKey("https://mp4ra.org/#/atoms"), referenceKey("https://mp4ra.org/#/brands"));
});

test("the format-focused reading leads, general articles stay out of single sheets, and passing mentions are excluded", () => {
  const general = new Set(extra.articles.supplementary);
  assert.equal(general.size, 7);
  for (const [id, f] of Object.entries(formats)) {
    for (const a of f.articles) {
      assert.ok(!general.has(a.slug), `${id} should not carry general article ${a.slug}`);
    }
  }
  assert.equal(formats.aac.articles[0].slug, "inside-an-aac-file");
  assert.equal(formats.heic.articles[0].slug, "inside-a-heic-photo");
  assert.equal(formats.aiff.articles[0].slug, "aiff-caf-and-rf64-audio-files");
  assert.equal(formats.caf.articles[0].slug, "aiff-caf-and-rf64-audio-files");
  assert.equal(formats.rf64.articles[0].slug, "aiff-caf-and-rf64-audio-files");
  assert.equal(formats.mp3.articles.length, 0);
  assert.ok(!formats.wav.articles.some(a => a.slug === "minecraft-nbt-warcraft-pud-and-heroes-bmp"));
  assert.ok(!formats.wav.articles.some(a => a.slug === "magic-numbers"));
  assert.ok(formats.aac.spec.limits.some(line => line.includes("individual header bits")));
  assert.ok(!formats.aac.spec.limits.some(line => line.includes("not per bit")));
});

test("articles read without the website", () => {
  const blog = path.join(root, "vendor/content/blog"), slugs = fs.readdirSync(blog);
  const general = extra.articles?.supplementary ?? [];
  const bundled = new Set([...used.flatMap((id) => formats[id].articles.map((a) => a.slug)), ...general]);
  for (const s of slugs) {
    const text = article(fs.readFileSync(path.join(blog, s, "en.md"), "utf8"), formats, bundled);
    assert.doesNotMatch(text, /\]\(\/|^---/, s + " has no link into the website");
    assert.doesNotMatch(text, /\]\(#/, s + " has no raw # fragment link");
    assert.doesNotMatch(text, /\b(?:the|this) site\b/i, s);
    for (const [, k] of text.matchAll(/\(anatomy:([\w-]+)\)/g)) assert.ok(formats[k], s + " links to " + k);
    for (const [, k] of text.matchAll(/\(anatomy-article:([\w-]+)\)/g)) assert.ok(bundled.has(k), s + " links to unbundled article " + k);
  }
  assert.equal(article("---\na: b\n---\n\nSee [ZIP](/zip/) and [padding](/glossary/padding/).", formats), "See [ZIP](anatomy:zip) and padding.");
});

test("every internal link in every sheet resolves to a real format or bundled article", () => {
  const general = extra.articles?.supplementary ?? [];
  const bundled = new Set([...used.flatMap((id) => formats[id].articles.map((a) => a.slug)), ...general]);
  for (const [id, f] of Object.entries(formats)) {
    const texts = [f.summary ?? "", f.sampleNote ?? "", ...(f.spec?.intro ?? []), ...(f.spec?.mapped ?? []), ...(f.spec?.limits ?? []),
      ...(f.faq ?? []).flatMap((qa) => [qa.q ?? "", qa.a ?? ""])];
    for (const text of texts) {
      for (const [, url] of text.matchAll(/\[[^\]]*\]\(([^)]+)\)/g)) {
        if (/^https?:\/\//i.test(url)) continue;
        if (url.startsWith("anatomy:")) {
          const target = url.slice(8);
          assert.ok(formats[target], `${id} links to unknown format ${target}`);
        } else if (url.startsWith("anatomy-article:")) {
          const target = url.slice(16);
          assert.ok(bundled.has(target), `${id} links to unbundled article ${target}`);
        } else {
          assert.fail(`${id} has non-external, non-anatomy link: ${url}`);
        }
      }
    }
  }
  assert.match(formats.wav.spec.limits.join(" "), /anatomy:rf64/);
  assert.match(formats.rf64.spec.mapped.join(" "), /anatomy:wav/);
  assert.match(formats.jpeg.spec.mapped.join(" "), /anatomy:tiff/);
  assert.match(formats.avif.spec.mapped.join(" "), /anatomy:heic/);
  assert.match(formats.iso.spec.limits.join(" "), /anatomy:udf/);
  assert.match(formats.nbt.spec.limits.join(" "), /anatomy:mca/);
});

test("t(en, tr) becomes its English half, nested templates included", () => {
  assert.equal(english("a.ts", "x(t('Width', 'Genişlik'), 1)"), "x(('Width'), 1)");
  assert.equal(english("a.ts", "t(`${n} of ${t('a', 'b')}`, `${n}`)"), "(`${n} of ${('a')}`)");
  assert.equal(here("In this site’s sample byte 2 is 5C"), "In the sample here byte 2 is 5C");
  assert.equal(here("How can I inspect my own DLL on this site?"), "How can I inspect my own DLL in this lab?");
});
