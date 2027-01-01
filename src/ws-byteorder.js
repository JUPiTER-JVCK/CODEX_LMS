/* Byte order (endianness) lab for computers#numbers. */
(function () {
  'use strict';
  const V = window.__viz, h = V.h, W = window.__widgets;

  function hex2(n) {
    return (n & 0xff).toString(16).toUpperCase().padStart(2, '0');
  }
  function hex4(n) {
    return (n & 0xffff).toString(16).toUpperCase().padStart(4, '0');
  }
  function parseU16(s) {
    const clean = String(s || '').trim().replace(/^0x/i, '');
    if (!/^[0-9a-fA-F]{1,4}$/.test(clean)) return null;
    return parseInt(clean, 16) & 0xffff;
  }

  W['computers-byte-order'] = function () {
    let val = 0x1234;
    let bytes = [(val >> 8) & 0xff, val & 0xff]; // big-endian start

    const style = document.getElementById('bo-lab-style') || h('style', { id: 'bo-lab-style' });
    if (!style.parentNode) {
      style.textContent = [
        '.bo-lab{border:1px solid var(--line);border-radius:10px;padding:14px;background:var(--panel);margin:14px 0;}',
        '.bo-row{display:flex;flex-wrap:wrap;gap:8px;align-items:center;margin:10px 0;}',
        '.bo-input{font-family:var(--font-mono);padding:5px 8px;border:1px solid var(--line);border-radius:6px;background:var(--bg);color:var(--fg);width:7em;}',
        '.bo-tray{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:10px;max-width:340px;margin:12px 0;}',
        '.bo-cell{border:2px solid var(--line);border-radius:8px;padding:10px;text-align:center;background:var(--panel2);}',
        '.bo-addr{font-family:var(--font-mono);font-size:12px;color:var(--mute);}',
        '.bo-val{font-family:var(--font-mono);font-size:22px;font-weight:700;margin:4px 0;color:var(--fg);}',
        '.bo-role{font-size:12px;color:var(--mute);}',
        '.bo-readout{font-family:var(--font-mono);font-size:13px;padding:10px;border-radius:6px;background:var(--code-bg);color:var(--code-fg);border:1px solid var(--line);margin:8px 0;overflow-wrap:anywhere;}',
        '.bo-status{font-size:13px;color:var(--mute);margin:6px 0 0;}'
      ].join('\n');
      document.head.appendChild(style);
    }

    const wrap = h('div', { class: 'bo-lab', role: 'region', 'aria-label': 'Byte order lab' });
    wrap.appendChild(h('p', { style: 'margin:0 0 8px;font-weight:600;', text: 'Two-byte memory tray (16-bit unsigned value)' }));

    const input = h('input', {
      type: 'text',
      id: 'bo-hex-input',
      class: 'bo-input',
      value: '0x1234',
      'aria-label': '16-bit hexadecimal value'
    });

    const tray = h('div', { class: 'bo-tray', role: 'group', 'aria-label': 'Memory bytes' });
    const readout = h('div', { class: 'bo-readout' });
    const status = h('p', { class: 'bo-status', role: 'status', 'aria-live': 'polite' });

    function makeBtn(label, onClick) {
      const b = h('button', { type: 'button', class: 'btn', text: label });
      b.addEventListener('click', onClick);
      return b;
    }

    function update(msg) {
      while (tray.firstChild) tray.removeChild(tray.firstChild);
      const hi = (val >> 8) & 0xff;
      const lo = val & 0xff;
      bytes.forEach(function (b, idx) {
        let role = 'byte ' + idx;
        if (hi === lo) role = 'high and low byte (equal)';
        else if (b === hi) role = 'high byte (most significant)';
        else if (b === lo) role = 'low byte (least significant)';
        const cell = h('div', { class: 'bo-cell' });
        cell.appendChild(h('div', { class: 'bo-addr', text: 'Address 0x010' + idx }));
        cell.appendChild(h('div', { class: 'bo-val', text: '0x' + hex2(b) }));
        cell.appendChild(h('div', { class: 'bo-role', text: role }));
        tray.appendChild(cell);
      });

      const asBE = ((bytes[0] << 8) | bytes[1]) >>> 0;
      const asLE = ((bytes[1] << 8) | bytes[0]) >>> 0;
      const order = (bytes[0] === hi && bytes[1] === lo)
        ? (hi === lo ? 'identical in both orders' : 'big-endian (network order)')
        : 'little-endian (least significant byte first)';

      readout.textContent =
        'Value: 0x' + hex4(val) + ' (' + val + ')\n' +
        'Stored order: ' + order + '\n' +
        'Read as big-endian:    0x' + hex4(asBE) + ' (' + asBE + ')\n' +
        'Read as little-endian: 0x' + hex4(asLE) + ' (' + asLE + ')';
      readout.style.whiteSpace = 'pre-wrap';

      if (msg) status.textContent = msg;
    }

    function setValue(nextVal, keepOrder) {
      val = nextVal & 0xffff;
      input.value = '0x' + hex4(val);
      if (keepOrder === 'le') bytes = [val & 0xff, (val >> 8) & 0xff];
      else bytes = [(val >> 8) & 0xff, val & 0xff];
      update('Loaded 0x' + hex4(val) + ' (' + val + ').');
    }

    input.addEventListener('change', function () {
      const parsed = parseU16(input.value);
      if (parsed === null) {
        status.textContent = 'Enter 1 to 4 hex digits, such as 0x1234 or 0050.';
        return;
      }
      setValue(parsed, 'be');
    });

    const controls1 = h('div', { class: 'bo-row' });
    controls1.appendChild(h('label', { for: 'bo-hex-input', text: 'Value: ' }));
    controls1.appendChild(input);
    controls1.appendChild(makeBtn('0x1234 (distinct)', function () { setValue(0x1234, 'be'); }));
    controls1.appendChild(makeBtn('0x4242 (repeated)', function () { setValue(0x4242, 'be'); }));
    controls1.appendChild(makeBtn('0x0050 (port 80)', function () { setValue(0x0050, 'be'); }));

    const controls2 = h('div', { class: 'bo-row' });
    controls2.appendChild(makeBtn('Store big-endian', function () {
      bytes = [(val >> 8) & 0xff, val & 0xff];
      update('Stored high byte first (big-endian).');
    }));
    controls2.appendChild(makeBtn('Store little-endian', function () {
      bytes = [val & 0xff, (val >> 8) & 0xff];
      update('Stored low byte first (little-endian).');
    }));
    controls2.appendChild(makeBtn('Swap bytes', function () {
      bytes = [bytes[1], bytes[0]];
      update('Swapped the two bytes in memory. Swap again to restore.');
    }));

    wrap.appendChild(controls1);
    wrap.appendChild(controls2);
    wrap.appendChild(tray);
    wrap.appendChild(readout);
    wrap.appendChild(status);
    update('Value 0x1234 starts in big-endian order. Swap bytes to see little-endian.');
    return wrap;
  };
})();
