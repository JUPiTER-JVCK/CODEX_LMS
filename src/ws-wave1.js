/* Wave 1 labs: Docker, Cloud, DevTools and HDMI. Simplified models, not live measurements. */
(function () {
  'use strict';
  const V = window.__viz, h = V.h, W = window.__widgets;

  function norm(s) {
    return String(s || '').trim().toLowerCase().replace(/,/g, '').replace(/\s+/g, ' ');
  }

  function accepted(field, value) {
    const got = norm(value);
    if (!got) return false;
    return (field.accept || []).some(a => norm(a) === got);
  }

  W.wavelab = function (args) {
    const a = args || {};
    const root = V.card(a.title || 'Lab', a.about || 'Read the evidence, then check. This is a simplified model.');
    const note = h('p', { class: 'wave-note', text: a.note || 'Simplified model. The cards are teaching evidence, not a live measurement of this machine.' });
    const evidence = h('pre', { class: 'wave-evidence', text: a.evidence || '' });
    evidence.setAttribute('aria-label', a.evidenceName || 'Lab evidence');
    const controls = h('div', { class: 'wave-controls' });
    const state = Object.assign({}, a.start || {});
    function paint() {
      if (typeof a.render === 'string') {
        try { evidence.textContent = Function('state', 'return (' + a.render + ')(state);')(state); }
        catch (e) { evidence.textContent = a.evidence || ''; }
      }
    }
    (a.buttons || []).forEach(btn => {
      V.button(controls, btn.label, () => {
        Object.assign(state, btn.set || {});
        if (btn.toggle) state[btn.toggle] = !state[btn.toggle];
        paint();
      });
    });
    (a.selects || []).forEach(sel => {
      V.select(controls, sel.label, sel.options.map(o => [o, o]), v => { state[sel.key] = v; paint(); }, state[sel.key] || sel.options[0]);
    });
    paint();
    const form = h('div', { class: 'wave-form' });
    const inputs = {};
    (a.fields || []).forEach(field => {
      const row = h('div', { class: 'wave-row' });
      const lab = h('label', { text: field.label });
      lab.htmlFor = a.id + '-' + field.id;
      row.append(lab);
      if (field.kind === 'choice') {
        const sel = h('select', { id: a.id + '-' + field.id });
        sel.append(h('option', { value: '', text: 'Choose' }));
        (field.options || []).forEach(opt => sel.append(h('option', { value: opt.v, text: opt.text })));
        row.append(sel);
        inputs[field.id] = sel;
      } else {
        const inp = h('input', { id: a.id + '-' + field.id, type: 'text' });
        inp.setAttribute('autocomplete', 'off');
        row.append(inp);
        inputs[field.id] = inp;
      }
      form.append(row);
    });
    const out = h('p', { class: 'wave-result', text: 'Answer, then press Check. The result appears here.' });
    out.setAttribute('role', 'status');
    const row = h('div', { class: 'wave-row' });
    V.button(row, 'Check', () => {
      const messages = [];
      let ok = true;
      (a.fields || []).forEach(field => {
        const raw = inputs[field.id].value;
        if (field.kind === 'choice') {
          const opt = (field.options || []).find(o => o.v === raw);
          if (!opt) { ok = false; messages.push(field.empty || (field.label + ' is empty. Choose an answer, then check again.')); return; }
          if (!opt.ok) { ok = false; messages.push(opt.msg); }
          return;
        }
        if (!String(raw || '').trim()) { ok = false; messages.push(field.empty || (field.label + ' is empty.')); return; }
        if (!accepted(field, raw)) {
          ok = false;
          const hit = (field.wrong || []).find(w => (w.match || []).some(m => norm(m) === norm(raw)));
          messages.push(hit ? hit.msg : (field.miss || ('The ' + field.label + ' box is wrong. Look at the evidence.')));
        }
      });
      out.className = 'wave-result ' + (ok ? 'ok' : 'bad');
      out.textContent = ok ? (a.success || 'Checked. The answers match the evidence.') : messages.join(' ');
    }, true);
    root.append(note, evidence, controls, form, row, out);
    return root;
  };

  W.wavedl = function (args) {
    const a = args || {};
    const root = V.card(a.title || 'Project files', a.about || 'Each download keeps its name. The hash is recorded beside the file.');
    (a.files || []).forEach(file => {
      const line = h('p', { class: 'wave-dl' });
      const btn = h('button', { type: 'button', text: 'Download ' + file.name });
      btn.addEventListener('click', () => {
        const bytes = Uint8Array.from(atob(file.b64), c => c.charCodeAt(0));
        const blob = new Blob([bytes], { type: 'application/octet-stream' });
        const link = document.createElement('a');
        link.href = URL.createObjectURL(blob);
        link.download = file.name;
        document.body.appendChild(link);
        link.click();
        setTimeout(() => { URL.revokeObjectURL(link.href); link.remove(); }, 1000);
      });
      const copy = h('button', { type: 'button', text: 'Copy ' + file.name + ' as base64' });
      copy.addEventListener('click', () => {
        if (navigator.clipboard && navigator.clipboard.writeText) navigator.clipboard.writeText(file.b64);
      });
      line.append(btn, document.createTextNode(' SHA-256 ' + file.sha + ' '), copy);
      root.append(line);
    });
    return root;
  };
})();
