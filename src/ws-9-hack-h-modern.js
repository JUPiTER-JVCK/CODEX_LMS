/* Containers and cloud (hack-priv), OAuth (sec-access), the supply chain (sec-supply); defence and reporting (hack-blue). Seven widgets:
   hkiam        cloud IAM as the same attack-path graph as hkpath: roles instead of accounts, wildcards instead of SUID bits
   hkcontainer  one container, seven flags, and how far an attacker who owns the app can get
   hkoauth      the redirect URI handoff: a normal login, a prefix check that leaks the code, the exact-match fix, and consent phishing
   hksupply     a build pipeline with five attack shapes and five controls
   hkcov        ATT&CK tactics against the detections the course built, and whether each has a log behind it
   hkrisk       the severity matrix, with findings you can move by changing likelihood and impact
   hkfinding    the anatomy of a finding: the same issue written badly and well, against the four questions a reader has
   Everything here is a model of data the chapters give you. Nothing touches a cloud account, a container or a registry. */
(function () {
  'use strict';
  if (!window.__core || !window.__hk) return;
  var K = window.__core, esc = K.esc, h = K.h, HK = window.__hk, W = window.__widgets = window.__widgets || {};
  function pick(root, attr, e) { var b = e.target.closest('[' + attr + ']'); return b && root.contains(b) ? b : null; }

  /* ================= hkiam ================= */
  var CLOUD = {
    title: 'Cloud IAM drawn the way this chapter drew file permissions', h: 290, goal: 'data', starts: ['ci', 'dev'],
    sub: 'The same map, with roles instead of accounts and policies instead of SUID bits. Each finding is a permission that lets one identity act as another. Start as the build pipeline\'s access key or as a developer role, and find the smallest set of policy fixes that closes every route to the customer data.',
    hint: 'A wildcard is the cloud\'s world-writable SUID binary: it is convenient when written, and an invitation the day any credential that holds it leaks.',
    nodes: [{ id: 'ci', label: 'ci-bot', sub: 'CI access key', icon: 'key', x: 100, y: 145 }, { id: 'dev', label: 'dev-role', sub: 'for developers', icon: 'user', x: 330, y: 55 }, { id: 'deploy', label: 'deploy-role', sub: 'for releases', icon: 'gear', x: 330, y: 235 }, { id: 'data', label: 'customer-data', sub: 'a storage bucket', icon: 'db', x: 610, y: 145, w: 150 }],
    edges: [
      { id: 'assume', from: 'ci', to: 'dev', label: '`sts:AssumeRole` is allowed on `role/*` (a wildcard resource)', fix: 'Name the exact role the pipeline may assume.', bend: -20, bend2: -30 },
      { id: 'passrole', from: 'ci', to: 'deploy', label: '`iam:PassRole` on `*`: it can hand any role to a service it creates', fix: 'Limit `PassRole` to one role, and only to the one service that needs it.', bend: -20, bend2: 30 },
      { id: 's3star', from: 'ci', to: 'data', label: '`s3:*` on `*`: the key can read every bucket', fix: 'Grant the one action on the one bucket the job needs.', t: 0.3 },
      { id: 'attach', from: 'dev', to: 'deploy', label: '`iam:AttachRolePolicy` lets `dev-role` attach any policy to `deploy-role`', fix: 'Remove it from developers; changes to IAM go through review.', bend: -30, t: 0.62 },
      { id: 'devread', from: 'dev', to: 'data', label: 'The bucket policy allows the whole account to read', fix: 'Allow named roles in the bucket policy, not the account.', bend: 40, bend2: -10 },
      { id: 'admin', from: 'deploy', to: 'data', label: '`deploy-role` carries `AdministratorAccess`', fix: 'Replace it with a policy that names the actions a release needs.', bend: 40, bend2: 10 }
    ]
  };
  W.hkiam = function () { return HK.pathgraph(CLOUD); };

  /* ================= hkcontainer ================= */
  var CT = [['priv', 'privileged: true', 4, 'The container gets nearly all of the host kernel\'s capabilities: an escape from the application is an escape from the container.'], ['sock', 'Docker socket mounted', 4, 'A container with the socket can start a new, privileged container: it controls the whole daemon, and so the host.'], ['rootfs', 'Host / mounted in', 3, 'The host\'s files are readable and writable from inside: keys, cron, the lot.'], ['cap', 'CAP_SYS_ADMIN added', 3, 'One capability that hands back a large slice of what privileged grants wholesale.'], ['hostns', 'hostPID / hostNetwork', 2, 'The container sees the host\'s processes and network, and is reachable from far more than its own traffic.'], ['root', 'Runs as root inside', 1, 'Not a breach by itself, but every other flaw becomes more powerful, and escapes get easier.'], ['latest', 'Image tag :latest', 0, 'Not a blast radius at all: the code that runs is whatever "latest" meant at pull time, which cannot be reproduced or audited.']];
  var CT_LV = ['the application only', 'the whole container, as root', 'the host\'s processes and network', 'the host\'s files and most of the kernel\'s powers', 'the whole host, and every other container on it'];
  var CT_PRE = { safe: ['Safe default', {}], dev: ['Dev convenience', { root: 1, latest: 1, hostns: 1 }], ci: ['A CI runner', { sock: 1, root: 1, latest: 1 }] };
  W.hkcontainer = function () {
    var r = HK.wrap('One flag, the whole host', 'The flags that make a container "just work" fastest are the same ones that remove its walls. Tick what a manifest says and see how far an attacker who owns the application could get.');
    var st = { f: {} }, ctl = h('div', { class: 'hk-ctl' }), out = h('div', { 'aria-live': 'polite' });
    r.appendChild(ctl); r.appendChild(out);
    function draw() {
      ctl.innerHTML = HK.row('Start from', HK.chips(Object.keys(CT_PRE).map(function (k) { return [k, CT_PRE[k][0]]; }), '-', 'data-pre')) + HK.row('The manifest', CT.map(function (c) { return HK.check('data-fl', c[0], c[1], !!st.f[c[0]]); }).join(''));
      var on = CT.filter(function (c) { return st.f[c[0]]; }), lv = on.reduce(function (m, c) { return Math.max(m, c[2]); }, 0), rootLift = st.f.root && lv < 2 ? 1 : lv;
      if (st.f.root && lv === 0) lv = 1; else lv = Math.max(lv, 0);
      var holes = on.filter(function (c) { return c[2] >= 2; });
      out.innerHTML = '<div class="hk-cn hk-cn-' + (lv >= 3 ? 'bad' : lv >= 2 ? 'warn' : 'ok') + '"><div class="hk-cnl">HOST KERNEL' + (st.f.hostns ? ' · shares its processes and network' : '') + '</div><div class="hk-cnb' + (holes.length ? ' broken' : '') + '"><div class="hk-cnl">CONTAINER' + (holes.length ? ' · wall breached: ' + holes.map(function (c) { return esc(c[1]); }).join(', ') : ' · isolated by namespaces') + '</div><div class="hk-cna"><b>your application</b><span>the compromised process</span></div></div></div>' +
        '<ol class="hk-lv" aria-label="Blast radius">' + CT_LV.map(function (t, i) { return '<li class="' + (i <= lv ? (i >= 3 ? 'bad' : i >= 2 ? 'warn' : 'ok') : '') + (i === lv ? ' cur' : '') + '"><b>' + i + '</b>' + esc(t) + '</li>'; }).join('') + '</ol>' +
        (on.length ? '<div class="hk-det"><h5>What each flag changes</h5>' + on.map(function (c) { return '<p><b>' + esc(c[1]) + '</b>' + esc(c[3]) + '</p>'; }).join('') + '</div>' : '<p class="hk-hint">No risky flag set. An attacker who owns the application is still inside the container.</p>') +
        HK.verdict(lv >= 3 ? 'bad' : lv >= 2 ? 'warn' : 'ok', 'blast radius ' + lv + ' of 4', 'If the application is compromised, the attacker can reach: <strong>' + esc(CT_LV[lv]) + '</strong>.' + (lv >= 3 ? ' Drop the flag, mount only the paths the container needs, and never the socket or the root filesystem.' : lv ? ' Prefer the safer default: drop all capabilities, run as a non-root user, keep the container in its own namespaces.' : ''));
    }
    r.addEventListener('click', function (e) {
      var b = pick(r, 'data-pre', e); if (b) { st.f = JSON.parse(JSON.stringify(CT_PRE[b.getAttribute('data-pre')][1])); draw(); return; }
      b = pick(r, 'data-fl', e); if (b && b.tagName === 'INPUT') { st.f[b.getAttribute('data-fl')] = b.checked; draw(); }
    });
    draw();
    return r;
  };

  /* ================= hkoauth ================= */
  function oauthScenario(k) {
    var S, V, A;
    if (k === 'normal') {
      A = [{ label: 'You', sub: 'browser' }, { label: 'app.lab.test', sub: 'the client' }, { label: 'Identity provider', sub: 'registered: https://app.lab.test/cb' }];
      S = [{ f: 0, t: 1, label: 'click "Sign in"', kind: 'req', note: 'You start at the application.' },
        { f: 1, t: 2, label: 'authorize?redirect_uri=…/cb', kind: 'req', note: 'The application sends you to the identity provider, naming **where to come back to**.' },
        { f: 2, t: 0, label: 'sign in and consent', kind: 'data', note: 'You prove who you are to the provider, not to the application. The provider checks the redirect URI against what the application registered in advance.' },
        { f: 2, t: 1, label: 'code, to https://app.lab.test/cb', kind: 'ok', note: 'The redirect URI is on the registered list, so the one-time **code** goes back to the real application, which redeems it for a token.' }];
      V = { cls: 'ok', head: 'working as designed', text: 'The handoff between "go there" and "come back" is itself a protocol with a trust question: the redirect URI.' };
    } else if (k === 'prefix') {
      A = [{ label: 'You', sub: 'browser' }, { label: 'Identity provider', sub: 'checks with startswith' }, { label: 'attacker.example', sub: 'a site they control' }];
      S = [{ f: 2, t: 0, label: 'a link to the real provider', kind: 'warn', note: 'The link goes to the **genuine** identity provider, so nothing looks wrong. Only one parameter is different: `redirect_uri=https://app.lab.test.attacker.example/cb`.' },
        { f: 0, t: 1, label: 'authorize?redirect_uri=app.lab.test.attacker.example', kind: 'req', note: 'You open it. The provider sees a client it knows and a redirect URI to check.' },
        { f: 1, t: 1, label: 'startswith("https://app.lab.test") ✓', kind: 'none', note: 'The check is **loose**: the URI merely *starts with* the registered value, so it passes. A string that starts the same way can belong to an entirely different host.' },
        { f: 1, t: 0, label: 'sign in and consent (the real page)', kind: 'data', note: 'You sign in on the real provider\'s real page. Nothing about it is fake.' },
        { f: 1, t: 2, label: 'code, to attacker.example', kind: 'bad', note: 'The provider delivers the authorisation code to the address it was told to, which belongs to the attacker.' },
        { f: 2, t: 2, label: 'redeemed for a token', kind: 'none', note: 'With the code, the attacker obtains a token that acts as you. No password was phished and no look-alike login page was needed: only a validation mistake.' }];
      V = { cls: 'bad', head: 'token delivered to the wrong place', text: 'A purely administrative way to steal a token. A phishing link is judged by its host. A redirect URI must match as a whole, because a different path on the right host is already wrong.' };
    } else if (k === 'exact') {
      A = [{ label: 'You', sub: 'browser' }, { label: 'Identity provider', sub: 'exact match' }, { label: 'attacker.example', sub: 'a site they control' }];
      S = [{ f: 2, t: 0, label: 'the same link, same redirect_uri', kind: 'warn', note: 'The same crafted link to the real provider.' },
        { f: 0, t: 1, label: 'authorize?redirect_uri=app.lab.test.attacker.example', kind: 'req', note: 'You open it.' },
        { f: 1, t: 1, label: 'in the registered set? no', kind: 'none', note: 'The provider compares the URI **exactly**, or against an explicit closed set. `https://app.lab.test.attacker.example/cb` is not on it.' },
        { f: 1, t: 0, label: 'error: redirect_uri mismatch', kind: 'ok', note: 'Nothing is redirected anywhere and no code is issued.' }];
      V = { cls: 'ok', head: 'refused', text: 'Match exactly, or against an explicit, closed set. Never with startswith.' };
    } else {
      A = [{ label: 'You', sub: 'browser' }, { label: 'Identity provider', sub: 'the real one' }, { label: '"Calendar Helper"', sub: 'an app the attacker registered' }];
      S = [{ f: 2, t: 0, label: 'a link: "connect Calendar Helper"', kind: 'warn', note: 'A plausible message points you at a perfectly **legitimate** OAuth request. The redirect is registered and exact; nothing is broken.' },
        { f: 0, t: 1, label: 'authorize: scope = read mail, read files', kind: 'req', note: 'The real provider shows a real consent screen for an app with a friendly name.' },
        { f: 0, t: 1, label: 'you click "Allow"', kind: 'bad', note: 'The screen looks like a normal login prompt, so you approve. **You** grant the access, on purpose, to the wrong party.' },
        { f: 1, t: 2, label: 'access token for your mailbox', kind: 'bad', note: 'The provider does exactly what it was asked. No password and no token was stolen.' }];
      V = { cls: 'bad', head: 'granted on purpose', text: 'There is no code to show for this one. The defence is procedural: review which third-party apps your organisation\'s users have authorised, and treat a consent screen with the suspicion you give a phishing email.' };
    }
    return { actors: A, steps: S, verdict: V };
  }
  W.hkoauth = function () {
    var r = HK.wrap('The handoff that sends you back', 'After you sign in at an identity provider you are sent back to the application with a code. Where you are sent back to is checked against a list the application registered. Step through a normal login, a loose check, the fix, and the attack that needs no bug at all.');
    var st = { k: 'prefix' }, ctl = h('div', { class: 'hk-ctl' }), host = h('div');
    r.appendChild(ctl); r.appendChild(host);
    function draw() {
      ctl.innerHTML = HK.row('Scenario', HK.chips([['normal', 'A normal login'], ['prefix', 'Attack: a prefix check'], ['exact', 'Same attack: exact match'], ['consent', 'Consent phishing']], st.k, 'data-k'));
      HK.stop(host); host.innerHTML = '';
      var S = oauthScenario(st.k);
      host.appendChild(HK.seq({ label: 'OAuth: ' + st.k, actors: S.actors, steps: S.steps, verdict: S.verdict }));
    }
    r.addEventListener('click', function (e) { var b = pick(r, 'data-k', e); if (b) { st.k = b.getAttribute('data-k'); draw(); } });
    draw();
    return r;
  };

  /* ================= hksupply ================= */
  var SU_ST = [['dev', 'Developer', 'laptop', 70], ['repo', 'Source repo', 'file', 190], ['deps', 'Dependencies', 'box', 310], ['ci', 'CI build', 'gear', 430], ['art', 'Artifact registry', 'db', 550], ['prod', 'Production', 'cloud', 660]];
  var SU_AT = [
    { id: 'typo', n: 'Typosquatting', at: 'deps', needs: ['lock'], what: 'A malicious package is published under a name one keystroke from a popular one (`reqeusts` for `requests`), hoping for a typo in an install command.', cure: 'A lockfile catches a name nobody reviewed, even if someone tries to add one.' },
    { id: 'conf', n: 'Dependency confusion', at: 'ci', needs: ['scope'], what: 'An internal package name also exists on the public registry with a higher version, and a misconfigured build pulls the public one.', cure: 'Scope internal packages to a private registry explicitly; never resolve an internal name against the public one.' },
    { id: 'maint', n: 'Compromised maintainer or pipeline', at: 'deps', needs: ['lock', 'review'], what: 'A real, trusted package starts shipping malicious code in a routine update because its publishing credentials were taken over. A wide range (`^1.0.0`) accepts it silently.', cure: 'Pin exact versions or digests for anything sensitive, and review dependency *updates*, not just additions.' },
    { id: 'creds', n: 'Long-lived pipeline credentials', at: 'ci', needs: ['oidc'], what: 'The pipeline holds a permanent cloud access key in a secrets store, waiting to be the one that leaks.', cure: 'OIDC federation: the pipeline proves its identity per run and receives a credential that expires in minutes.' },
    { id: 'unsigned', n: 'Unsigned or unverifiable releases', at: 'art', needs: ['sign'], what: 'There is no way to confirm that a downloaded artifact matches what its source actually built.', cure: 'Signing and provenance (Sigstore, SLSA, a signed SBOM) make "this binary came from this exact commit" checkable.' }
  ];
  var SU_CT = [['lock', 'Lockfile with pinned versions or digests'], ['scope', 'Internal packages scoped to a private registry'], ['oidc', 'Short-lived credentials via OIDC'], ['sign', 'Signed artifacts, SBOM and provenance'], ['review', 'Review dependency updates, not only additions']];
  function supplyStatus(a, on) { var n = a.needs.filter(function (c) { return on[c]; }).length; return n === a.needs.length ? 'closed' : n ? 'partial' : 'open'; }
  W.hksupply = function () {
    var r = HK.wrap('Your code is mostly other people\'s code', 'Every version range is a promise that whoever publishes the next matching version is trusted as much as the one you reviewed. Five attack shapes sit at different stages of the pipeline. Turn the controls on and watch which ones close.');
    var st = { on: {}, sel: 'maint' }, ctl = h('div', { class: 'hk-ctl' }), fig = h('div'), out = h('div', { 'aria-live': 'polite' });
    r.appendChild(ctl); r.appendChild(fig); r.appendChild(out);
    function draw(keep) {
      if (!keep) ctl.innerHTML = HK.row('Controls', SU_CT.map(function (c) { return HK.check('data-c', c[0], c[1], !!st.on[c[0]]); }).join(''));
      var id = HK.uid('su'), B = '', pos = {};
      SU_ST.forEach(function (s, i) { pos[s[0]] = s[3]; if (i) B += HK.link({ x1: SU_ST[i - 1][3] + 46, y1: 84, x2: s[3] - 46, y2: 84, tone: 'acc', arrow: true, flow: true, id: id }); });
      SU_ST.forEach(function (s) { B += HK.node({ x: s[3], y: 84, w: 86, h: 72, label: s[1].split(' ')[0], sub: s[1].split(' ').slice(1).join(' ') || ' ', tone: 'acc' }) + HK.icon(s[2], s[3] - 10, 50, 20); });
      var stack = {};
      SU_AT.forEach(function (a) {
        var s = supplyStatus(a, st.on), k = stack[a.at] = (stack[a.at] || 0) + 1, x = pos[a.at] + (k === 1 ? -16 : 16), y = 152, tone = s === 'closed' ? 'ok' : s === 'partial' ? 'warn' : 'bad';
        B += HK.link({ x1: x, y1: y - 13, x2: pos[a.at] + (k === 1 ? -16 : 16) * 0.5, y2: 122, tone: tone, dash: true });
        B += '<g class="hk-sbd hk-t-' + tone + (a.id === st.sel ? ' on' : '') + '" data-a="' + a.id + '" tabindex="0" role="button" aria-label="' + esc(a.n + ': ' + s) + '"><circle cx="' + x + '" cy="' + y + '" r="13"/><text x="' + x + '" y="' + (y + 4.5) + '" text-anchor="middle">' + (SU_AT.indexOf(a) + 1) + '</text></g>';
      });
      fig.innerHTML = HK.svg({ w: 720, h: 178, body: B, label: 'A build pipeline with five attack shapes marked at the stage each one targets', id: id, min: 600 });
      var closed = SU_AT.filter(function (a) { return supplyStatus(a, st.on) === 'closed'; }).length, sel = SU_AT.filter(function (a) { return a.id === st.sel; })[0], ss = supplyStatus(sel, st.on);
      out.innerHTML = '<ol class="hk-sua" aria-label="The five attack shapes">' + SU_AT.map(function (a, i) { var s = supplyStatus(a, st.on); return '<li><button type="button" class="hk-sab ' + s + (a.id === st.sel ? ' sel' : '') + '" data-a="' + a.id + '" aria-pressed="' + (a.id === st.sel) + '"><b>' + (i + 1) + '</b><span>' + esc(a.n) + '</span><em>' + s + '</em></button></li>'; }).join('') + '</ol>' +
        '<div class="hk-det"><h5>' + esc(sel.n) + ' <span class="hk-mute-t">(' + ss + ')</span></h5><p><b>What happens</b>' + K.inl(sel.what) + '</p><p><b>The defence</b>' + K.inl(sel.cure) + '</p><p><b>Needs</b>' + sel.needs.map(function (c) { var on = st.on[c]; return '<code class="' + (on ? 'hk-ok-t' : '') + '">' + (on ? '✓ ' : '') + esc(SU_CT.filter(function (x) { return x[0] === c; })[0][1]) + '</code>'; }).join(' ') + '</p></div>' +
        HK.verdict(closed === 5 ? 'ok' : closed ? 'warn' : 'bad', closed + ' of 5 closed', closed === 5 ? 'Every shape has its control. <code>npm audit</code> and Dependabot compare your lockfile with known-bad versions, but a brand-new malicious release of a package with no known vulnerability is exactly what the harder attacks rely on, so these controls matter more than the scan.' : 'A scanner cannot catch a malicious release that nobody has reported yet. Each control here closes a different gap; most attacks need more than one.');
    }
    r.addEventListener('click', function (e) {
      var b = pick(r, 'data-c', e); if (b && b.tagName === 'INPUT') { st.on[b.getAttribute('data-c')] = b.checked; draw(true); return; }
      b = e.target.closest('[data-a]'); if (b && r.contains(b)) { st.sel = b.getAttribute('data-a'); draw(true); }
    });
    r.addEventListener('keydown', function (e) { if ((e.key === 'Enter' || e.key === ' ') && e.target.hasAttribute && e.target.hasAttribute('data-a') && e.target.tagName !== 'BUTTON') { e.preventDefault(); st.sel = e.target.getAttribute('data-a'); draw(true); } });
    draw();
    return r;
  };

  /* ================= hkcov ================= */
  var TAC = ['Reconnaissance', 'Resource Development', 'Initial Access', 'Execution', 'Persistence', 'Privilege Escalation', 'Stealth', 'Defense Impairment', 'Credential Access', 'Discovery', 'Lateral Movement', 'Collection', 'Command and Control', 'Exfiltration', 'Impact'];
  var DET = [
    { id: 'T1071.004', n: 'Application Layer Protocol: DNS', t: ['Command and Control'], d: 'DNS tunnel detector: label length, uniqueness, parent domain', ch: 'hack-dns', src: true, log: 'resolver query log' },
    { id: 'T1110', n: 'Brute Force', t: ['Credential Access'], d: 'Brute-force vs spray classifier, and the success-after-failure rule', ch: 'hack-ssh', src: true, log: 'sshd or web authentication log' },
    { id: 'T1557', n: 'Adversary-in-the-Middle', t: ['Credential Access', 'Collection'], d: 'ARP snapshot and history change detector', ch: 'hack-spoof', src: false, log: 'an ARP table you actually collect (arpwatch, switch logs)' },
    { id: 'T1190', n: 'Exploit Public-Facing Application', t: ['Initial Access'], d: 'SQLi-pattern detector; IDOR/BOLA mismatch finder', ch: 'hack-web', src: true, log: 'web access and application logs' },
    { id: 'T1548', n: 'Abuse Elevation Control Mechanism', t: ['Privilege Escalation'], d: 'SUID and SGID baseline diff', ch: 'hack-priv', src: false, log: 'a scheduled inventory of privileged files' },
    { id: 'T1574', n: 'Hijack Execution Flow', t: ['Execution', 'Stealth'], d: 'PATH hijack-point finder', ch: 'hack-priv', src: true, log: 'script and PATH review' },
    { id: 'T1078.004', n: 'Valid Accounts: Cloud Accounts', t: ['Initial Access', 'Persistence', 'Privilege Escalation', 'Stealth'], d: 'IAM wildcard-grant audit', ch: 'hack-priv/iam', src: true, log: 'IAM policy export and cloud audit log' },
    { id: 'T1611', n: 'Escape to Host', t: ['Privilege Escalation'], d: 'Container configuration audit', ch: 'hack-priv/containers', src: false, log: 'container and pod specifications' },
    { id: 'T1528', n: 'Steal Application Access Token', t: ['Credential Access'], d: 'Strict redirect-URI check', ch: 'sec-access/redirect-uri', src: true, log: 'identity provider configuration' }
  ];
  var DET_X = [
    { id: 'T1595', n: 'Active Scanning', t: ['Reconnaissance'], d: 'The access-log reader that spots a block of 404s from one address', ch: 'hack-enum', src: true, log: 'web access log', extra: true },
    { id: 'T1566', n: 'Phishing', t: ['Initial Access'], d: 'The sender-versus-address and link-versus-destination checks', ch: 'sec-identity/phishing', src: true, log: 'mail gateway headers', extra: true },
    { id: 'T1200', n: 'Hardware Additions', t: ['Initial Access'], d: 'The USB attach-and-vanish rule', ch: 'hack-physical', src: true, log: 'USB device-control log', extra: true }
  ];
  W.hkcov = function () {
    var r = HK.wrap('Which tactics could you actually notice?', 'The detections this course built, laid against the 15 enterprise tactics of ATT&CK (version 19). A detection only counts if something in your own environment produces the log it needs: switch a data source off to see a green cell turn amber. IDs are pointers to look up, not fixed facts.');
    var st = { src: {}, extra: false, sel: 'T1557' }, ctl = h('div', { class: 'hk-ctl' }), out = h('div', { 'aria-live': 'polite' });
    DET.concat(DET_X).forEach(function (d) { st.src[d.id] = d.src; });
    r.appendChild(ctl); r.appendChild(out);
    function draw(keep) {
      var all = DET.concat(st.extra ? DET_X : []);
      if (!keep) ctl.innerHTML = HK.row('Include', HK.check('data-x', 'x', 'detections from earlier chapters\' exercises, which the inventory table leaves out', st.extra));
      var cols = TAC.map(function (t) { return { t: t, d: all.filter(function (x) { return x.t.indexOf(t) >= 0; }) }; });
      var good = cols.filter(function (c) { return c.d.some(function (x) { return st.src[x.id]; }); }).length, blind = cols.filter(function (c) { return !c.d.some(function (x) { return st.src[x.id]; }); });
      var sel = all.filter(function (x) { return x.id === st.sel; })[0];
      out.innerHTML = '<div class="hk-scroll"><div class="hk-tcols" role="list">' + cols.map(function (c) {
        var ok = c.d.some(function (x) { return st.src[x.id]; }), cls = !c.d.length ? 'none' : ok ? 'ok' : 'warn';
        return '<div class="hk-tc ' + cls + '" role="listitem"><b>' + esc(c.t) + '</b>' + (c.d.length ? c.d.map(function (x) { return '<button type="button" class="hk-tq ' + (st.src[x.id] ? 'ok' : 'warn') + (x.id === st.sel ? ' sel' : '') + '" data-t="' + x.id + '" aria-pressed="' + (x.id === st.sel) + '">' + esc(x.id) + '</button>'; }).join('') : '<em>blind</em>') + '</div>';
      }).join('') + '</div></div><div class="hk-sleg"><span><i class="hk-sc hk-sc-ok"></i>a detection with data behind it</span><span><i class="hk-sc hk-sc-bad"></i>built, but nothing produces its log</span><span><i class="hk-sc hk-sc-mute"></i>blind</span></div>' +
        (sel ? '<div class="hk-det"><h5>' + esc(sel.id) + ' ' + esc(sel.n) + (sel.extra ? ' <span class="hk-mute-t">(an earlier exercise)</span>' : '') + '</h5><p><b>The detection</b>' + esc(sel.d) + ' · <a href="#' + sel.ch + '">open the chapter</a></p><p><b>It needs</b>' + esc(sel.log) + '</p>' + HK.check('data-s', sel.id, 'My environment produces this log', st.src[sel.id]) + '</div>' : '') +
        HK.verdict(good >= 9 ? 'ok' : good >= 6 ? 'warn' : 'bad', good + ' of ' + TAC.length + ' tactics have a working detection', 'Blind: <strong>' + blind.map(function (c) { return esc(c.t); }).join(', ') + '</strong>. Passive reconnaissance cannot be seen at all, by design, which is why the first line of defence is publishing less. A short, honest gap list, reviewed on a schedule, is worth more than an impressive dashboard of detections nobody checked still receive data.');
    }
    r.addEventListener('click', function (e) {
      var b = pick(r, 'data-x', e); if (b && b.tagName === 'INPUT') { st.extra = b.checked; draw(true); return; }
      b = pick(r, 'data-s', e); if (b && b.tagName === 'INPUT') { st.src[b.getAttribute('data-s')] = b.checked; draw(true); return; }
      b = pick(r, 'data-t', e); if (b) { st.sel = b.getAttribute('data-t'); draw(true); }
    });
    draw();
    return r;
  };

  /* ================= hkrisk ================= */
  var RM = { 'high,low': 'Medium', 'high,medium': 'High', 'high,high': 'Critical', 'medium,low': 'Low', 'medium,medium': 'Medium', 'medium,high': 'High', 'low,low': 'Low', 'low,medium': 'Low', 'low,high': 'Medium' };
  var RK = [
    { id: 'idor', n: 'Any logged-in user can read other customers\' invoices (IDOR)', l: 'high', i: 'high' },
    { id: 'ssh', n: 'SSH on web01 accepts password logins from the Internet', l: 'medium', i: 'high' },
    { id: 'iam', n: 'The CI role has a wildcard IAM policy', l: 'low', i: 'high' },
    { id: 'axfr', n: 'The name server answers a zone transfer to anyone', l: 'high', i: 'low' },
    { id: 'take', n: 'A dangling CNAME (old-shop) can be claimed by a stranger', l: 'medium', i: 'medium' },
    { id: 'hdr', n: 'The lab web app is missing two security headers', l: 'high', i: 'low' }
  ];
  W.hkrisk = function () {
    var r = HK.wrap('How bad is this, really?', 'Two honest estimates are enough for most reports: how hard is it to exploit, and how bad is it if someone does. Change a finding\'s estimates and it moves on the matrix; the table underneath is the order to fix them in.');
    var st = { f: RK.map(function (x) { return { id: x.id, n: x.n, l: x.l, i: x.i }; }), sel: 'idor' }, out = h('div', { 'aria-live': 'polite' });
    r.appendChild(out);
    var LV = ['low', 'medium', 'high'], ORD = { Critical: 0, High: 1, Medium: 2, Low: 3 };
    function sel2(k, id, v, label) { return '<select data-k="' + k + '" data-id="' + id + '" aria-label="' + esc(label) + '">' + LV.map(function (x) { return '<option value="' + x + '"' + (x === v ? ' selected' : '') + '>' + x + '</option>'; }).join('') + '</select>'; }
    function draw(keepFocus) {
      var cells = ['high', 'medium', 'low'].map(function (im) {
        return '<tr><th scope="row">' + im + ' impact</th>' + LV.map(function (lk) {
          var rate = RM[im + ',' + lk], here = st.f.filter(function (x) { return x.i === im && x.l === lk; });
          return '<td class="hk-rm hk-rm-' + rate.toLowerCase() + '"><b>' + rate + '</b>' + here.map(function (x) { return '<button type="button" class="hk-rf' + (x.id === st.sel ? ' sel' : '') + '" data-f="' + x.id + '" title="' + esc(x.n) + '">' + (RK.map(function (k) { return k.id; }).indexOf(x.id) + 1) + '</button>'; }).join('') + '</td>';
        }).join('') + '</tr>';
      }).join('');
      var sorted = st.f.slice().sort(function (a, b) { return ORD[RM[a.i + ',' + a.l]] - ORD[RM[b.i + ',' + b.l]] || RK.map(function (k) { return k.id; }).indexOf(a.id) - RK.map(function (k) { return k.id; }).indexOf(b.id); });
      out.innerHTML = '<div class="hk-scroll"><table class="hk-rmx"><thead><tr><th></th>' + LV.map(function (l) { return '<th scope="col">' + l + ' likelihood</th>'; }).join('') + '</tr></thead><tbody>' + cells + '</tbody></table></div>' +
        '<table class="hk-rft"><thead><tr><th>#</th><th>Finding</th><th>Likelihood</th><th>Impact</th><th>Fix</th></tr></thead><tbody>' + sorted.map(function (x) {
          var rate = RM[x.i + ',' + x.l], n = RK.map(function (k) { return k.id; }).indexOf(x.id) + 1;
          return '<tr class="' + (x.id === st.sel ? 'sel' : '') + '"><td><b>' + n + '</b></td><td>' + esc(x.n) + '</td><td>' + sel2('l', x.id, x.l, 'Likelihood of finding ' + n) + '</td><td>' + sel2('i', x.id, x.i, 'Impact of finding ' + n) + '</td><td><span class="hk-pill hk-rm-' + rate.toLowerCase() + '">' + rate + '</span></td></tr>';
        }).join('') + '</tbody></table>' +
        '<p class="hk-hint">Read the table top to bottom: that is the order to fix in. A list of findings with no ranking is not useful, because the reader needs to know what to fix <strong>first</strong>. <strong>Likelihood</strong> asks how hard it is to exploit (does it need a credential? is it reachable from the Internet?). <strong>Impact</strong> asks how bad it is if someone does (one account, or the whole customer database?). Be honest in both directions: inflating a finding costs you the reader\'s trust.</p>';
      if (keepFocus) { var el = out.querySelector('[data-k="' + keepFocus[0] + '"][data-id="' + keepFocus[1] + '"]'); if (el) el.focus(); }
    }
    r.addEventListener('change', function (e) {
      var k = e.target.getAttribute && e.target.getAttribute('data-k'); if (!k) return;
      var id = e.target.getAttribute('data-id'); st.f.forEach(function (x) { if (x.id === id) x[k] = e.target.value; }); st.sel = id; draw([k, id]);
    });
    r.addEventListener('click', function (e) { var b = pick(r, 'data-f', e); if (b) { st.sel = b.getAttribute('data-f'); draw(); } });
    draw();
    return r;
  };

  /* ================= hkfinding ================= */
  var FD = {
    weak: { title: 'SSH is insecure', sev: 'High', q: [
      ['What did you find?', 'The SSH configuration should be hardened.', false], ['How do you know?', '', false], ['Why does it matter here?', 'Security could be improved.', false], ['What exactly should change?', 'Harden the server.', false]] },
    strong: { title: 'web01 accepts SSH password logins from the Internet', sev: 'High', q: [
      ['What did you find?', '`web01` (198.51.100.20) offers password authentication for any account on port 22.', true], ['How do you know?', '`sshd -T` shows `passwordauthentication yes`. The auth log records 24 failed passwords for `root` and one success for `pi` after three tries, from 203.0.113.50 (lines 12 to 61).', true], ['Why does it matter here?', 'One guessable account is a shell on the server that holds customer orders. The lab log shows that exact account was guessed in four attempts.', true], ['What exactly should change?', 'Set `PasswordAuthentication no` and `PermitRootLogin no` in `/etc/ssh/sshd_config`, check with `sudo sshd -t`, run `sudo systemctl reload ssh`, then confirm with `sshd -T`.', true]] }
  };
  W.hkfinding = function () {
    var r = HK.wrap('One finding, written two ways', 'A test that finds real problems and produces no usable report has, for the client, found nothing. Every finding earns its place by answering four questions a reader actually has. Compare the same issue written badly and well.');
    var st = { v: 'weak', sel: 0 }, ctl = h('div', { class: 'hk-ctl' }), out = h('div', { 'aria-live': 'polite' });
    r.appendChild(ctl); r.appendChild(out);
    var WHY = ['A reader must be able to say in one line what is wrong, and where.', 'Evidence, not assertion: a command, a log line, a screenshot someone else can repeat.', 'Impact for this organisation, not a generic severity label. Lead with it.', 'The exact setting, command or code change an engineer can do on Monday morning.'];
    function draw() {
      ctl.innerHTML = HK.row('The report says', HK.chips([['weak', 'The vague version'], ['strong', 'The useful version']], st.v, 'data-v'));
      var F = FD[st.v], got = F.q.filter(function (x) { return x[2]; }).length;
      out.innerHTML = '<div class="hk-fd"><div class="hk-fdh"><span class="hk-pill hk-rm-high">' + F.sev + '</span><b>' + esc(F.title) + '</b></div>' + F.q.map(function (q, i) {
        return '<button type="button" class="hk-fq ' + (q[2] ? 'ok' : 'miss') + (i === st.sel ? ' sel' : '') + '" data-q="' + i + '" aria-pressed="' + (i === st.sel) + '"><span>' + (i + 1) + '. ' + esc(q[0]) + '</span>' + (q[1] ? '<p>' + K.inl(q[1]) + '</p>' : '<p class="hk-miss">(nothing: the reader has to take it on trust)</p>') + '</button>';
      }).join('') + '</div>' +
        '<div class="hk-det"><h5>' + (st.sel + 1) + '. ' + esc(F.q[st.sel][0]) + '</h5><p>' + esc(WHY[st.sel]) + '</p></div>' +
        HK.verdict(got === 4 ? 'ok' : got ? 'warn' : 'bad', got + ' of 4 questions answered', got === 4 ? 'Someone can act on this without asking you anything. That is the test of a finding: "harden the server" is not a fix; the exact config line on the exact host is.' : 'A reader cannot act on this. "Harden the server" tells an engineer nothing to do on Monday morning. Lead with impact, keep one finding per entry, and write the fix you would actually accept.');
    }
    r.addEventListener('click', function (e) { var b = pick(r, 'data-v', e); if (b) { st.v = b.getAttribute('data-v'); draw(); return; } b = pick(r, 'data-q', e); if (b) { st.sel = +b.getAttribute('data-q'); draw(); } });
    draw();
    return r;
  };

  window.__hklab = window.__hklab || {};
  window.__hklab.modern = { oauthScenario: oauthScenario, supplyStatus: supplyStatus, SU_AT: SU_AT, DET: DET, TAC: TAC, RM: RM, CLOUD: CLOUD, CT: CT };
})();
