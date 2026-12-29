/* Project-file downloads. The lab engines live in the chapter files. */
(function () {
  'use strict';
  const V = window.__viz, h = V.h, W = window.__widgets;
  W.wavedl = function (args) {
    const a = args || {};
    const root = V.card(a.title || 'Project files', a.about || 'Each download keeps its name. The hash is recorded beside the file.');
    (a.files || []).forEach(function (file) {
      const line = h('p', { class: 'wave-dl' });
      const btn = h('button', { type: 'button', class: 'btn', text: 'Download ' + file.name });
      btn.addEventListener('click', function () {
        const bytes = Uint8Array.from(atob(file.b64), function (c) { return c.charCodeAt(0); });
        const blob = new Blob([bytes], { type: 'application/octet-stream' });
        const link = document.createElement('a');
        link.href = URL.createObjectURL(blob);
        link.download = file.name;
        document.body.appendChild(link);
        link.click();
        setTimeout(function () { URL.revokeObjectURL(link.href); link.remove(); }, 1000);
      });
      const copy = h('button', { type: 'button', class: 'btn sec', text: 'Copy ' + file.name + ' as base64' });
      copy.addEventListener('click', function () {
        if (navigator.clipboard && navigator.clipboard.writeText) navigator.clipboard.writeText(file.b64);
      });
      line.append(btn, copy, h('span', { class: 'wave-sha', text: ' SHA-256 ' + file.sha }));
      root.append(line);
    });
    return root;
  };
})();
