// Everything that is needed to read a digit. No library, and no browser either, so that it can be tested.
const SIZE = 28;

export function load(json) {
  return json.layers.map(({ weights, bias }) => {
    const [rows, columns] = weights.shape, bytes = Uint8Array.from(atob(weights.data), (c) => c.charCodeAt(0));
    return { rows, columns, bias, weights: Float32Array.from(new Int8Array(bytes.buffer), (w) => w * weights.scale) };
  });
}

// 784 numbers go in, ten probabilities come out.
export function read(layers, pixels) {
  let values = pixels;
  layers.forEach((layer, n) => {
    const next = new Float32Array(layer.rows);
    for (let r = 0; r < layer.rows; r++) {
      let sum = layer.bias[r];
      for (let c = 0; c < layer.columns; c++) sum += layer.weights[r * layer.columns + c] * values[c];
      next[r] = n < layers.length - 1 ? Math.max(0, sum) : sum;
    }
    values = next;
  });
  const top = Math.max(...values), powers = Array.from(values, (v) => Math.exp(v - top)), total = powers.reduce((a, b) => a + b);
  return powers.map((p) => p / total);
}

// Make a drawing look like the pictures the network learned from: 20 pixels high or wide, its centre of gravity in the middle.
export function normalise(ink, width, height) {
  let left = width, right = -1, top = height, bottom = -1, mass = 0, sumX = 0, sumY = 0;
  for (let y = 0; y < height; y++) for (let x = 0; x < width; x++) {
    const v = ink[y * width + x];
    if (v < 0.1) continue;
    left = Math.min(left, x); right = Math.max(right, x); top = Math.min(top, y); bottom = Math.max(bottom, y);
    mass += v; sumX += v * (x + 0.5); sumY += v * (y + 0.5);
  }
  const out = new Float32Array(SIZE * SIZE);
  if (!mass) return out;
  const step = Math.max(right - left + 1, bottom - top + 1) / 20, middleX = sumX / mass, middleY = sumY / mass;
  for (let r = 0; r < SIZE; r++) for (let c = 0; c < SIZE; c++) {
    // every pixel of the small picture is the average of the area it covers in the large one
    const x0 = Math.round(middleX + (c - SIZE / 2) * step), y0 = Math.round(middleY + (r - SIZE / 2) * step), n = Math.max(1, Math.round(step));
    let sum = 0;
    for (let y = y0; y < y0 + n; y++) for (let x = x0; x < x0 + n; x++) if (x >= 0 && x < width && y >= 0 && y < height) sum += ink[y * width + x];
    out[r * SIZE + c] = sum / (n * n);
  }
  return out;
}
