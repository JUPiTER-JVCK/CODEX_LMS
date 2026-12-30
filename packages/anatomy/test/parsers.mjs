// Runs the bundled parsers on every sample.
// usage: npm run test:parsers -w @codex/anatomy
import assert from "node:assert/strict";
import { execFileSync } from "node:child_process";
import fs from "node:fs";
import os from "node:os";
import path from "node:path";
import { after, test } from "node:test";
import { fileURLToPath } from "node:url";
import { gunzipSync } from "node:zlib";

const root = path.join(path.dirname(fileURLToPath(import.meta.url)), "..");
const out = fs.mkdtempSync(path.join(os.tmpdir(), "anatomy-"));
after(() => fs.rmSync(out, { recursive: true, force: true }));
execFileSync(process.execPath, ["build.mjs"], { cwd: root, env: { ...process.env, ANATOMY_ALL: "1", ANATOMY_OUT: out } });
const unzip = (f) => gunzipSync(fs.readFileSync(path.join(out, f))).toString("utf8");
const data = JSON.parse(unzip("sheets-data.json.gz")).formats;
new Function(unzip("sheets.js.gz"))();
const { open, checksumWidth, fixBytePlurals } = globalThis.__anatomy;
const brokenText = /\b(?:undefined|NaN)\b|\[object\b/;
const singularPluralByte = /(?<!\ba\s)\b(?!1\b)\d+(?:,\d+)* byte\b/;

for (const [id, f] of Object.entries(data)) test(id, () => {
  for (const s of f.samples) {
    const raw = new Uint8Array(Buffer.from(s.b64, "base64"));
    const { model: m, bytes, faults } = s.model
      ? { model: s.model, bytes: raw, faults: { summary: "", findings: [] } }
      : open(raw);
    const where = id + "/" + s.id;
    if (f.own) assert.ok(m.fmt, where + " names its format");
    else assert.equal(m.fmt, f.name, where + " is recognised");
    let end = 0;
    for (const x of m.fields) {
      assert.equal(x.o, end, where + " has no hole");
      assert.ok(x.n > 0);
      end = x.o + x.n;
      assert.doesNotMatch(x.name ?? "", singularPluralByte, where + " field name plural");
      assert.doesNotMatch(x.val ?? "", singularPluralByte, where + " field val plural");
      assert.doesNotMatch(x.desc ?? "", singularPluralByte, where + " field desc plural");
      if (x.k === "chk" && x.val && x.val.includes("0x") && !(id === "cpio" && x.name === "Data sum") && !(id === "hex" && x.name === "Checksum")) {
        const expected = checksumWidth(x.name ?? "", x.desc ?? "", x.n);
        for (const [, hex] of x.val.matchAll(/\b0x([0-9a-fA-F]+)\b/g)) {
          assert.ok(hex.length >= expected, `${where} checksum ${x.name} (${x.n} bytes): 0x${hex} has fewer than ${expected} digits`);
        }
      }
    }
    assert.equal(end, bytes.length, where + " is covered to the end");
    for (const group of m.groups) {
      assert.doesNotMatch(group.name, brokenText, where + " group name");
      assert.doesNotMatch(group.name, singularPluralByte, where + " group name plural");
    }
    assert.doesNotMatch(faults.summary ?? "", singularPluralByte, where + " fault summary plural");
    for (const fault of faults.findings ?? []) {
      assert.doesNotMatch(fault.title ?? "", singularPluralByte, where + " fault title plural");
      assert.doesNotMatch(fault.detail ?? "", singularPluralByte, where + " fault detail plural");
    }
    for (const { say } of m.tour ?? []) {
      let prose = say;
      // LC_DYSYMTAB counts undefined symbols; DICOM uses FFFFFFFF for an undefined length.
      if (id === "macho" && prose.includes("LC_DYSYMTAB")) {
        prose = prose.replace(/\band \d+ undefined\.$/, "");
      }
      if (id === "dicom") {
        prose = prose.replace("has undefined length (FFFFFFFF)", "");
      }
      assert.doesNotMatch(prose, brokenText, where + " tour step");
      assert.doesNotMatch(prose, singularPluralByte, where + " tour plural");
    }
  }
});

test("byte plurals preserve 1 byte and hyphenated adjectives", () => {
  assert.equal(fixBytePlurals("209 byte"), "209 bytes");
  assert.equal(fixBytePlurals("0 byte"), "0 bytes");
  assert.equal(fixBytePlurals("1 byte"), "1 byte");
  assert.equal(fixBytePlurals("16-byte header"), "16-byte header");
  assert.equal(fixBytePlurals("16000 byte/s"), "16000 bytes/s");
  assert.equal(fixBytePlurals("ended by a 0 byte"), "ended by a 0 byte");
});

test("checksum width rules cover CRC-8/16/24/32/64, Adler-32, and multi-byte/flag fields", () => {
  assert.equal(checksumWidth("CRC-8", "", 1), 2);
  assert.equal(checksumWidth("CRC-16", "", 2), 4);
  assert.equal(checksumWidth("CRC-24", "", 3), 6);
  assert.equal(checksumWidth("CRC-32", "", 4), 8);
  assert.equal(checksumWidth("Adler-32", "", 4), 8);
  assert.equal(checksumWidth("CRC-64", "", 8), 16);
  assert.equal(checksumWidth("CRC-32 values", "", 5), 8);
  assert.equal(checksumWidth("CRC-32 values", "", 9), 8);
  assert.equal(checksumWidth("e_csum", "", 2), 4);
  assert.equal(checksumWidth("CheckSum", "", 4), 8);
  assert.equal(checksumWidth("Tag checksum", "", 1), 2);
  assert.equal(checksumWidth("Header CRC", "", 3), 6);

  // Patch the 7-Zip copy sample's 5-byte CRC-32 values field (1 flag byte + 4-byte LE CRC) to have leading zeros (0x00123456).
  const copySample = data.sevenzip.samples.find((s) => s.id === "copy");
  const raw = new Uint8Array(Buffer.from(copySample.b64, "base64"));
  const before = open(raw);
  const crcField = before.model.fields.find((x) => x.name === "CRC-32 values" && x.n === 5);
  assert.ok(crcField, "sevenzip copy sample has 5-byte CRC-32 values field");
  const patched = raw.slice();
  patched[crcField.o + 1] = 0x56;
  patched[crcField.o + 2] = 0x34;
  patched[crcField.o + 3] = 0x12;
  patched[crcField.o + 4] = 0x00;
  const afterPatch = open(patched);
  const paddedField = afterPatch.model.fields.find((x) => x.name === "CRC-32 values" && x.n === 5);
  assert.equal(paddedField.val, "0x00123456");
});
