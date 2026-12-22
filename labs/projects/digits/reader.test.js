// node --test
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import test from "node:test";
import { load, normalise, read } from "./reader.js";

const json = (name) => JSON.parse(readFileSync(new URL(name, import.meta.url)));
const layers = load(json("weights.json")), examples = json("examples.json");
const pixelsOf = (e) => Float32Array.from(Buffer.from(e.pixels, "base64"), (v) => v / 255);
const best = (p) => p.indexOf(Math.max(...p));

test("the page says the same as Python, picture by picture", () => {
  for (const e of examples) assert.equal(best(read(layers, pixelsOf(e))), e.says);
});

test("ten probabilities that add up to one", () => {
  const p = read(layers, pixelsOf(examples[0]));
  assert.equal(p.length, 10);
  assert.ok(Math.abs(p.reduce((a, b) => a + b) - 1) < 1e-6);
});

test("large, small, in a corner: the network always sees the same picture", () => {
  const drawing = (scale, dx, dy) => {                       // a seven, drawn into 280 x 280 points
    const ink = new Float32Array(280 * 280);
    const dot = (x, y) => { for (let v = -8 * scale; v <= 8 * scale; v++) for (let u = -8 * scale; u <= 8 * scale; u++) if (u * u + v * v < 64 * scale * scale) ink[Math.round(y + v) * 280 + Math.round(x + u)] = 1; };
    for (let t = 0; t <= 1; t += 0.01) { dot(dx + (60 + 70 * t) * scale, dy + 40 * scale); dot(dx + (130 - 45 * t) * scale, dy + (40 + 110 * t) * scale); }
    return ink;
  };
  const reference = normalise(drawing(1, 40, 40), 280, 280);
  for (const [scale, dx, dy] of [[1, 90, 90], [1.5, 0, 0], [0.6, 180, 10]]) {
    const other = normalise(drawing(scale, dx, dy), 280, 280);
    const difference = reference.reduce((s, v, i) => s + Math.abs(v - other[i]), 0) / reference.reduce((s, v) => s + v, 0);
    assert.ok(difference < 0.2, `scale ${scale}: ${difference.toFixed(2)}`);
    assert.equal(best(read(layers, other)), 7);
  }
});

test("an empty sheet does not break anything", () => {
  assert.equal(normalise(new Float32Array(100), 10, 10).some((v) => v), false);
});
