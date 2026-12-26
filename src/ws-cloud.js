/* Cloud Computing labs and diagrams. Each lab owns its controls. Teaching models, not a cloud account. */
(function () {
  'use strict';
  const V = window.__viz, h = V.h, W = window.__widgets;

  function norm(s) {
    return String(s || '').trim().toLowerCase().replace(/,/g, '').replace(/\s+/g, ' ');
  }
  function note(text) {
    return h('p', { class: 'wave-note', text: text });
  }
  function resultBox() {
    return h('p', { class: 'wave-result', text: 'Use the controls, then check.', role: 'status' });
  }
  function setResult(el, text, kind) {
    el.className = 'wave-result' + (kind ? ' ' + kind : '');
    el.textContent = text;
  }
  function evidence(label) {
    const pre = h('pre', { class: 'wave-evidence', text: '' });
    pre.setAttribute('aria-label', label);
    return pre;
  }
  function field(form, labId, id, label, kind, options) {
    const row = h('div', { class: 'wave-row' });
    const lab = h('label', { text: label });
    lab.htmlFor = labId + '-' + id;
    row.append(lab);
    let input;
    if (kind === 'choice') {
      input = h('select', { id: labId + '-' + id });
      input.append(h('option', { value: '', text: 'Choose' }));
      options.forEach(function (opt) { input.append(h('option', { value: opt.v, text: opt.text })); });
    } else {
      input = h('input', { id: labId + '-' + id, type: 'text' });
      input.setAttribute('autocomplete', 'off');
    }
    row.append(input);
    form.append(row);
    return input;
  }
  function gradeChoice(input, options, empty) {
    const opt = options.find(function (o) { return o.v === input.value; });
    if (!opt) return empty;
    if (!opt.ok) return opt.msg;
    return '';
  }
  function gradeText(input, accept, miss, wrong) {
    const got = norm(input.value);
    if (!got) return miss.replace('Look', 'The box is empty. Look');
    const plain = got.replace(/ addresses$/, '');
    if (accept.some(function (a) { return norm(a) === got || norm(a) === plain; })) return '';
    const hit = (wrong || []).find(function (w) { return w.match.some(function (m) { return norm(m) === got || norm(m) === plain; }); });
    return hit ? hit.msg : miss;
  }
  function fig(title, about, label, view, draw) {
    const root = V.card(title, about);
    const box = h('div', { class: 'wave-fig art' });
    box.setAttribute('role', 'img');
    box.setAttribute('aria-label', label);
    const svg = V.s('svg', { viewBox: view, width: '760', height: view.split(' ')[3] });
    draw(svg);
    box.append(svg);
    root.append(box);
    return root;
  }
  function add(svg, name, attrs) { svg.append(V.s(name, attrs)); }
  function label(svg, x, y, text, cls) { add(svg, 'text', { x: x, y: y, class: cls || 'tx', text: text }); }
  function panel(svg, x, y, w, hgt, cls) { add(svg, 'rect', { x: x, y: y, width: w, height: hgt, rx: 8, class: cls || 'panel' }); }

  W.cloudmodels = function () {
    return fig('Who patches the machine', 'IaaS leaves the operating system on your side. PaaS and SaaS put the machine under the provider.', 'Who patches the operating system', '0 0 760 220', function (svg) {
      [['IaaS', 'you patch the OS', 'a', 24], ['PaaS', 'provider patches the OS', 'b', 268], ['SaaS', 'provider runs the app', 'ok', 512]].forEach(function (row) {
        panel(svg, row[3], 36, 224, 140, row[2]);
        label(svg, row[3] + 112, 88, row[0], 'tp mid');
        label(svg, row[3] + 112, 118, row[1], 'tp mid');
      });
      label(svg, 24, 204, 'The higher the model, the less of the machine stays on your side.', 'tx');
    });
  };
  W.cloudzones = function () {
    return fig('Two zones and one load balancer', 'Two copies in zone A disappear together. One copy in zone B can still answer.', 'Zone loss with two placements', '0 0 760 250', function (svg) {
      panel(svg, 280, 16, 200, 48, 'a');
      label(svg, 380, 46, 'load balancer', 'tp mid');
      panel(svg, 24, 96, 340, 120, 'bad');
      label(svg, 194, 128, 'zone A lost', 'tp mid');
      label(svg, 194, 156, 'both copies gone', 'tp mid');
      label(svg, 194, 184, 'same-zone placement', 'tp mid');
      panel(svg, 396, 96, 340, 120, 'ok');
      label(svg, 566, 128, 'zone B still up', 'tp mid');
      label(svg, 566, 156, 'one copy remains', 'tp mid');
      label(svg, 566, 184, 'one copy in each zone', 'tp mid');
      add(svg, 'path', { d: 'M380 64 L194 96', class: 'sbad w3' });
      add(svg, 'path', { d: 'M380 64 L566 96', class: 'sok w3' });
    });
  };
  W.cloudrecoverfig = function () {
    return fig('Recovery point and recovery time', 'Backups at minute 0 and minute 60. Failure at minute 95. The gap is 35 minutes. The restore takes 40 minutes.', 'Backup timeline', '0 0 760 200', function (svg) {
      add(svg, 'line', { x1: 40, y1: 90, x2: 720, y2: 90, class: 'smu w2' });
      [[0, '0'], [60, '60'], [95, '95'], [135, '135']].forEach(function (tick) {
        const x = 40 + tick[0] * 4.8;
        add(svg, 'line', { x1: x, y1: 78, x2: x, y2: 102, class: 'sink w2' });
        label(svg, x, 128, 'minute ' + tick[1], 'tx mid');
      });
      label(svg, 40, 48, 'backup', 'tok');
      label(svg, 328, 48, 'last backup', 'tok');
      label(svg, 470, 48, 'failure', 'tbad');
      label(svg, 620, 48, 'restore ends', 'tb');
      label(svg, 40, 172, 'Recovery point is 95 − 60 = 35. Recovery time is 40. The failure minute is not the data lost.', 'tx');
    });
  };

  W.cloudpatch = function (args) {
    const a = args || {};
    const id = a.id || 'lab-cloud-patch';
    const root = V.card(a.title || 'Who patches the machine', a.about || 'Mark who patches the operating system.');
    root.append(note('Simplified model. The cards are the three service models. They are not a live account.'));
    const marks = { iaas: '', paas: '', saas: '' };
    let model = 'iaas', owner = 'you', used = false;
    const controls = h('div', { class: 'wave-controls' });
    V.select(controls, 'Model', [['iaas', 'IaaS'], ['paas', 'PaaS'], ['saas', 'SaaS']], function (v) { model = v; }, 'iaas');
    V.select(controls, 'Who patches the OS', [['you', 'you'], ['provider', 'provider']], function (v) { owner = v; }, 'you');
    V.button(controls, 'Mark this model', function () { marks[model] = owner; used = true; draw(); });
    const ev = evidence('Who patches the operating system');
    function draw() {
      ev.textContent = ['IaaS: ' + (marks.iaas || 'not marked'), 'PaaS: ' + (marks.paas || 'not marked'), 'SaaS: ' + (marks.saas || 'not marked')].join('\n');
    }
    const form = h('div', { class: 'wave-form' });
    const iaas = field(form, id, 'iaas', 'IaaS', 'text');
    const paas = field(form, id, 'paas', 'PaaS', 'text');
    const saas = field(form, id, 'saas', 'SaaS', 'text');
    const out = resultBox();
    const row = h('div', { class: 'wave-row' });
    V.button(row, 'Check', function () {
      if (!used || !marks.iaas || !marks.paas || !marks.saas) { setResult(out, 'Mark who patches the operating system on all three models, then check.', 'bad'); return; }
      const you = ['you', 'the customer', 'the reader', 'i'];
      const prov = ['provider', 'the provider', 'the cloud provider'];
      const msgs = [
        gradeText(iaas, you, 'The IaaS box is wrong. In IaaS the operating system is on your side of the line. Look at the service-model table in this section.', [
          { match: prov, msg: 'The IaaS box is wrong. In IaaS the operating system is on your side of the line. Look at the service-model table in this section.' },
        ]),
        gradeText(paas, prov, 'The PaaS box is wrong. Look at the PaaS row. The provider runs the runtime and the machine under it.', [
          { match: you, msg: 'The PaaS box is wrong. Look at the PaaS row. The provider runs the runtime and the machine under it.' },
        ]),
        gradeText(saas, prov, 'The SaaS box is wrong. For SaaS the provider runs the application and the machine under it. Look at the SaaS row of the same table.', [
          { match: you, msg: 'The SaaS box is wrong. For SaaS the provider runs the application and the machine under it. Look at the SaaS row of the same table.' },
        ]),
      ].filter(Boolean);
      if (msgs.length) setResult(out, msgs.join(' '), 'bad');
      else setResult(out, 'IaaS leaves the operating system with you. PaaS and SaaS leave it with the provider.', 'ok');
    }, true);
    root.append(controls, ev, form, row, out);
    draw();
    return root;
  };

  W.cloudaddr = function (args) {
    const a = args || {};
    const id = a.id || 'lab-cloud-addresses';
    const root = V.card(a.title || 'Usable addresses', a.about || 'Choose a provider and count the usable addresses.');
    root.append(note('Simplified model. The subnet is 10.20.0.0/20. The reserved list is the teaching rule for that provider.'));
    let provider = 'aws';
    const seen = {};
    const controls = h('div', { class: 'wave-controls' });
    const ev = evidence('Reserved addresses for the chosen provider');
    function draw() {
      seen[provider] = true;
      if (provider === 'google') {
        ev.textContent = 'Provider: Google Cloud\nSubnet: 10.20.0.0/20\nSize: 4096\nReserved: 10.20.0.0, 10.20.0.1, 10.20.15.254, 10.20.15.255\nReserved count: 4';
      } else {
        const name = provider === 'aws' ? 'AWS' : 'Azure';
        ev.textContent = 'Provider: ' + name + '\nSubnet: 10.20.0.0/20\nSize: 4096\nReserved: network, gateway, two further addresses, and broadcast\nReserved count: 5';
      }
    }
    V.select(controls, 'Provider', [['aws', 'AWS'], ['azure', 'Azure'], ['google', 'Google Cloud']], function (v) { provider = v; draw(); }, 'aws');
    const form = h('div', { class: 'wave-form' });
    const count = field(form, id, 'usable', 'Usable addresses', 'text');
    const out = resultBox();
    const row = h('div', { class: 'wave-row' });
    V.button(row, 'Check', function () {
      if (!seen.google || !(seen.aws || seen.azure)) { setResult(out, 'Read the reserved list for Google Cloud and for AWS or Azure, then check.', 'bad'); return; }
      const want = provider === 'google' ? ['4092'] : ['4091'];
      const msg = gradeText(count, want, 'The count box is wrong. Some addresses are reserved. Read the reserved list for the provider you chose.', [
        { match: ['4096'], msg: 'The count box is wrong. 4,096 is the size of the subnet. Some addresses are reserved. Read the reserved list for the provider you chose.' },
        { match: ['4091'], msg: provider === 'google' ? 'The count box is wrong. Google Cloud reserves four addresses in a primary range, not five. Look at the four addresses listed for this /20.' : 'The count box is wrong. Read the reserved list for the provider you chose.' },
        { match: ['4092'], msg: 'The count box is wrong. AWS and Azure each reserve five addresses. Look at the reserved list for the provider you chose.' },
      ]);
      if (msg) setResult(out, count.value.trim() ? msg : 'The count box is empty. Read the reserved list for the provider you chose.', 'bad');
      else setResult(out, provider === 'google' ? 'Google Cloud leaves 4092 usable addresses on this /20.' : 'AWS and Azure leave 4091 usable addresses on this /20.', 'ok');
    }, true);
    root.append(controls, ev, form, row, out);
    draw();
    return root;
  };

  W.clouddeny = function (args) {
    const a = args || {};
    const id = a.id || 'lab-cloud-deny';
    const root = V.card(a.title || 'Which firewall can deny', a.about || 'Try Add deny on each instance firewall.');
    root.append(note('Simplified model. Add deny records whether that control stores a deny rule. All three controls are stateful.'));
    const tried = {};
    let control = 'aws';
    const controls = h('div', { class: 'wave-controls' });
    const ev = evidence('Add deny on the chosen firewall');
    function draw() {
      const names = { aws: 'AWS security group', azure: 'Azure network security group', google: 'Google Cloud VPC firewall rule' };
      const result = !tried[control] ? 'Add deny has not been tried.' : (control === 'aws' ? 'refused: this control stores allow rules only' : 'accepted: this control can deny');
      ev.textContent = names[control] + '\n' + result + '\nStateful: a reply to an allowed request is allowed.';
    }
    V.select(controls, 'Control', [['aws', 'AWS security group'], ['azure', 'Azure network security group'], ['google', 'Google Cloud VPC firewall rule']], function (v) { control = v; draw(); }, 'aws');
    V.button(controls, 'Add deny', function () { tried[control] = true; draw(); });
    const form = h('div', { class: 'wave-form' });
    const aws = field(form, id, 'aws', 'AWS security group', 'text');
    const azure = field(form, id, 'azure', 'Azure network security group', 'text');
    const google = field(form, id, 'google', 'Google Cloud VPC firewall rule', 'text');
    const stateful = field(form, id, 'stateful', 'Are the three controls stateful', 'text');
    const out = resultBox();
    const row = h('div', { class: 'wave-row' });
    V.button(row, 'Check', function () {
      if (!tried.aws || !tried.azure || !tried.google) { setResult(out, 'Try Add deny on all three controls, then check.', 'bad'); return; }
      const refused = ['refused', 'no', 'cannot deny', 'allow only'];
      const accepted = ['accepted', 'yes', 'can deny'];
      const msgs = [
        gradeText(aws, refused, 'The AWS security group box is wrong. That control stores allow rules only. Look at the AWS security-group card, then try Add deny again.', [
          { match: accepted, msg: 'The AWS security group box is wrong. That control stores allow rules only. Look at the AWS security-group card, then try Add deny again.' },
        ]),
        gradeText(azure, accepted, 'The Azure box is wrong. A network security group rule’s action is Allow or deny. Look at the Azure card.', [
          { match: refused, msg: 'The Azure box is wrong. A network security group rule’s action is Allow or deny. Look at the Azure card.' },
        ]),
        gradeText(google, accepted, 'The Google Cloud box is wrong. A VPC firewall rule can allow or deny. Look at the Google Cloud card.', [
          { match: refused, msg: 'The Google Cloud box is wrong. A VPC firewall rule can allow or deny. Look at the Google Cloud card.' },
        ]),
        gradeText(stateful, ['yes', 'stateful'], 'The stateful box is wrong. These three controls remember an allowed request and allow the reply. Look at the note under the cards.', [
          { match: ['no', 'stateless'], msg: 'The stateful box is wrong. These three controls remember an allowed request and allow the reply. Look at the note under the cards.' },
        ]),
      ].filter(Boolean);
      if (msgs.length) setResult(out, msgs.join(' '), 'bad');
      else setResult(out, 'The AWS security group refused the deny. Azure and Google Cloud accepted it. All three are stateful.', 'ok');
    }, true);
    root.append(controls, ev, form, row, out);
    draw();
    return root;
  };

  W.cloudzone = function (args) {
    const a = args || {};
    const id = a.id || 'lab-cloud-zone';
    const root = V.card(a.title || 'Lose one zone', a.about || 'Place the copies, then fail a zone.');
    root.append(note('Simplified model. Fail zone removes every copy in the zone you fail. The load balancer answers only while a healthy copy remains.'));
    let place = 'same', failed = '';
    const seen = {};
    const controls = h('div', { class: 'wave-controls' });
    const ev = evidence('Copies after the zone failure');
    function copies() {
      if (place === 'same') return failed === 'a' ? { a: 0, b: 0 } : { a: 2, b: 0 };
      return failed === 'a' ? { a: 0, b: 1 } : failed === 'b' ? { a: 1, b: 0 } : { a: 1, b: 1 };
    }
    function draw() {
      const c = copies();
      const healthy = c.a + c.b;
      ev.textContent = 'Placement: ' + (place === 'same' ? 'both copies in zone A' : 'one copy in zone A and one in zone B') + '\nFailed zone: ' + (failed || 'none') + '\nZone A copies: ' + c.a + '\nZone B copies: ' + c.b + '\nLoad balancer: ' + (healthy ? 'a healthy copy remains' : 'no healthy copy');
    }
    V.select(controls, 'Placement', [['same', 'both copies in zone A'], ['split', 'one copy in each zone']], function (v) { place = v; failed = ''; draw(); }, 'same');
    V.button(controls, 'Fail zone A', function () { failed = 'a'; seen[place] = true; draw(); });
    const form = h('div', { class: 'wave-form' });
    const same = field(form, id, 'same-zone', 'Does the same-zone placement survive', 'text');
    const split = field(form, id, 'split-zone', 'Does the split placement survive', 'text');
    const out = resultBox();
    const row = h('div', { class: 'wave-row' });
    V.button(row, 'Check', function () {
      if (!seen.same || !seen.split) { setResult(out, 'Fail zone A for both placements, then check.', 'bad'); return; }
      const msgs = [
        gradeText(same, ['no', 'does not survive', '0 copies'], 'The placement box is wrong. Both copies sit in the zone that failed. Put one copy in the other zone, then fail a zone again.', [
          { match: ['yes', 'survives', 'zone-redundant'], msg: 'The placement box is wrong. Both copies sit in the zone that failed. Put one copy in the other zone, then fail a zone again.' },
        ]),
        gradeText(split, ['yes', 'survives', '1 copy'], 'The answer box is wrong. One copy sat in the zone that did not fail. Look at the two zone cards after Fail zone.', [
          { match: ['no', 'does not survive'], msg: 'The answer box is wrong. The load balancer has no healthy copy left only when every copy was in the failed zone. Look at the split placement.' },
        ]),
      ].filter(Boolean);
      if (msgs.length) setResult(out, msgs.join(' '), 'bad');
      else setResult(out, 'Two copies in one zone disappear together. One copy in the other zone still answers.', 'ok');
    }, true);
    root.append(controls, ev, form, row, out);
    draw();
    return root;
  };

  W.cloudrecover = function (args) {
    const a = args || {};
    const id = a.id || 'lab-cloud-recovery';
    const root = V.card(a.title || 'Recovery point and recovery time', a.about || 'Read the labelled backup timeline.');
    root.append(note('Simplified model. The timeline is a labelled fixture, not a provider backup service.'));
    let step = 0;
    const controls = h('div', { class: 'wave-controls' });
    const ev = evidence('Backup timeline');
    const marks = [
      'Backups at minute 0 and minute 60.',
      'Failure at minute 95.',
      'Last backup before the failure: minute 60.',
      'Restore takes 40 minutes.',
    ];
    function draw() { ev.textContent = marks.slice(0, step + 1).join('\n'); }
    V.button(controls, 'Next mark', function () { step = Math.min(step + 1, marks.length - 1); draw(); });
    const form = h('div', { class: 'wave-form' });
    const backup = field(form, id, 'last-backup', 'Last backup', 'text');
    const gap = field(form, id, 'recovery-point', 'Recovery-point gap', 'text');
    const restore = field(form, id, 'recovery-time', 'Recovery time', 'text');
    const out = resultBox();
    const row = h('div', { class: 'wave-row' });
    V.button(row, 'Check', function () {
      if (step < marks.length - 1) { setResult(out, 'Step through every mark on the timeline, then check.', 'bad'); return; }
      const swapped = (norm(gap.value).indexOf('40') === 0 && norm(restore.value).indexOf('35') === 0);
      const msgs = [];
      const b = gradeText(backup, ['60', 'minute 60'], 'The last-backup box is wrong. Mark the last backup before the failure.', []);
      if (b) msgs.push(backup.value.trim() ? b : 'The last-backup box is empty. Mark the last backup on the timeline.');
      if (swapped) msgs.push('Those two boxes are swapped, or one of them is. Recovery point is the gap back to the last backup. Recovery time is how long the restore takes. Read both marks on the timeline.');
      else {
        const g = gradeText(gap, ['35', '35 minutes', '35 min'], 'The recovery-point box is wrong. Mark the last backup on the timeline, then subtract.', [
          { match: ['95', '95 minutes'], msg: 'The recovery-point box is wrong. The failure minute is not the amount of data lost. Mark the last backup on the timeline, then subtract.' },
          { match: ['40', '40 minutes', '40 min'], msg: 'Those two boxes are swapped, or one of them is. Recovery point is the gap back to the last backup. Recovery time is how long the restore takes. Read both marks on the timeline.' },
        ]);
        if (g) msgs.push(gap.value.trim() ? g : 'The recovery-point box is empty. Read the gap on the timeline.');
        const r = gradeText(restore, ['40', '40 minutes', '40 min'], 'The recovery-time box is wrong. Read how long the restore takes.', [
          { match: ['35', '35 minutes', '35 min'], msg: 'Those two boxes are swapped, or one of them is. Recovery point is the gap back to the last backup. Recovery time is how long the restore takes. Read both marks on the timeline.' },
        ]);
        if (r) msgs.push(restore.value.trim() ? r : 'The recovery-time box is empty. Read the restore mark.');
      }
      if (msgs.length) setResult(out, msgs.join(' '), 'bad');
      else setResult(out, 'The last backup is minute 60. The recovery-point gap is 35 minutes. The recovery time is 40 minutes.', 'ok');
    }, true);
    root.append(controls, ev, form, row, out);
    draw();
    return root;
  };

  W.cloudscale = function (args) {
    const a = args || {};
    const id = a.id || 'lab-cloud-scale';
    const root = V.card(a.title || 'Autoscaling changes the copy count', a.about || 'Set the load and read the copy count.');
    root.append(note('Simplified model. Minimum 2, desired 2, maximum 4. The load line is a teaching line, not a provider metric.'));
    let load = 'below';
    const seen = {};
    const controls = h('div', { class: 'wave-controls' });
    const ev = evidence('Copy count for the chosen load');
    function draw() {
      seen[load] = true;
      const count = load === 'below' ? 2 : 4;
      ev.textContent = 'Minimum 2. Desired 2. Maximum 4.\nLoad: ' + load + ' the scale-out line\nCopies running: ' + count;
    }
    V.select(controls, 'Load', [['below', 'below the line'], ['above', 'above the line']], function (v) { load = v; draw(); }, 'below');
    const form = h('div', { class: 'wave-form' });
    const count = field(form, id, 'copies', 'Copy count', 'text');
    const out = resultBox();
    const row = h('div', { class: 'wave-row' });
    V.button(row, 'Check', function () {
      if (!seen.below || !seen.above) { setResult(out, 'Set the load below the line and above the line, then check.', 'bad'); return; }
      const want = load === 'below' ? ['2', 'two'] : ['4', 'four'];
      const msg = gradeText(count, want, 'The copy-count box is wrong. Set the load, then read the count.', [
        { match: ['5', '6', '8'], msg: 'The copy-count box is wrong. This group’s maximum is 4. Read the maximum on the group card.' },
        { match: ['1', 'one'], msg: 'The copy-count box is wrong. Autoscaling changes how many copies run. A zone loss is Lab 4. Set the load, then read the count.' },
      ]);
      if (msg) setResult(out, count.value.trim() ? msg : 'The copy-count box is empty. Read the count on the evidence.', 'bad');
      else setResult(out, load === 'below' ? 'Load below the line keeps 2 copies.' : 'Load above the line raises the group to 4, and not above 4.', 'ok');
    }, true);
    root.append(controls, ev, form, row, out);
    draw();
    return root;
  };

  W.cloudmatch = function (args) {
    const a = args || {};
    const id = a.id || 'lab-cloud-match';
    const root = V.card(a.title || 'Match the name', a.about || 'Name one idea on three providers.');
    root.append(note('Simplified model. The names come from the matching table. The services are not identical.'));
    let idea = 'object';
    const seen = {};
    const controls = h('div', { class: 'wave-controls' });
    const ev = evidence('The idea to match');
    function draw() {
      seen[idea] = true;
      ev.textContent = idea === 'object' ? 'Idea: object storage\nLook up the three names in the matching table.' : 'Idea: zone inside a region\nLook up the three names in the matching table.';
    }
    V.select(controls, 'Idea', [['object', 'object storage'], ['zone', 'zone inside a region']], function (v) { idea = v; draw(); }, 'object');
    const form = h('div', { class: 'wave-form' });
    const aws = field(form, id, 'aws', 'AWS', 'text');
    const azure = field(form, id, 'azure', 'Azure', 'text');
    const google = field(form, id, 'google', 'Google Cloud', 'text');
    const out = resultBox();
    const row = h('div', { class: 'wave-row' });
    V.button(row, 'Check', function () {
      if (!seen.object || !seen.zone) { setResult(out, 'Choose both ideas, then check the idea now on screen.', 'bad'); return; }
      const same = norm(aws.value) && norm(aws.value) === norm(azure.value) && norm(azure.value) === norm(google.value);
      if (same) { setResult(out, 'The three name boxes do not match. Each provider has its own name. Fill AWS, Azure and Google Cloud from the same row.', 'bad'); return; }
      const spec = idea === 'object'
        ? [['aws', aws, ['s3', 'amazon s3'], 'The AWS box is wrong. Cloud Storage is the Google Cloud name. Look at the object-storage row of the matching table.'],
           ['azure', azure, ['blob storage', 'azure blob storage', 'blobs'], 'The Azure box is wrong. Look at the object-storage row of the matching table.'],
           ['google', google, ['cloud storage'], 'The Google Cloud box is wrong. The matching table says Cloud Storage. Look at the object-storage row.']]
        : [['aws', aws, ['availability zone', 'az'], 'The AWS box is wrong. Look at the zone row of the matching table.'],
           ['azure', azure, ['availability zone'], 'The Azure box is wrong. Look at the zone row of the matching table.'],
           ['google', google, ['zone'], 'The Google Cloud box is wrong. Google Cloud says zone. Look at the zone row of the matching table.']];
      const msgs = [];
      spec.forEach(function (rowSpec) {
        const wrong = idea === 'object' && rowSpec[0] === 'aws' ? [{ match: ['cloud storage', 'gcs', 'blob storage'], msg: rowSpec[3] }] : [];
        const msg = gradeText(rowSpec[1], rowSpec[2], rowSpec[3], wrong);
        if (msg && idea === 'object' && rowSpec[0] === 'google' && ['gcs', 'google cloud storage'].indexOf(norm(google.value)) >= 0) {
          msgs.push('The Google Cloud box is wrong. The matching table says Cloud Storage, not GCS.');
        } else if (msg) msgs.push(rowSpec[1].value.trim() ? msg : 'The ' + rowSpec[0] + ' box is empty. Look at the matching table.');
      });
      if (msgs.length) setResult(out, msgs.join(' '), 'bad');
      else setResult(out, 'The three names match the row for the idea on screen.', 'ok');
    }, true);
    root.append(controls, ev, form, row, out);
    draw();
    return root;
  };

  W.clouddesign = function (args) {
    const a = args || {};
    const id = a.id || 'lab-cloud-designs';
    const root = V.card(a.title || 'A different pair of designs', a.about || 'Fail one zone on design C and design D.');
    root.append(note('Simplified model. Design C and design D use their own illustration rates. Those rates are not a checked provider price. The monthly totals stay hidden until Check.'));
    let design = 'c', failed = false;
    const seen = {};
    const controls = h('div', { class: 'wave-controls' });
    const ev = evidence('Design after one zone fails');
    function draw() {
      const left = !failed ? 'both copies placed' : (design === 'c' ? 'no copy remains' : 'one copy remains');
      ev.textContent = 'Design ' + design.toUpperCase() + ': ' + (design === 'c' ? 'both copies in one zone' : 'one copy in each zone') + '\nZone failed: ' + (failed ? 'yes' : 'no') + '\nAfter the failure: ' + left;
    }
    V.select(controls, 'Design', [['c', 'design C'], ['d', 'design D']], function (v) { design = v; failed = false; draw(); }, 'c');
    V.button(controls, 'Fail one zone', function () { failed = true; seen[design] = true; draw(); });
    const serves = [
      { v: 'c', text: 'Design C, because it is cheaper', ok: false, msg: 'Fail the zone, then read whether a copy remains.' },
      { v: 'd', text: 'Design D', ok: true },
      { v: 'neither', text: 'Neither, because a load balancer cannot use two zones', ok: false, msg: 'Design D still has a copy in the zone that did not fail.' },
    ];
    const gives = [
      { v: 'copy', text: 'It gives up the copy that would still serve', ok: true },
      { v: 'nothing', text: 'Nothing, because both designs keep a copy', ok: false, msg: 'Design C puts both copies in the zone that failed.' },
      { v: 'price', text: 'The monthly figure from the cost example', ok: false, msg: 'The choice is not a price copied from the cost example. Say which design still serves.' },
    ];
    const form = h('div', { class: 'wave-form' });
    const servesIn = field(form, id, 'still-serves', 'Which design still serves', 'choice', serves);
    const givesIn = field(form, id, 'gives-up', 'What the cheaper design gives up', 'choice', gives);
    const out = resultBox();
    const row = h('div', { class: 'wave-row' });
    V.button(row, 'Check', function () {
      if (!seen.c || !seen.d) { setResult(out, 'Fail one zone on design C and on design D, then check.', 'bad'); return; }
      const msgs = [
        gradeChoice(servesIn, serves, 'Which design still serves is empty. Choose an answer, then check again.'),
        gradeChoice(givesIn, gives, 'What the cheaper design gives up is empty. Choose an answer, then check again.'),
      ].filter(Boolean);
      if (msgs.length) setResult(out, msgs.join(' '), 'bad');
      else setResult(out, 'Design D still serves. The cheaper design gives up the copy that would still serve. Design C totals 26.90. Design D totals 103.55.', 'ok');
    }, true);
    root.append(controls, ev, form, row, out);
    draw();
    return root;
  };
})();
