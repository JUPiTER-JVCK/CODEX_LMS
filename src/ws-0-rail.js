/* rail   quick-jump section rail beside the chapter text */
(function () {
  'use strict';

  var WIDTHS = [26, 20, 14, 10];
  var REST = 6;
  var MIN_SECTIONS = 3;
  var MIN_GAP = 24;
  var STEP = 10;
  var VERT_PAD = 12;

  var rail = null;
  var label = null;
  var items = [];
  var activeIdx = -1;
  var pinnedIdx = -1;
  var pinTime = 0;
  var pinElTop = null;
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

  function topBarBottom() {
    var topBar = document.getElementById('top');
    return (topBar && topBar.offsetHeight) ? Math.max(0, topBar.getBoundingClientRect().bottom) : 0;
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

  function setActive(idx) {
    if (idx === activeIdx) return;
    if (activeIdx >= 0 && items[activeIdx]) items[activeIdx].row.classList.remove('cur');
    activeIdx = idx;
    if (activeIdx >= 0 && items[activeIdx]) items[activeIdx].row.classList.add('cur');
  }

  function pinActive(idx) {
    if (idx < 0 || idx >= items.length) return;
    pinnedIdx = idx;
    pinTime = Date.now();
    pinElTop = items[idx].el.getBoundingClientRect().top;
    setActive(idx);
  }

  function unpin() {
    if (pinnedIdx < 0) return;
    pinnedIdx = -1;
    pinElTop = null;
    onScroll();
  }

  function findHashIdx() {
    var h = decodeURIComponent(location.hash.replace(/^#/, ''));
    if (!h) return -1;
    for (var i = 0; i < items.length; i++) {
      if (items[i].id === h) return i;
    }
    return -1;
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
      var idealY = idx * STEP + STEP / 2;
      label.style.top = idealY + 'px';
      label.classList.add('show');
      var rr = rail.getBoundingClientRect();
      var lh = label.offsetHeight || 22;
      var barB = topBarBottom();
      var minCenter = barB + 8 + lh / 2;
      var maxCenter = window.innerHeight - 8 - lh / 2;
      var center = rr.top + idealY;
      if (minCenter <= maxCenter) {
        if (center < minCenter) idealY = minCenter - rr.top;
        else if (center > maxCenter) idealY = maxCenter - rr.top;
      }
      label.style.top = Math.round(idealY) + 'px';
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
    pinActive(idx);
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
    if (pinnedIdx >= 0 && items[pinnedIdx]) {
      var curTop = items[pinnedIdx].el.getBoundingClientRect().top;
      if (Date.now() - pinTime <= 250) {
        pinElTop = curTop;
        setActive(pinnedIdx);
        return;
      }
      if (pinElTop === null || Math.abs(curTop - pinElTop) <= 8) {
        setActive(pinnedIdx);
        return;
      }
      pinnedIdx = -1;
      pinElTop = null;
    }
    var doc = document.documentElement;
    var maxScroll = Math.max(0, doc.scrollHeight - window.innerHeight);
    var cur = 0;
    if (maxScroll > 0 && window.scrollY >= maxScroll - 4) {
      cur = items.length - 1;
    } else {
      var cut = topBarBottom() + 64;
      for (var i = 0; i < items.length; i++) {
        if (items[i].el.getBoundingClientRect().top <= cut) cur = i;
        else break;
      }
    }
    setActive(cur);
  }

  function onScroll() {
    if (scrollRaf || !items.length) return;
    scrollRaf = requestAnimationFrame(updateActive);
  }

  function onHashChange() {
    if (!items.length) return;
    var idx = findHashIdx();
    if (idx >= 0) pinActive(idx);
  }

  function onKeyDown(e) {
    if (pinnedIdx < 0) return;
    var t = e.target;
    if (t && (t.tagName === 'INPUT' || t.tagName === 'TEXTAREA' || t.isContentEditable)) return;
    var k = e.key;
    if (k === 'ArrowUp' || k === 'ArrowDown' || k === 'PageUp' || k === 'PageDown' || k === 'Home' || k === 'End' || k === ' ') {
      unpin();
    }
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
    var barB = topBarBottom();
    var railH = items.length * STEP;
    if (railH + VERT_PAD * 2 > window.innerHeight - barB) {
      rail.classList.remove('on');
      clearHover();
      return;
    }
    var pr = page.getBoundingClientRect();
    var mr = main.getBoundingClientRect();
    var gap = pr.left - mr.left;
    var cs = getComputedStyle(page);
    var padLeft = parseFloat(cs.paddingLeft) || 0;
    var padRight = parseFloat(cs.paddingRight) || 0;
    var textLeft = pr.left + padLeft;
    if (gap < MIN_GAP) {
      rail.classList.remove('on');
      clearHover();
      return;
    }
    var railW = 44;
    var railRight = Math.round(textLeft - 12);
    var railLeft = railRight - railW;
    if (railRight - WIDTHS[0] < mr.left + 4) {
      rail.classList.remove('on');
      clearHover();
      return;
    }
    rail.style.left = railLeft + 'px';
    rail.style.top = Math.round((barB + window.innerHeight) / 2) + 'px';
    rail.style.width = railW + 'px';
    if (label) {
      var lblRight = railRight - WIDTHS[0] - 8;
      var leftBound = window.__app ? (mr.left + 8) : 8;
      var roomLeft = Math.floor(lblRight - leftBound);
      if (roomLeft >= 160) {
        label.classList.remove('flip');
        label.style.maxWidth = roomLeft + 'px';
      } else {
        var colRight = Math.min(window.innerWidth - 8, pr.right - padRight);
        var maxW = Math.max(160, Math.floor(colRight - (railLeft + railW + 12)));
        label.classList.add('flip');
        label.style.maxWidth = maxW + 'px';
      }
    }
    rail.classList.add('on');
    updateActive();
  }

  function rebuild(detail) {
    ensureRail();
    clearHover();
    activeIdx = -1;
    pinnedIdx = -1;
    pinElTop = null;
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
    var hIdx = findHashIdx();
    if (hIdx >= 0) pinActive(hIdx);
    layout();
  }

  function watchLayout() {
    window.addEventListener('scroll', onScroll, { passive: true });
    window.addEventListener('wheel', unpin, { passive: true });
    window.addEventListener('touchmove', unpin, { passive: true });
    window.addEventListener('keydown', onKeyDown, { passive: true });
    window.addEventListener('hashchange', onHashChange);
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
