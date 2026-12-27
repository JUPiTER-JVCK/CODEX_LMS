/* bar   scroll signal for the Mac app's title bar fade (T3); does nothing on the web */
(function () {
  'use strict';

  if (!window.__app) return;

  var TOP_ZONE = 120;
  var DELTA = 8;
  var POINTER_TOP = 56;

  var quiet = false;
  var lastY = window.scrollY || 0;
  var anchorY = lastY;
  var dir = 0;

  function send(next) {
    if (next === quiet) return;
    quiet = next;
    try {
      window.webkit.messageHandlers.codex.postMessage({ type: 'bar', quiet: quiet });
    } catch (e) { }
  }

  function onScroll() {
    var y = window.scrollY || 0;
    if (y <= TOP_ZONE) {
      lastY = y;
      anchorY = y;
      dir = 0;
      send(false);
      return;
    }
    if (y > lastY) {
      if (dir <= 0) { anchorY = lastY; dir = 1; }
      if (y - anchorY >= DELTA) send(true);
    } else if (y < lastY) {
      if (dir >= 0) { anchorY = lastY; dir = -1; }
      if (anchorY - y >= DELTA) send(false);
    }
    lastY = y;
  }

  function onPointerMove(e) {
    if (e.clientY <= POINTER_TOP) {
      anchorY = window.scrollY || 0;
      dir = 0;
      send(false);
    }
  }

  function reset() {
    lastY = window.scrollY || 0;
    anchorY = lastY;
    dir = 0;
    send(false);
  }

  window.addEventListener('scroll', onScroll, { passive: true });
  document.addEventListener('pointermove', onPointerMove, { passive: true });
  window.addEventListener('hashchange', reset);
  document.addEventListener('codex:page', reset);
})();
