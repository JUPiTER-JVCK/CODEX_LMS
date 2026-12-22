// node --test
import assert from "node:assert/strict";
import test from "node:test";
import { W, H, distance, newWorld, step, touching, wrap } from "./world.js";

const DT = 1 / 60, NONE = {};
function dice(seed) {                                  // always the same "random" numbers, so that a test can be repeated
  return () => (seed = (seed * 16807) % 2147483647) / 2147483647;
}

const still = (x, y, size, r) => ({ x, y, size, r, vx: 0, vy: 0, turn: 0, spin: 0, shape: [1] });      // a rock that does not move

test("whatever leaves on one side comes back on the other", () => {
  assert.equal(wrap(W + 5, W), 5);
  assert.equal(wrap(-5, W), W - 5);
});

test("the short way round counts", () => {
  assert.equal(distance({ x: 5, y: 100 }, { x: W - 5, y: 100 }), 10);
  assert.ok(touching({ x: 2, y: 2, r: 5 }, { x: W - 2, y: H - 2, r: 5 }));
});

test("without thrust the ship slows down, with thrust it flies where it points", () => {
  const world = newWorld(dice(1));
  world.rocks = [still(0, 0, 1, 1)];
  world.ship.angle = 0;
  for (let i = 0; i < 30; i++) step(world, { up: true }, DT);
  const speed = world.ship.vx;
  assert.ok(speed > 100 && Math.abs(world.ship.vy) < 1e-9);
  for (let i = 0; i < 60; i++) step(world, NONE, DT);
  assert.ok(world.ship.vx < speed * 0.6 && world.ship.vx > 0);
});

test("a hit rock becomes two smaller ones, the smallest disappears", () => {
  const world = newWorld(dice(2)), shot = () => [{ x: 300, y: 100, vx: 0, vy: 0, r: 2, life: 1 }];
  world.rocks = [still(300, 100, 3, 46)];
  world.shots = shot();
  step(world, NONE, DT);
  assert.deepEqual(world.rocks.map((r) => r.size), [2, 2]);
  assert.equal(world.score, 20);
  assert.equal(world.events[0].kind, "hit");
  world.rocks = [still(300, 100, 1, 14), still(700, 400, 3, 46)];
  world.shots = shot();
  step(world, NONE, DT);
  assert.equal(world.rocks.length, 1);
});

test("the shield protects at the start, a crash costs a ship, three end the game", () => {
  const world = newWorld(dice(3));
  const onTop = () => still(world.ship.x, world.ship.y, 3, 40);
  world.rocks = [onTop()];
  step(world, NONE, DT);
  assert.equal(world.lives, 3);
  for (const left of [2, 1, 0]) {
    world.ship.shield = 0;
    world.rocks = [onTop()];
    step(world, NONE, DT);
    assert.equal(world.lives, left);
  }
});

test("ten thousand steps with random keys never break anything", () => {
  const random = dice(4), world = newWorld(random);
  for (let i = 0; i < 10000; i++) {
    step(world, { left: random() < 0.3, right: random() < 0.3, up: random() < 0.4, fire: true }, DT);
    for (const t of [world.ship, ...world.rocks, ...world.shots]) assert.ok(t.x >= 0 && t.x < W && t.y >= 0 && t.y < H);
    if (world.lives === 0) world.lives = 3;
  }
  assert.ok(world.level > 3, "level " + world.level);
});
