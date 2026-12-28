/* bar   scroll and section signals for the Mac app's title bar (T3, B2); does nothing on the web */
(function () {
  'use strict';

  if (!window.__app) return;

  var TOP_ZONE = 120;
  var DELTA = 8;
  var POINTER_TOP = 56;
  var FADE_PT = 12;

  var quiet = false;
  var lastY = window.scrollY || 0;
  var anchorY = lastY;
  var dir = 0;

  var barPt = 0;
  var viewPt = 0;
  var pageZoom = 1;
  var isSpecial = false;
  var heads = [];
  var lastSecTitle = null;
  var lastSecLeft = null;
  var ro = null;

  function post(msg) {
    try {
      window.webkit.messageHandlers.codex.postMessage(msg);
    } catch (e) { }
  }

  function sendBar(next) {
    if (next === quiet) return;
    quiet = next;
    post({ type: 'bar', quiet: quiet });
  }

  function headingTitle(el) {
    var clone = el.cloneNode(true);
    var ancs = clone.querySelectorAll('.anc');
    for (var i = 0; i < ancs.length; i++) ancs[i].remove();
    return clone.textContent.trim();
  }

  function textLeft() {
    var page = document.getElementById('page');
    if (!page) return 0;
    var pr = page.getBoundingClientRect();
    var padLeft = parseFloat(getComputedStyle(page).paddingLeft) || 0;
    return Math.round(pr.left + padLeft);
  }

  function insetPt() {
    var z = pageZoom > 0 ? pageZoom : 1;
    if (barPt > 0 && viewPt > 0) {
      return Math.max(0, viewPt - window.innerHeight * z);
    }
    return 0;
  }

  function coveredCSS() {
    var z = pageZoom > 0 ? pageZoom : 1;
    if (barPt > 0 && viewPt > 0) {
      return Math.max(0, barPt - insetPt()) / z;
    }
    return 0;
  }

  function applyMetrics() {
    if (!(barPt > 0 && viewPt > 0)) return;
    var z = pageZoom > 0 ? pageZoom : 1;
    var ins = insetPt();
    var padPt = Math.max(0, barPt + FADE_PT - ins) + 12;
    var padCSS = Math.ceil(Math.max(12, padPt / z));
    document.documentElement.style.scrollPaddingTop = padCSS + 'px';
  }

  function refreshHeads(special) {
    isSpecial = !!special;
    heads = [];
    if (isSpecial) return;
    var page = document.getElementById('page');
    if (!page) return;
    var list = page.querySelectorAll('h2.s[id]');
    for (var i = 0; i < list.length; i++) {
      heads.push({ el: list[i], title: headingTitle(list[i]) });
    }
  }

  function currentSectionTitle() {
    if (isSpecial || !heads.length) return '';
    if ((window.scrollY || 0) <= 2) return '';
    var cov = coveredCSS();
    var cut = cov + 2;
    var lastIdx = -1;
    for (var i = 0; i < heads.length; i++) {
      if (heads[i].el.getBoundingClientRect().top <= cut) lastIdx = i;
      else break;
    }
    var nextIdx = lastIdx + 1;
    if (nextIdx < heads.length) {
      var nextTop = heads[nextIdx].el.getBoundingClientRect().top;
      var pad = parseFloat(getComputedStyle(document.documentElement).scrollPaddingTop) || 0;
      if (nextTop > cov && nextTop <= pad + 2) return '';
    }
    return lastIdx >= 0 ? heads[lastIdx].title : '';
  }

  function sendSection() {
    var title = currentSectionTitle();
    var left = textLeft();
    if (title === lastSecTitle && left === lastSecLeft) return;
    lastSecTitle = title;
    lastSecLeft = left;
    post({ type: 'section', title: title, left: left });
  }

  function onScroll() {
    var y = window.scrollY || 0;
    if (y <= TOP_ZONE) {
      lastY = y;
      anchorY = y;
      dir = 0;
      sendBar(false);
    } else {
      if (y > lastY) {
        if (dir <= 0) { anchorY = lastY; dir = 1; }
        if (y - anchorY >= DELTA) sendBar(true);
      } else if (y < lastY) {
        if (dir >= 0) { anchorY = lastY; dir = -1; }
        if (anchorY - y >= DELTA) sendBar(false);
      }
      lastY = y;
    }
    sendSection();
  }

  function onPointerMove(e) {
    if (e.clientY <= POINTER_TOP) {
      anchorY = window.scrollY || 0;
      dir = 0;
      sendBar(false);
    }
  }

  function resetBar() {
    lastY = window.scrollY || 0;
    anchorY = lastY;
    dir = 0;
    sendBar(false);
  }

  function onHashChange() {
    resetBar();
    sendSection();
    setTimeout(sendSection, 60);
  }

  function onPage(e) {
    resetBar();
    refreshHeads(e && e.detail && e.detail.special);
    applyMetrics();
    sendSection();
  }

  function onLayout() {
    applyMetrics();
    sendSection();
  }

  window.__setBarMetrics = function (barHeight, viewHeight, zoom) {
    barPt = Number(barHeight) || 0;
    viewPt = Number(viewHeight) || 0;
    pageZoom = Number(zoom) || 1;
    applyMetrics();
    sendSection();
  };

  function watchPage() {
    if (window.ResizeObserver && !ro) {
      var page = document.getElementById('page');
      if (page) {
        ro = new ResizeObserver(onLayout);
        ro.observe(page);
      }
    }
  }

  window.addEventListener('scroll', onScroll, { passive: true });
  window.addEventListener('resize', onLayout, { passive: true });
  if (window.visualViewport) window.visualViewport.addEventListener('resize', onLayout, { passive: true });
  document.addEventListener('pointermove', onPointerMove, { passive: true });
  window.addEventListener('hashchange', onHashChange);
  document.addEventListener('codex:page', onPage);

  var boot = window.__boot;
  window.__boot = function () {
    if (boot) boot();
    watchPage();
    applyMetrics();
    sendSection();
  };
})();
