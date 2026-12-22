import { load, normalise, read } from "./reader.js";

const paper = document.querySelector("#paper"), pen = paper.getContext("2d", { willReadFrequently: true });
const small = document.querySelector("#small"), bars = document.querySelector("#bars"), answer = document.querySelector("#answer");
const layers = load(await (await fetch("weights.json")).json());
let last = null;

bars.innerHTML = Array.from({ length: 10 }, (_, d) => `<li><span>${d}</span><meter max="1" value="0" aria-label="${d}"></meter></li>`).join("");

function clear() {
  pen.fillStyle = "#000";
  pen.fillRect(0, 0, paper.width, paper.height);
  look();
}

function look() {
  const { width, height } = paper, data = pen.getImageData(0, 0, width, height).data;
  const ink = Float32Array.from({ length: width * height }, (_, i) => data[i * 4] / 255);
  const pixels = normalise(ink, width, height), empty = !pixels.some((v) => v > 0.1);
  const picture = new ImageData(28, 28);
  pixels.forEach((v, i) => { picture.data.fill(v * 255, i * 4, i * 4 + 3); picture.data[i * 4 + 3] = 255; });
  small.getContext("2d").putImageData(picture, 0, 0);
  const chances = empty ? Array(10).fill(0) : read(layers, pixels), best = chances.indexOf(Math.max(...chances));
  bars.querySelectorAll("meter").forEach((m, d) => { m.value = chances[d]; });
  answer.textContent = empty ? "Draw a digit." : chances[best] > 0.6 ? `That is a ${best}.` : `Perhaps a ${best}? I am not sure.`;
}

function at(event) {
  const box = paper.getBoundingClientRect();
  return [(event.clientX - box.left) / box.width * paper.width, (event.clientY - box.top) / box.height * paper.height];
}
paper.addEventListener("pointerdown", (event) => { paper.setPointerCapture(event.pointerId); last = at(event); draw(event); });
paper.addEventListener("pointermove", (event) => { if (last) draw(event); });
paper.addEventListener("pointerup", () => { last = null; });
function draw(event) {
  const now = at(event);
  pen.strokeStyle = "#fff";
  pen.lineWidth = 22;
  pen.lineCap = pen.lineJoin = "round";
  pen.beginPath();
  pen.moveTo(...last);
  pen.lineTo(...now);
  pen.stroke();
  last = now;
  look();
}
document.querySelector("#clear").addEventListener("click", clear);
clear();
