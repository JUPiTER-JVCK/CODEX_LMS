/* Media segments queue before the playback buffer. */
(function () {
  'use strict';
  const A = window.__art;
  if (!A) return;
  A.SC.streaming = function () {
    let drawing = A.box(30, 43, 235, 83, 'panel', 5)
      + A.text(148, 158, 'server · finished segments', 'tx mid')
      + A.arrow(279, 84, 342, 84, 'sb w2')
      + A.box(355, 43, 214, 83, 'panel', 5)
      + A.text(462, 158, 'player · seconds in hand', 'tx mid')
      + A.arrow(582, 84, 630, 84, 'sb w2')
      + A.box(643, 52, 88, 66, 'panel', 5)
      + A.path('M677 67l22 17-22 17z', 'a')
      + A.text(687, 158, 'picture', 'tx mid');
    drawing += A.map(4, i => {
      const x = 47 + 52 * i;
      return A.box(x, 66, 42, 36, 'a', 3, 'opacity=".28"')
        + A.text(x + 21, 84, i + 1, 'tx mid');
    });
    drawing += A.map(8, i => A.box(372 + 22 * i, 67, 17, 34, i < 5 ? 'a' : 'mu', 2, 'opacity=".65"'));
    return drawing;
  };
})();
