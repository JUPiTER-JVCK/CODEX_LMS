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
    const box = h('div', { class: 'aws-fig' });
    box.setAttribute('role', 'img');
    box.setAttribute('aria-label', label);
    const svg = V.s('svg', { viewBox: view, width: '760', height: view.split(' ')[3] });
    draw(svg);
    box.append(svg);
    root.append(box);
    return root;
  }
  function add(svg, name, attrs) { svg.append(V.s(name, attrs)); }
  function label(svg, x, y, text) { add(svg, 'text', { x: x, y: y, class: 'tx', text: text }); }
  function panel(svg, x, y, w, hgt) { add(svg, 'rect', { x: x, y: y, width: w, height: hgt, rx: 6, class: 'panel' }); }

  W.awsregionsfig = function () {
    return fig('An account with two Regions', 'A visit names one site. The other site is not on that visit.',
      'One account drawn as a building with two Region sites', '0 0 760 220', function (svg) {
        panel(svg, 20, 20, 720, 180);
        label(svg, 40, 50, 'Account');
        panel(svg, 50, 70, 300, 110);
        panel(svg, 410, 70, 300, 110);
        label(svg, 70, 100, 'Region us-east-1');
        label(svg, 70, 130, 'bucket and instance live here');
        label(svg, 430, 100, 'Region eu-west-1');
        label(svg, 430, 130, 'a visit here does not list them');
      });
  };
  W.awskeysfig = function () {
    return fig('A user key beside a role session', 'The user card can keep a long-term key. The role session expires.',
      'A user key card beside a role session card', '0 0 760 200', function (svg) {
        panel(svg, 30, 30, 330, 140);
        panel(svg, 400, 30, 330, 140);
        label(svg, 50, 70, 'IAM user');
        label(svg, 50, 100, 'named badge');
        label(svg, 50, 130, 'may keep a long-term key');
        label(svg, 420, 70, 'Role session');
        label(svg, 420, 100, 'visitor badge');
        label(svg, 420, 130, 'temporary key and a token');
      });
  };
  W.awsvpcfig = function () {
    return fig('A VPC with one subnet and one rule', 'The instance sits in the subnet. The security group is the door rule.',
      'A VPC box containing one subnet, one instance and one security-group rule', '0 0 760 220', function (svg) {
        panel(svg, 20, 20, 720, 180);
        label(svg, 40, 50, 'VPC 10.0.0.0/16');
        panel(svg, 50, 70, 400, 110);
        label(svg, 70, 100, 'Subnet 10.0.1.0/24');
        label(svg, 70, 140, 'one instance');
        panel(svg, 480, 70, 230, 110);
        label(svg, 500, 110, 'Security group');
        label(svg, 500, 145, 'door rule on the room');
      });
  };
  W.awspolicyfig = function () {
    return fig('A public policy beside the block flags', 'Order decides whether a new public policy is refused. Restrict Public Buckets cuts anonymous access under a policy already attached.',
      'A public policy card beside Block Public Policy and Restrict Public Buckets', '0 0 760 200', function (svg) {
        panel(svg, 20, 30, 300, 140);
        panel(svg, 360, 30, 380, 140);
        label(svg, 40, 80, 'Public policy');
        label(svg, 40, 120, 'allows anonymous read');
        label(svg, 380, 70, 'Block Public Policy');
        label(svg, 380, 105, 'refuses a new public policy');
        label(svg, 380, 140, 'Restrict Public Buckets');
      });
  };

  W.awsregion = function (args) {
    const a = args || {};
    const id = a.id || 'lab-aws-region';
    const root = V.card(a.title || 'Which Region this client names', a.about || 'Choose the client Region and the service. The list stays hidden until Check.');
    root.append(note('Recorded Moto notes from 26 December 2026. A real AWS listing needs an account. List EC2 in us-east-1, list EC2 in eu-west-1, and list S3 in eu-west-1 before Check.'));
    let region = 'us-east-1', service = 'ec2', listed = false, sawEastEc2 = false, sawWestEc2 = false, sawWestS3 = false, checked = false;
    const controls = h('div', { class: 'aws-controls' });
    V.select(controls, 'Client Region', [['us-east-1', 'us-east-1'], ['eu-west-1', 'eu-west-1']], function (v) { region = v; listed = false; draw(); }, 'us-east-1');
    V.select(controls, 'Service', [['ec2', 'EC2'], ['s3', 'S3']], function (v) { service = v; listed = false; draw(); }, 'ec2');
    V.button(controls, 'List', function () {
      listed = true;
      if (service === 'ec2' && region === 'us-east-1') sawEastEc2 = true;
      if (service === 'ec2' && region === 'eu-west-1') sawWestEc2 = true;
      if (service === 's3' && region === 'eu-west-1') sawWestS3 = true;
      draw();
    });
    const ev = evidence('Client Region, service and list');
    function listing() {
      if (service === 'ec2' && region === 'us-east-1') return 'EC2 reservations: 1';
      if (service === 'ec2') return 'EC2 reservations: 0';
      return 'S3 buckets: codex-region-east';
    }
    function draw() {
      const lines = ['Client Region: ' + region, 'Service: ' + service];
      if (!listed) lines.push('Press List. The list stays hidden until Check.');
      else if (!checked) lines.push('The list is ready. Check to read it.');
      else lines.push(listing());
      ev.textContent = lines.join('\n');
    }
    const opts = [
      { v: 'follow', text: 'The EC2 list follows the client Region. The S3 list still names the bucket created in the other Region.', ok: true },
      { v: 'both', text: 'Both services hide every resource that was created in the other Region.', ok: false, msg: 'That choice is wrong. After Check, compare the eu-west-1 EC2 list with the eu-west-1 S3 list.' },
      { v: 's3only', text: 'Only the S3 client follows the Region. An EC2 client lists every Region.', ok: false, msg: 'That choice is wrong. Look at the EC2 list after you name eu-west-1.' },
    ];
    const form = h('div', { class: 'aws-form' });
    const ans = field(form, id, 'what', 'What this pair of clients shows', opts);
    const out = resultBox();
    const row = h('div', { class: 'aws-row' });
    V.button(row, 'Check', function () {
      if (!sawEastEc2 || !sawWestEc2 || !sawWestS3) {
        setResult(out, 'List EC2 in us-east-1, list EC2 in eu-west-1, and list S3 in eu-west-1. Then check.', 'bad');
        return;
      }
      const msg = gradeChoice(ans, opts, 'The answer is empty. Choose an answer, then check again.');
      checked = true;
      draw();
      if (msg) setResult(out, msg, 'bad');
      else setResult(out, 'The eu-west-1 EC2 client listed 0 reservations. The eu-west-1 S3 client still named codex-region-east.', 'ok');
    }, true);
    root.append(controls, ev, form, row, out);
    draw();
    return root;
  };

  W.awsprofile = function (args) {
    const a = args || {};
    const id = a.id || 'lab-aws-profile';
    const root = V.card(a.title || 'A profile and a command with no --region', a.about || 'Read the config file. Choose a profile. The Region stays hidden until Check.');
    root.append(note('The file has no access key. A real profile needs an account.'));
    const config = '[default]\nregion = us-east-1\noutput = json\n\n[profile lab]\nregion = eu-west-1\noutput = text';
    let profile = 'default', ran = false, checked = false;
    const controls = h('div', { class: 'aws-controls' });
    V.select(controls, 'Profile', [['default', 'default'], ['lab', 'lab']], function (v) { profile = v; ran = false; checked = false; draw(); }, 'default');
    V.button(controls, 'Run a command that omits --region', function () { ran = true; checked = false; draw(); });
    const ev = evidence('Config file and the chosen profile');
    function draw() {
      const lines = [config, '', 'Profile: ' + profile, 'Command: aws ec2 describe-instances'];
      if (!ran) lines.push('The command has not run.');
      else if (!checked) lines.push('The command used the chosen profile. The Region stays hidden until Check.');
      else lines.push('Region used: ' + (profile === 'lab' ? 'eu-west-1' : 'us-east-1'));
      ev.textContent = lines.join('\n');
    }
    function optsFor() {
      const right = profile === 'lab' ? 'eu-west-1' : 'us-east-1';
      return [
        { v: 'us-east-1', text: 'us-east-1', ok: right === 'us-east-1', msg: 'That Region is wrong. Look at the region line of the profile you chose.' },
        { v: 'eu-west-1', text: 'eu-west-1', ok: right === 'eu-west-1', msg: 'That Region is wrong. Look at the region line of the profile you chose.' },
        { v: 'none', text: 'No Region, because --region was omitted', ok: false, msg: 'Omitting --region does not remove the Region. Look at the profile in the config file.' },
      ];
    }
    const form = h('div', { class: 'aws-form' });
    const ans = field(form, id, 'region', 'Which Region that command uses', optsFor());
    const out = resultBox();
    const row = h('div', { class: 'aws-row' });
    V.button(row, 'Check', function () {
      if (!ran) { setResult(out, 'Choose a profile and run the command that omits --region. Then check.', 'bad'); return; }
      const opts = optsFor();
      ans.querySelectorAll('option').forEach(function (node, i) {
        if (i === 0) return;
        const opt = opts[i - 1];
        node.value = opt.v;
      });
      const chosen = opts.find(function (o) { return o.v === ans.value; });
      checked = true;
      draw();
      if (!chosen) setResult(out, 'The Region choice is empty. Choose a Region, then check again.', 'bad');
      else if (!chosen.ok) setResult(out, chosen.msg || 'That Region is wrong. Look at the region line of the profile you chose.', 'bad');
      else setResult(out, 'The command used the Region named by the chosen profile.', 'ok');
    }, true);
    root.append(controls, ev, form, row, out);
    draw();
    return root;
  };

  W.awsrole = function (args) {
    const a = args || {};
    const id = a.id || 'lab-aws-role';
    const root = V.card(a.title || 'User card and role card', a.about || 'Read both cards. Assume the role. The session result stays hidden until Check.');
    root.append(note('Moto assume on 26 December 2026. The full key and the token are not shown.'));
    let assumed = false, checked = false;
    const controls = h('div', { class: 'aws-controls' });
    V.button(controls, 'Assume lab-reader', function () { assumed = true; draw(); });
    const ev = evidence('User card, role card and session');
    function draw() {
      const lines = [
        'User card: name reader. A user may hold a long-term access key.',
        'Role card: name lab-reader. The role itself holds no long-term key.',
      ];
      if (!assumed) lines.push('Assume lab-reader to request a session.');
      else if (!checked) lines.push('The session was requested. Check to read the card.');
      else {
        lines.push('Assumed-role ARN: arn:aws:sts::123456789012:assumed-role/lab-reader/lab-session');
        lines.push('Key prefix: ASIA');
        lines.push('Session token present: yes');
      }
      ev.textContent = lines.join('\n');
    }
    const opts = [
      { v: 'user', text: 'The user card', ok: true },
      { v: 'role', text: 'The role card', ok: false, msg: 'That card is wrong. Look at which card the roles page says has no long-term credentials.' },
      { v: 'both', text: 'Both cards, because Assume copies the user key onto the role', ok: false, msg: 'Assume does not copy a user key onto the role. Look at the session prefix after Check.' },
    ];
    const form = h('div', { class: 'aws-form' });
    const ans = field(form, id, 'keeps', 'Which card can keep a long-term key', opts);
    const out = resultBox();
    const row = h('div', { class: 'aws-row' });
    V.button(row, 'Check', function () {
      if (!assumed) { setResult(out, 'Assume lab-reader, then check.', 'bad'); return; }
      checked = true;
      draw();
      const msg = gradeChoice(ans, opts, 'The card choice is empty. Choose an answer, then check again.');
      if (msg) setResult(out, msg, 'bad');
      else setResult(out, 'The user card can keep a long-term key. The role session used a temporary key.', 'ok');
    }, true);
    root.append(controls, ev, form, row, out);
    draw();
    return root;
  };

  W.awssigned = function (args) {
    const a = args || {};
    const id = a.id || 'lab-aws-signed';
    const root = V.card(a.title || 'Signed read of the lab note', a.about || 'Choose a user. The read result stays hidden until Check.');
    root.append(note('Moto 5.2.7 with permission checks on, after setup. This is not the project bucket.'));
    let user = 'reader', tried = {}, checked = false;
    const controls = h('div', { class: 'aws-controls' });
    V.select(controls, 'User', [['reader', 'reader'], ['bare', 'bare']], function (v) { user = v; draw(); }, 'reader');
    V.button(controls, 'Read note.txt', function () { tried[user] = true; draw(); });
    const ev = evidence('Selected user, object and read');
    function resultFor(name) {
      return name === 'reader' ? 'reader read lab note' : 'bare refused AccessDenied 403';
    }
    function draw() {
      const lines = ['User: ' + user, 'Object: note.txt in codex-lab-auth'];
      if (!tried[user]) lines.push('Press Read. The result stays hidden until Check.');
      else if (!checked) lines.push('The read was sent. Check to read the result.');
      else lines.push(resultFor(user));
      ev.textContent = lines.join('\n');
    }
    const opts = [
      { v: 'bare', text: 'bare is refused, because that user has no policy that allows the read', ok: true },
      { v: 'reader', text: 'reader is refused, because the object name is note.txt', ok: false, msg: 'That user is wrong. After Check, compare the two read results.' },
      { v: 'both', text: 'Both users are refused, because Moto never checks a policy', ok: false, msg: 'Permission checks were on for this read. Look at the result for each user after Check.' },
    ];
    const form = h('div', { class: 'aws-form' });
    const ans = field(form, id, 'who', 'Which user is refused, and why', opts);
    const out = resultBox();
    const row = h('div', { class: 'aws-row' });
    V.button(row, 'Check', function () {
      if (!tried.reader || !tried.bare) { setResult(out, 'Read note.txt as reader and as bare. Then check.', 'bad'); return; }
      checked = true;
      draw();
      const msg = gradeChoice(ans, opts, 'The answer is empty. Choose an answer, then check again.');
      if (msg) setResult(out, msg, 'bad');
      else setResult(out, 'bare was refused. reader had a policy that allows the read. These lines are Moto results.', 'ok');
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
    const root = V.card(a.title || 'Public policy and the two flags', a.about || 'Choose the order and the flags. The checker result stays hidden until Check.');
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
      if (!checked) lines.push('The checker result stays hidden until Check.');
      else lines.push('Checker: ' + publicDecision(order, true, block, restrict));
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
    const root = V.card(a.title || 'Launch, read the rule, terminate', a.about || 'The subnet and the rule stay on screen. The state after terminate stays hidden until Check.');
    root.append(note('Moto launch on 26 December 2026. No packet was sent. Instance IDs change between runs, so this lab keeps the state and the rule.'));
    let launched = false, read = false, stopped = false, checked = false;
    const controls = h('div', { class: 'aws-controls' });
    V.button(controls, 'Launch', function () { launched = true; draw(); });
    V.button(controls, 'Read the rule', function () { if (launched) read = true; draw(); });
    V.button(controls, 'Terminate', function () { if (launched) stopped = true; draw(); });
    const ev = evidence('Subnet, rule and instance state');
    function draw() {
      const lines = ['Subnet: 10.0.1.0/24', 'Rule: TCP 443 from 10.0.0.0/16'];
      if (!launched) lines.push('Launch the instance.');
      else if (!checked) {
        lines.push('Launch requested.');
        if (read) lines.push('The rule was read. The rule text stays with the setup.');
        if (stopped) lines.push('Terminate was sent. The state after terminate stays hidden until Check.');
      } else {
        lines.push('Launch state: pending');
        lines.push('Rule read: TCP 443 from 10.0.0.0/16');
        lines.push('State after terminate: terminated');
      }
      ev.textContent = lines.join('\n');
    }
    const opts = [
      { v: 'gone', text: 'The instance is terminated. The security-group rule is still the rule that was read.', ok: true },
      { v: 'rule', text: 'Terminate deletes the security-group rule with the instance.', ok: false, msg: 'That is wrong. Look at whether the rule was part of the instance or of the group.' },
      { v: 'running', text: 'The instance stays pending, and the rule is removed.', ok: false, msg: 'That is wrong. After Check, read the state line and the rule line.' },
    ];
    const form = h('div', { class: 'aws-form' });
    const ans = field(form, id, 'after', 'After terminate, what is true', opts);
    const out = resultBox();
    const row = h('div', { class: 'aws-row' });
    V.button(row, 'Check', function () {
      if (!launched || !read || !stopped) { setResult(out, 'Launch the instance, read the rule, and terminate it. Then check.', 'bad'); return; }
      checked = true;
      draw();
      const msg = gradeChoice(ans, opts, 'The answer is empty. Choose an answer, then check again.');
      if (msg) setResult(out, msg, 'bad');
      else setResult(out, 'Terminate changed the instance state. The rule stayed on the security group.', 'ok');
    }, true);
    root.append(controls, ev, form, row, out);
    draw();
    return root;
  };

  W.awsrecords = function (args) {
    const a = args || {};
    const id = a.id || 'lab-aws-records';
    const root = V.card(a.title || 'Log, metric and trail', a.about || 'Write the records, then delete the trail. The question is what CloudTrail still shows.');
    root.append(note('Moto records on 26 December 2026. A real trail delivery needs an account.'));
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
      { v: 'history', text: 'Event history: the past 90 days of management events in that Region', ok: true },
      { v: 'gone', text: 'Nothing. Deleting the trail deletes Event history with it.', ok: false, msg: 'That is wrong. Look at the section that separates a trail from Event history.' },
      { v: 'data', text: 'Every data event from the trail, for as long as the account exists', ok: false, msg: 'That is wrong. Look at what Event history is limited to.' },
    ];
    const form = h('div', { class: 'aws-form' });
    const ans = field(form, id, 'still', 'After the trail is deleted, what CloudTrail still shows', opts);
    const out = resultBox();
    const row = h('div', { class: 'aws-row' });
    V.button(row, 'Check', function () {
      if (!logged || !metric || !deleted) { setResult(out, 'Write the log, publish the metric, create the trail, and delete the trail. Then check.', 'bad'); return; }
      checked = true;
      draw();
      const msg = gradeChoice(ans, opts, 'The answer is empty. Choose an answer, then check again.');
      if (msg) setResult(out, msg, 'bad');
      else setResult(out, 'The trail list is empty. Event history is a separate record.', 'ok');
    }, true);
    root.append(controls, ev, form, row, out);
    draw();
    return root;
  };

  W.awsteardown = function (args) {
    const a = args || {};
    const id = a.id || 'lab-aws-teardown';
    const root = V.card(a.title || 'Delete the bucket that still holds the object', a.about || 'Try the bucket delete while the object is still there. The error stays hidden until Check.');
    root.append(note('Moto 5.2.7 on 26 December 2026. Users stay listed until the mock ends.'));
    let tried = false, emptied = false, checked = false;
    const controls = h('div', { class: 'aws-controls' });
    V.button(controls, 'Try to delete the bucket', function () { tried = true; draw(); });
    V.button(controls, 'Delete the object, then the bucket', function () {
      if (!checked) { setResult(out, 'Check the first delete before you remove the object.', 'bad'); return; }
      emptied = true;
      draw();
    });
    const ev = evidence('Bucket, object and lists');
    function draw() {
      const lines = ['Bucket: codex-lab-auth', 'Object still in the bucket: note.txt'];
      if (!tried) lines.push('Try to delete the bucket.');
      else if (!checked) lines.push('The delete was tried. The result stays hidden until Check.');
      else lines.push('Delete result: BucketNotEmpty 409');
      if (emptied) {
        lines.push('Buckets: none');
        lines.push('Users: bare, denied, reader');
      }
      ev.textContent = lines.join('\n');
    }
    const opts = [
      { v: 'object', text: 'Delete the object first', ok: true },
      { v: 'users', text: 'Delete the IAM users first', ok: false, msg: 'That is wrong. Look at what the bucket still holds.' },
      { v: 'again', text: 'Retry the same bucket delete, because the first try was a timeout', ok: false, msg: 'That is wrong. After Check, read the delete result.' },
    ];
    const form = h('div', { class: 'aws-form' });
    const ans = field(form, id, 'first', 'What must happen before the bucket can be deleted', opts);
    const out = resultBox();
    const row = h('div', { class: 'aws-row' });
    V.button(row, 'Check', function () {
      if (!tried) { setResult(out, 'Try to delete the bucket while the object is still there. Then check.', 'bad'); return; }
      checked = true;
      draw();
      const msg = gradeChoice(ans, opts, 'The answer is empty. Choose an answer, then check again.');
      if (msg) setResult(out, msg, 'bad');
      else setResult(out, 'The bucket still held the object. Delete the object, then the bucket.', 'ok');
    }, true);
    root.append(controls, ev, form, row, out);
    draw();
    return root;
  };
})();
