/* paste   one shared Paste button that follows the focused text field */
(function () {
  'use strict';

  var INPUT_TYPES = { '': 1, text: 1, search: 1, number: 1, password: 1, url: 1, email: 1 };
  var INLINE_MIN_W = 160;
  var INLINE_MIN_H = 24;

  var btn = null;
  var target = null;
  var savedPad = null;
  var paddedEl = null;
  var pointerDown = false;
  var pendingRestore = false;
  var okTimer = 0;
  var posRaf = 0;

  function isApplePlatform() {
    var p = (navigator.platform || navigator.userAgent || '');
    return /(Mac|iPhone|iPad|iPod)/i.test(p);
  }

  function hintToast() {
    var msg = isApplePlatform() ? 'Press \u2318V to paste' : 'Press Ctrl+V to paste';
    if (window.__core && window.__core.toast) window.__core.toast(msg);
  }

  function isEligible(el) {
    if (!el || el.nodeType !== 1) return false;
    if (el.disabled || el.readOnly) return false;
    var tag = el.tagName;
    if (tag === 'TEXTAREA') return true;
    if (tag === 'INPUT') {
      var t = (el.getAttribute('type') || '').trim().toLowerCase();
      return !!INPUT_TYPES[t];
    }
    return false;
  }

  function deepActive() {
    var a = document.activeElement;
    while (a && a.shadowRoot && a.shadowRoot.activeElement) a = a.shadowRoot.activeElement;
    return a;
  }

  function restorePaddingNow() {
    pendingRestore = false;
    if (!paddedEl) return;
    if (savedPad === null || savedPad === '') paddedEl.style.removeProperty('padding-right');
    else paddedEl.style.paddingRight = savedPad;
    paddedEl = null;
    savedPad = null;
  }

  function restorePadding() {
    if (!paddedEl) return;
    if (pointerDown) {
      pendingRestore = true;
      return;
    }
    restorePaddingNow();
  }

  function ensureButton() {
    if (btn && btn.isConnected) return btn;
    btn = document.createElement('button');
    btn.type = 'button';
    btn.className = 'cp paste-btn';
    btn.textContent = 'Paste';
    btn.setAttribute('aria-label', 'Paste from clipboard');
    btn.setAttribute('tabindex', '-1');
    btn.addEventListener('pointerdown', function (e) { e.preventDefault(); });
    btn.addEventListener('mousedown', function (e) { e.preventDefault(); });
    btn.addEventListener('click', onPasteClick);
    document.body.appendChild(btn);
    return btn;
  }

  function hide() {
    restorePadding();
    target = null;
    if (btn) btn.classList.remove('on');
  }

  function position() {
    posRaf = 0;
    if (!target || !target.isConnected || !isEligible(target)) { hide(); return; }
    var r = target.getBoundingClientRect();
    if (r.width === 0 || r.height === 0 || r.bottom < 0 || r.top > window.innerHeight || r.right < 0 || r.left > window.innerWidth) {
      if (btn) btn.classList.remove('on');
      restorePadding();
      return;
    }
    ensureButton();
    btn.classList.add('on');
    var bw = btn.offsetWidth || 54;
    var bh = btn.offsetHeight || 22;
    var inline = target.tagName === 'INPUT' && r.width >= INLINE_MIN_W && r.height >= INLINE_MIN_H;
    var top, left;
    if (inline) {
      if (paddedEl !== target) {
        restorePaddingNow();
        savedPad = target.style.paddingRight;
        paddedEl = target;
        var basePad = parseFloat(getComputedStyle(target).paddingRight) || 0;
        target.style.paddingRight = Math.max(basePad, bw + 12) + 'px';
      }
      r = target.getBoundingClientRect();
      top = r.top + (r.height - bh) / 2;
      left = r.right - bw - 6;
    } else {
      restorePadding();
      top = r.top - bh - 4;
      if (top < 4) top = r.top + 4;
      left = r.right - bw;
    }
    if (left < 4) left = 4;
    if (left + bw > window.innerWidth - 4) left = Math.max(4, window.innerWidth - bw - 4);
    if (top + bh > window.innerHeight - 4) top = Math.max(4, window.innerHeight - bh - 4);
    btn.style.top = Math.round(top) + 'px';
    btn.style.left = Math.round(left) + 'px';
  }

  function schedulePosition() {
    if (posRaf || !target) return;
    posRaf = requestAnimationFrame(position);
  }

  function readClipboard() {
    if (window.__app && window.webkit && window.webkit.messageHandlers && window.webkit.messageHandlers.codexClipboard) {
      try {
        return Promise.resolve(window.webkit.messageHandlers.codexClipboard.postMessage({}));
      } catch (e) {
        return Promise.resolve(null);
      }
    }
    if (navigator.clipboard && typeof navigator.clipboard.readText === 'function') {
      try {
        return navigator.clipboard.readText().catch(function () { return null; });
      } catch (e) {
        return Promise.resolve(null);
      }
    }
    return Promise.resolve(null);
  }

  function insertInto(el, text) {
    if (!el || !el.isConnected || !isEligible(el)) return;
    if (el.tagName === 'INPUT') text = text.replace(/[\r\n]+/g, '');
    if (!text) { hintToast(); return; }
    if (deepActive() !== el) el.focus();

    var fired = false;
    function markInput() { fired = true; }
    el.addEventListener('input', markInput, { once: true });

    var beforeVal = el.value;
    var start = null, end = null;
    try { start = el.selectionStart; end = el.selectionEnd; } catch (e) { }

    var ok = false;
    try {
      ok = document.execCommand('insertText', false, text);
    } catch (e) {
      ok = false;
    }
    el.removeEventListener('input', markInput);

    // Some inputs (such as type=number or detached selection) report false or leave value untouched.
    var expectedChanged = !(start !== null && end !== null && beforeVal.slice(start, end) === text);
    if (!ok || (!fired && expectedChanged && el.value === beforeVal)) {
      if (typeof el.setRangeText === 'function' && start !== null && end !== null) {
        el.setRangeText(text, start, end, 'end');
      } else {
        el.value = beforeVal + text;
      }
      if (!fired) {
        var ev;
        try {
          ev = new InputEvent('input', { bubbles: true, composed: true, inputType: 'insertFromPaste', data: text });
        } catch (e) {
          ev = new Event('input', { bubbles: true, composed: true });
        }
        el.dispatchEvent(ev);
      }
    } else if (!fired) {
      el.dispatchEvent(new Event('input', { bubbles: true, composed: true }));
    }

    if (btn) {
      clearTimeout(okTimer);
      btn.classList.add('ok');
      okTimer = setTimeout(function () { if (btn) btn.classList.remove('ok'); }, 900);
    }
    schedulePosition();
  }

  function onPasteClick(e) {
    e.preventDefault();
    var el = target;
    if (!el || !el.isConnected || !isEligible(el)) { hide(); return; }
    readClipboard().then(function (text) {
      if (typeof text !== 'string' || !text.length) {
        if (el.isConnected && deepActive() !== el) el.focus();
        hintToast();
        return;
      }
      insertInto(el, text);
    }, function () {
      if (el.isConnected && deepActive() !== el) el.focus();
      hintToast();
    });
  }

  function onFocusIn(e) {
    var path = e.composedPath ? e.composedPath() : [e.target];
    var el = path[0];
    if (el === btn) return;
    if (!isEligible(el)) {
      if (target) hide();
      return;
    }
    if (target !== el) restorePaddingNow();
    target = el;
    position();
  }

  function onFocusOut() {
    if (!target) return;
    setTimeout(function () {
      var active = deepActive();
      if (active === btn) return;
      if (isEligible(active)) {
        if (target !== active) {
          restorePaddingNow();
          target = active;
        }
        position();
      } else {
        hide();
      }
    }, 0);
  }

  function onPointerUp() {
    pointerDown = false;
    if (pendingRestore) {
      setTimeout(function () {
        if (pendingRestore && !target) restorePaddingNow();
      }, 0);
    }
  }

  window.addEventListener('pointerdown', function () { pointerDown = true; }, true);
  window.addEventListener('pointerup', onPointerUp, true);
  window.addEventListener('pointercancel', onPointerUp, true);
  document.addEventListener('focusin', onFocusIn, true);
  document.addEventListener('focusout', onFocusOut, true);
  document.addEventListener('scroll', schedulePosition, true);
  window.addEventListener('resize', schedulePosition, { passive: true });
  document.addEventListener('codex:page', function () {
    if (target && !target.isConnected) hide();
  });
})();
