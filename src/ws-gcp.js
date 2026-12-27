/* Google Cloud labs and drawings. Labs are teaching models. Drawings have no controls. */
(function () {
  'use strict';
  const V = window.__viz, h = V.h, W = window.__widgets;

  function note(text) { return h('p', { class: 'wave-note', text: text }); }
  function resultBox() { return h('p', { class: 'wave-result', text: 'Use the controls, then check.', role: 'status' }); }
  function setResult(el, text, kind) {
    el.className = 'wave-result' + (kind ? ' ' + kind : '');
    el.textContent = text;
  }
  function evidence(label) {
    const pre = h('pre', { class: 'wave-evidence', text: '' });
    pre.setAttribute('aria-label', label);
    return pre;
  }
  function field(form, labId, id, label, options) {
    const row = h('div', { class: 'wave-row' });
    const lab = h('label', { text: label });
    lab.htmlFor = labId + '-' + id;
    row.append(lab);
    const input = h('select', { id: labId + '-' + id });
    input.append(h('option', { value: '', text: 'Choose' }));
    options.forEach(function (opt) { input.append(h('option', { value: opt.v, text: opt.text })); });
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
  function panel(svg, x, y, w, hgt, cls, border) {
    add(svg, 'rect', { x: x, y: y, width: w, height: hgt, rx: 8, class: cls || 'panel' });
    add(svg, 'rect', { x: x, y: y, width: w, height: hgt, rx: 8, class: (border || 'smu3 w2') });
  }
  function arrow(svg, x1, y1, x2, y2, cls) {
    const a = Math.atan2(y2 - y1, x2 - x1), s = 8, q = 0.45;
    const p1x = (x2 - s * Math.cos(a - q)).toFixed(1), p1y = (y2 - s * Math.sin(a - q)).toFixed(1);
    const p2x = (x2 - s * Math.cos(a + q)).toFixed(1), p2y = (y2 - s * Math.sin(a + q)).toFixed(1);
    add(svg, 'path', { d: 'M' + x1 + ' ' + y1 + 'L' + x2 + ' ' + y2, class: (cls || 'sink') + ' w3' });
    add(svg, 'path', { d: 'M' + p1x + ' ' + p1y + 'L' + x2 + ' ' + y2 + 'L' + p2x + ' ' + p2y, class: (cls || 'sink') + ' w3' });
  }

  function labShell(args, title, about, intro) {
    const a = args || {};
    const root = V.card(a.title || title, a.about || about);
    root.append(note(intro));
    return { a: a, id: a.id || 'lab', root: root };
  }
  function finish(root, form, opts, question, ready, okText, id) {
    const ans = field(form, id, 'answer', question, opts);
    const out = resultBox();
    const row = h('div', { class: 'wave-row' });
    V.button(row, 'Check', function () {
      if (!ready()) { setResult(out, 'Use the control, then check.', 'bad'); return; }
      const msg = gradeChoice(ans, opts, 'The answer is empty. Choose an answer, then check again.');
      if (msg) setResult(out, msg, 'bad');
      else setResult(out, okText, 'ok');
    }, true);
    root.append(form, row, out);
  }

  W.gcpbadgefig = function () {
    return fig('A person beside a service account', 'A person signs in. A service account is the badge a program wears.',
      'A person card and a service account card', '0 0 760 200', function (svg) {
        panel(svg, 24, 24, 340, 150, 'a', 'sink w2');
        label(svg, 194, 58, 'person', 'tp mid');
        label(svg, 194, 92, 'signs in', 'tp mid');
        label(svg, 194, 126, 'a user account', 'tp mid');
        panel(svg, 396, 24, 340, 150, 'ok', 'sink w2');
        label(svg, 566, 58, 'service account', 'tp mid');
        label(svg, 566, 92, 'worn by a program', 'tp mid');
        label(svg, 566, 126, 'an email address', 'tp mid');
      });
  };
  W.gcprunfig = function () {
    return fig('A service, its revision, its image and a trigger', 'Deleting the service removes its revisions and leaves the image and trigger behind.',
      'Deleting a Cloud Run service removes its revision and leaves the Artifact Registry image and Eventarc trigger', '0 0 760 236', function (svg) {
        panel(svg, 16, 14, 370, 208, 'panel', 'sbad w2 dash');
        label(svg, 32, 38, 'removed when service is deleted', 'tbad');
        panel(svg, 32, 54, 134, 122, 'a', 'sink w2');
        label(svg, 99, 88, 'service', 'tp mid');
        label(svg, 99, 118, 'shop', 'tp mid');
        label(svg, 99, 148, 'deleted', 'tp mid');
        arrow(svg, 170, 115, 226, 115, 'sbad');
        label(svg, 198, 102, 'removes', 'tbad mid');
        panel(svg, 232, 54, 138, 122, 'panel', 'sbad w2');
        label(svg, 301, 88, 'revision', 'tb mid');
        label(svg, 301, 118, 'shop-00001', 'tb mid');
        label(svg, 301, 148, 'goes too', 'tbad mid');
        label(svg, 201, 204, 'revisions go with the service', 'tx mid');

        panel(svg, 404, 14, 340, 208, 'panel', 'sok w2');
        label(svg, 420, 38, 'left behind after delete', 'tok');
        panel(svg, 420, 54, 148, 122, 'ok', 'sink w2');
        label(svg, 494, 88, 'image', 'tp mid');
        label(svg, 494, 118, 'shop-image', 'tp mid');
        label(svg, 494, 148, 'stays on shelf', 'tp mid');
        panel(svg, 580, 54, 148, 122, 'mu', 'smu3 w2');
        label(svg, 654, 88, 'trigger', 'tb mid');
        label(svg, 654, 118, 'Eventarc', 'tx mid');
        label(svg, 654, 148, 'stays in place', 'tx mid');
        label(svg, 574, 204, 'not removed automatically', 'tx mid');
      });
  };

  W.gcpfolder = function (args) {
    const shell = labShell(args, 'A Viewer role on one folder', 'Choose the folder that receives Viewer. The projects appear at once.', 'Choose the folder. The projects that inherit Viewer appear at once.');
    const id = shell.a.id || 'lab-gcp-folder';
    let folder = '';
    const controls = h('div', { class: 'wave-controls' });
    V.select(controls, 'Folder', [['', 'Choose'], ['sales', 'sales'], ['support', 'support']], function (v) { folder = v; draw(); }, '');
    const ev = evidence('Folder grant and the projects that inherit it');
    function draw() {
      if (!folder) { ev.textContent = 'Choose a folder to place the Viewer role.'; return; }
      const kids = folder === 'sales' ? 'shop-sales, shop-sales-eu' : 'shop-support';
      const other = folder === 'sales' ? 'shop-support' : 'shop-sales, shop-sales-eu';
      ev.textContent = [
        'Viewer granted on folder ' + folder,
        'Projects in ' + folder + ': ' + kids,
        'Those projects inherit Viewer.',
        'Projects in the other folder: ' + other,
        'Those projects do not inherit this grant.',
      ].join('\n');
    }
    const form = h('div', { class: 'wave-form' });
    const opts = [
      { v: 'yes', text: 'Yes. A folder role reaches every project in the organisation.', ok: false, msg: 'Look at which folder received the role, and which folder holds the new project.' },
      { v: 'no', text: 'No. The grant is inherited only inside the folder that received it.', ok: true },
      { v: 'maybe', text: 'Yes, if the new project uses the same billing account.', ok: false, msg: 'Inheritance follows the folder, not the billing account. Look at the two folders on the evidence.' },
    ];
    shell.root.append(controls, ev);
    finish(shell.root, form, opts, 'A new project is created in a different folder. Does that project receive this Viewer role?', function () { return !!folder; }, 'No. Only projects in the folder that received the role inherit it.', id);
    draw();
    return shell.root;
  };

  W.gcpconfig = function (args) {
    const shell = labShell(args, 'The active configuration', 'Activate a configuration. The active name and its project appear at once.', 'Activate a recorded configuration. The list appears at once.');
    const id = shell.a.id || 'lab-gcp-config';
    let active = '';
    const projects = { 'codex-lab': 'codex-lab-project', 'codex-notes': 'codex-notes-project' };
    const controls = h('div', { class: 'wave-controls' });
    V.button(controls, 'Activate codex-lab', function () { active = 'codex-lab'; draw(); });
    V.button(controls, 'Activate codex-notes', function () { active = 'codex-notes'; draw(); });
    const ev = evidence('Recorded configuration list');
    function draw() {
      if (!active) { ev.textContent = 'Activate a configuration to read the list.'; return; }
      ev.textContent = [
        'NAME         IS_ACTIVE  ACCOUNT  PROJECT              COMPUTE_DEFAULT_ZONE  COMPUTE_DEFAULT_REGION',
        'codex-lab    ' + (active === 'codex-lab' ? 'True ' : 'False') + '               codex-lab-project',
        'codex-notes  ' + (active === 'codex-notes' ? 'True ' : 'False') + '               codex-notes-project',
        'Active configuration: ' + active,
        'Project on that configuration: ' + projects[active],
      ].join('\n');
    }
    const form = h('div', { class: 'wave-form' });
    const opts = [
      { v: 'active', text: 'The project on the active configuration.', ok: true },
      { v: 'other', text: 'The project on the configuration that is not active.', ok: false, msg: 'Look at the IS_ACTIVE column and the project on that same row.' },
      { v: 'none', text: 'No project, because the command named no --project.', ok: false, msg: 'A command with no --project still uses the active configuration. Look at the project on the active row.' },
    ];
    shell.root.append(controls, ev);
    finish(shell.root, form, opts, 'The next command names no --project. Which project does it use?', function () { return !!active; }, 'The command uses the project on the active configuration.', id);
    draw();
    return shell.root;
  };

  W.gcpidentity = function (args) {
    const shell = labShell(args, 'The identity a job used', 'Choose the person or the service account. The identity appears at once.', 'Choose who runs the job. The identity appears at once.');
    const id = shell.a.id || 'lab-gcp-identity';
    let who = '';
    const controls = h('div', { class: 'wave-controls' });
    V.select(controls, 'Identity', [['', 'Choose'], ['person', 'person'], ['service', 'service account']], function (v) { who = v; draw(); }, '');
    const ev = evidence('Identity used by the job');
    function draw() {
      if (!who) { ev.textContent = 'Choose an identity.'; return; }
      ev.textContent = who === 'person'
        ? 'Job identity: reader@example.com\nA person signed in for this run.'
        : 'Job identity: shop@codex-lab-project.iam.gserviceaccount.com\nA program wore this badge. No person signed in.';
    }
    const form = h('div', { class: 'wave-form' });
    const opts = [
      { v: 'person', text: 'The person, because every job needs a signed-in user.', ok: false, msg: 'Look at the service-account card. A program can wear that badge with no person signed in.' },
      { v: 'either', text: 'Either identity, because both are email addresses.', ok: false, msg: 'Look at which card needs a person to sign in.' },
      { v: 'service', text: 'The service account.', ok: true },
    ];
    shell.root.append(controls, ev);
    finish(shell.root, form, opts, 'A scheduled job must run with no person signed in. Which identity fits?', function () { return !!who; }, 'The service account fits. A program wears that badge.', id);
    draw();
    return shell.root;
  };

  W.gcpdisk = function (args) {
    const shell = labShell(args, 'A zonal disk and an instance', 'Choose an instance. The attach result appears at once.', 'Choose an instance. The attach result appears at once.');
    const id = shell.a.id || 'lab-gcp-disk';
    let zone = '';
    const controls = h('div', { class: 'wave-controls' });
    V.select(controls, 'Instance zone', [['', 'Choose'], ['same', 'us-central1-a'], ['other', 'us-central1-b']], function (v) { zone = v; draw(); }, '');
    const ev = evidence('Disk zone and attach result');
    function draw() {
      if (!zone) { ev.textContent = 'The disk is zonal and sits in us-central1-a. Choose an instance.'; return; }
      ev.textContent = zone === 'same'
        ? 'Disk zone: us-central1-a\nInstance zone: us-central1-a\nAttach: allowed'
        : 'Disk zone: us-central1-a\nInstance zone: us-central1-b\nAttach: refused';
    }
    const form = h('div', { class: 'wave-form' });
    const opts = [
      { v: 'yes', text: 'Yes. Both zones are in the same region.', ok: false, msg: 'Look at the refused attach. The region matched, and the zones did not.' },
      { v: 'no', text: 'No. A zonal disk attaches only in its own zone.', ok: true },
      { v: 'copy', text: 'Yes, after the disk is renamed.', ok: false, msg: 'The refusal follows the zone, not the name. Look at the two zone lines.' },
    ];
    shell.root.append(controls, ev);
    finish(shell.root, form, opts, 'The disk is in one zone, and a new instance is in another zone of the same region. Can this disk attach?', function () { return !!zone; }, 'No. A zonal disk attaches only in its own zone.', id);
    draw();
    return shell.root;
  };

  W.gcptag = function (args) {
    const shell = labShell(args, 'A tag pushed twice', 'Turn immutability off or on, then push the same tag. The result appears at once.', 'Set immutability, then push the tag shop. The result appears at once.');
    const id = shell.a.id || 'lab-gcp-tag';
    let immutable = null, pushed = false;
    const controls = h('div', { class: 'wave-controls' });
    V.button(controls, 'Immutability off', function () { immutable = false; pushed = false; draw(); });
    V.button(controls, 'Immutability on', function () { immutable = true; pushed = false; draw(); });
    V.button(controls, 'Push tag shop again', function () { if (immutable !== null) { pushed = true; draw(); } });
    const ev = evidence('Tag immutability and the second push');
    function draw() {
      if (immutable === null) { ev.textContent = 'Choose whether immutability is off or on.'; return; }
      const lines = ['Immutability: ' + (immutable ? 'on' : 'off'), 'Tag shop already points at the first image.'];
      if (!pushed) lines.push('Push tag shop again to see the result.');
      else if (immutable) lines.push('Second push of shop: refused. The tag stays on the first image.');
      else lines.push('Second push of shop: the tag moves to the new image.');
      ev.textContent = lines.join('\n');
    }
    const form = h('div', { class: 'wave-form' });
    const opts = [
      { v: 'accept', text: 'The new tag is accepted. Immutability refuses a reused tag.', ok: true },
      { v: 'refuse', text: 'The new tag is refused, because immutability blocks every push.', ok: false, msg: 'Look at what immutability refused. It refused the reused name, not a new name.' },
      { v: 'move', text: 'The new tag moves the old tag.', ok: false, msg: 'A new name does not reuse the old tag. Look at the second push of the same name.' },
    ];
    shell.root.append(controls, ev);
    finish(shell.root, form, opts, 'Immutability is on, and a later push uses a new tag name. What happens?', function () { return pushed; }, 'The new tag is accepted. Immutability refuses a reused tag.', id);
    draw();
    return shell.root;
  };

  W.gcpleftover = function (args) {
    const shell = labShell(args, 'What a delete list leaves', 'Choose a delete list. The names that remain appear at once.', 'Choose a delete list. The names that remain appear at once.');
    const id = shell.a.id || 'lab-gcp-leftover';
    let list = '';
    const controls = h('div', { class: 'wave-controls' });
    V.select(controls, 'Delete list', [
      ['', 'Choose'],
      ['quick', 'service and repository'],
      ['full', 'service, image, repository, bucket and logs'],
    ], function (v) { list = v; draw(); }, '');
    const ev = evidence('Names left after the delete list');
    function draw() {
      if (!list) { ev.textContent = 'Inventory: shop, shop-00001, shop-image, cloud-run-source-deploy, source-bucket, source-build, service-logs, build-logs.'; return; }
      if (list === 'quick') ev.textContent = 'Left: shop-image, source-bucket, source-build, service-logs, build-logs';
      else ev.textContent = 'Left: source-build\nThe fullest list still leaves the build record.';
    }
    const form = h('div', { class: 'wave-form' });
    const opts = [
      { v: 'image', text: 'shop-image', ok: false, msg: 'Look at the fullest list. The image is one of the names that list removes.' },
      { v: 'logs', text: 'service-logs', ok: false, msg: 'Look at the fullest list. The log names are removed by that list.' },
      { v: 'build', text: 'source-build', ok: true },
    ];
    shell.root.append(controls, ev);
    finish(shell.root, form, opts, 'A later list deletes the service, the image and the repository, and has no command for the build record. Which name remains?', function () { return !!list; }, 'source-build remains. A build record has no delete command.', id);
    draw();
    return shell.root;
  };

  W.gcplogs = function (args) {
    const shell = labShell(args, 'Two log buckets', 'Choose _Default or _Required. The retention and the delete rule appear at once.', 'Choose a log bucket. The retention appears at once.');
    const id = shell.a.id || 'lab-gcp-logs';
    let bucket = '';
    const controls = h('div', { class: 'wave-controls' });
    V.select(controls, 'Log bucket', [['', 'Choose'], ['default', '_Default'], ['required', '_Required']], function (v) { bucket = v; draw(); }, '');
    const ev = evidence('Log bucket retention and delete rule');
    function draw() {
      if (!bucket) { ev.textContent = 'Choose _Default or _Required.'; return; }
      ev.textContent = bucket === 'default'
        ? '_Default\nRetention: 30 days unless custom retention is set\nCan be deleted: no'
        : '_Required\nRetention: 400 days, and that period cannot be changed\nCan be deleted: no';
    }
    const form = h('div', { class: 'wave-form' });
    const opts = [
      { v: 'no', text: 'No. Every log bucket is kept.', ok: false, msg: 'Look at the two buckets on this lab. Then read the rule for a user-defined bucket.' },
      { v: 'yes', text: 'Yes.', ok: true },
      { v: 'locked', text: 'No, because every user-defined bucket is locked.', ok: false, msg: 'The question says the bucket is unlocked and has no link. Look back at that sentence.' },
    ];
    shell.root.append(controls, ev);
    finish(shell.root, form, opts, 'A user-defined log bucket is unlocked and has no link. Can that bucket be deleted?', function () { return !!bucket; }, 'Yes. An unlocked user-defined log bucket with no link can be deleted.', id);
    draw();
    return shell.root;
  };

  W.gcpvm = function (args) {
    const shell = labShell(args, 'What a VM delete leaves', 'Delete the VM. The names that remain appear at once.', 'Delete the VM. The names that remain appear at once.');
    const id = shell.a.id || 'lab-gcp-vm';
    let deleted = false;
    const controls = h('div', { class: 'wave-controls' });
    V.button(controls, 'Delete the VM', function () { deleted = true; draw(); });
    const ev = evidence('Names after the VM delete');
    function draw() {
      ev.textContent = deleted
        ? 'VM: gone\nDisk with auto-delete off: kept\nReserved external address: still reserved'
        : 'VM: running\nDisk auto-delete: off\nExternal address: reserved';
    }
    const form = h('div', { class: 'wave-form' });
    const opts = [
      { v: 'both', text: 'The preserved disk and the reserved address.', ok: true },
      { v: 'vm', text: 'The VM, because a delete is only a request.', ok: false, msg: 'Look at the evidence after Delete. The VM line says gone.' },
      { v: 'none', text: 'Nothing, because the VM delete removes every attached name.', ok: false, msg: 'Look at the disk line and the address line after the delete.' },
    ];
    shell.root.append(controls, ev);
    finish(shell.root, form, opts, 'The disk was kept, and the reserved address is still listed. What still charges?', function () { return deleted; }, 'The preserved disk and the reserved address still charge.', id);
    draw();
    return shell.root;
  };
})();
