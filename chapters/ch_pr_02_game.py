from buildkit import *

blocks = [
    P('A small ship, drifting rocks, and no brakes. At the end of this project you will have written a complete game in six files. The rules and the drawing are world.js and game.js, 244 lines together, no library, no pictures, no sound files. It runs in every browser, on a phone as well. Play it first. Then we take it apart.'),
    PLAY('game', ['world.js', 'game.js'], 'Drift: the finished game, and its code', 560),
    P('The editors above contain the real files. Change something and press **Run**. Set `THRUST` to 900, or let a large rock break into five. If you spoil it, press **Reset**.'),
    TABLE(['You need', 'Details'], [
        ['Time', 'about two evenings'],
        ['Chapters', '[JavaScript Fundamentals](#js-basics), [JavaScript Data](#js-data), [JavaScript in Depth](#js-deeper), [The DOM](#dom); helpful: [Objects and Classes](#code-objects)'],
        ['Tools', 'a browser, an editor, Node.js for the tests'],
        ['You practise', 'vectors, the game loop, separating rules from drawing, testing'],
    ]),
    KIT('game', 'Six files. Save them if you want to compare with your own, but type the important parts yourself: that is where the learning is.', 'Drift'),
    H2('Rules and drawing: two files, the most important decision', 'split'),
    P('`world.js` contains the **rules**: where everything is, how it moves, what happens when two things touch. It knows nothing of screens and keys. `game.js` contains the rest: it draws, listens and makes noise.'),
    P('Why the trouble? Because you can test rules on their own. You can run ten thousand steps in a tenth of a second and check that nothing ever leaves the world. And because you can exchange one half: a different look, a second player, a computer that plays by itself.'),
    ASCII('''
      keys ──▶ { left, up, fire } ──┐
                                    ▼
      clock ──▶  1/60 s  ──▶  step(world, keys, dt)  ──▶  world  ──▶  draw
                                                     └──▶ events ──▶  sound, sparks
    '''),
    H2('A position, a speed, and nothing else', 'motion'),
    P('Every thing in the game has a place `x, y` and a speed `vx, vy` in pixels per second. After a short time `dt` it is a little further on. That is the whole of physics here.'),
    SRC('game', 'world.js', 'export const wrap', '}', 'world.js (part): a world without edges'),
    P('The remainder `%` sends whatever leaves on the right back in on the left. In JavaScript the remainder of a negative number is negative, hence the detour of adding `size` once. The **distance** is trickier. A rock at the left edge and a ship at the right edge are neighbours, although their numbers are far apart. So for each direction the shorter way counts.'),
    EX('prgame-ex-distance', 'The short way round', 'js',
       'Write `distance(a, b, width, height)` for two points in a world without edges. For each direction take the smaller of the direct way and the way across the edge, then use `Math.hypot`.',
       '''
       function distance(a, b, width, height) {
         const dx = Math.abs(a.x - b.x), dy = Math.abs(a.y - b.y);
         return Math.hypot(Math.min(dx, width - dx), Math.min(dy, height - dy));
       }
       ''',
       hints=['If the direct way is `dx`, the other way round is `width - dx`.'],
       starter='function distance(a, b, width, height) {\n  return Math.hypot(a.x - b.x, a.y - b.y);\n}',
       check='assert(distance({x: 0, y: 0}, {x: 3, y: 4}, 100, 100) === 5, "a direct way");\nassert(distance({x: 2, y: 50}, {x: 98, y: 50}, 100, 100) === 4, "across the left edge");\nassert(distance({x: 1, y: 1}, {x: 97, y: 98}, 100, 100) === 5, "across a corner");\nassert(distance({x: 0, y: 0}, {x: 50, y: 0}, 100, 80) === 50);',
       why='The world is a doughnut: what leaves on the right comes in on the left. If you measured only the direct way, a rock at the edge would pass through the ship without touching it, in one of a hundred cases. That is the kind of mistake nobody can reproduce.'),
    H2('Thrust', 'thrust'),
    P('The ship does not fly where it points. It flies on, and the engine **changes** its speed in the direction of the nose. Sine and cosine turn an angle into a direction: `cos` is the share to the right, `sin` the share downwards.'),
    SRC('game', 'world.js', 'ship.angle += ((keys.right', 'move(ship, dt);', 'world.js (part): steering'),
    P('`keep` makes the ship slower by the same proportion in the same time, however the time is divided. If you simply wrote `vx *= 0.99` per picture, the game would be harder on a fast screen than on a slow one. Such mistakes are found only by players with different hardware from yours.'),
    H2('Hits', 'hits'),
    P('Rocks look jagged, but for the calculation they are circles. Two circles touch if the distance between their centres is smaller than the sum of their radii. Players do not notice the inaccuracy, and it is thousands of times quicker than comparing outlines.'),
    SRC('game', 'world.js', 'for (const shot of world.shots) {', 'world.rocks = world.rocks.filter', 'world.js (part): shots and rocks'),
    P('Two details. A hit rock is first marked with `gone` and removed after the loop, because taking things out of a list while you walk through it makes you skip others. And the rules do not make a sound themselves. They write down what happened in `events`. The other file decides what that sounds like.'),
    H2('The game loop: a clock with a fixed step', 'clock'),
    P('Browsers ask for a new picture 60, 120 or 144 times a second, and sometimes far less often, if the machine is busy. The rules must not depend on that. So real time is collected and spent in portions of exactly one sixtieth of a second.'),
    SRC('game', 'game.js', 'const DT = 1 / 60;', 'shake *= 0.9;', 'game.js (part): the clock'),
    P('The `Math.min(0.1, …)` is for the case that somebody switches to another tab for an hour. Without it, the game would try to make up for 216,000 steps on return.'),
    H2('Drawing', 'drawing'),
    P('A canvas knows only simple commands: move the pen, draw a line, change the colour. The trick for everything that turns is to move and turn the **paper** first and then draw as if the thing were lying straight at the origin.'),
    SRC('game', 'game.js', 'function at(thing, angle, draw)', '    pen.restore();', 'game.js (part): the paper is moved, not the thing'),
    P('The double loop draws a thing that hangs over the edge a second time on the opposite side. Watch a large rock leave the picture above: without this it would jump.'),
    H2('Sound from nothing', 'sound'),
    P('An oscillator produces a tone. Let it slide quickly from high to low, and you hear a shot. Let a rough one slide slowly, and it is an explosion. Early games had nothing else.'),
    SRC('game', 'game.js', 'function beep', '};', 'game.js (part): three noises'),
    P('Browsers allow sound only after a click or a key. That is why the audio context is created in `start()` and not at the beginning.'),
    H2('For everybody', 'everybody'),
    TABLE(['Consideration', 'How the game deals with it'], [
        ['No keyboard', 'Four buttons appear on devices with a touch screen (`@media (pointer: coarse)`).'],
        ['Motion makes some people ill', 'If the system says `prefers-reduced-motion`, there is no shaking, there are few sparks, and the stars stand still. [CSS](#css/motion) shows the media query.'],
        ['Keys belong to the page', 'Arrow keys and space scroll. So they are taken over only while the game is running.'],
        ['Somebody looks away', 'Losing the focus pauses the game.'],
    ]),
    H2('Test it', 'tests'),
    P('The most interesting test plays by itself: ten thousand steps with random keys, and after each one a check that nothing is outside. The random numbers come from a small formula with a fixed start. So a failing test fails again in exactly the same way. `node --test` is the test runner of Node, explained in [Building Servers with Node](#node-servers/testing).'),
    SRC('game', 'world.test.js', 'test("ten thousand steps', None, 'world.test.js (part)'),
    TERM('''
    $ node --test
    ✔ whatever leaves on one side comes back on the other
    ✔ the short way round counts
    ✔ without thrust the ship slows down, with thrust it flies where it points
    ✔ a hit rock becomes two smaller ones, the smallest disappears
    ✔ the shield protects at the start, a crash costs a ship, three end the game
    ✔ ten thousand steps with random keys never break anything
    ℹ pass 6
    '''),
    H2('Build it', 'build'),
    PROJECT('prgame-project', 'Drift, step by step', 'intermediate', 180, ['JavaScript', 'canvas', 'vectors', 'testing'],
            H3('An empty sky'), P('Create `index.html` with a canvas and start a local server with `python3 -m http.server --bind 127.0.0.1`. Modules do not load from a double-clicked file, as [JavaScript in Depth](#js-deeper/modules) explains. Paint the background and ninety stars.'),
            H3('A ship that drifts'), P('Write `wrap`, `move` and the steering in `world.js`. Draw a triangle. Fly for a while. If it feels too heavy or too quick, change `THRUST` and `DRAG`. This feeling is worth more than any effect.'),
            H3('Rocks'), P('Write `newRock` with a random outline. Let three of them drift. Draw them twice at the edge.'),
            H3('Shots and hits'), P('Write `touching`. Let rocks break in two. Then write the first test for it.'),
            H3('Rules'), P('Three ships, a shield at the start, a new level when all rocks are gone, a score, the best result in `localStorage`.'),
            H3('Sound and sparks'), P('Collect events in the rules and turn them into noise and particles outside.'),
            H3('Give it to somebody'), P('Put it on the internet as in [Ship It](#pr-ship) and watch somebody play without explaining anything. Write down where they hesitate. Repair the three worst places.')),
    H2('Make it yours', 'yours'),
    UL('**An enemy** that flies across the screen and shoots roughly at the ship. How well may it aim, so that it is still fun?',
       '**A black hole** in the middle that attracts everything. One line of physics, a completely different game.',
       '**Two players** on one keyboard, or each on their own device, with the server from [Chat from Scratch](#pr-chat).',
       '**A player made of code**: a function that looks at the world and returns keys. Let it play a thousand games overnight and improve its numbers by chance. That is the principle of evolution, and the rules in their own file make it possible.'),
    H2('Practice', 'practice'),
    CHECK('prgame-check', 'Check your understanding',
          Q('Why does the game advance in fixed portions of 1/60 s?', [('So that it behaves the same on every screen', True), ('Because browsers cannot do otherwise', False)], 'Drawing may happen at any rate. The rules must not notice.'),
          Q('Why are the random numbers in the tests not random?', [('So that a failure can be repeated', True), ('Because random numbers are slow', False)], 'A test that fails only sometimes is nearly worthless.'),
          Q('What is gained by collecting events in a list?', [('The rules stay free of sound and pictures and can be tested', True), ('It saves memory', False)], 'And you can add effects without touching the rules.')),
    H2('Key terms and what comes next', 'glossary-and-next-steps'),
    P('The best free book on what comes next is [Game Programming Patterns](https://gameprogrammingpatterns.com/) by Robert Nystrom. The documentation of the [Canvas API](https://developer.mozilla.org/en-US/docs/Web/API/Canvas_API) lists every command. Next project: [A DNS Server That Says No](#pr-dns).'),
]

CHAPTER = chapter('pr-game', 'B02: A Game in the Browser',
                  '244 lines, no library: a ship, drifting rocks, sound from nothing, and tests that play by themselves.', 'pr-backup', 180,
                  ['Separate the rules of a program from its surface', 'Move things with vectors at a fixed rate', 'Test a game without a browser', 'Make it playable on a phone and for sensitive eyes'],
                  blocks, [('game loop', 'the repeated cycle of reading input, moving everything on, and drawing'),
                           ('fixed time step', 'advancing the rules in equal portions of time, independent of the screen'),
                           ('collision radius', 'the circle used instead of the exact outline when testing for contact')],
                  part='proj', file='43p-1-02-game.gm', section=SECTION,
                  needs=['js-basics', 'js-deeper', 'dom'],
                  summary=[
                      'The rules of the game live in world.js and know nothing of screens and keys. game.js draws, listens and makes noise. Because the rules stand alone, they can be tested without a browser.',
                      'Every thing has a place and a speed. After a short time it is a little further on. The world has no edges: what leaves on the right comes in on the left.',
                      'The rules advance in portions of exactly one sixtieth of a second, so the game behaves the same on every screen.',
                      'Sound is an oscillator that slides from one pitch to another. Browsers allow it only after a click or a key.',
                      'The tests play by themselves with random keys from a fixed start, so a failure can be repeated.',
                  ])
