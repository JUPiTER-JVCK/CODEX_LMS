/* search   typo-tolerant ranking for the top-bar search, and a shorter placeholder on a narrow phone */
(function () {
  'use strict';

  var LONG_PLACEHOLDER = 'Search commands and topics';
  var SHORT_PLACEHOLDER = 'Search';
  var PHONE_QUERY = '(max-width: 600px)';
  var WORD = /[a-z0-9][a-z0-9+._-]*/g;

  function wordsOf(s) {
    return String(s || '').toLowerCase().match(WORD) || [];
  }

  /** True when a and b are the same length and differ only by one swap of two neighbouring letters. */
  function adjacentSwap(a, b) {
    var i = 0, n = a.length;
    if (n !== b.length || n < 2) return false;
    while (i < n && a.charCodeAt(i) === b.charCodeAt(i)) i++;
    if (i >= n - 1) return false;
    if (a.charCodeAt(i) !== b.charCodeAt(i + 1) || a.charCodeAt(i + 1) !== b.charCodeAt(i)) return false;
    for (i += 2; i < n; i++) {
      if (a.charCodeAt(i) !== b.charCodeAt(i)) return false;
    }
    return true;
  }

  /** True when a and b differ by one missing, extra or substituted letter, or one swap of two neighbouring letters. */
  function oneEdit(a, b) {
    var la = a.length, lb = b.length, i, d;
    if (a === b || Math.abs(la - lb) > 1) return false;
    if (la === lb) {
      d = 0;
      for (i = 0; i < la; i++) {
        if (a.charCodeAt(i) !== b.charCodeAt(i) && ++d > 1) break;
      }
      if (d === 1) return true;
      return adjacentSwap(a, b);
    }
    var longer = la > lb ? a : b, shorter = la > lb ? b : a;
    i = 0;
    var j = 0, skipped = 0;
    while (i < longer.length && j < shorter.length) {
      if (longer.charCodeAt(i) === shorter.charCodeAt(j)) { i++; j++; }
      else {
        if (skipped++) return false;
        i++;
      }
    }
    return true;
  }

  function fuzzyWord(token, list) {
    if (token.length < 3) return false;
    for (var i = 0; i < list.length; i++) {
      var w = list[i];
      if (w.length >= 4 && oneEdit(token, w)) return true;
    }
    return false;
  }

  function prepared(r) {
    if (r._searchPrep) return r._searchPrep;
    var t = String(r.t || '').toLowerCase();
    var s = (String(r.s || '') + ' ' + String(r.x || '')).toLowerCase();
    r._searchPrep = { t: t, s: s, tw: wordsOf(t), sw: wordsOf(s) };
    return r._searchPrep;
  }

  /**
   * Score one index record against the query tokens.
   * Exact rules match the engine: whole title 12, title prefix 8, title substring 5, body 1.
   * A token of a word of four or more letters may then match with one missing, extra or substituted letter,
   * or one swap of two neighbouring letters.
   * Returns 0 when any token misses. A title typo scores 4, below an exact title substring (5),
   * so an exact title hit of the same kind still ranks above a typo hit.
   */
  function scoreRecord(r, toks) {
    var p = prepared(r), sc = 0, i, k, add;
    for (i = 0; i < toks.length; i++) {
      k = toks[i];
      if (p.t === k) add = 12;
      else if (p.t.indexOf(k) === 0) add = 8;
      else if (p.t.indexOf(k) >= 0) add = 5;
      else if (p.s.indexOf(k) >= 0) add = 1;
      else if (fuzzyWord(k, p.tw)) add = 4;
      else if (fuzzyWord(k, p.sw)) add = 0.5;
      else return 0;
      sc += add;
    }
    if (!sc) return 0;
    sc += r.k === 'Command' ? 2 : r.k === 'Chapter' ? 1 : 0;
    return sc;
  }

  /**
   * Rank the engine index for a query that the engine has already trimmed and lowercased.
   * The engine still sorts, keeps 12 hits, and handles the keyboard.
   */
  function searchRank(idx, q) {
    q = String(q || '').trim().toLowerCase();
    if (!q) return [];
    var toks = q.split(/\s+/), scored = [], i, sc;
    for (i = 0; i < idx.length; i++) {
      sc = scoreRecord(idx[i], toks);
      if (sc) scored.push([sc, idx[i]]);
    }
    scored.sort(function (a, b) { return b[0] - a[0]; });
    return scored;
  }

  window.__searchRank = searchRank;

  function applyPlaceholder() {
    var q = document.getElementById('q');
    if (!q) return;
    var phone = window.matchMedia && window.matchMedia(PHONE_QUERY).matches;
    q.setAttribute('placeholder', phone ? SHORT_PLACEHOLDER : LONG_PLACEHOLDER);
  }

  function watchPlaceholder() {
    applyPlaceholder();
    if (!window.matchMedia) return;
    var mq = window.matchMedia(PHONE_QUERY);
    if (mq.addEventListener) mq.addEventListener('change', applyPlaceholder);
    else if (mq.addListener) mq.addListener(applyPlaceholder);
  }

  var start = window.__boot;
  window.__boot = function () {
    if (typeof start === 'function') start.apply(this, arguments);
    watchPlaceholder();
  };
})();
