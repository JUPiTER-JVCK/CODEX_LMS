/* rail   quick-jump section rail beside the chapter text */
(function () {
  'use strict';

  var WIDTHS = [26, 20, 14, 10];
  var REST = 6;
  var MIN_SECTIONS = 3;
  var MIN_GAP = 24;
  var STEP = 10;
  var OFFSET_LEFT = 20;

  var rail = null;
  var label = null;
  var items = [];
  var activeIdx = -1;
  var hoverIdx = -1;
  var scrollRaf = 0;
  var ro = null;
  var hoverMql = window.matchMedia ? window.matchMedia('(hover: hover)') : null;

  function headingTitle(el) {
    var clone = el.cloneNode(true);
    var ancs = clone.querySelectorAll('.anc');
    for (var i = 0; i < ancs.length; i++) ancs[i].remove();
    return clone.textContent.trim();
  }

  function ensureRail() {
    if (rail && rail.isConnected) return rail;
    rail = document.createElement('nav');
    rail.className = 'rail';
    rail.setAttribute('aria-hidden', 'true');
    label = document.createElement('div');
    label.className = 'rail-lbl';
    rail.appendChild(label);
    rail.addEventListener('pointermove', onPointerMove);
    rail.addEventListener('pointerleave', clearHover);
    rail.addEventListener('click', onClick);
    document.body.appendChild(rail);
    return rail;
  }

  function setHover(idx) {
    if (idx === hoverIdx) return;
    hoverIdx = idx;
    for (var i = 0; i < items.length; i++) {
      var d = idx < 0 ? 99 : Math.abs(i - idx);
      var w = d < WIDTHS.length ? WIDTHS[d] : REST;
      items[i].row.style.setProperty('--w', w + 'px');
      items[i].row.classList.toggle('hot', i === idx);
    }
    if (idx >= 0 && items[idx]) {
      label.textContent = items[idx].title;
      label.style.top = (idx * STEP + STEP / 2) + 'px';
      label.classList.add('show');
    } else if (label) {
      label.classList.remove('show');
    }
  }

  function clearHover() { setHover(-1); }

  function indexForY(clientY) {
    if (!rail || !items.length) return -1;
    var r = rail.getBoundingClientRect();
    var idx = Math.floor((clientY - r.top) / STEP);
    if (idx < 0) idx = 0;
    if (idx >= items.length) idx = items.length - 1;
    return idx;
  }

  function onPointerMove(e) {
    if (!items.length) return;
    setHover(indexForY(e.clientY));
  }

  function onClick(e) {
    if (!items.length) return;
    var a = e.target && e.target.closest ? e.target.closest('.rail-i') : null;
    var idx = a ? Number(a.getAttribute('data-i')) : indexForY(e.clientY);
    if (idx < 0 || idx >= items.length) return;
    e.preventDefault();
    var item = items[idx];
    var targetHash = '#' + item.id;
    if (location.hash === targetHash) {
      item.el.scrollIntoView();
    } else {
      location.hash = targetHash;
    }
  }

  function updateActive() {
    scrollRaf = 0;
    if (!items.length || !rail || !rail.classList.contains('on')) return;
    var topBar = document.getElementById('top');
    var cut = (topBar && topBar.offsetHeight ? topBar.offsetHeight : 0) + 64;
    var cur = 0;
    for (var i = 0; i < items.length; i++) {
      if (items[i].el.getBoundingClientRect().top <= cut) cur = i;
      else break;
    }
    if (cur === activeIdx) return;
    if (activeIdx >= 0 && items[activeIdx]) items[activeIdx].row.classList.remove('cur');
    activeIdx = cur;
    if (items[activeIdx]) items[activeIdx].row.classList.add('cur');
  }

  function onScroll() {
    if (scrollRaf || !items.length) return;
    scrollRaf = requestAnimationFrame(updateActive);
  }

  function layout() {
    if (!rail) return;
    var canHover = !hoverMql || hoverMql.matches;
    var page = document.getElementById('page');
    var main = document.getElementById('main');
    if (!canHover || items.length < MIN_SECTIONS || !page || !main) {
      rail.classList.remove('on');
      clearHover();
      return;
    }
    var pr = page.getBoundingClientRect();
    var mr = main.getBoundingClientRect();
    var gap = pr.left - mr.left;
    var padLeft = parseFloat(getComputedStyle(page).paddingLeft) || 0;
    var textLeft = pr.left + padLeft;
    if (gap < MIN_GAP) {
      rail.classList.remove('on');
      clearHover();
      return;
    }
    var left = pr.left - OFFSET_LEFT;
    var width = 44;
    if (left + width > textLeft) {
      left = Math.max(mr.left + 4, textLeft - width);
      if (left + width > textLeft) width = Math.floor(textLeft - left);
    }
    if (left < mr.left + 2 || width < 28) {
      rail.classList.remove('on');
      clearHover();
      return;
    }
    rail.style.left = Math.round(left) + 'px';
    rail.style.width = width + 'px';
    rail.classList.add('on');
    updateActive();
  }

  function rebuild(detail) {
    ensureRail();
    clearHover();
    activeIdx = -1;
    items = [];
    while (rail.firstChild) rail.removeChild(rail.firstChild);
    rail.appendChild(label);
    if (detail && detail.special) {
      rail.classList.remove('on');
      return;
    }
    var page = document.getElementById('page');
    if (!page) return;
    var heads = page.querySelectorAll('h2.s[id]');
    if (heads.length < MIN_SECTIONS) {
      rail.classList.remove('on');
      return;
    }
    var frag = document.createDocumentFragment();
    for (var i = 0; i < heads.length; i++) {
      var h2 = heads[i];
      var title = headingTitle(h2);
      var row = document.createElement('a');
      row.className = 'rail-i';
      row.setAttribute('tabindex', '-1');
      row.setAttribute('data-i', String(i));
      row.setAttribute('href', '#' + h2.id);
      var tick = document.createElement('span');
      tick.className = 'rail-t';
      row.appendChild(tick);
      frag.appendChild(row);
      items.push({ id: h2.id, title: title, el: h2, row: row });
    }
    rail.insertBefore(frag, label);
    layout();
  }

  function watchLayout() {
    window.addEventListener('scroll', onScroll, { passive: true });
    window.addEventListener('resize', layout, { passive: true });
    if (window.visualViewport) window.visualViewport.addEventListener('resize', layout, { passive: true });
    if (hoverMql && hoverMql.addEventListener) hoverMql.addEventListener('change', layout);
    if (window.ResizeObserver) {
      ro = new ResizeObserver(layout);
      var page = document.getElementById('page');
      var main = document.getElementById('main');
      if (page) ro.observe(page);
      if (main) ro.observe(main);
    }
  }

  document.addEventListener('codex:page', function (e) { rebuild(e.detail); });

  var boot = window.__boot;
  window.__boot = function () {
    if (boot) boot();
    watchLayout();
    layout();
  };
})();
