/* AWS labs and drawings. Labs are teaching models of the recorded Moto run. Drawings have no controls. */
(function () {
  'use strict';
  const V = window.__viz, h = V.h, W = window.__widgets;

  function note(text) {
    return h('p', { class: 'aws-note', text: text });
  }
  function resultBox() {
    return h('p', { class: 'aws-result', text: 'Use the controls, then check.', role: 'status' });
  }
  function setResult(el, text, kind) {
    el.className = 'aws-result' + (kind ? ' ' + kind : '');
    el.textContent = text;
  }
  function evidence(label) {
    const pre = h('pre', { class: 'aws-evidence', text: '' });
    pre.setAttribute('aria-label', label);
    return pre;
  }
  function field(form, labId, id, label, options) {
    const row = h('div', { class: 'aws-row' });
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
    const box = h('div', { class: 'aws-fig art' });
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
  function arrow(svg, d, cls) { add(svg, 'path', { d: d, class: (cls || 'sa') + ' w3' }); }
  function head(svg, points, cls) { add(svg, 'polygon', { points: points, class: cls || 'a' }); }

  W.awsregionsfig = function () {
    return fig('EC2 lists one Region. The bucket list covers the account.', 'Each EC2 list covers one Region. The S3 bucket list covers both.',
      'An EC2 list for us-east-1, an empty EC2 list for eu-west-1, and one S3 bucket list for the account', '0 0 760 230', function (svg) {
        panel(svg, 16, 16, 728, 198, 'panel');
        add(svg, 'rect', { x: 16, y: 16, width: 728, height: 198, rx: 8, class: 'smu w2' });
        label(svg, 36, 42, 'one account', 'tb');
        panel(svg, 36, 58, 220, 132, 'a');
        label(svg, 146, 86, 'EC2 list', 'tp mid');
        label(svg, 146, 112, 'us-east-1', 'tp mid');
        label(svg, 146, 142, 'the instance', 'tp mid');
        label(svg, 146, 168, 'this Region only', 'tp mid');
        panel(svg, 270, 58, 220, 132, 'mu');
        add(svg, 'rect', { x: 270, y: 58, width: 220, height: 132, rx: 8, class: 'smu w2' });
        label(svg, 380, 86, 'EC2 list', 'tb mid');
        label(svg, 380, 112, 'eu-west-1', 'tb mid');
        label(svg, 380, 142, 'empty', 'tx mid');
        label(svg, 380, 168, 'this Region only', 'tx mid');
        panel(svg, 504, 58, 220, 132, 'ok');
        label(svg, 614, 86, 'S3 bucket list', 'tp mid');
        label(svg, 614, 112, 'the account', 'tp mid');
        label(svg, 614, 142, 'the bucket', 'tp mid');
        label(svg, 614, 168, 'both Regions', 'tp mid');
      });
  };
  W.awskeysfig = function () {
    return fig('A user key beside a role session', 'The user card can keep a long-term key. The role session expires.',
      'A user key card, an assume arrow, and a role session card', '0 0 760 210', function (svg) {
        panel(svg, 24, 36, 280, 130, 'a');
        label(svg, 164, 72, 'IAM user', 'tp mid');
        label(svg, 164, 102, 'named badge', 'tp mid');
        label(svg, 164, 132, 'long-term key stays here', 'tp mid');
        arrow(svg, 'M304 100 H444', 'sb');
        head(svg, '456,100 444,94 444,106', 'b');
        label(svg, 380, 88, 'assume', 'tb mid');
        panel(svg, 456, 36, 280, 130, 'b');
        label(svg, 596, 72, 'role session', 'tp mid');
        label(svg, 596, 102, 'temporary key', 'tp mid');
        label(svg, 596, 132, 'expires', 'tp mid');
        label(svg, 24, 192, 'The role itself keeps no long-term key.', 'tx');
      });
  };
  W.awsvpcfig = function () {
    return fig('A VPC with one subnet and one rule', 'Traffic from 203.0.113.10 passes the security group and reaches the instance.',
      'Incoming traffic from 203.0.113.10 through the security group to the instance in the subnet', '0 0 760 248', function (svg) {
        panel(svg, 16, 78, 148, 72, 'b');
        label(svg, 90, 108, '203.0.113.10', 'tp mid');
        label(svg, 90, 132, 'TCP 443', 'tp mid');
        arrow(svg, 'M164 114 H188', 'sb');
        head(svg, '200,114 188,108 188,120', 'b');
        panel(svg, 200, 62, 156, 104, 'ok');
        label(svg, 278, 104, 'security group', 'tp mid');
        label(svg, 278, 130, 'TCP 443', 'tp mid');
        arrow(svg, 'M356 114 H380', 'sok');
        head(svg, '392,114 380,108 380,120', 'ok');
        panel(svg, 392, 16, 352, 196, 'panel');
        add(svg, 'rect', { x: 392, y: 16, width: 352, height: 196, rx: 8, class: 'sa w2' });
        label(svg, 410, 42, 'VPC', 'tb');
        panel(svg, 412, 56, 312, 136, 'mu');
        label(svg, 568, 82, 'subnet', 'tb mid');
        panel(svg, 452, 100, 232, 68, 'a');
        label(svg, 568, 140, 'instance', 'tp mid');
        label(svg, 16, 234, 'The rule allows TCP 443 from 203.0.113.10.', 'tx');
      });
  };
  W.awspolicyfig = function () {
    return fig('A public policy beside the block flags', 'Order decides whether a new public policy is refused. Restrict Public Buckets cuts anonymous access under a policy already attached.',
      'A public policy card beside Block Public Policy and Restrict Public Buckets', '0 0 760 220', function (svg) {
        panel(svg, 24, 28, 280, 120, 'warn');
        label(svg, 164, 72, 'public policy', 'tp mid');
        label(svg, 164, 104, 'anonymous read', 'tp mid');
        arrow(svg, 'M304 88 H388', 'swarn');
        head(svg, '400,88 388,82 388,94', 'warn');
        panel(svg, 400, 20, 330, 64, 'bad');
        label(svg, 565, 58, 'Block Public Policy', 'tp mid');
        panel(svg, 400, 100, 330, 64, 'b');
        label(svg, 565, 138, 'Restrict Public Buckets', 'tp mid');
        label(svg, 24, 188, 'A flag that comes first can refuse a new public policy.', 'tx');
        label(svg, 24, 208, 'A policy already attached stays until you remove it.', 'tx');
      });
  };

  W.awsregion = function (args) {
    const a = args || {};
    const id = a.id || 'lab-aws-region';
    const root = V.card(a.title || 'An empty EC2 list in eu-west-1', a.about || 'List the instance, then say what you check before you call it gone.');
    root.append(note('The list appears as soon as you press List.'));
    let region = 'us-east-1', listed = false;
    const controls = h('div', { class: 'aws-controls' });
    V.select(controls, 'Client Region', [['us-east-1', 'us-east-1'], ['eu-west-1', 'eu-west-1']], function (v) { region = v; listed = false; draw(); }, 'us-east-1');
    V.button(controls, 'List', function () { listed = true; draw(); });
    const ev = evidence('Client Region and EC2 list');
    function draw() {
      const lines = ['Client Region: ' + region, 'Command: aws ec2 describe-instances'];
      if (!listed) lines.push('Press List to read this Region.');
      else if (region === 'us-east-1') lines.push('Instance: i-7331597c580c96d20  running  us-east-1a');
      else lines.push('Reservations: none');
      ev.textContent = lines.join('\n');
    }
    const opts = [
      { v: 'gone', text: 'Nothing. An empty list means the instance was deleted.', ok: false, msg: 'An empty list is only this Region. Look at the Region the client named.' },
      { v: 'region', text: 'The Region named by the client, and the Region where the instance was launched.', ok: true },
      { v: 'bucket', text: 'The bucket list, because S3 and EC2 use the same Region rule.', ok: false, msg: 'A bucket list does not say whether this instance still exists. Look at the EC2 list in the launch Region.' },
    ];
    const form = h('div', { class: 'aws-form' });
    const ans = field(form, id, 'what', 'describe-instances shows nothing in eu-west-1. What do you check before saying the instance is gone?', opts);
    const out = resultBox();
    const row = h('div', { class: 'aws-row' });
    V.button(row, 'Check', function () {
      if (!listed) { setResult(out, 'List one Region first, then check.', 'bad'); return; }
      const msg = gradeChoice(ans, opts, 'The answer is empty. Choose an answer, then check again.');
      if (msg) setResult(out, msg, 'bad');
      else setResult(out, 'Check the client Region and the launch Region before you say the instance is gone.', 'ok');
    }, true);
    root.append(controls, ev, form, row, out);
    draw();
    return root;
  };

  W.awsprofile = function (args) {
    const a = args || {};
    const id = a.id || 'lab-aws-profile';
    const root = V.card(a.title || 'A profile and a --region flag', a.about || 'Run the profile, then say which Region a --region flag uses.');
    root.append(note('The file has no access key.'));
    const config = '[default]\nregion = us-east-1\noutput = json\n\n[profile lab]\nregion = eu-west-1\noutput = text';
    let profile = 'lab', ran = false, overridden = false;
    const controls = h('div', { class: 'aws-controls' });
    V.select(controls, 'Profile', [['default', 'default'], ['lab', 'lab']], function (v) { profile = v; ran = false; overridden = false; draw(); }, 'lab');
    V.button(controls, 'Run with this profile', function () { ran = true; overridden = false; draw(); });
    V.button(controls, 'Add --region us-east-1', function () { ran = true; overridden = true; draw(); });
    const ev = evidence('Config file, profile and Region used');
    function draw() {
      const command = overridden
        ? 'aws ec2 describe-instances --profile ' + profile + ' --region us-east-1'
        : 'aws ec2 describe-instances --profile ' + profile;
      const lines = [config, '', 'Profile: ' + profile, 'Command: ' + command];
      if (!ran) lines.push('Press Run to see the Region.');
      else if (overridden) lines.push('Region used: us-east-1');
      else lines.push('Region used: ' + (profile === 'lab' ? 'eu-west-1' : 'us-east-1'));
      ev.textContent = lines.join('\n');
    }
    const opts = [
      { v: 'eu-west-1', text: 'eu-west-1, because the lab profile still wins', ok: false, msg: 'Look at which setting the command wrote on its own line.' },
      { v: 'none', text: 'No Region, because the profile and the flag disagree', ok: false, msg: 'The command still names a Region. Look at the --region value.' },
      { v: 'us-east-1', text: 'us-east-1, because --region overrides the profile', ok: true },
    ];
    const form = h('div', { class: 'aws-form' });
    const ans = field(form, id, 'region', 'The next command adds --region us-east-1. Which Region does it use?', opts);
    const out = resultBox();
    const row = h('div', { class: 'aws-row' });
    V.button(row, 'Check', function () {
      if (!overridden) { setResult(out, 'Add --region us-east-1, then check.', 'bad'); return; }
      const msg = gradeChoice(ans, opts, 'The Region choice is empty. Choose a Region, then check again.');
      if (msg) setResult(out, msg, 'bad');
      else setResult(out, 'The --region flag overrides the profile. This command uses us-east-1.', 'ok');
    }, true);
    root.append(controls, ev, form, row, out);
    draw();
    return root;
  };

  W.awsrole = function (args) {
    const a = args || {};
    const id = a.id || 'lab-aws-role';
    const root = V.card(a.title || 'User card and role card', a.about || 'Assume the role. The session appears at once. Then say what to do when it has expired.');
    root.append(note('Assume the role. The session appears at once.'));
    let assumed = false;
    const controls = h('div', { class: 'aws-controls' });
    V.button(controls, 'Assume lab-reader', function () { assumed = true; draw(); });
    const ev = evidence('User card, role card and session');
    function draw() {
      const lines = [
        'User card: name reader. A user may hold a long-term access key.',
        'Role card: name lab-reader. The role itself holds no long-term key.',
      ];
      if (!assumed) lines.push('Assume lab-reader to request a session.');
      else {
        lines.push('Assumed-role ARN: arn:aws:sts::123456789012:assumed-role/lab-reader/lab');
        lines.push('Temporary key prefix: ASIA');
        lines.push('Expiration: 2026-12-27T02:10:57Z');
      }
      ev.textContent = lines.join('\n');
    }
    const opts = [
      { v: 'again', text: 'Assume the role again and use the new session.', ok: true },
      { v: 'reuse', text: 'Keep using the expired key, because the role itself does not expire.', ok: false, msg: 'The session has an expiration time. Look at that time on the session card.' },
      { v: 'userkey', text: 'Copy the user long-term key onto the role.', ok: false, msg: 'A role does not keep a long-term key. Look at what Assume returns.' },
    ];
    const form = h('div', { class: 'aws-form' });
    const ans = field(form, id, 'keeps', 'The session has expired. What do you do next?', opts);
    const out = resultBox();
    const row = h('div', { class: 'aws-row' });
    V.button(row, 'Check', function () {
      if (!assumed) { setResult(out, 'Assume lab-reader, then check.', 'bad'); return; }
      const msg = gradeChoice(ans, opts, 'The answer is empty. Choose an answer, then check again.');
      if (msg) setResult(out, msg, 'bad');
      else setResult(out, 'Assume the role again. The new session has its own expiration.', 'ok');
    }, true);
    root.append(controls, ev, form, row, out);
    draw();
    return root;
  };

  W.awssigned = function (args) {
    const a = args || {};
    const id = a.id || 'lab-aws-signed';
    const root = V.card(a.title || 'Signed read of the lab note', a.about || 'Read the note as both users, then choose the policy change.');
    root.append(note('Permission checks are on. Each read shows its result at once.'));
    let user = 'reader', tried = {};
    const controls = h('div', { class: 'aws-controls' });
    V.select(controls, 'User', [['reader', 'reader'], ['bare', 'bare']], function (v) { user = v; draw(); }, 'reader');
    V.button(controls, 'Read note.txt', function () { tried[user] = true; draw(); });
    const ev = evidence('Policies and read results');
    function draw() {
      const lines = [
        'reader policy: Allow s3:GetObject on arn:aws:s3:::codex-aws-lab/note.txt',
        'bare policy: none',
        'User: ' + user,
      ];
      if (!tried[user]) lines.push('Press Read to see this user.');
      else lines.push(user === 'reader' ? 'reader: read succeeded' : 'bare: AccessDenied');
      if (tried.reader) lines.push('reader result: read succeeded');
      if (tried.bare) lines.push('bare result: AccessDenied');
      ev.textContent = lines.join('\n');
    }
    const opts = [
      { v: 'star', text: 'Allow bare s3:GetObject on arn:aws:s3:::codex-aws-lab/*', ok: false, msg: 'That Resource also names every other object in the bucket. Look at the one object in the question.' },
      { v: 'reader', text: 'Remove the policy from reader', ok: false, msg: 'That change takes access away from reader. The question is about bare.' },
      { v: 'one', text: 'Allow bare s3:GetObject on arn:aws:s3:::codex-aws-lab/note.txt only', ok: true },
    ];
    const form = h('div', { class: 'aws-form' });
    const ans = field(form, id, 'who', 'Which change lets bare read this object and nothing more?', opts);
    const out = resultBox();
    const row = h('div', { class: 'aws-row' });
    V.button(row, 'Check', function () {
      if (!tried.reader || !tried.bare) { setResult(out, 'Read note.txt as reader and as bare. Then check.', 'bad'); return; }
      const msg = gradeChoice(ans, opts, 'The answer is empty. Choose an answer, then check again.');
      if (msg) setResult(out, msg, 'bad');
      else setResult(out, 'Give bare GetObject on that one object ARN, and on nothing else.', 'ok');
    }, true);
    root.append(controls, ev, form, row, out);
    draw();
    return root;
  };

  function publicDecision(order, policyPublic, block, restrict) {
    if (order === 'flag-then-policy' && block && policyPublic) return 'refused';
    if (!policyPublic) return 'private';
    if (restrict) return 'refused';
    return 'allowed';
  }

  W.awspublic = function (args) {
    const a = args || {};
    const id = a.id || 'lab-aws-public';
    const root = V.card(a.title || 'Public policy and the two flags', a.about || 'Choose the order and the two flags. The checker result appears after Check.');
    root.append(note('The checker applies the documented AWS rules. It is not a Moto read. A real PutBucketPolicy needs an account.'));
    let order = 'policy-then-flag', block = false, restrict = false, checked = false;
    const controls = h('div', { class: 'aws-controls' });
    V.select(controls, 'Order', [['policy-then-flag', 'policy first, then the flags'], ['flag-then-policy', 'Block Public Policy first, then the policy']], function (v) { order = v; checked = false; draw(); }, 'policy-then-flag');
    const blockLab = h('label', { text: 'Block Public Policy' });
    const blockBox = h('input', { type: 'checkbox' });
    blockBox.id = id + '-block';
    blockLab.htmlFor = blockBox.id;
    blockBox.addEventListener('change', function () { block = blockBox.checked; checked = false; draw(); });
    const restLab = h('label', { text: 'Restrict Public Buckets' });
    const restBox = h('input', { type: 'checkbox' });
    restBox.id = id + '-restrict';
    restLab.htmlFor = restBox.id;
    restBox.addEventListener('change', function () { restrict = restBox.checked; checked = false; draw(); });
    controls.append(blockLab, blockBox, restLab, restBox);
    const ev = evidence('Order, flags and checker result');
    function draw() {
      const lines = [
        'Order: ' + order,
        'Block Public Policy: ' + (block ? 'on' : 'off'),
        'Restrict Public Buckets: ' + (restrict ? 'on' : 'off'),
        'Policy: public',
      ];
      if (checked) lines.push('Checker: ' + publicDecision(order, true, block, restrict));
      ev.textContent = lines.join('\n');
    }
    const form = h('div', { class: 'aws-form' });
    const ans = h('select', { id: id + '-access' });
    const ansRow = h('div', { class: 'aws-row' });
    const ansLab = h('label', { text: 'What anonymous access does in this order' });
    ansLab.htmlFor = ans.id;
    ans.append(h('option', { value: '', text: 'Choose' }));
    ['allowed', 'refused', 'private'].forEach(function (v) { ans.append(h('option', { value: v, text: v })); });
    ansRow.append(ansLab, ans);
    form.append(ansRow);
    const out = resultBox();
    const row = h('div', { class: 'aws-row' });
    V.button(row, 'Check', function () {
      checked = true;
      draw();
      const want = publicDecision(order, true, block, restrict);
      if (!ans.value) { setResult(out, 'The access choice is empty. Choose allowed, refused or private, then check again.', 'bad'); return; }
      if (ans.value !== want) { setResult(out, 'That result is wrong. Look at the order and at which flag is on.', 'bad'); return; }
      setResult(out, 'The checker result follows the order and the two flags. This is the documented AWS rule, not a Moto read.', 'ok');
    }, true);
    root.append(controls, ev, form, row, out);
    draw();
    return root;
  };

  W.awsinstance = function (args) {
    const a = args || {};
    const id = a.id || 'lab-aws-instance';
    const root = V.card(a.title || 'A security group after terminate', a.about || 'Launch, read the rule and terminate. The state appears at once.');
    root.append(note('No packet is sent. The rule stays on screen.'));
    let launched = false, read = false, stopped = false;
    const controls = h('div', { class: 'aws-controls' });
    V.button(controls, 'Launch', function () { launched = true; draw(); });
    V.button(controls, 'Read the rule', function () { if (launched) read = true; draw(); });
    V.button(controls, 'Terminate', function () { if (launched) stopped = true; draw(); });
    const ev = evidence('Subnet, rule and instance state');
    function draw() {
      const lines = ['Subnet: 10.0.1.0/24', 'Rule: TCP 443 from 203.0.113.10/32'];
      if (!launched) lines.push('Launch the instance.');
      else lines.push('Launch state: pending');
      if (read) lines.push('Rule read: TCP 443 from 203.0.113.10/32');
      if (stopped) lines.push('State after terminate: terminated');
      ev.textContent = lines.join('\n');
    }
    const opts = [
      { v: 'same', text: 'The same rule: TCP 443 from 203.0.113.10/32', ok: true },
      { v: 'any', text: 'Every address, because a new instance starts with no rule', ok: false, msg: 'The new instance joins the same group. Look at the rule you read.' },
      { v: 'none', text: 'Nothing, because terminate deleted the rule', ok: false, msg: 'Terminate changes the instance. Look at whether the rule belongs to the group.' },
    ];
    const form = h('div', { class: 'aws-form' });
    const ans = field(form, id, 'after', 'A new instance joins the same security group. What can reach it?', opts);
    const out = resultBox();
    const row = h('div', { class: 'aws-row' });
    V.button(row, 'Check', function () {
      if (!launched || !read || !stopped) { setResult(out, 'Launch the instance, read the rule, and terminate it. Then check.', 'bad'); return; }
      const msg = gradeChoice(ans, opts, 'The answer is empty. Choose an answer, then check again.');
      if (msg) setResult(out, msg, 'bad');
      else setResult(out, 'The new instance uses the same group, so the same rule can reach it.', 'ok');
    }, true);
    root.append(controls, ev, form, row, out);
    draw();
    return root;
  };

  W.awsrecords = function (args) {
    const a = args || {};
    const id = a.id || 'lab-aws-records';
    const root = V.card(a.title || 'Log, metric and trail', a.about || 'Write the records, then delete the trail. The question is what CloudTrail still shows.');
    root.append(note('Create the trail, then delete it. The trail list updates at once.'));
    let logged = false, metric = false, trail = false, deleted = false, checked = false;
    const controls = h('div', { class: 'aws-controls' });
    V.button(controls, 'Write the log', function () { logged = true; draw(); });
    V.button(controls, 'Publish the metric', function () { metric = true; draw(); });
    V.button(controls, 'Create the trail', function () { trail = true; draw(); });
    V.button(controls, 'Delete the trail', function () { if (trail) { deleted = true; trail = false; } draw(); });
    const ev = evidence('Log, metric and trail list');
    function draw() {
      const lines = [];
      lines.push(logged ? 'Log message written.' : 'Log not written.');
      lines.push(metric ? 'Metric published.' : 'Metric not published.');
      if (deleted) lines.push('Trail list: empty');
      else if (trail) lines.push('Trail list: lab-trail');
      else lines.push('Trail list: empty');
      if (checked && deleted) lines.push('The trail list is still empty.');
      ev.textContent = lines.join('\n');
    }
    const opts = [
      { v: 'read', text: 'An object read from yesterday', ok: false, msg: 'An object read is a data event. Look at which events Event history keeps.' },
      { v: 'stop', text: 'A stop from 20 days ago', ok: true },
      { v: 'launch', text: 'A launch from 120 days ago', ok: false, msg: 'Event history keeps 90 days. Look at the age of that launch.' },
    ];
    const form = h('div', { class: 'aws-form' });
    const ans = field(form, id, 'still', 'The trail is deleted. Which event can Event history still show?', opts);
    const out = resultBox();
    const row = h('div', { class: 'aws-row' });
    V.button(row, 'Check', function () {
      if (!logged || !metric || !deleted) { setResult(out, 'Write the log, publish the metric, create the trail, and delete the trail. Then check.', 'bad'); return; }
      checked = true;
      draw();
      const msg = gradeChoice(ans, opts, 'The answer is empty. Choose an answer, then check again.');
      if (msg) setResult(out, msg, 'bad');
      else setResult(out, 'Event history can still show the stop from 20 days ago. The object read and the old launch are outside it.', 'ok');
    }, true);
    root.append(controls, ev, form, row, out);
    draw();
    return root;
  };

  W.awsteardown = function (args) {
    const a = args || {};
    const id = a.id || 'lab-aws-teardown';
    const root = V.card(a.title || 'Delete the bucket that still holds the object', a.about || 'Try the bucket delete. The error appears at once.');
    root.append(note('The bucket still holds note.txt.'));
    let tried = false;
    const out = resultBox();
    const controls = h('div', { class: 'aws-controls' });
    V.button(controls, 'Try to delete the bucket', function () { tried = true; draw(); });
    const ev = evidence('Bucket, object and lists');
    function draw() {
      const lines = ['Bucket: codex-aws-lab', 'Object still in the bucket: note.txt'];
      if (!tried) lines.push('Try to delete the bucket.');
      else lines.push('remove_bucket failed: BucketNotEmpty');
      ev.textContent = lines.join('\n');
    }
    const opts = [
      { v: 'users', text: 'Delete the IAM users first', ok: false, msg: 'The error names the bucket, not the users. Look at what the bucket still holds.' },
      { v: 'again', text: 'Retry the same bucket delete', ok: false, msg: 'The same delete fails while the object remains. Look at the error name.' },
      { v: 'object', text: 'Delete the object, then delete the bucket', ok: true },
    ];
    const form = h('div', { class: 'aws-form' });
    const ans = field(form, id, 'first', 'The delete returned BucketNotEmpty. What do you do next?', opts);
    const row = h('div', { class: 'aws-row' });
    V.button(row, 'Check', function () {
      if (!tried) { setResult(out, 'Try to delete the bucket while the object is still there. Then check.', 'bad'); return; }
      const msg = gradeChoice(ans, opts, 'The answer is empty. Choose an answer, then check again.');
      if (msg) setResult(out, msg, 'bad');
      else setResult(out, 'Delete the object, then delete the bucket.', 'ok');
    }, true);
    root.append(controls, ev, form, row, out);
    draw();
    return root;
  };
})();
