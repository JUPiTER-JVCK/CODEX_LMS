/* Ethical Hacking, chapters 5 to 7: physical and local access; user and identity security; SSH. Eleven widgets:
   hkboot     three ways to reach a laptop's data, and which of firmware password, Secure Boot and full-disk encryption stops each
   hkusb      the chapter's USB log as a timeline: what an attach-and-vanish keyboard looks like, and what an allow-list does
   hkmfa      which factor resists which attack, as a matrix with a reason in every cell
   hkrelay    a real-time phishing relay against a password, a code and a passkey
   hkfix      session fixation, with and without a new session ID at login
   hkphish    an email to inspect: four signals to find, and the real destination of the link
   hkrecovery an account has two doors; it is as strong as the weaker one
   hktofu     the SSH host key: first connection, later connections, a changed key, and a stranger on the path
   hkpivot    -L, -R, -D and -J drawn as paths, and what AllowTcpForwarding no does to them
   hkspray    brute force, spraying and stuffing as patterns on a users-by-passwords grid, against a lockout limit
   hkauthlog  the lab's sec/auth.txt as a timeline: one log, five phases
   Everything here is a model of data the chapters give you. Nothing sends a packet or guesses a credential. */
(function () {
  'use strict';
  if (!window.__core || !window.__hk) return;
  var K = window.__core, esc = K.esc, h = K.h, HK = window.__hk, W = window.__widgets = window.__widgets || {};
  function pick(root, attr, e) { var b = e.target.closest('[' + attr + ']'); return b && root.contains(b) ? b : null; }

  /* ================= hkboot ================= */
  function bootPaths(c) {
    // each path: steps of [label, state, note]; state is stop (the control wins), pass (the attacker gets through), na
    var ext = [['Change the boot device', c.fw ? 'stop' : 'pass', c.fw ? 'the firmware password is asked for' : 'no password: any device can be chosen'],
      ['Firmware checks the image', c.fw ? 'na' : 'pass', c.fw ? 'not reached' : c.sb ? 'Secure Boot refuses only unsigned images; a legitimately signed recovery tool is accepted' : 'no check at all']];
    ext.push(['Read the disk', c.fw ? 'na' : (c.fde ? 'stop' : 'pass'), c.fw ? 'not reached' : (c.fde ? 'only ciphertext, without the unlock key' : 'every file, as if it were a plain disk')]);
    var pull = [['Open the case, remove the drive', 'pass', 'nothing in the firmware is involved'], ['Plug it into another computer', 'pass', 'that computer boots normally'], ['Read the disk', c.fde ? 'stop' : 'pass', c.fde ? 'only ciphertext' : 'every file']];
    var live = [['Find the screen on and logged in', c.unlocked ? 'pass' : 'stop', c.unlocked ? 'the operating system already did the work' : 'it asks for a password'], ['Use what the user can reach', c.unlocked ? 'pass' : 'na', c.unlocked ? 'files, mail, sessions: encryption keys are already loaded' : 'not reached'], ['Read the data', c.unlocked ? 'pass' : 'na', c.unlocked ? 'full-disk encryption is irrelevant while unlocked' : 'not reached']];
    return [{ id: 'ext', n: 'Boot from a USB installer or recovery drive', s: ext, fix: 'full-disk encryption (or, for this one route, a firmware password)' },
      { id: 'pull', n: 'Take the drive out and read it elsewhere', s: pull, fix: 'full-disk encryption: the only control that works here' },
      { id: 'live', n: 'Walk up to a machine that is on and unlocked', s: live, fix: 'a short automatic lock, and the habit of locking the screen' }];
  }
  W.hkboot = function () {
    var r = HK.wrap('Who can reach the data on a lost or unattended laptop?', 'Turn the protections on and off. Three routes lead to the data; each stage is stopped by a control (green) or passed by the attacker (red). Only one control stops them all except the unlocked screen.');
    var st = { fw: false, sb: false, fde: false, unlocked: false }, ctl = h('div', { class: 'hk-ctl' }), out = h('div', { 'aria-live': 'polite' });
    r.appendChild(ctl); r.appendChild(out);
    function draw(keep) {
      if (!keep) ctl.innerHTML = HK.row('Protections', HK.check('data-b', 'fw', 'Firmware password', st.fw, 'stops a change of boot device') + HK.check('data-b', 'sb', 'Secure Boot', st.sb, 'stops unsigned system images') + HK.check('data-b', 'fde', 'Full-disk encryption', st.fde, 'FileVault, BitLocker')) +
        HK.row('The situation', HK.check('data-b', 'unlocked', 'The screen was left unlocked', st.unlocked));
      var P = bootPaths(st), reach = 0, hit = [];
      out.innerHTML = '<div class="hk-bp">' + P.map(function (p) {
        var last = p.s[p.s.length - 1], got = last[1] === 'pass'; if (got) { reach++; hit.push(p); }
        return '<div class="hk-bpr"><div class="hk-bpt">' + esc(p.n) + '</div><ol>' + p.s.map(function (s, i) {
          return '<li class="' + s[1] + '"><b>' + (s[1] === 'stop' ? '🔒 stopped' : s[1] === 'pass' ? 'passes' : 'not reached') + '</b><span>' + esc(s[0]) + '</span><small>' + esc(s[2]) + '</small></li>' + (i < p.s.length - 1 ? '<li class="arr" aria-hidden="true">→</li>' : '');
        }).join('') + '<li class="arr" aria-hidden="true">→</li><li class="end ' + (got ? 'bad' : 'ok') + '"><b>' + (got ? 'DATA READABLE' : 'DATA SAFE') + '</b></li></ol></div>';
      }).join('') + '</div>' +
        (reach === 0 ? HK.verdict('ok', 'no route reaches the data', 'Encryption protects the data at rest and the lock protects it in use. Note what did the work on each route: the firmware password only ever closed the first one.') :
          HK.verdict('bad', reach + ' of 3 routes reach the data', 'To close them: ' + hit.map(function (p) { return '<strong>' + esc(p.n.toLowerCase()) + '</strong>: ' + esc(p.fix); }).join('; ') + '.')) +
        '<p class="hk-hint">A firmware password and Secure Boot make it harder to <em>get there</em>. Encryption is what makes getting there not matter. A firmware password can also be cleared by someone who can open the case, which is why the second route skips it entirely.</p>';
    }
    r.addEventListener('click', function (e) { var b = pick(r, 'data-b', e); if (b && b.tagName === 'INPUT') { st[b.getAttribute('data-b')] = b.checked; draw(true); } });
    draw();
    return r;
  };

  /* ================= hkusb ================= */
  var USB = [['keyboard', '1a2b:0001', 'claims: HID keyboard', 0, 14000, true], ['mouse', '1a2b:0002', 'claims: HID mouse', 120, 13990, true], ['keyboard-2', 'f00d:0042', 'claims: HID keyboard', 4210, 4212, false], ['storage', '3c4d:5678', 'mass storage', 9000, 9480, false]];
  W.hkusb = function () {
    var r = HK.wrap('A keyboard that typed and vanished', 'The chapter\'s USB log, drawn as a timeline of one afternoon. A real keyboard is attached for hours. An injection device is attached for a second or two, long enough to type. Set the alert threshold, and try an allow-list.');
    var st = { thr: 5, allow: false }, ctl = h('div', { class: 'hk-ctl' }), fig = h('div'), out = h('div', { 'aria-live': 'polite' });
    r.appendChild(ctl); r.appendChild(fig); r.appendChild(out);
    function fmt(s) { var t = 13 * 3600 + s; return String(Math.floor(t / 3600)).padStart(2, '0') + ':' + String(Math.floor(t % 3600 / 60)).padStart(2, '0') + ':' + String(t % 60).padStart(2, '0'); }
    function draw(keep) {
      if (!keep) ctl.innerHTML = '<div class="hk-row"><span class="hk-lab">Alert if a keyboard stays</span><input type="range" min="1" max="60" step="1" value="' + st.thr + '" data-thr aria-label="Alert when a keyboard is attached for less than this many seconds"> <span class="hk-out" data-o></span></div>' + HK.row('Prevention', HK.check('data-al', 'allow', 'Device control: only approved hardware IDs may attach', st.allow));
      var o = r.querySelector('[data-o]'); if (o) o.textContent = 'under ' + st.thr + ' s';
      var X0 = 130, X1 = 700, xs = function (s) { return X0 + s / 14000 * (X1 - X0); }, id = HK.uid('us'), B = '', flagged = [], refused = [];
      for (var t = 0; t <= 3; t++) B += '<path d="M' + xs(t * 3600) + ' 20V' + (36 + USB.length * 46) + '" class="hk-grid"/>' + HK.text(xs(t * 3600), 14, fmt(t * 3600).slice(0, 5), 'hk-cap');
      USB.forEach(function (u, i) {
        var y = 52 + i * 46, dur = u[4] - u[3], isKb = u[0].indexOf('keyboard') === 0, deny = st.allow && !u[5], flag = !deny && isKb && dur < st.thr;
        if (deny) refused.push(u); else if (flag) flagged.push(u);
        B += HK.text(8, y - 2, u[0], 'hk-cap-b', 'start') + HK.text(8, y + 13, u[1], 'hk-ll', 'start');
        B += '<rect x="' + xs(u[3]) + '" y="' + (y - 10) + '" width="' + Math.max(6, xs(u[4]) - xs(u[3])) + '" height="22" rx="5" class="hk-bar' + (deny ? ' deny' : flag ? ' flag' : '') + '"><title>' + esc(u[0] + ' attached ' + fmt(u[3]) + ' to ' + fmt(u[4]) + ' (' + dur + ' s)') + '</title></rect>';
        var long = xs(u[4]) - xs(u[3]) > 300, tx = long ? xs(u[4]) - 10 : xs(u[3]) + Math.max(6, xs(u[4]) - xs(u[3])) + 8;
        B += HK.text(tx, y + 5, deny ? 'refused before it could send anything' : (dur >= 3600 ? (dur / 3600).toFixed(1) + ' h' : dur >= 120 ? Math.round(dur / 60) + ' min' : dur + ' s') + (long ? ' · ' + u[2] : ''), flag ? 'hk-lt-bad hk-ll' : 'hk-ll', long ? 'end' : 'start');
      });
      fig.innerHTML = HK.svg({ w: 720, h: 52 + USB.length * 46, body: B, label: 'USB attach and detach times over one afternoon', id: id, min: 600 });
      out.innerHTML = (refused.length ? HK.verdict('ok', refused.length + ' device' + (refused.length > 1 ? 's' : '') + ' refused', 'With an allow-list, <strong>' + refused.map(function (u) { return esc(u[0]); }).join('</strong> and <strong>') + '</strong> never enumerated: the operating system does not even listen to a device it has not been told to trust. Prevention beats detection, and the log still records the attempt.') :
        flagged.length ? HK.verdict('bad', 'alert: ' + flagged.map(function (u) { return u[0]; }).join(', '), 'Attached for <strong>' + (flagged[0][4] - flagged[0][3]) + ' seconds</strong> and gone. A real keyboard is attached once, for the whole session, by a person who is still there. Typing a payload at machine speed takes a second or two, and the device has no reason to stay.') :
          HK.verdict('warn', 'no alert', 'No keyboard was attached for less than ' + st.thr + ' seconds. Raise the threshold: the one judgement the rule needs is a human deciding what the normal duration is on this fleet.')) +
        '<p class="hk-hint">The operating system cannot tell a real keyboard from a small computer pretending to be one: both send the same HID protocol. The signature a defender can use is <strong>timing</strong>, and the control is not trusting the claim by default.</p>';
    }
    r.addEventListener('input', function (e) { if (e.target.hasAttribute('data-thr')) { st.thr = +e.target.value; draw(true); } });
    r.addEventListener('click', function (e) { var b = pick(r, 'data-al', e); if (b && b.tagName === 'INPUT') { st.allow = b.checked; draw(true); } });
    draw();
    return r;
  };

  /* ================= hkmfa ================= */
  var MFA_A = [['guess', 'Password guessing or stuffing'], ['swap', 'SIM swap'], ['relay', 'Real-time phishing relay'], ['spam', 'Prompt spam (fatigue)'], ['cookie', 'Session cookie stolen after login']];
  var MFA_F = [
    ['pw', 'Password only', [['no', 'One guessable factor. A reused password makes stuffing work.'], ['na', 'No phone is involved.'], ['no', 'The look-alike page simply collects the password.'], ['na', 'There are no prompts.'], ['no', 'The session exists after login; nothing here protects it.']]],
    ['sms', 'SMS code', [['yes', 'A second factor an online guesser does not have.'], ['no', 'The code goes to whoever controls the number.'], ['no', 'A victim can be tricked into relaying the code.'], ['na', 'Codes are not prompts.'], ['no', 'MFA ran before the cookie existed.']]],
    ['totp', 'Authenticator app code', [['yes', 'A second factor an online guesser does not have.'], ['yes', 'Not tied to a phone number.'], ['no', 'A proxying page relays the code within its short validity window.'], ['na', 'Codes are not prompts.'], ['no', 'MFA ran before the cookie existed.']]],
    ['push', 'Push: tap to approve', [['yes', 'A second factor an online guesser does not have.'], ['yes', 'Not tied to a phone number.'], ['part', 'A basic tap can be approved by habit.'], ['no', 'Repeated prompts at an awkward hour get approved to make them stop.'], ['no', 'MFA ran before the cookie existed.']]],
    ['num', 'Push with number matching', [['yes', 'A second factor an online guesser does not have.'], ['yes', 'Not tied to a phone number.'], ['part', 'Better than a blind tap, but a person still decides on what a look-alike page shows.'], ['yes', 'Approving needs a number read from the real session, not just a tap.'], ['no', 'MFA ran before the cookie existed.']]],
    ['fido', 'Passkey or security key', [['yes', 'A second factor an online guesser does not have.'], ['yes', 'Not tied to a phone number.'], ['yes', 'The credential is bound to the real origin, so a look-alike domain cannot get a valid signature.'], ['yes', 'There is nothing to approve by habit.'], ['no', 'Logging in proved the person; a stolen session is a separate problem (short lifetimes, device binding).']]]
  ];
  var MFA_T = { yes: ['resists', 'ok'], part: ['partly', 'warn'], no: ['does not resist', 'bad'], na: ['not applicable', 'mute'] };
  W.hkmfa = function () {
    var r = HK.wrap('Which factor stops which attack?', 'More factors is not the point; the right factor is. Each cell is one factor against one attack. Select a cell for the reason, or an attack to see which factors survive it.');
    var st = { f: 'fido', a: 'relay' }, grid = h('div'), det = h('div', { 'aria-live': 'polite' });
    r.appendChild(grid); r.appendChild(det);
    function draw() {
      grid.innerHTML = '<div class="hk-scroll"><table class="hk-mx"><thead><tr><th></th>' + MFA_A.map(function (a) { return '<th scope="col"><button type="button" class="hk-mh' + (a[0] === st.a ? ' on' : '') + '" data-a="' + a[0] + '" aria-pressed="' + (a[0] === st.a) + '">' + esc(a[1]) + '</button></th>'; }).join('') + '</tr></thead><tbody>' +
        MFA_F.map(function (f) { return '<tr><th scope="row">' + esc(f[1]) + '</th>' + f[2].map(function (c, i) { var on = f[0] === st.f && MFA_A[i][0] === st.a; return '<td><button type="button" class="hk-mc hk-mc-' + c[0] + (on ? ' sel' : '') + (MFA_A[i][0] === st.a ? ' col' : '') + '" data-f="' + f[0] + '" data-c="' + MFA_A[i][0] + '" aria-label="' + esc(f[1] + ' against ' + MFA_A[i][1] + ': ' + MFA_T[c[0]][0]) + '">' + (c[0] === 'yes' ? '✓' : c[0] === 'part' ? '~' : c[0] === 'no' ? '✗' : '·') + '</button></td>'; }).join('') + '</tr>'; }).join('') + '</tbody></table></div>' +
        '<div class="hk-sleg"><span><b class="hk-ok-t">✓</b> resists</span><span><b class="hk-warn-t">~</b> partly</span><span><b class="hk-bad-t">✗</b> does not resist</span><span><b class="hk-mute-t">·</b> not applicable</span></div>';
      var ai = MFA_A.map(function (a) { return a[0]; }).indexOf(st.a), fi = MFA_F.map(function (f) { return f[0]; }).indexOf(st.f), cell = MFA_F[fi][2][ai], good = MFA_F.filter(function (f) { return f[2][ai][0] === 'yes' || f[2][ai][0] === 'na' && f[0] !== 'pw'; }).map(function (f) { return f[1]; });
      var strong = MFA_F.filter(function (f) { return f[2][ai][0] === 'yes'; }).map(function (f) { return f[1]; });
      det.innerHTML = HK.verdict(MFA_T[cell[0]][1], MFA_F[fi][1] + ': ' + MFA_T[cell[0]][0], '<strong>' + esc(MFA_A[ai][1]) + '.</strong> ' + esc(cell[1])) +
        '<p class="hk-hint">' + (strong.length ? 'Against <strong>' + esc(MFA_A[ai][1].toLowerCase()) + '</strong> these resist: ' + strong.map(esc).join(', ') + '.' : 'Nothing in this table resists <strong>' + esc(MFA_A[ai][1].toLowerCase()) + '</strong>: it is a different problem, solved by short sessions and device binding, not by a stronger login factor.') + '</p>';
    }
    r.addEventListener('click', function (e) {
      var b = pick(r, 'data-c', e); if (b) { st.f = b.getAttribute('data-f'); st.a = b.getAttribute('data-c'); draw(); return; }
      b = pick(r, 'data-a', e); if (b) { st.a = b.getAttribute('data-a'); draw(); }
    });
    draw();
    return r;
  };

  /* ================= hkrelay ================= */
  function relayScenario(k) {
    var A = [{ label: 'You', sub: 'at the look-alike page' }, { label: 'Look-alike site', sub: 'lab-test.example' }, { label: 'Real site', sub: 'lab.test' }], S, V;
    if (k === 'pw') {
      S = [{ f: 0, t: 1, label: 'you type your password', kind: 'req', note: 'A convincing email sends you to a page that looks exactly like the real login. You type your password.' },
        { f: 1, t: 2, label: 'password, relayed', kind: 'req', note: 'The page is a **proxy**, not a copy: it forwards what you type to the real site, instantly.' },
        { f: 2, t: 1, label: 'session cookie', kind: 'bad', note: 'With no second factor, the real site is satisfied. The cookie goes to the proxy.' }];
      V = { cls: 'bad', head: 'taken over', text: 'One factor is one thing to phish.' };
    } else if (k === 'code') {
      S = [{ f: 0, t: 1, label: 'you type your password', kind: 'req', note: 'You type your password into the look-alike page.' },
        { f: 1, t: 2, label: 'password, relayed', kind: 'req', note: 'The proxy forwards it to the real site.' },
        { f: 2, t: 0, label: 'code sent to your phone', kind: 'data', note: 'The real site sends the code to **you**, exactly as designed: by SMS, or from your authenticator app.' },
        { f: 0, t: 1, label: 'you type the 6-digit code', kind: 'req', note: 'The page asks for it, and you type it, because that is what you do at a login.' },
        { f: 1, t: 2, label: 'code, relayed within 30 s', kind: 'req', note: 'The proxy forwards it while it is still valid.' },
        { f: 2, t: 1, label: 'session cookie', kind: 'bad', note: 'The code was correct and fresh, so the real site accepts it. The session belongs to the proxy.' }];
      V = { cls: 'bad', head: 'taken over', text: 'A code is just a number. Nothing in it says which website it is being typed into.' };
    } else {
      S = [{ f: 0, t: 1, label: 'you visit lab-test.example', kind: 'req', note: 'The same convincing email, the same look-alike page.' },
        { f: 1, t: 2, label: 'username, relayed', kind: 'req', note: 'The proxy starts a real login to see what the real site asks for.' },
        { f: 2, t: 1, label: 'challenge for origin lab.test', kind: 'data', note: 'The real site issues a cryptographic challenge, and says which **origin** it is for.' },
        { f: 1, t: 0, label: 'challenge, passed to your browser', kind: 'data', note: 'The proxy hands the challenge to your browser.' },
        { f: 0, t: 1, label: 'no passkey for this origin', kind: 'none', note: 'Your browser knows it is on `lab-test.example`. The credential is bound to `https://lab.test` and the browser will not use it anywhere else, however good the page looks. A person cannot be fooled here, because a person is not the one checking.' },
        { f: 1, t: 2, label: 'nothing to relay', kind: 'none', note: 'The proxy has no valid signature, so the real site never issues a session.' }];
      V = { cls: 'ok', head: 'login refused', text: 'WebAuthn enforces the exact-match idea cryptographically, at the browser, for every login.' };
    }
    return { actors: A, steps: S, verdict: V };
  }
  W.hkrelay = function () {
    var r = HK.wrap('A phishing page that relays your login in real time', 'The attacker does not need your password to be weak. Step through the same attack against three kinds of login and watch where it stops.');
    var st = { k: 'code' }, ctl = h('div', { class: 'hk-ctl' }), host = h('div');
    r.appendChild(ctl); r.appendChild(host);
    function draw() {
      ctl.innerHTML = HK.row('Your login uses', HK.chips([['pw', 'Password only'], ['code', 'A code (SMS or app)'], ['key', 'A passkey or security key']], st.k, 'data-k'));
      HK.stop(host); host.innerHTML = '';
      var S = relayScenario(st.k);
      host.appendChild(HK.seq({ label: 'Real-time phishing relay against ' + st.k, actors: S.actors, steps: S.steps, verdict: S.verdict }));
    }
    r.addEventListener('click', function (e) { var b = pick(r, 'data-k', e); if (b) { st.k = b.getAttribute('data-k'); draw(); } });
    draw();
    return r;
  };

  /* ================= hkfix ================= */
  function fixScenario(rotate) {
    var A = [{ label: 'Attacker', sub: 'knows the plan' }, { label: 'Your browser', sub: 'alice' }, { label: 'The application', sub: 'app.lab.test' }];
    var S = [{ f: 0, t: 2, label: 'GET /  (anonymous)', kind: 'req', note: 'The attacker visits the site and is handed a session ID, as every visitor is.', state: [['Server sessions', 'A1B2  (anonymous)'], ['Attacker knows', 'sid = A1B2', 'warn']] },
      { f: 0, t: 1, label: 'link carrying sid=A1B2', kind: 'warn', note: 'The attacker gets the victim to use that ID: a link with the ID in the URL, or a cookie set for the victim. This only works if the application **accepts an ID the client supplies**.', state: [['Your browser holds', 'sid = A1B2', 'warn']] },
      { f: 1, t: 2, label: 'alice logs in using A1B2', kind: 'req', note: 'The victim logs in normally, through that session.', state: [['Server sessions', 'A1B2  (anonymous)']] }];
    if (rotate) {
      S.push({ f: 2, t: 1, label: 'logged in: new sid=Z9Y8', kind: 'ok', note: 'The application **issues a brand new ID at the moment of login** and discards the old one. A change of privilege is a new session.', state: [['Server sessions', 'Z9Y8  (alice, authenticated)', 'ok'], ['A1B2', 'discarded', 'ok']] },
        { f: 0, t: 2, label: 'request with sid=A1B2', kind: 'req', note: 'The attacker uses the ID they planted.' },
        { f: 2, t: 0, label: '401: unknown session', kind: 'ok', note: 'The server did not issue that ID moments ago, so it means nothing. The planted seat was never occupied.' });
    } else {
      S.push({ f: 2, t: 1, label: 'logged in: sid=A1B2 kept', kind: 'bad', note: 'The application **keeps the same ID after login**. The session the attacker knows is now authenticated as alice.', state: [['Server sessions', 'A1B2  (alice, authenticated)', 'bad']] },
        { f: 0, t: 2, label: 'request with sid=A1B2', kind: 'req', note: 'The attacker uses the ID they planted before alice ever logged in.' },
        { f: 2, t: 0, label: '200: alice\'s account', kind: 'bad', note: 'The attacker is alice. They needed no password, no cookie theft and no script on the page: only an ID that outlived a change of privilege.' });
    }
    return { actors: A, steps: S, verdict: rotate ? { cls: 'ok', head: 'closed', text: 'One rule, applied without exception: issue a new session ID at every change of privilege, and reject any ID the server did not issue itself.' } : { cls: 'bad', head: 'account taken over', text: 'Fixation plants the ID before the victim logs in, then waits.' } };
  }
  W.hkfix = function () {
    var r = HK.wrap('Stealing a seat before it is taken', 'Session fixation needs neither a stolen cookie nor a script: it plants a session ID the attacker already knows, then waits for the victim to log in through it.');
    var st = { rot: false }, ctl = h('div', { class: 'hk-ctl' }), host = h('div');
    r.appendChild(ctl); r.appendChild(host);
    function draw() {
      ctl.innerHTML = HK.row('At login, the app', HK.chips([['keep', 'keeps the session ID'], ['new', 'issues a new session ID']], st.rot ? 'new' : 'keep', 'data-k'));
      HK.stop(host); host.innerHTML = '';
      var S = fixScenario(st.rot);
      host.appendChild(HK.seq({ label: 'Session fixation, ' + (st.rot ? 'new ID at login' : 'ID kept at login'), actors: S.actors, steps: S.steps, verdict: S.verdict }));
    }
    r.addEventListener('click', function (e) { var b = pick(r, 'data-k', e); if (b) { st.rot = b.getAttribute('data-k') === 'new'; draw(); } });
    draw();
    return r;
  };

  /* ================= hkphish ================= */
  var PH = [
    { k: 'from', t: 'The name and the address disagree', d: 'The friendly name says "IT Support"; the actual address is <code>support-noreply@mail-secure-alerts.net</code>, a domain that is not yours. Read past the display name to the address.' },
    { k: 'link', t: 'The link text and the real destination disagree', d: 'The text shows <code>https://app.lab.test/reset</code>, but the link goes to <code>https://app.lab.test.attacker.example/reset</code>. Read the host from the <strong>right</strong>: the owner is <code>attacker.example</code>. The real name only <em>starts</em> the same way, which is the exact-match lesson again.' },
    { k: 'urg', t: 'Urgency and consequence are stacked', d: '"Within 2 hours or your account will be suspended" exists to make a careful second look feel too slow to afford.' },
    { k: 'ask', t: 'It asks for something a real reset never would', d: 'A genuine recovery flow never asks you to read a code to someone who contacted you. That is the shape of a real-time relay run against a person instead of a browser.' }
  ];
  W.hkphish = function () {
    var r = HK.wrap('Inspect this message', 'Select anything that looks wrong. There are four signals, and each is something you can check rather than a feeling. Select the link to see where it really goes.');
    var st = { found: {}, last: '', hdr: false, link: false }, body = h('div');
    r.appendChild(body);
    function hot(k, inner, cls) { return '<button type="button" class="hk-hot' + (st.found[k] ? ' found' : '') + (cls ? ' ' + cls : '') + '" data-h="' + k + '" aria-pressed="' + (st.found[k] ? 'true' : 'false') + '">' + inner + '</button>'; }
    function draw() {
      var n = Object.keys(st.found).length, last = PH.filter(function (p) { return p.k === st.last; })[0];
      var real = '<span class="hk-u-s">https://</span><span class="hk-u-d">app.lab.test.</span><span class="hk-u-o">attacker.example</span><span class="hk-u-p">/reset</span>';
      body.innerHTML = '<div class="hk-mail"><div class="hk-mh2"><div><span>From</span>' + hot('from', 'IT Support') + ' &lt;support-noreply@mail-secure-alerts.net&gt;</div><div><span>To</span>you@lab.test</div><div><span>Subject</span>' + hot('urg', 'Action required: your password expires in 2 hours') + '</div></div>' +
        '<div class="hk-mb2"><p>Hello,</p><p>Your account will be suspended unless you verify it now.</p><p><a href="#" class="hk-lnk' + (st.found.link ? ' found' : '') + '" data-h="link">https://app.lab.test/reset</a></p><p>If the page asks, ' + hot('ask', 'read out the 6-digit code we text you to the person who calls') + '.</p><p>IT Support</p></div>' +
        (st.hdr ? '<pre class="hk-pre">Return-Path: &lt;bounce@mail-secure-alerts.net&gt;\nReply-To: &lt;helpdesk@mail-secure-alerts.net&gt;\nAuthentication-Results: spf=<span class="b">fail</span>; dkim=<span class="b">none</span>; dmarc=<span class="b">fail</span> header.from=mail-secure-alerts.net</pre>' : '') +
        '<div class="hk-sb" aria-live="polite">' + (st.link ? '<span>Real destination:</span> ' + real : '<span>Select the link to see where it goes</span>') + '</div></div>' +
        '<div class="hk-row" style="margin-top:10px">' + HK.check('data-hd', 'hdr', 'Show the message headers', st.hdr) + '<span class="hk-out">' + n + ' of 4 signals found</span></div>' +
        (last ? '<div class="hk-det"><h5>' + esc(last.t) + '</h5><p>' + last.d + '</p></div>' : '<p class="hk-hint">Four things are wrong with this message. Find them by checking, not by feel.</p>') +
        (st.link ? '<div class="hk-det"><h5>Read a web address from the right</h5><div class="hk-url">' + real + '</div><p><span class="hk-u-o">attacker.example</span> is the registered domain: the owner. <span class="hk-u-d">app.lab.test.</span> is only decoration the owner chose to put in front of it. Everything to the left of the owner is theirs to make up.</p></div>' : '') +
        (n === 4 ? HK.verdict('ok', 'all four found', 'None of these needed technical tools. The same four checks, applied every time, are the whole of "recognising phishing".') : '');
    }
    r.addEventListener('click', function (e) {
      var b = pick(r, 'data-h', e); if (b) { e.preventDefault(); var k = b.getAttribute('data-h'); st.found[k] = 1; st.last = k; if (k === 'link') st.link = true; draw(); return; }
      b = pick(r, 'data-hd', e); if (b && b.tagName === 'INPUT') { st.hdr = b.checked; draw(); }
    });
    draw();
    return r;
  };

  /* ================= hkrecovery ================= */
  var RF = [['pw', 'Password only', 1, 'One guessable factor.'], ['sms', 'Password + SMS code', 2, 'The code can be hijacked with the phone number.'], ['totp', 'Password + authenticator app', 3, 'Strong against guessing, but a relay can still catch the code.'], ['key', 'Password + passkey', 5, 'Bound to the real site: phishing-resistant.']];
  var RR = [['q', 'Security questions', 1, 'The answers are on social media and in the OSINT chapter\'s sources.'], ['sms', 'A code sent to the phone number', 2, 'Weak against a SIM swap.'], ['mail', 'A link sent to the email address', 3, 'As strong as the mailbox it goes to.'], ['mailmfa', 'A link to the email, then MFA again', 4, 'Needs the mailbox and a second factor.'], ['codes', 'Printed recovery codes, kept offline', 4, 'Nothing to intercept; depends on where you keep the paper.'], ['id', 'Identity check in person', 5, 'Slow and costly, and very hard to forge remotely.']];
  W.hkrecovery = function () {
    var r = HK.wrap('Two doors into one account', 'The login is reviewed carefully; the "forgot your password" flow next to it often is not. An account is only as strong as the weaker door. The scores are a relative scale for comparing, not a measurement.');
    var st = { f: 'totp', r: 'q', open: false }, ctl = h('div', { class: 'hk-ctl' }), out = h('div', { 'aria-live': 'polite' });
    r.appendChild(ctl); r.appendChild(out);
    function pips(n, cls) { var s = ''; for (var i = 1; i <= 5; i++) s += '<i class="' + (i <= n ? 'f ' + cls : '') + '"></i>'; return '<span class="hk-pips" role="img" aria-label="' + n + ' out of 5">' + s + '</span>'; }
    function draw() {
      ctl.innerHTML = HK.row('Front door (login)', HK.chips(RF.map(function (x) { return [x[0], x[1]]; }), st.f, 'data-f')) + HK.row('Side door (recovery)', HK.chips(RR.map(function (x) { return [x[0], x[1]]; }), st.r, 'data-r')) +
        HK.row('A third weakness', HK.check('data-open', 'open', 'A new recovery email or phone can be added without confirming with the old one', st.open, 'an attacker with a briefly stolen session adds their own'));
      var f = RF.filter(function (x) { return x[0] === st.f; })[0], rr = RR.filter(function (x) { return x[0] === st.r; })[0], rs = st.open ? 1 : rr[2], min = Math.min(f[2], rs), weak = f[2] <= rs ? 'front' : 'side';
      out.innerHTML = '<div class="hk-doors"><div class="hk-dr' + (weak === 'front' && f[2] !== rs ? ' weak' : '') + '"><b>Front door: the login</b><span>' + esc(f[1]) + '</span>' + pips(f[2], 'a') + '<small>' + esc(f[3]) + '</small></div>' +
        '<div class="hk-dr' + (weak === 'side' && f[2] !== rs ? ' weak' : '') + '"><b>Side door: recovery</b><span>' + esc(rr[1]) + '</span>' + pips(rs, 'b') + '<small>' + esc(st.open ? 'And a stolen session can swap the recovery channel for one the attacker controls.' : rr[3]) + '</small></div>' +
        '<div class="hk-dr total"><b>The account is only as strong as</b><span>' + (f[2] === rs ? 'both doors alike' : weak === 'side' ? 'the recovery door' : 'the login') + '</span>' + pips(min, 'c') + '<small>the lower of the two</small></div></div>' +
        (f[2] >= 3 && rs <= 2 ? HK.verdict('bad', 'the side door wins', 'A strong login does not help while the account can be reset through something weak. Upgrading the front door changes nothing here: fix the recovery flow, and require re-authentication plus a confirmation to the <strong>old</strong> channel before adding a new one.') :
          f[2] < rs ? HK.verdict('warn', 'the login is the weak point', 'Recovery is the stronger door. Raise the login: a second factor, ideally one that resists phishing.') : HK.verdict(min >= 4 ? 'ok' : 'warn', min >= 4 ? 'balanced and strong' : 'balanced but modest', 'Both doors are about equally strong. Raising either one alone does not raise the account; raise them together.'));
    }
    r.addEventListener('click', function (e) {
      var b = pick(r, 'data-f', e); if (b) { st.f = b.getAttribute('data-f'); draw(); return; }
      b = pick(r, 'data-r', e); if (b) { st.r = b.getAttribute('data-r'); draw(); return; }
      b = pick(r, 'data-open', e); if (b && b.tagName === 'INPUT') { st.open = b.checked; draw(); }
    });
    draw();
    return r;
  };

  /* ================= hktofu ================= */
  var FP1 = 'SHA256:L3c9gW0sYtq7ZpD1xRk2VuJm8NfA4bHeT6oQzXyP5iE', FP2 = 'SHA256:Bp9TnV2cXw0qYhK4mR7sLd1uEj6aZfG8oNiH3yCtQ5M', FP3 = 'SHA256:Qm4sJd7KvB1xZn0RyT3pWc9LhE6aNfU2oGiY8tXeA5w';
  function tofuScenario(k) {
    var A = [{ label: 'You', sub: 'ssh client' }, { label: 'The path', sub: 'router, Wi-Fi, a stranger' }, { label: 'pi.lan', sub: '192.168.1.50' }], S, V, KH = function (v, c) { return [['~/.ssh/known_hosts', v, c]]; };
    if (k === 'first') {
      S = [{ f: 0, t: 2, label: 'ssh pi@192.168.1.50', kind: 'req', note: 'The first time you connect to a new host.', state: KH('(empty)') },
        { f: 2, t: 0, label: 'host key ' + FP1.slice(0, 14) + '…', kind: 'data', note: 'The server presents its public host key. **Nobody vouches for it**: there is no authority, as there is for a TLS certificate.', state: KH('(empty)') },
        { f: 0, t: 2, label: 'you type "yes"', kind: 'none', note: 'SSH shows the fingerprint and asks you to accept it. This is **trust on first use**: you are trusting that nobody intercepted this very first connection.', state: KH('(empty)', 'warn') },
        { f: 0, t: 2, label: 'saved to known_hosts', kind: 'none', note: 'From now on the key is checked silently on every connection.', state: KH('192.168.1.50 ' + FP1.slice(0, 22) + '…', 'ok') }];
      V = { cls: 'warn', head: 'trusted on faith', text: 'If someone sat on the path during step 2, you have just trusted them. Compare the fingerprint with one you saved when you built the server.' };
    } else if (k === 'same') {
      S = [{ f: 0, t: 2, label: 'ssh pi@192.168.1.50', kind: 'req', note: 'A later connection.', state: KH('192.168.1.50 ' + FP1.slice(0, 22) + '…') },
        { f: 2, t: 0, label: 'host key ' + FP1.slice(0, 14) + '…', kind: 'data', note: 'The same key as last time.', state: KH('192.168.1.50 ' + FP1.slice(0, 22) + '…') },
        { f: 0, t: 2, label: 'matches known_hosts', kind: 'none', note: 'The check is silent. This is the whole benefit of the cache.', state: KH('match', 'ok') }];
      V = { cls: 'ok', head: 'verified', text: 'The key is the one you accepted before, so this is the same machine.' };
    } else if (k === 'reinstall') {
      S = [{ f: 0, t: 2, label: 'ssh pi@192.168.1.50', kind: 'req', note: 'You connect as usual.', state: KH('192.168.1.50 ' + FP1.slice(0, 22) + '…') },
        { f: 2, t: 0, label: 'host key ' + FP2.slice(0, 14) + '…', kind: 'data', note: 'A **different** key. The server was reinstalled, or its key was rotated on purpose.', state: KH('192.168.1.50 ' + FP1.slice(0, 22) + '…') },
        { f: 0, t: 2, label: 'WARNING: HOST IDENTIFICATION HAS CHANGED', kind: 'none', note: 'The client refuses loudly. That is the design working.', state: KH('mismatch', 'bad') },
        { f: 0, t: 2, label: 'verify the new fingerprint out of band', kind: 'none', note: 'Check it on the console, by phone, or against the value you saved when you built the server. Then remove the old line with `ssh-keygen -R`.', state: KH('verified by another route', 'ok') }];
      V = { cls: 'warn', head: 'honest, but check', text: 'Most changed keys are innocent. You still cannot tell which kind this is without verifying by a second route.' };
    } else {
      S = [{ f: 0, t: 1, label: 'ssh pi@192.168.1.50', kind: 'req', note: 'Something on the path (see the spoofing chapter for how it gets there) answers in the server\'s place.', state: KH('192.168.1.50 ' + FP1.slice(0, 22) + '…') },
        { f: 1, t: 0, label: 'host key ' + FP3.slice(0, 14) + '…', kind: 'bad', note: 'A key that is **not** the server\'s. A forged host key only works if the attacker is already on the path.', state: KH('192.168.1.50 ' + FP1.slice(0, 22) + '…') },
        { f: 0, t: 1, label: 'WARNING: HOST IDENTIFICATION HAS CHANGED', kind: 'none', note: 'The same loud refusal as the innocent case. The screen cannot tell you which one it is.', state: KH('mismatch', 'bad') },
        { f: 0, t: 1, label: 'you answer "yes" to get past it', kind: 'bad', note: 'The prompt is in your way, and `StrictHostKeyChecking=no` in a script answers it for you every time. Both turn the whole check off.', state: KH('replaced with the attacker\'s key', 'bad') }];
      V = { cls: 'bad', head: 'a stranger in the middle', text: 'Never answer "yes" because the prompt is in your way. Stop, and verify out of band.' };
    }
    return { actors: A, steps: S, verdict: V };
  }
  W.hktofu = function () {
    var r = HK.wrap('Trust on first use, and what changes', 'Every SSH connection asks two questions: is this the right server (the host key) and is this the right user (authentication). Step through four connections to the same address.');
    var st = { k: 'first' }, ctl = h('div', { class: 'hk-ctl' }), host = h('div');
    r.appendChild(ctl); r.appendChild(host);
    function draw() {
      ctl.innerHTML = HK.row('The connection', HK.chips([['first', 'The first time'], ['same', 'Later, same key'], ['reinstall', 'Key changed: reinstalled'], ['mitm', 'Key changed: a stranger on the path']], st.k, 'data-k'));
      HK.stop(host); host.innerHTML = '';
      var S = tofuScenario(st.k);
      host.appendChild(HK.seq({ label: 'SSH host key: ' + st.k, actors: S.actors, steps: S.steps, verdict: S.verdict }));
    }
    r.addEventListener('click', function (e) { var b = pick(r, 'data-k', e); if (b) { st.k = b.getAttribute('data-k'); draw(); } });
    draw();
    return r;
  };

  /* ================= hkpivot ================= */
  var PV = {
    L: { cmd: 'ssh -L 9000:db.internal:5432 bastion', who: 'You run it on your machine. It listens on <code>localhost:9000</code> there.', reach: 'Connections to <code>localhost:9000</code> on your machine arrive at <code>db.internal:5432</code> as seen <em>from the bastion</em>: a database that only listens inside.', log: 'sshd on bastion: <code>Accepted publickey for you</code>; the connection to db.internal comes from the bastion\'s address.' },
    R: { cmd: 'ssh -R 8080:127.0.0.1:3000 bastion', who: 'You run it on your machine. It makes <strong>the server</strong> listen on <code>:8080</code>.', reach: 'Connections to port 8080 <em>on the bastion</em> arrive at <code>127.0.0.1:3000</code> on <em>your</em> machine: a service you thought was private is now reachable from the server\'s side.', log: 'sshd on bastion: a new listening socket for 8080; with <code>GatewayPorts yes</code> it listens on every interface, not just loopback.' },
    D: { cmd: 'ssh -D 1080 bastion', who: 'You run it on your machine. It opens a SOCKS proxy on <code>localhost:1080</code>.', reach: 'Anything configured to use that proxy reaches whatever <em>the bastion</em> can reach: the database, other internal hosts, the Internet.', log: 'sshd on bastion: one session, then many outgoing connections to different destinations, from the bastion.' },
    J: { cmd: 'ssh -J bastion pi@db.internal', who: 'You run it on your machine. No listener opens anywhere.', reach: 'One command hops through the bastion to the real target. Two SSH connections are nested; the private key never leaves your machine.', log: 'sshd on bastion: a session that opens a direct-tcpip channel to db.internal:22.' }
  };
  W.hkpivot = function () {
    var r = HK.wrap('SSH as a tunnel: what becomes reachable from where', 'An SSH connection carries more than a shell. Choose a forwarding flag to see where the listener appears and where the traffic ends up. The mechanism is the same for an administrator and an intruder; only the authorisation differs.');
    var st = { m: 'L', block: false }, ctl = h('div', { class: 'hk-ctl' }), fig = h('div'), out = h('div', { 'aria-live': 'polite' });
    r.appendChild(ctl); r.appendChild(fig); r.appendChild(out);
    function draw() {
      var id = HK.uid('pv'), L = function (o) { o.id = id; return HK.link(o); }, m = st.m, P = PV[m], B = '', blk = st.block;
      ctl.innerHTML = HK.row('Flag', HK.chips([['L', '-L local'], ['R', '-R remote'], ['D', '-D dynamic (SOCKS)'], ['J', '-J jump host']], m, 'data-m')) + HK.row('On the bastion', HK.check('data-blk', 'block', 'AllowTcpForwarding no', blk, 'the sshd_config hardening line'));
      B += HK.node({ x: 96, y: 96, w: 140, h: 62, label: 'You', sub: m === 'L' ? 'listens :9000' : m === 'D' ? 'SOCKS :1080' : m === 'R' ? 'app on :3000' : 'ssh client', icon: 'laptop', tone: 'acc' }) +
        HK.node({ x: 360, y: 96, w: 140, h: 62, label: 'Bastion', sub: m === 'R' ? 'listens :8080' : 'sshd', icon: 'server', tone: 'ok' }) +
        HK.node({ x: 624, y: 96, w: 150, h: 62, label: 'db.internal', sub: m === 'L' || m === 'D' ? ':5432' : m === 'J' ? 'sshd :22' : 'inside', icon: 'db', tone: 'warn' });
      B += L({ x1: 168, y1: 96, x2: 288, y2: 96, tone: 'ok', thick: true, label: 'one ssh connection', ly: 80 });
      if (m === 'R') B += L({ d: 'M360 130 C 300 190, 160 190, 110 130', tone: blk ? 'mute' : 'warn', arrow: !blk, flow: !blk, dash: blk, label: 'traffic from the server side', lx: 235, ly: 184 });
      else B += L({ x1: 432, y1: 96, x2: 546, y2: 96, tone: blk ? 'bad' : 'warn', arrow: !blk, flow: !blk, dash: blk, label: m === 'J' ? 'direct-tcpip to :22' : 'forwarded', ly: 80 });
      if (blk) B += HK.cross(m === 'R' ? 235 : 490, m === 'R' ? 170 : 96);
      if (m === 'D') B += HK.node({ x: 360, y: 180, w: 140, h: 36, label: 'the Internet', icon: 'cloud', tone: 'mute' }) + L({ x1: 360, y1: 128, x2: 360, y2: 160, tone: blk ? 'bad' : 'warn', arrow: !blk, flow: !blk, dash: blk });
      B += HK.badge(96, 150, m === 'J' ? 'no listener' : m === 'R' ? 'local app exposed' : 'listener on your side', m === 'R' ? 'bad' : 'acc');
      fig.innerHTML = HK.svg({ w: 720, h: 186, body: '<g transform="translate(0 -24)">' + B + '</g>', label: 'ssh ' + m + ' forwarding', id: id, min: 600 });
      out.innerHTML = '<pre class="hk-pre nw">$ ' + esc(P.cmd) + '</pre>' + (blk ? HK.verdict('ok', 'forwarding refused', 'With <code>AllowTcpForwarding no</code> the bastion answers "administratively prohibited" and nothing is carried. <code>-J</code> is a forward in disguise, so it is refused too. Use it on every host that does not need tunnelling.') :
        '<div class="hk-det"><p><b>Who runs it</b>' + P.who + '</p><p><b>What becomes reachable</b>' + P.reach + '</p><p><b>What the log shows</b>' + P.log + '</p></div>' + HK.verdict(m === 'J' ? 'ok' : 'warn', m === 'J' ? 'a convenience' : 'a pivot, if unauthorised', 'On your own lab this is administration. On an intruder\'s foothold it is how a machine that was never exposed becomes reachable. Defend with <code>AllowTcpForwarding no</code>, <code>GatewayPorts no</code>, and a single watched bastion.'));
    }
    r.addEventListener('click', function (e) {
      var b = pick(r, 'data-m', e); if (b) { st.m = b.getAttribute('data-m'); draw(); return; }
      b = pick(r, 'data-blk', e); if (b && b.tagName === 'INPUT') { st.block = b.checked; draw(); }
    });
    draw();
    return r;
  };

  /* ================= hkspray ================= */
  var SPU = ['root', 'admin', 'pi', 'alice', 'test', 'deploy', 'git', 'guest'], SPN = 8;
  function sprayOrder(mode, lock) {
    var seq = [], u, p;
    if (mode === 'brute') { for (p = 0; p < SPN; p++) seq.push([0, p]); }
    else if (mode === 'spray') { var rounds = Math.max(1, Math.min(SPN, lock - 1)); for (p = 0; p < rounds; p++) for (u = 0; u < SPU.length; u++) seq.push([u, p]); }
    else { for (u = 0; u < SPU.length; u++) seq.push([u, u]); }
    return seq;
  }
  W.hkspray = function () {
    var r = HK.wrap('Brute force, spraying and stuffing, drawn as patterns', 'Rows are accounts, columns are passwords tried. Each pattern looks different in a log, and only one of them trips a per-account lockout. Move the slider to replay the attempts in order.');
    var st = { mode: 'brute', lock: 5, n: 99 }, ctl = h('div', { class: 'hk-ctl' }), out = h('div', { 'aria-live': 'polite' });
    r.appendChild(ctl); r.appendChild(out);
    var INFO = { brute: ['Brute force', 'one account, many passwords, from one source', 'Failed password for <b>root</b> from 203.0.113.50, again and again; MaxAuthTries makes the source reconnect.'], spray: ['Password spraying', 'many accounts, one or a few passwords each', 'Invalid user admin, test, ubuntu, oracle... from 198.51.100.77, one failure each, a few seconds apart.'], stuff: ['Credential stuffing', 'each account tried once with a password leaked elsewhere', 'One failure per account, each with a different password: the leaked list is matched, not guessed.'] };
    function draw(keep) {
      var seq = sprayOrder(st.mode, st.lock), n = Math.min(st.n, seq.length), tried = {}, fails = {}, locked = {}, i;
      if (!keep) ctl.innerHTML = HK.row('The attacker', HK.chips([['brute', 'Brute force'], ['spray', 'Password spraying'], ['stuff', 'Credential stuffing']], st.mode, 'data-m')) +
        '<div class="hk-row"><span class="hk-lab">Lock account after</span><input type="range" min="3" max="10" step="1" value="' + st.lock + '" data-lock aria-label="Lock an account after this many failures"> <span class="hk-out" data-lo></span></div>' +
        '<div class="hk-row"><span class="hk-lab">Replay attempts</span><input type="range" min="0" max="' + seq.length + '" step="1" value="' + n + '" data-n aria-label="How many attempts to replay"> <span class="hk-out" data-no></span></div>';
      else { var sl = r.querySelector('[data-n]'); if (sl) { sl.max = seq.length; sl.value = n; } }
      var lo = r.querySelector('[data-lo]'); if (lo) lo.textContent = st.lock + ' failures';
      var no = r.querySelector('[data-no]'); if (no) no.textContent = n + ' of ' + seq.length;
      var hit = null;
      for (i = 0; i < n; i++) {
        var u = seq[i][0], p = seq[i][1];
        if (locked[u]) { tried[u + ',' + p] = 'sk'; continue; }
        var ok = (st.mode !== 'brute' && SPU[u] === 'pi' && (st.mode === 'stuff' || p === 2));
        if (ok) { tried[u + ',' + p] = 'ok'; hit = hit || SPU[u]; continue; }
        tried[u + ',' + p] = 'fail'; fails[u] = (fails[u] || 0) + 1; if (fails[u] >= st.lock) locked[u] = 1;
      }
      var accounts = Object.keys(fails).length, worst = Object.keys(fails).reduce(function (m, k) { return Math.max(m, fails[k]); }, 0), nl = Object.keys(locked).length;
      var grid = '<div class="hk-scroll"><table class="hk-sp"><thead><tr><th></th>' + [1, 2, 3, 4, 5, 6, 7, 8].map(function (x) { return '<th scope="col">pw' + x + '</th>'; }).join('') + '<th scope="col" class="hk-spl">failures</th></tr></thead><tbody>' +
        SPU.map(function (name, u) { var row = ''; for (var p = 0; p < SPN; p++) { var c = tried[u + ',' + p]; row += '<td class="' + (c === 'sk' ? 'hk-sk' : c || '') + '" title="' + esc(name + ' / pw' + (p + 1) + (c ? ': ' + c : '')) + '">' + (c === 'fail' ? '✗' : c === 'ok' ? '✓' : c === 'sk' ? '·' : '') + '</td>'; } return '<tr class="' + (locked[u] ? 'lock' : '') + '"><th scope="row">' + esc(name) + (locked[u] ? ' 🔒' : '') + '</th>' + row + '<td class="hk-spl">' + (fails[u] || 0) + '</td></tr>'; }).join('') + '</tbody></table></div>';
      var I = INFO[st.mode];
      out.innerHTML = grid + '<div class="hk-stats"><span><b>' + accounts + '</b>accounts touched</span><span><b>' + worst + '</b>most failures on one account</span><span><b>' + nl + '</b>accounts locked</span><span><b>' + (hit ? esc(hit) : 'none') + '</b>got in</span></div>' +
        '<div class="hk-det"><h5>' + I[0] + ': ' + I[1] + '</h5><p><b>In the log</b>' + I[2] + '</p></div>' +
        (st.mode === 'brute' ? (nl ? HK.verdict('ok', 'the lockout stopped it', 'A per-account limit works against one account and many guesses. Watch out: it also lets an attacker lock a real user out on purpose.') : HK.verdict('warn', 'not locked yet', 'Replay further, or lower the limit. A brute force piles failures onto one account until something stops it.')) :
          HK.verdict(nl ? 'warn' : 'bad', nl ? 'some accounts locked' : 'no account ever locked', 'The sprayer tries at most <strong>' + (st.mode === 'spray' ? Math.max(1, st.lock - 1) : 1) + '</strong> password' + (st.mode === 'spray' && st.lock > 2 ? 's' : '') + ' per account, always one short of the limit. The most failures on any one account is ' + worst + '. Detection has to look <strong>across</strong> accounts, by source, not at each account alone. Any success that follows failures from the same source deserves a look.'));
    }
    r.addEventListener('input', function (e) {
      if (e.target.hasAttribute('data-lock')) { st.lock = +e.target.value; draw(true); }
      else if (e.target.hasAttribute('data-n')) { st.n = +e.target.value; draw(true); }
    });
    r.addEventListener('click', function (e) { var b = pick(r, 'data-m', e); if (b) { st.mode = b.getAttribute('data-m'); st.n = 999; draw(); } });
    draw();
    return r;
  };

  /* ================= hkauthlog ================= */
  var AL_PHASES = [
    ['normal', 'Normal use', 'alice logs in with her key from the usual address, then again later. This is what "ordinary" looks like.', 'ok', ''],
    ['brute', 'Brute force on root', 'Four connections of six failed passwords each, all against <code>root</code>, all from 203.0.113.50. MaxAuthTries makes the source reconnect.', 'bad', 'T1110.001'],
    ['spray', 'Password spraying', 'Fourteen different user names, one failure each, a few seconds apart, from 198.51.100.77. No account ever sees more than one failure.', 'warn', 'T1110.003'],
    ['pi', 'Success after failure', 'The first source returns, tries the well-known default account <code>pi</code> three times, and gets in. The shape (one source, one new account, few tries) looks nothing like the brute force before it.', 'bad', 'T1078'],
    ['post', 'After access', 'Within three minutes: <code>sudo cat /etc/shadow</code>, a new account <code>support</code>, and a login as that account with a key. Reading credentials, then persistence.', 'bad', 'T1003, T1136, T1098']
  ];
  function authEvents() {
    var raw = (window.__BOOK && window.__BOOK.fixtures && window.__BOOK.fixtures.files && window.__BOOK.fixtures.files['sec/auth.txt']) || '', out = [];
    raw.split('\n').forEach(function (l) {
      var m = /^\w+\s+\d+\s+(\d\d):(\d\d):(\d\d)\s+\S+\s+(.*)$/.exec(l); if (!m) return;
      var t = (+m[1]) * 3600 + (+m[2]) * 60 + (+m[3]), msg = m[4], src = (/from (\d+\.\d+\.\d+\.\d+)/.exec(msg) || [])[1] || '', e = { t: t, line: l, src: src, kind: '', user: '' }, x;
      if ((x = /Failed password for (?:invalid user )?(\S+) from/.exec(msg))) { e.kind = 'fail'; e.user = x[1]; }
      else if ((x = /Accepted (\w+) for (\S+) from/.exec(msg))) { e.kind = 'ok'; e.user = x[2]; e.method = x[1]; }
      else if (/sudo:/.test(msg)) { e.kind = 'sudo'; e.user = 'pi'; }
      else if (/useradd\[/.test(msg)) { e.kind = 'useradd'; e.user = 'support'; }
      else return;
      out.push(e);
    });
    out.forEach(function (e) {
      e.phase = e.kind === 'sudo' || e.kind === 'useradd' ? 'post' : e.src === '192.168.1.23' ? 'normal' : e.user === 'support' && e.kind === 'ok' ? 'post' : e.src === '198.51.100.77' ? 'spray' : e.user === 'pi' ? 'pi' : e.user === 'root' ? 'brute' : 'normal';
    });
    return out;
  }
  W.hkauthlog = function () {
    var r = HK.wrap('One log, five phases', 'The practice terminal\'s `sec/auth.txt` drawn as a timeline. Each dot is a line of the log. Select a phase to see what it is, or a dot for the line itself. The volume tells you something happened; the account that got in tells you what.');
    var ev = authEvents(), st = { ph: 'brute', pick: -1 }, ctl = h('div', { class: 'hk-ctl' }), fig = h('div'), out = h('div', { 'aria-live': 'polite' });
    r.appendChild(ctl); r.appendChild(fig); r.appendChild(out);
    if (!ev.length) { out.innerHTML = '<p class="hk-miss">The lab log is not available in this build.</p>'; return r; }
    var T0 = 8 * 3600 + 53 * 60, T1 = 9 * 3600 + 32 * 60;
    function draw() {
      ctl.innerHTML = HK.row('Phase', HK.chips(AL_PHASES.map(function (p, i) { return [p[0], (i + 1) + '. ' + p[1]]; }), st.ph, 'data-ph'));
      var X0 = 150, X1 = 700, xs = function (t) { return X0 + (t - T0) / (T1 - T0) * (X1 - X0); }, B = '', id = HK.uid('al'), lanes = AL_PHASES.map(function (p) { return p[0]; });
      for (var t = 9 * 3600; t <= T1; t += 600) B += '<path d="M' + xs(t) + ' 22V' + (34 + lanes.length * 38) + '" class="hk-grid"/>' + HK.text(xs(t), 14, '09:' + String(Math.floor((t - 9 * 3600) / 60)).padStart(2, '0'), 'hk-cap');
      B += HK.text(xs(8 * 3600 + 55 * 60), 14, '08:55', 'hk-cap');
      AL_PHASES.forEach(function (p, i) {
        var y = 46 + i * 38, on = p[0] === st.ph;
        B += '<rect x="0" y="' + (y - 17) + '" width="720" height="34" class="hk-lane' + (on ? ' on' : '') + '"/>' + HK.text(8, y + 4, (i + 1) + '. ' + p[1], on ? 'hk-cap-b' : 'hk-cap', 'start');
      });
      ev.forEach(function (e, i) {
        var y = 46 + lanes.indexOf(e.phase) * 38, cls = e.kind === 'fail' ? 'fail' : e.kind === 'ok' ? 'ok' : 'post';
        B += '<circle cx="' + xs(e.t) + '" cy="' + y + '" r="' + (i === st.pick ? 6 : 3.4) + '" class="hk-ev ' + cls + (e.phase === st.ph ? ' hi' : '') + (i === st.pick ? ' sel' : '') + '" data-e="' + i + '"><title>' + esc(e.line.slice(0, 110)) + '</title></circle>';
      });
      fig.innerHTML = HK.svg({ w: 720, h: 46 + lanes.length * 38 + 6, body: B, label: 'Timeline of the sshd log, one lane per phase', id: id, min: 600 });
      var P = AL_PHASES.filter(function (p) { return p[0] === st.ph; })[0], mine = ev.filter(function (e) { return e.phase === st.ph; }), fails = mine.filter(function (e) { return e.kind === 'fail'; }), users = {};
      mine.forEach(function (e) { if (e.user) users[e.user] = 1; });
      var sel = ev[st.pick];
      out.innerHTML = '<div class="hk-sleg"><span><i class="hk-dot2"></i>failed password</span><span><i class="hk-dot2" style="background:var(--ok)"></i>accepted</span><span><i class="hk-dot2" style="background:var(--warn)"></i>sudo, new account</span></div>' +
        HK.verdict(P[3], P[1], P[2] + (P[4] ? ' <span class="hk-mute-t">(ATT&amp;CK ' + P[4] + ')</span>' : '')) +
        '<div class="hk-stats"><span><b>' + mine.length + '</b>log lines</span><span><b>' + fails.length + '</b>failures</span><span><b>' + Object.keys(users).length + '</b>distinct account' + (Object.keys(users).length === 1 ? '' : 's') + '</span></div>' +
        (sel ? '<pre class="hk-pre">' + esc(sel.line) + '</pre>' : '<p class="hk-hint">Select a dot to read the line behind it.</p>');
    }
    r.addEventListener('click', function (e) {
      var b = pick(r, 'data-ph', e); if (b) { st.ph = b.getAttribute('data-ph'); st.pick = -1; draw(); return; }
      b = e.target.closest('[data-e]'); if (b && r.contains(b)) { st.pick = +b.getAttribute('data-e'); st.ph = ev[st.pick].phase; draw(); }
    });
    draw();
    return r;
  };

  window.__hklab = window.__hklab || {};
  window.__hklab.access = { bootPaths: bootPaths, relayScenario: relayScenario, fixScenario: fixScenario, tofuScenario: tofuScenario, sprayOrder: sprayOrder, authEvents: authEvents, MFA_F: MFA_F, MFA_A: MFA_A };
})();
