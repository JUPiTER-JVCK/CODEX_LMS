/* One complete picture and three changes to the same scene. */
(function () {
  'use strict';
  const A = window.__art;
  if (!A) return;
  A.SC.video = function () {
    const shifts = [0, 13, 25, 39];
    return A.map(4, i => {
      const x = 30 + 181 * i, y = 36, shift = shifts[i];
      let drawing = A.box(x, y, 152, 105, 'panel', 4);
      drawing += A.line(x + 12, y + 80, x + 140, y + 80, 'smu w1');
      if (i === 0) {
        drawing += A.path('M' + (x + 8) + ' ' + (y + 65) + 'l22 -25 23 25z', 'mu');
        drawing += A.dot(x + 116, y + 27, 10, 'b');
      } else {
        drawing += A.box(x + 44 + shifts[i - 1], y + 52, 25, 27, 'mu', 3, 'opacity=".3"');
        drawing += A.arrow(x + 22, y + 34, x + 48, y + 34, 'sb w2');
      }
      drawing += A.box(x + 44 + shift, y + 52, 25, 27, 'a', 3);
      return drawing + A.text(x + 76, 170, i ? 'change ' + i : 'whole picture', 'tx mid');
    });
  };
})();
