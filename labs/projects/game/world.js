// The rules of the game. No canvas, no keyboard, no clock: everything in this file can be tested without a browser.
export const W = 800, H = 500;
const TURN = 4.2, THRUST = 330, DRAG = 0.7;                       // radians per second, pixels per second squared; DRAG = 0.7 means the ship keeps about half its speed after one second
const SHOT_SPEED = 520, SHOT_LIFE = 0.9, RELOAD = 0.18, SHIELD = 2;
const RADIUS = { 3: 46, 2: 27, 1: 14 }, POINTS = { 3: 20, 2: 50, 1: 100 };

// The world has no edge. Whatever leaves on the right comes back on the left.
export const wrap = (value, size) => ((value % size) + size) % size;

// The distance between two things, the short way round if that is shorter.
export function distance(a, b) {
  const dx = Math.abs(a.x - b.x), dy = Math.abs(a.y - b.y);
  return Math.hypot(Math.min(dx, W - dx), Math.min(dy, H - dy));
}
export const touching = (a, b) => distance(a, b) < a.r + b.r;

function move(thing, dt) {
  thing.x = wrap(thing.x + thing.vx * dt, W);
  thing.y = wrap(thing.y + thing.vy * dt, H);
}

export function newRock(x, y, size, random) {
  const angle = random() * Math.PI * 2, speed = (45 + random() * 45) * (1 + (3 - size) * 0.45);
  return {
    x, y, size, r: RADIUS[size], vx: Math.cos(angle) * speed, vy: Math.sin(angle) * speed, turn: 0, spin: random() * 2 - 1,
    shape: Array.from({ length: 11 }, () => 0.78 + random() * 0.4),       // how far each corner is from the middle
  };
}

const newShip = () => ({ x: W / 2, y: H / 2, vx: 0, vy: 0, r: 11, angle: -Math.PI / 2, reload: 0, shield: SHIELD, thrusting: false });

export function newWorld(random = Math.random) {
  const world = { random, level: 0, score: 0, lives: 3, ship: newShip(), rocks: [], shots: [], events: [] };
  nextLevel(world);
  return world;
}

function nextLevel(world) {
  world.level += 1;
  world.ship.shield = SHIELD;
  for (let i = 0; i < 2 + world.level; i++) {
    let rock;
    do rock = newRock(world.random() * W, world.random() * H, 3, world.random);
    while (distance(rock, world.ship) < 170);                              // not on top of the player
    world.rocks.push(rock);
  }
}

// Move everything on by dt seconds. keys: { left, right, up, fire }
export function step(world, keys, dt) {
  const { ship } = world;
  world.events = [];                                                       // what happened, for sound and sparks
  if (world.lives > 0) {
    ship.angle += ((keys.right ? 1 : 0) - (keys.left ? 1 : 0)) * TURN * dt;
    ship.thrusting = Boolean(keys.up);
    if (keys.up) {
      ship.vx += Math.cos(ship.angle) * THRUST * dt;
      ship.vy += Math.sin(ship.angle) * THRUST * dt;
    }
    const keep = Math.exp(-DRAG * dt);
    ship.vx *= keep;
    ship.vy *= keep;
    ship.reload -= dt;
    ship.shield -= dt;
    move(ship, dt);
    if (keys.fire && ship.reload <= 0) {
      ship.reload = RELOAD;
      world.shots.push({
        x: ship.x + Math.cos(ship.angle) * 14, y: ship.y + Math.sin(ship.angle) * 14, r: 2, life: SHOT_LIFE,
        vx: ship.vx + Math.cos(ship.angle) * SHOT_SPEED, vy: ship.vy + Math.sin(ship.angle) * SHOT_SPEED,
      });
      world.events.push({ kind: "shot", x: ship.x, y: ship.y });
    }
  }
  for (const rock of world.rocks) { move(rock, dt); rock.turn += rock.spin * dt; }
  for (const shot of world.shots) { move(shot, dt); shot.life -= dt; }

  for (const shot of world.shots) {
    const rock = world.rocks.find((r) => !r.gone && touching(shot, r));
    if (!rock) continue;
    shot.life = 0;
    rock.gone = true;
    world.score += POINTS[rock.size];
    world.events.push({ kind: "hit", x: rock.x, y: rock.y, size: rock.size });
    if (rock.size > 1) for (let i = 0; i < 2; i++) world.rocks.push(newRock(rock.x, rock.y, rock.size - 1, world.random));
  }
  world.shots = world.shots.filter((s) => s.life > 0);
  world.rocks = world.rocks.filter((r) => !r.gone);

  if (world.lives > 0 && ship.shield <= 0 && world.rocks.some((r) => touching(ship, r))) {
    world.lives -= 1;
    world.events.push({ kind: "crash", x: ship.x, y: ship.y });
    if (world.lives > 0) world.ship = newShip();
  }
  if (world.lives > 0 && world.rocks.length === 0) nextLevel(world);
  return world;
}
