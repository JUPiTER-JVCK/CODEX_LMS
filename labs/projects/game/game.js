// Everything that needs a browser: drawing, keys, sound and the clock.
import { W, H, newWorld, step } from "./world.js";

const canvas = document.querySelector("#sky"), pen = canvas.getContext("2d");
const scoreBox = document.querySelector("#score"), message = document.querySelector("#message");
const calm = matchMedia("(prefers-reduced-motion: reduce)").matches;
const KEYS = { ArrowLeft: "left", a: "left", ArrowRight: "right", d: "right", ArrowUp: "up", w: "up", " ": "fire" };
const stars = Array.from({ length: 90 }, () => ({ x: Math.random() * W, y: Math.random() * H, depth: 0.2 + Math.random() * 0.8 }));

let world = newWorld(), keys = {}, sparks = [], running = false, shake = 0;
let best = Number(localStorage.getItem("drift-best") || 0);

/* ---- sound: no files, only an oscillator that slides from one pitch to another ---- */
let audio;
function beep(from, to, seconds, volume = 0.04, shape = "square") {
  if (!audio) return;
  const tone = audio.createOscillator(), gain = audio.createGain(), now = audio.currentTime;
  tone.type = shape;
  tone.frequency.setValueAtTime(from, now);
  tone.frequency.exponentialRampToValueAtTime(to, now + seconds);
  gain.gain.setValueAtTime(volume, now);
  gain.gain.exponentialRampToValueAtTime(0.0001, now + seconds);
  tone.connect(gain).connect(audio.destination);
  tone.start(now);
  tone.stop(now + seconds);
}
const SOUND = {
  shot: () => beep(900, 220, 0.1, 0.025),
  hit: (event) => beep(120 + 60 * (3 - event.size), 40, 0.25, 0.08, "sawtooth"),
  crash: () => beep(220, 30, 0.9, 0.12, "sawtooth"),
};

/* ---- drawing ---- */
function outline(points, colour, close = true) {
  pen.beginPath();
  points.forEach(([x, y], i) => (i ? pen.lineTo(x, y) : pen.moveTo(x, y)));
  if (close) pen.closePath();
  pen.strokeStyle = pen.shadowColor = colour;
  pen.stroke();
}
function at(thing, angle, draw) {                       // draw in the thing's own coordinates
  for (const dx of [-W, 0, W]) for (const dy of [-H, 0, H]) {      // and once more on the far side if it hangs over the edge
    if (Math.abs(thing.x + dx - W / 2) > W / 2 + 60 || Math.abs(thing.y + dy - H / 2) > H / 2 + 60) continue;
    pen.save();
    pen.translate(thing.x + dx, thing.y + dy);
    pen.rotate(angle);
    draw();
    pen.restore();
  }
}
function draw() {
  pen.setTransform(canvas.width / W, 0, 0, canvas.height / H, 0, 0);
  pen.shadowBlur = 0;
  pen.fillStyle = "#0b1020";
  pen.fillRect(0, 0, W, H);
  for (const s of stars) {                              // near stars move faster than far ones
    pen.fillStyle = `rgba(200,215,255,${s.depth * 0.7})`;
    const x = calm ? s.x : (((s.x - world.ship.x * s.depth * 0.12) % W) + W) % W;
    pen.fillRect(x, s.y, s.depth * 2, s.depth * 2);
  }
  if (shake > 0 && !calm) pen.translate((Math.random() - 0.5) * shake, (Math.random() - 0.5) * shake);
  pen.lineWidth = 2;
  pen.lineJoin = "round";
  pen.shadowBlur = 10;
  for (const rock of world.rocks) at(rock, rock.turn, () => {
    outline(rock.shape.map((far, i) => {
      const a = (i / rock.shape.length) * Math.PI * 2;
      return [Math.cos(a) * rock.r * far, Math.sin(a) * rock.r * far];
    }), "#8fb4ff");
  });
  for (const shot of world.shots) at(shot, Math.atan2(shot.vy, shot.vx), () => outline([[-5, 0], [4, 0]], "#ffe28a", false));
  const { ship } = world;
  if (world.lives > 0) at(ship, ship.angle, () => {
    outline([[15, 0], [-10, 9], [-6, 0], [-10, -9]], "#7df0c5");
    if (ship.thrusting) outline([[-8, 4], [-16 - Math.random() * 8, 0], [-8, -4]], "#ffb06b", false);
    if (ship.shield > 0) { pen.globalAlpha = Math.min(1, ship.shield); pen.beginPath(); pen.arc(0, 0, 21, 0, Math.PI * 2); pen.stroke(); }
  });
  for (const p of sparks) { pen.globalAlpha = p.life; pen.fillStyle = p.colour; pen.fillRect(p.x, p.y, 2.5, 2.5); }
  pen.globalAlpha = 1;
}

/* ---- the clock: the rules always move on by exactly 1/60 s, however fast the screen is ---- */
const DT = 1 / 60;
let before = 0, owed = 0;
function frame(now) {
  if (!running) return;
  owed += Math.min(0.1, (now - before) / 1000);         // after a pause do not try to catch up on everything
  before = now;
  while (owed >= DT) {
    step(world, keys, DT);
    owed -= DT;
    shake *= 0.9;
    for (const event of world.events) {
      SOUND[event.kind](event);
      if (event.kind === "shot") continue;
      if (event.kind === "crash") shake = 14;
      for (let i = 0; i < (calm ? 4 : event.kind === "crash" ? 40 : 14); i++) {
        const a = Math.random() * Math.PI * 2, speed = Math.random() * 130;
        sparks.push({ x: event.x, y: event.y, vx: Math.cos(a) * speed, vy: Math.sin(a) * speed, life: 1, colour: event.kind === "crash" ? "#ffb06b" : "#8fb4ff" });
      }
    }
    for (const p of sparks) { p.x += p.vx * DT; p.y += p.vy * DT; p.life -= DT * 1.6; }
    sparks = sparks.filter((p) => p.life > 0);
  }
  best = Math.max(best, world.score);
  scoreBox.textContent = `Score ${world.score}   Best ${best}   Level ${world.level}   Ships ${"▲".repeat(world.lives) || "none"}`;
  draw();
  if (world.lives > 0 || sparks.length) requestAnimationFrame(frame);
  else {
    localStorage.setItem("drift-best", best);
    running = false;
    say(`Game over with ${world.score} points. Press Enter or tap to play again.`);
  }
}

function say(text) { message.textContent = text; message.hidden = !text; }
function start() {
  if (running) return;
  if (world.lives === 0) world = newWorld();
  audio ??= window.AudioContext ? new AudioContext() : null;       // browsers allow sound only after a key or a click
  running = true;
  before = performance.now();
  owed = 0;
  say("");
  requestAnimationFrame(frame);
}
function pause() { if (running) { running = false; keys = {}; say("Paused. Press Enter or tap to go on."); } }

/* ---- keys, buttons, leaving the page ---- */
addEventListener("keydown", (event) => {
  if (event.key === "Enter") start();
  if (event.key === "Escape" || event.key === "p") pause();
  const name = KEYS[event.key];
  if (name && running) { keys[name] = true; event.preventDefault(); }          // or the page would scroll
});
addEventListener("keyup", (event) => { if (KEYS[event.key]) keys[KEYS[event.key]] = false; });
for (const button of document.querySelectorAll("[data-key]")) {
  const set = (down) => (event) => { event.preventDefault(); keys[button.dataset.key] = down; };
  button.addEventListener("pointerdown", set(true));
  for (const kind of ["pointerup", "pointerleave", "pointercancel"]) button.addEventListener(kind, set(false));
}
canvas.addEventListener("click", start);
addEventListener("blur", pause);
canvas.width = W * Math.min(2, devicePixelRatio || 1);
canvas.height = H * Math.min(2, devicePixelRatio || 1);
draw();
say("Arrow keys or A, D, W to steer, space to fire. Click here or press Enter to start.");
