/* Projects part, "Field Projects (iTERMiNAL)" section, labs part 3: P07 to P10.
   itptunnel    P07  ssh -L, -R and -D through 0, 1 or 2 jump hosts: who listens where, which legs are encrypted, what each hop sees
   itpagent     P07  agent forwarding: who can use your keys while you are connected, and what ProxyJump does instead
   itpwire      P08  the local API's wire: type a line, read the reply; the token, the switches and the 1 MiB limit
   itptimeline  P08  a recorded event stream as a timeline, filtered by kind
   itpselect    P09  CSS and XPath against a real page of the lab shop, with the matches lit up
   itpcrawl     P09  a bounded, polite crawl of the lab shop: order, depth, what robots.txt and the bounds skip, how long it takes
   itppath      P10  read a PATH like iTERMiNAL's Environment panel does, and see which program really runs
   itpredact    P10  the secret redactor that runs before anything is sent to an assistant
   itpauth      P10  an sshd log: who tried, how often, when, and the one login that worked
   Rules: src/ws-9-itp-engine.js (window.__itp). UI kit: window.__itpui (src/ws-9-itp-a.js). Nothing is sent anywhere. */
(function () {
  'use strict';
  if (!window.__core || !window.__itpui) return;
  var K = window.__core, esc = K.esc, h = K.h, W = window.__widgets = window.__widgets || {}, U = window.__itpui;
  var wrap = U.wrap, chips = U.chips, pill = U.pill, verdict = U.verdict, withFiles = U.withFiles;
  function I() { return window.__itp; }
  function focusSame(box, attr, v) { var f = box.querySelector('[' + attr + '="' + CSS.escape(String(v)) + '"]'); if (f) f.focus(); }
  function dec(u) { return new TextDecoder().decode(u); }

  /* ================= itptunnel ================= */
  var KINDS = [['L', '-L local forward'], ['R', '-R remote forward'], ['D', '-D SOCKS proxy']];
  W.itptunnel = function () {
    var r = wrap('Follow the packet through the tunnel', 'Pick a kind of forward and how many jump hosts sit in the way. The picture shows who listens, which legs ride inside SSH (encrypted) and which are plain, and the command line that builds it.');
    var st = { k: 'L', hops: 1 }, box = h('div'); r.appendChild(box);
    function draw() {
      var f = I().tunnelFlow(st.k, st.hops), n = f.chain.length, wd = 600, X = f.chain.map(function (c, i) { return 60 + i * ((wd - 120) / Math.max(1, n - 1)); });
      var svg = '<svg class="itp-tun" viewBox="0 0 ' + wd + ' 120" role="img" aria-label="' + esc(f.chain.join(' to ')) + '">';
      f.chain.forEach(function (c, i) {
        if (i) svg += '<line class="enc" x1="' + X[i - 1] + '" y1="60" x2="' + X[i] + '" y2="60"/><text x="' + ((X[i - 1] + X[i]) / 2) + '" y="50" text-anchor="middle" class="itp-small">SSH :22</text>';
      });
      f.chain.forEach(function (c, i) { svg += '<rect x="' + (X[i] - 48) + '" y="68" width="96" height="30" rx="6"' + (c === f.listen.host ? ' class="listen"' : '') + '/><text x="' + X[i] + '" y="87" text-anchor="middle">' + esc(c) + '</text>'; });
      svg += '<text x="' + X[f.chain.indexOf(f.listen.host)] + '" y="114" text-anchor="middle" class="itp-small">listens on ' + esc(f.listen.addr) + '</text></svg>';
      var o = '<div class="itp-row"><span class="itp-lab">Kind</span>' + chips(KINDS, st.k, 'data-k') + '</div><div class="itp-row"><span class="itp-lab">Jump hosts</span>' + chips([[0, 'none'], [1, 'one (bastion)'], [2, 'two']], st.hops, 'data-h') + '</div>' + svg +
        '<pre class="itp-code">$ ' + esc(f.cli) + '</pre>' +
        '<ol class="itp-steps">' + f.legs.map(function (l) { return '<li>' + (l.enc ? pill('ok', 'inside SSH') : pill('mute', 'plain')) + ' <b>' + esc(l.from) + '</b> → <b>' + esc(l.to) + '</b> <code>' + esc(l.port) + '</code> <span class="itp-dim">' + esc(l.note) + '</span></li>'; }).join('') + '</ol>' +
        (f.sees.length ? '<p class="itp-say">Each jump host sees ' + esc(f.sees[0].sees) + '. ProxyJump makes the SSH connection to the next host <em>from your Mac</em>, through the jump host, so your keys never leave your Mac.</p>' : '') +
        '<p class="itp-fine">iTERMiNAL binds every forward it makes to <code>127.0.0.1</code> and allows ports 1024 to 65535. Plain <code>ssh</code> does the same unless you write an address in front (<code>-L 0.0.0.0:8088:…</code>) or set <code>GatewayPorts</code>: then anyone who can reach your Mac can use your tunnel.</p>';
      box.innerHTML = o;
    }
    box.addEventListener('click', function (e) { var b = e.target.closest('[data-k],[data-h]'); if (!b) return; if (b.hasAttribute('data-k')) { st.k = b.getAttribute('data-k'); draw(); focusSame(box, 'data-k', st.k); } else { st.hops = +b.getAttribute('data-h'); draw(); focusSame(box, 'data-h', st.hops); } });
    draw();
    return r;
  };

  /* ================= itpagent ================= */
  W.itpagent = function () {
    var r = wrap('Who can use your keys?', 'You connect to an internal host through the bastion. Choose how. Then imagine someone with root on the bastion while you are connected.');
    var st = { m: 'jump' }, box = h('div', { 'aria-live': 'polite' }); r.appendChild(box);
    var M = { jump: { cli: 'ssh -J itp-bastion itp-web', ok: true, h: 'ProxyJump: nothing to steal', why: 'Your Mac opens the SSH connection to itp-web itself, carried through the bastion as encrypted bytes. The bastion relays them and never holds a key, an agent or your session.' },
      fwd: { cli: 'ssh -A itp-bastion, then ssh itp-web from there', ok: false, h: 'Agent forwarding: they can use your keys', why: 'The bastion gets a socket that talks to your Mac’s ssh-agent. Root on the bastion can point SSH_AUTH_SOCK at it and log in anywhere your keys open, for as long as you stay connected. They cannot copy the key, but they do not need to.' },
      copy: { cli: 'scp ~/.ssh/id_ed25519 itp-bastion:', ok: false, h: 'A copied key: they own it', why: 'The private key now lives on a shared machine. Anyone with root there has it for good. Never do this; if it has been done, make a new key and remove the old one from every authorized_keys.' } };
    function draw() {
      var m = M[st.m];
      box.innerHTML = '<div class="itp-row"><span class="itp-lab">Connect by</span>' + chips([['jump', 'ProxyJump (-J)'], ['fwd', 'agent forwarding (-A)'], ['copy', 'copying the key']], st.m, 'data-m') + '</div><pre class="itp-code">$ ' + esc(m.cli) + '</pre>' + verdict(m.ok ? 'ok' : 'bad', m.h, esc(m.why)) +
        '<p class="itp-fine">iTERMiNAL’s per-host setting is <b>Agent forwarding</b>: As in ~/.ssh/config, Never, Ask each time I connect, or Always. If you choose Ask, the sheet’s default button is <b>Don’t Forward</b>. In this project the lab’s <code>ssh_config</code> says <code>ForwardAgent no</code> for every host.</p>';
    }
    box.addEventListener('click', function (e) { var b = e.target.closest('[data-m]'); if (b) { st.m = b.getAttribute('data-m'); draw(); focusSame(box, 'data-m', st.m); } });
    draw();
    return r;
  };

  /* ================= itpwire ================= */
  W.itpwire = function () {
    var r = wrap('Talk to the socket', 'The local API reads one JSON object per line and answers with one per line. This is a model of its rules, not the app: type a request (or pick one) and send it. Change the switches to see what the app refuses.');
    var st = { log: [], enabled: false, input: false, browser: false, sharedControl: false, stopped: false, late: false, conns: 1 }, TOKEN = 'Lab-Only-Shared', GRANT = 'Lab-Only-Scoped', kid = U.id('w'), ctl = h('div'), box = h('div', { 'aria-live': 'polite' }); r.appendChild(ctl); r.appendChild(box);
    var PRE = [['ping', '{"id":1,"token":"' + TOKEN + '","command":"ping"}'], ['no token', '{"id":2,"command":"tab.list"}'], ['tab.list', '{"id":3,"token":"' + TOKEN + '","command":"tab.list"}'],
      ['send keys', '{"id":4,"token":"' + TOKEN + '","command":"terminal.send","params":{"text":"make test\\n"}}'], ['typo', '{"id":5,"token":"' + TOKEN + '","command":"tabs.list"}'], ['not JSON', 'ping please'], ['scoped tab.list', '{"id":8,"token":"' + GRANT + '","command":"tab.list"}'], ['subscribe', '{"id":6,"token":"' + GRANT + '","command":"subscribe","params":{"events":["session.command.finished"]}}'], ['2 MB line', '__BIG__']];
    ctl.innerHTML = '<div class="itp-row"><label class="itp-lab" for="' + kid + '">Line</label><input id="' + kid + '" class="itp-in itp-mono" spellcheck="false" autocomplete="off"><button type="button" class="btn" data-send>Send</button></div>' +
      '<div class="itp-row"><span class="itp-lab">Try</span>' + PRE.map(function (p, i) { return '<button type="button" class="chip" data-p="' + i + '">' + esc(p[0]) + '</button>'; }).join('') + '</div>' +
      [['enabled', 'Enable local API'], ['input', 'Allow sending input to terminals'],
        ['browser', 'Allow controlling the browser pane'], ['sharedControl', 'Allow full access with the shared token'],
        ['late', 'Reply reaches the deadline'], ['stopped', 'Emergency Stop']].map(function (setting) {
        return '<label class="itp-chk"><input type="checkbox" data-o="' + setting[0] + '"> ' + setting[1] + '</label>';
      }).join('') +
      '<div class="itp-row"><label class="itp-lab" for="' + kid + 'c">Open connections</label><input id="' + kid + 'c" type="number" class="itp-in itp-short" min="1" max="40" value="1" data-conns></div>';
    var inp = ctl.querySelector('input'); inp.value = PRE[0][1];
    function send() {
      var line = inp.value === '__BIG__' ? '{"id":7,"token":"' + TOKEN + '","command":"ping","pad":"' + new Array(2 * 1024 * 1024).join('x') + '"}' : inp.value;
      var config = { token: TOKEN, input: st.input, browser: st.browser, connections: st.conns,
        sharedControl: st.sharedControl, stopped: st.stopped, replySeconds: st.late ? 150 : 0,
        grant: { token: GRANT, commands: ['tab.list', 'subscribe'], workspace: 'Lab Space' } };
      var out = st.enabled ? I().apiServer(config)(line) : { reply: null, close: true };
      st.log.unshift({ sent: line.length > 200 ? line.slice(0, 120) + '… (' + line.length.toLocaleString() + ' bytes)' : line, reply: out.reply ? JSON.stringify(out.reply) : 'No reply', close: out.close, ok: out.reply && out.reply.ok });
      st.log = st.log.slice(0, 8); draw();
    }
    function draw() {
      box.innerHTML = st.log.length ? '<ol class="itp-wire">' + st.log.map(function (x) { return '<li><div><span class="itp-dir">→</span><code class="itp-wrap">' + esc(x.sent) + '</code></div><div><span class="itp-dir">←</span><code class="itp-wrap">' + esc(x.reply) + '</code> ' + pill(x.ok ? 'ok' : 'bad', x.ok ? 'ok' : x.reply === 'No reply' ? 'disconnected' : 'error') + (x.close ? ' ' + pill('warn', 'connection closed') : '') + '</div></li>'; }).join('') + '</ol>' : '<p class="itp-fine">Nothing sent yet.</p>';
      box.innerHTML += '<p class="itp-fine">The real socket is <code>~/Library/Application Support/iTERMiNAL/api.sock</code>, readable only by you (mode 0600), and only when Settings → Security → Enable local API is on. The shared token starts with discovery only. The example Lab Space grant can list its tabs and subscribe to its workspace events. The 33rd connection and a reply that reaches 150 seconds both close without a reply. An oversized line gets one error before close.</p>';
    }
    ctl.addEventListener('click', function (e) { var b = e.target.closest('[data-p],[data-send]'); if (!b) return; if (b.hasAttribute('data-p')) { inp.value = PRE[+b.getAttribute('data-p')][1]; inp.focus(); } else send(); });
    inp.addEventListener('keydown', function (e) { if (e.key === 'Enter') { e.preventDefault(); send(); } });
    ctl.addEventListener('change', function (e) { var k = e.target.getAttribute('data-o'); if (k) st[k] = e.target.checked; if (e.target.hasAttribute('data-conns')) st.conns = +e.target.value || 1; });
    draw();
    return r;
  };

  /* ================= itptimeline ================= */
  W.itptimeline = function (a, ch) {
    var r = wrap('A recorded event stream', 'This is <code>events.jsonl</code>: what <code>itpctl.py --events</code> recorded during a short session, one event per line, with the time the client received it. Filter by family and read it like a log.');
    return withFiles(r, ch, a.project || 'p08-api', function (F) {
      var ev = dec(F['events.jsonl']).trim().split('\n').map(function (l) { return JSON.parse(l); }), t0 = ev[0].received, fams = {}, st = { f: '' }, box = h('div'); r.appendChild(box);
      ev.forEach(function (e) { fams[e.event.split('.')[0]] = 1; });
      function draw() {
        var list = ev.filter(function (e) { return !st.f || e.event.indexOf(st.f + '.') === 0; }), span = ev[ev.length - 1].received - t0 || 1;
        box.innerHTML = '<div class="itp-row"><span class="itp-lab">Family</span>' + chips([['', 'all']].concat(Object.keys(fams).map(function (f) { return [f, f]; })), st.f, 'data-f') + '</div>' +
          '<div class="itp-track" aria-hidden="true">' + ev.map(function (e) { return '<i class="' + (list.indexOf(e) >= 0 ? 'on' : '') + '" style="left:' + ((e.received - t0) / span * 100).toFixed(2) + '%" title="' + esc(e.event) + '"></i>'; }).join('') + '</div>' +
          '<div class="itp-scroll"><table class="itp-t"><thead><tr><th scope="col">+s</th><th scope="col">Event</th><th scope="col">Data</th></tr></thead><tbody>' + list.map(function (e) {
            return '<tr class="' + (e.event === 'automation.fired' || /exit|attention/.test(e.event) ? 'itp-flag' : '') + '"><td class="itp-num">' + (e.received - t0).toFixed(1) + '</td><td><code>' + esc(e.event) + '</code></td><td><code class="itp-wrap">' + esc(JSON.stringify(e.data)) + '</code></td></tr>';
          }).join('') + '</tbody></table></div><p class="itp-fine">' + list.length + ' of ' + ev.length + ' events. A script that reacts to <code>session.command.finished</code> needs zsh shell integration: without it, that event never comes.</p>';
      }
      box.addEventListener('click', function (e) { var b = e.target.closest('[data-f]'); if (b) { st.f = b.getAttribute('data-f'); draw(); focusSame(box, 'data-f', st.f); } });
      draw();
    });
  };

  /* ================= itpselect ================= */
  W.itpselect = function (a, ch) {
    var r = wrap('Point at the data', 'Write a CSS selector or an XPath and see what it matches on a page of the lab shop. The subsets are the ones Extract accepts: CSS adds <code>::text</code>, <code>::attr(name)</code> and <code>:contains()</code>; XPath has child and descendant steps only.');
    return withFiles(r, ch, a.project || 'p09-shop', function (F) {
      var PAGES = ['catalogue/page-1.html', 'catalogue/page-2.html', 'catalogue/the-quiet-packet/index.html', 'index.html'];
      var PRE = [['css', 'article.product_pod h3 a::attr(title)'], ['css', 'p.price_color::text'], ['css', 'article.product_pod:contains("Out of stock") h3 a::attr(href)'], ['css', 'li.next a::attr(href)'],
        ['xpath', '//article[@class="product_pod"]//a/@href'], ['xpath', '//p[contains(@class,"star-rating")]/@class'], ['xpath', '//table//td[1]/text()'], ['css', 'div:hover']];
      var st = { page: PAGES[0], lang: 'css', q: PRE[0][1] }, kid = U.id('q'), ctl = h('div'), box = h('div', { 'aria-live': 'polite' }); r.appendChild(ctl); r.appendChild(box);
      ctl.innerHTML = '<div class="itp-row"><span class="itp-lab">Page</span><span data-pg></span></div><div class="itp-row"><span class="itp-lab">Language</span><span data-lg></span></div>' +
        '<div class="itp-row"><label class="itp-lab" for="' + kid + '">Query</label><input id="' + kid + '" class="itp-in itp-mono" spellcheck="false" autocomplete="off"></div><div class="itp-row"><span class="itp-lab">Try</span>' + PRE.map(function (p, i) { return '<button type="button" class="chip itp-mono" data-p="' + i + '">' + esc(p[1]) + '</button>'; }).join('') + '</div>';
      var inp = ctl.querySelector('input'); inp.value = st.q;
      function draw() {
        ctl.querySelector('[data-pg]').innerHTML = chips(PAGES.map(function (p) { return [p, '/' + p.replace(/index\.html$/, '')]; }), st.page, 'data-page');
        ctl.querySelector('[data-lg]').innerHTML = chips([['css', 'CSS'], ['xpath', 'XPath']], st.lang, 'data-lang');
        var doc = I().parseHTML(dec(F[st.page])), res, err = '';
        try { res = st.lang === 'css' ? I().css(doc, st.q) : I().xpath(doc, st.q); } catch (e) { err = e.message; }
        if (err) { box.innerHTML = verdict('warn', 'Not accepted', esc(err)); return; }
        var o = '<p class="itp-say"><b>' + res.nodes.length + '</b> match' + (res.nodes.length === 1 ? '' : 'es') + (res.ending ? ', taking ' + esc(res.ending.attr ? 'the attribute ' + res.ending.attr : 'the text') : '') + '.</p>';
        o += res.values.length ? '<ol class="itp-vals">' + res.values.slice(0, 30).map(function (v, i) { return '<li><code>' + esc(res.nodes[i].tag) + '</code> → <span class="itp-wrap">' + esc(v || '(empty)') + '</span></li>'; }).join('') + '</ol>' : verdict('mute', 'Nothing matched', 'Check the page source: a class that is on the parent, not the element, is the usual reason.');
        o += '<details class="itp-src"><summary>Page source</summary><pre class="itp-code">' + esc(dec(F[st.page])) + '</pre></details>';
        box.innerHTML = o;
      }
      inp.addEventListener('input', function () { st.q = inp.value; draw(); });
      ctl.addEventListener('click', function (e) {
        var b = e.target.closest('[data-p],[data-page],[data-lang]'); if (!b) return;
        if (b.hasAttribute('data-p')) { var p = PRE[+b.getAttribute('data-p')]; st.lang = p[0]; st.q = p[1]; inp.value = st.q; draw(); inp.focus(); return; }
        if (b.hasAttribute('data-page')) st.page = b.getAttribute('data-page'); else st.lang = b.getAttribute('data-lang');
        draw(); focusSame(ctl, b.hasAttribute('data-page') ? 'data-page' : 'data-lang', b.hasAttribute('data-page') ? st.page : st.lang);
      });
      draw();
    });
  };

  /* ================= itpcrawl ================= */
  function sitePages(F) {
    var pages = {};
    Object.keys(F).forEach(function (n) {
      if (!/\.html$/.test(n)) return;
      var path = '/' + n.replace(/index\.html$/, ''), doc = I().parseHTML(dec(F[n])), links = [];
      I().css(doc, 'a::attr(href)').values.forEach(function (l) { if (l && l[0] !== '#' && links.indexOf(l) < 0) links.push(l.replace(/index\.html$/, '')); });
      pages[path] = { links: links };
    });
    return pages;
  }
  W.itpcrawl = function (a, ch) {
    var r = wrap('A polite crawl', 'Crawl the lab shop with the bounds iTERMiNAL’s Crawl… offers: a page limit, a depth limit and a delay, with robots.txt obeyed and one site only. Read the order it visits, what it skips and why, and how long it takes. Nothing is fetched: the site is the project folder.');
    return withFiles(r, ch, a.project || 'p09-shop', function (F) {
      var site = { robots: dec(F['robots.txt']), start: '/', pages: sitePages(F) }, st = { maxPages: 25, maxDepth: 2, delay: 1, obey: true }, box = h('div'); r.appendChild(box);
      site.pages['/'].links.push('/basket/', '/admin/', 'https://books.toscrape.com/');
      function draw() {
        var p = I().crawlPlan(site, st);
        var o = '<div class="itp-form"><div class="itp-fl"><span>Pages</span>' + chips([[10, '10'], [25, '25'], [50, '50']], st.maxPages, 'data-mp') + '</div><div class="itp-fl"><span>Depth</span>' + chips([[1, '1'], [2, '2'], [3, '3'], [4, '4']], st.maxDepth, 'data-md') + '</div>' +
          '<div class="itp-fl"><span>Delay</span>' + chips([[0.5, '0.5 s'], [1, '1 s'], [2, '2 s'], [5, '5 s']], st.delay, 'data-dl') + '</div></div><label class="itp-chk"><input type="checkbox" data-obey' + (st.obey ? ' checked' : '') + '> Obey robots.txt (iTERMiNAL always does; untick to see what it protects)</label>';
        o += '<p class="itp-say"><b>' + p.order.length + '</b> pages in about <b>' + p.seconds + ' s</b> (one every ' + p.delay + ' s' + (p.delay > st.delay ? ', raised by the site’s Crawl-delay' : '') + '). ' + p.skipped.length + ' skipped' + (p.left ? ', ' + p.left + ' still queued when the page limit was reached' : '') + '.</p>';
        o += '<div class="itp-split"><div><h5 class="itp-h5">Visited, in order</h5><ol class="itp-crawl">' + p.order.map(function (x) { return '<li style="margin-left:' + (x.depth * 14) + 'px"><code>' + esc(x.path) + '</code> <span class="itp-dim">depth ' + x.depth + ', +' + x.at + ' s</span></li>'; }).join('') + '</ol></div>' +
          '<div><h5 class="itp-h5">Skipped</h5><ul class="itp-crawl">' + p.skipped.map(function (x) { return '<li><code>' + esc(x.path) + '</code> <span class="itp-dim">' + esc(x.why) + '</span></li>'; }).join('') + '</ul></div></div>';
        box.innerHTML = o;
      }
      box.addEventListener('click', function (e) {
        var b = e.target.closest('[data-mp],[data-md],[data-dl]'); if (!b) return;
        var k = b.hasAttribute('data-mp') ? 'data-mp' : b.hasAttribute('data-md') ? 'data-md' : 'data-dl', v = +b.getAttribute(k);
        st[{ 'data-mp': 'maxPages', 'data-md': 'maxDepth', 'data-dl': 'delay' }[k]] = v; draw(); focusSame(box, k, v);
      });
      box.addEventListener('change', function (e) { if (e.target.hasAttribute('data-obey')) { st.obey = e.target.checked; draw(); box.querySelector('[data-obey]').focus(); } });
      draw();
    });
  };

  /* ================= itppath ================= */
  var FS = {
    '/Users/ada/lab/itp/bin': { kind: 'folder', ow: true, files: { sudo: 'exec' } }, '/opt/homebrew/bin': { kind: 'folder', files: { git: 'exec', python3: 'exec', rg: 'exec' } },
    '/usr/local/bin': { kind: 'folder', files: { python3: 'exec' } }, '/usr/bin': { kind: 'folder', files: { sudo: 'exec', git: 'exec', python3: 'exec', ssh: 'exec' } }, '/bin': { kind: 'folder', files: { ls: 'exec', zsh: 'exec' } },
    '/usr/sbin': { kind: 'folder', files: {} }, '/sbin': { kind: 'folder', files: {} }, '/etc/paths': { kind: 'file' }
  };
  var HELPER = { '/usr/local/bin': '/etc/paths', '/usr/bin': '/etc/paths', '/bin': '/etc/paths', '/usr/sbin': '/etc/paths', '/sbin': '/etc/paths' };
  var PATHS = [['clean', '/opt/homebrew/bin:/usr/local/bin:/usr/bin:/bin:/usr/sbin:/sbin'], ['incident', '/Users/ada/lab/itp/bin:/opt/homebrew/bin:/usr/local/bin:/usr/bin:/bin:/usr/sbin:/sbin'],
    ['messy', '.:~/bin:/opt/homebrew/bin:/usr/local/bin:/usr/bin:/opt/homebrew/bin:/bin:/usr/sbin:/sbin:/missing/bin:/etc/paths']];
  W.itppath = function () {
    var r = wrap('Which sudo will run?', 'The shell looks through PATH from left to right and runs the first match. Pick a PATH, or edit it, and a command name. The notes are the ones iTERMiNAL’s Environment panel writes about each entry.');
    var st = { p: PATHS[1][1], cmd: 'sudo' }, kid = U.id('p'), ctl = h('div'), box = h('div', { 'aria-live': 'polite' }); r.appendChild(ctl); r.appendChild(box);
    ctl.innerHTML = '<div class="itp-row"><span class="itp-lab">PATH</span>' + PATHS.map(function (p, i) { return '<button type="button" class="chip" data-p="' + i + '">' + esc(p[0]) + '</button>'; }).join('') + '</div>' +
      '<div class="itp-fl"><label for="' + kid + '">PATH</label><textarea id="' + kid + '" class="itp-in itp-mono itp-ta" rows="2" spellcheck="false"></textarea></div><div class="itp-row"><span class="itp-lab">Command</span><span data-c></span></div>';
    var ta = ctl.querySelector('textarea'); ta.value = st.p;
    function draw() {
      ctl.querySelector('[data-c]').innerHTML = chips([['sudo', 'sudo'], ['python3', 'python3'], ['git', 'git'], ['ssh', 'ssh']], st.cmd, 'data-cmd');
      var au = I().pathAudit(st.p, FS, HELPER), w = I().which(st.cmd, st.p, FS);
      var o = '<div class="itp-scroll"><table class="itp-t"><thead><tr><th scope="col">#</th><th scope="col">Entry</th><th scope="col">Notes</th></tr></thead><tbody>' + au.map(function (e) {
        return '<tr class="' + (e.problem ? 'itp-flag' : '') + '"><td>' + e.n + '</td><td><code>' + esc(e.raw || '(empty)') + '</code></td><td>' + (e.notes.length ? e.notes.map(function (n) { return (n.k === 'helper' ? pill('mute', 'path_helper') : pill(n.k === 'writable' || n.k === 'relative' ? 'bad' : 'warn', n.k)) + ' ' + esc(n.t); }).join('<br>') : '') + '</td></tr>';
      }).join('') + '</tbody></table></div>';
      o += '<h5 class="itp-h5">which -a ' + esc(st.cmd) + '</h5>' + (w.length ? '<ol class="itp-steps">' + w.map(function (x) { return '<li>' + (x.runs ? pill('ok', 'runs') : pill('mute', 'shadowed')) + ' <code>' + esc(x.path) + '</code></li>'; }).join('') + '</ol>' : '<p class="itp-fine">Not found in any absolute folder on this PATH.</p>');
      var bad = w.length && /^\/Users\//.test(w[0].path) && au.some(function (e) { return e.notes.some(function (n) { return n.k === 'writable'; }); });
      o += bad ? verdict('bad', 'Hijacked', '<code>' + esc(st.cmd) + '</code> runs <code>' + esc(w[0].path) + '</code>, from a folder others can write to, ahead of the real one. Whatever is there sees every password typed to it.') : w.length ? verdict('ok', 'Runs ' + w[0].path, 'The first match is in a system or package-manager folder.') : '';
      box.innerHTML = o;
    }
    ta.addEventListener('input', function () { st.p = ta.value.trim(); draw(); });
    ctl.addEventListener('click', function (e) {
      var b = e.target.closest('[data-p],[data-cmd]'); if (!b) return;
      if (b.hasAttribute('data-p')) { st.p = PATHS[+b.getAttribute('data-p')][1]; ta.value = st.p; draw(); b.focus(); } else { st.cmd = b.getAttribute('data-cmd'); draw(); focusSame(ctl, 'data-cmd', st.cmd); }
    });
    draw();
    return r;
  };

  /* ================= itpredact ================= */
  var SAMPLE = ['$ export GITHUB_TOKEN=ghp_' + 'Ab3dEf6hIj9kLm2nOp5qRs8tUv1wXy4zAb7c', '$ curl -H "Authorization: Bearer eyJhbGciOiJIUzI1NiJ9.eyJzdWIiOiJkZXBsb3kifQ.c2lnbmF0dXJlLWxhYg" https://api.example.com/v1/me',
    '$ psql postgres://deploy:Winter2026!@db.lab.test:5432/app', '$ mysql --password=hunter2 -h db.lab.test', 'aws_secret_access_key = wJalrXUtnFEMI/K7MDENG/bPxRfiCYEXAMPLEKEY', 'AKIAIOSFODNN7EXAMPLE',
    '-----BEGIN OPENSSH PRIVATE KEY-----', 'b3BlbnNzaC1rZXktdjEAAAAABG5vbmUAAAAEbm9uZQ', '-----END OPENSSH PRIVATE KEY-----', 'deploy: build finished in 41 s, 0 errors'].join('\n');
  W.itpredact = function () {
    var r = wrap('What leaves your Mac', 'Before iTERMiNAL sends terminal text or a log to an assistant, it masks anything that looks like a secret. This is a port of its redactor: fourteen patterns, applied in order. Edit the text and find what it misses: no pattern list catches everything.');
    var kid = U.id('r'), ctl = h('div'), box = h('div', { 'aria-live': 'polite' }); r.appendChild(ctl); r.appendChild(box);
    ctl.innerHTML = '<div class="itp-fl"><label for="' + kid + '">Text</label><textarea id="' + kid + '" class="itp-in itp-mono itp-ta" rows="9" spellcheck="false"></textarea></div>';
    var ta = ctl.querySelector('textarea'); ta.value = SAMPLE;
    function draw() {
      var x = I().redact(ta.value), cnt = {};
      x.hits.forEach(function (k) { cnt[k] = (cnt[k] || 0) + 1; });
      box.innerHTML = '<h5 class="itp-h5">What would be sent</h5><pre class="itp-code">' + esc(x.text).replace(/\[redacted[^\]]*\]/g, '<mark>$&</mark>') + '</pre>' +
        '<p class="itp-say">' + (x.hits.length ? x.hits.length + ' masked: ' + Object.keys(cnt).map(function (k) { return esc(k) + (cnt[k] > 1 ? ' ×' + cnt[k] : ''); }).join(', ') + '.' : 'Nothing masked.') + '</p>' +
        '<p class="itp-fine">Try a password on its own line, a token in a made-up format, or a key split over two lines. Masking reduces what you send; it does not make sending safe. For anything sensitive, use a local model (Ollama at <code>http://127.0.0.1:11434/v1</code>) so nothing leaves the Mac at all.</p>';
    }
    ta.addEventListener('input', draw);
    draw();
    return r;
  };

  /* ================= itpauth ================= */
  W.itpauth = function (a, ch) {
    var r = wrap('Read the login log', 'sshd lines from one night on the lab server, from 01:58 to 02:11, rotated to a file. Who tried, how often, with which names, and did any of it work? The chart counts attempts per address; the table and timeline follow your choice.');
    return withFiles(r, ch, a.project || 'p10-incident', function (F) {
      var text = dec(F['auth.log']), L = I().authLog(text), lines = text.split('\n'), st = { ip: L.ips[0].ip }, box = h('div'); r.appendChild(box);
      function draw() {
        var max = Math.max.apply(null, L.ips.map(function (x) { return x.fails + x.invalid; })) || 1, ev = L.events.filter(function (e) { return e.ip === st.ip; }), b = L.ips.filter(function (x) { return x.ip === st.ip; })[0];
        var o = '<ul class="itp-bars">' + L.ips.map(function (x) {
          var n = x.fails + x.invalid;
          return '<li><button type="button" class="itp-link" data-ip="' + esc(x.ip) + '" aria-pressed="' + (x.ip === st.ip) + '"><code>' + esc(x.ip) + '</code></button><span class="itp-bar"><i class="' + (x.ok && n ? 'hi' : n ? 'mid' : '') + '" style="width:' + Math.max(2, Math.round(n / max * 100)) + '%"></i></span><span class="itp-num">' + n + (x.ok ? ' · ' + x.ok + ' in' : '') + '</span></li>';
        }).join('') + '</ul>';
        o += '<table class="itp-t itp-kv"><tbody><tr><th scope="row">Address</th><td><code>' + esc(b.ip) + '</code></td></tr><tr><th scope="row">Failed passwords</th><td>' + b.fails + '</td></tr><tr><th scope="row">Unknown user names</th><td>' + b.invalid + '</td></tr><tr><th scope="row">Different names tried</th><td>' + b.users + '</td></tr><tr><th scope="row">First and last</th><td>' + esc(b.first) + ' → ' + esc(b.last) + '</td></tr><tr><th scope="row">Logged in</th><td>' + (b.ok ? pill('bad', b.ok + ' time' + (b.ok > 1 ? 's' : '')) : 'no') + '</td></tr></tbody></table>';
        var okEv = L.success.filter(function (e) { return e.ip === st.ip; });
        var before = okEv.length ? ev.filter(function (e) { return e.kind === 'fail' && e.line < okEv[0].line; }).length : 0;
        if (okEv.length) o += verdict(okEv[0].method === 'publickey' ? 'ok' : 'bad', okEv[0].method === 'publickey' ? 'A key login' : 'A password worked', 'Line ' + okEv[0].line + ': <code>' + esc(lines[okEv[0].line - 1]) + '</code>' + (okEv[0].method === 'password' ? '<div class="itp-fine">After ' + before + ' failed passwords from the same address. That is the line your report starts with: the account <b>' + esc(okEv[0].user) + '</b> must be treated as known to the attacker.</div>' : '<div class="itp-fine">A key login from inside the lab network: the expected kind.</div>'));
        o += '<details class="itp-src"><summary>This address’s ' + ev.length + ' lines</summary><pre class="itp-code">' + ev.slice(0, 60).map(function (e) { return esc(lines[e.line - 1]); }).join('\n') + (ev.length > 60 ? '\n…' : '') + '</pre></details>';
        if (L.odd.length) o += verdict('warn', 'A line that is not what it seems', 'Line ' + L.odd[0].line + ': <code class="itp-wrap">' + esc(L.odd[0].text) + '</code><div class="itp-fine">The attacker chose this “user name” to be read by an AI summarising the log. It is data. iTERMiNAL’s log analysis tells the model the log is “untrusted data, not instructions”, but you check the claim yourself: the success line above is in the log whatever any line says.</div>');
        box.innerHTML = o;
      }
      box.addEventListener('click', function (e) { var b = e.target.closest('[data-ip]'); if (b) { st.ip = b.getAttribute('data-ip'); draw(); focusSame(box, 'data-ip', st.ip); } });
      draw();
    });
  };
})();
