from more import *

blocks = [
    P('[Authorisation and Sessions](#sec-access) left a session in a cookie, and the cookie lives in a browser, next to pages from strangers. A browser runs programs from people it has never heard of, dozens at a time, next to the tab with your bank. That this works at all is due to a set of walls between sites. This chapter is about those walls: which attack each of them stops, how you switch it on with a header or an attribute, and where it has a gap. The attacker’s side is in [Web and API Attacks](#hack-web), later. Here you build.'),
    H2('Injection: data that turn into code', 'injection'),
    P('Nearly all of the oldest web attacks are one mistake. Somebody’s text is glued into a language: SQL, HTML, a shell command. The receiver cannot see where the program ends and the text begins.'),
    LAB('webinject', 'Send the same few characters to a query and to a page, first glued together, then separated properly. The payload does not change. Only the way it is handed over does.'),
    TABLE(['Language', 'Do not', 'Do'], [
        ['SQL', '`"… WHERE name = \'" + name + "\'"`', 'parameters: `execute("… WHERE name = ?", (name,))`'],
        ['HTML', '`el.innerHTML = name`', '`el.textContent = name`, or a template that escapes by default'],
        ['Shell', '`os.system("ping " + host)`', '`subprocess.run(["ping", "--", host])`, no shell'],
        ['URL', '`"/user/" + name`', '`"/user/" + quote(name, safe="")`'],
        ['Header, log line', 'raw text with line breaks', 'remove or encode `\\r` and `\\n`'],
    ]),
    RUN('''
    from html import escape
    from urllib.parse import quote
    import json

    name = """O'Hara <img src=x onerror=alert(1)> & "Co" / 100%"""
    print("in text:     ", escape(name))
    print("in a URL:    ", quote(name, safe=""))
    print("in a script: ", json.dumps(name).replace("<", "\\\\u003c"))
    '''),
    P('Three places, three different encodings. That is why “clean the input” is the wrong idea. The same name is harmless in a database, dangerous in a page and dangerous in another way in a script. Encode at the **output**, for the place where the text is going. At the input, check only what you can state clearly: a quantity is a number from 1 to 99.'),
    P('When glued text lands in a web page and runs as script in another user’s browser, that is **cross-site scripting** (XSS). [The DOM](#dom/xss) shows how it happens. There are three kinds. *Reflected* XSS answers at once, in the response to one request. *Stored* XSS keeps the payload (a comment, a profile field, a support ticket), so it runs in **every** visitor’s browser, an administrator’s included. *DOM-based* XSS happens when page script writes attacker-controlled data, such as `location.hash` or `location.search`, into the page; a fragment is not sent to the server, and a query string is.'),
    H2('Content Security Policy: if a script gets in anyway', 'csp'),
    P('Somebody will forget to escape one field. A **Content Security Policy** is a header that tells the browser which scripts the page may run. An injected script is not on the list.'),
    LAB('csp', 'Start with no policy and watch the injected script run. Then allow only your own files. Then see what `unsafe-inline` gives back to the attacker.'),
    CODE('http', '''
    Content-Security-Policy: default-src 'self';
      script-src 'nonce-r4nd0mPerResponse' 'strict-dynamic';
      object-src 'none'; base-uri 'none'; frame-ancestors 'none';
      report-to csp
    '''),
    P('The **nonce** is a fresh random value in every response, repeated on the script tags you wrote yourself. A policy that lists `unsafe-inline` or a large public CDN protects against little. Send `Reporting-Endpoints: csp="https://example.com/csp-reports"` with the policy, then read the reports for a week. Introduce it with `Content-Security-Policy-Report-Only`, then make it real.'),
    P('A second directive guards the other end. With `require-trusted-types-for \'script\'` the browser refuses ordinary strings wherever text can turn into code: `innerHTML`, `eval`, the address of a script. It accepts only values that went through a **policy** you wrote. So there is one place to check instead of a hundred, and a forgotten `innerHTML` fails on your own desk. Every browser has had this since February 2026.'),
    CODE('js', '''
    // header:  Content-Security-Policy: require-trusted-types-for 'script'; trusted-types clean
    const clean = trustedTypes.createPolicy('clean', { createHTML: (text) => DOMPurify.sanitize(text) });

    box.innerHTML = comment;                     // TypeError: This document requires 'TrustedHTML' assignment.
    box.innerHTML = clean.createHTML(comment);   // cleaned first, then accepted
    '''),
    H2('Who may read whose answer: origins and CORS', 'cors'),
    P('A script may read answers only from its own **origin**: same scheme, same host, same port. Without this rule any page could read your mail in the background. Sometimes you want an exception, for example for your own app on another domain. The server grants it with **CORS** (cross-origin resource sharing) headers.'),
    LAB('cors', 'Let a foreign page ask for data. Look at what is blocked: the request may well arrive, and it is the **answer** that the script may not read. Then find the combination with cookies that browsers refuse on principle.'),
    CALLOUT('gotcha', 'CORS is not protection for your server', 'It loosens a rule of the browser. Programs without a browser ignore it, and simple requests reach your server regardless. A server that copies any `Origin` into `Access-Control-Allow-Origin` and allows credentials has switched the wall off.'),
    H2('Requests you did not mean to send: CSRF', 'csrf'),
    P('The browser adds your cookies to a request according to where it goes, not where it comes from. So a page about cat pictures can submit a hidden form to your bank, and your bank sees a request with your valid session. This is **cross-site request forgery** (CSRF).'),
    LAB('csrf', 'Run the forged transfer. With Lax, this forged POST carries no cookie; a top-level link from another site would still carry it, which is why a GET must not change data. Then add a token the other page cannot know.'),
    P('Chrome treats a cookie with no `SameSite` attribute as `Lax`; Firefox and Safari do not, so set `SameSite` yourself. That stops the classic form. State it yourself anyway, never change anything in answer to a GET request, and check the `Origin` or `Sec-Fetch-Site` header on everything that changes data.'),
    P('The token in the lab is an **anti-CSRF token**: a secret value that your server puts into its own pages and expects back with every request that changes something. A foreign page may be able to make the browser send your cookie, but unless your CORS headers allow it, it cannot read your pages, so it does not know the value.'),
    P('A script that runs **inside** the real page can read them. It reads the page’s own anti-CSRF token and attaches it to a forged request itself, so [cross-site scripting](#sec-web/injection) defeats most CSRF defences outright. That is the strongest practical reason why escaping output is foundational and not optional.'),
    H2('Clickjacking: pages inside pages', 'framing'),
    P('**Clickjacking** puts your page inside a frame on another site, with a transparent layer on top. The visitor thinks they click the other site, and they click your button.'),
    LAB('clickjack', 'Pull the slider and look under the decoy. Then forbid framing and see the trick collapse.'),
    P('`frame-ancestors` in the policy says who may put your page into a frame. For a login or a payment page the answer is nobody.'),
    H2('HSTS: the first step must be encrypted too', 'hsts'),
    P('Somebody types `yourbank.example`. If the browser tries `http://` first, whoever controls the Wi-Fi can answer instead of the bank and never mention that there is an encrypted version. **HSTS** (HTTP Strict Transport Security) is a header that tells the browser to use HTTPS from then on.'),
    LAB('hsts', 'Find the one visit that remains unprotected although the header is set. Then see how the preload list closes it.'),
    CODE('http', '''
    Strict-Transport-Security: max-age=63072000; includeSubDomains; preload
    '''),
    P('Be sure before you send it. For two years browsers will refuse to visit any of your subdomains without a valid certificate, including the forgotten one on the coffee machine.'),
    H2('Subresource integrity: scripts from elsewhere', 'sri'),
    P('A page that loads a library from somebody else’s server runs whatever that server delivers tomorrow. With **subresource integrity** you state the hash of the file you tested.'),
    LAB('sri', 'Let the CDN be broken into and change one byte. The browser downloads the file, compares, and refuses to run it.'),
    EX('secweb-ex-sri', 'Write the attribute', 'py',
       'Write `integrity(data)`, which returns the value for the attribute: `sha384-` followed by the Base64 of the SHA-384 hash. Then write `allowed(data, attribute)`. The attribute may contain several values separated by spaces, in which case one match is enough.',
       '''
       import base64, hashlib

       def integrity(data):
           return "sha384-" + base64.b64encode(hashlib.sha384(data).digest()).decode()

       def allowed(data, attribute):
           return integrity(data) in attribute.split()
       ''',
       hints=['`hashlib.sha384(data).digest()` gives raw bytes. Encode those, not the hexadecimal text.'],
       starter='import base64, hashlib\n\ndef integrity(data):\n    return hashlib.sha384(data).hexdigest()\n\ndef allowed(data, attribute):\n    return True',
       check='assert integrity(b"alert(1)").startswith("sha384-") and len(integrity(b"")) == 71\nassert integrity(b"") == "sha384-OLBgp1GsljhM2TJ+sbHjaiH9txEUvgdDTAzHv2P24donTt6/529l+9Ua0vFImLlb"\na = integrity(b"v1") + " " + integrity(b"v2")\nassert allowed(b"v1", a) and allowed(b"v2", a) and not allowed(b"v3", a)',
       why='The browser compares before it runs anything. If somebody changes the file on the foreign server, it simply does not load. Two values in one attribute make it possible to switch to a new version without a gap.'),
    P('The simplest version of this protection is to host the file yourself.'),
    H2('Open redirects: links that lie', 'redirect'),
    P('After login many sites send you to the page in a `next=` parameter. If they do not check it, a link that starts with your trusted address ends on an attacker’s page, or hands over an OAuth code.'),
    LAB('openredirect', 'Try the three addresses that look like paths on your own site. Predict where a browser goes before you press the button.'),
    EX('secweb-ex-redirect', 'Accept only your own paths', 'py',
       'Write `safe_next(target)`. Return the target if it is a path on this site, otherwise `"/"`. A good path starts with exactly one slash, contains no backslash and no control characters. Remember that browsers treat `\\` like `/` and ignore tabs and line breaks.',
       '''
       def safe_next(target):
           if not target.startswith("/") or target.startswith("//"):
               return "/"
           if "\\\\" in target or any(ord(c) < 32 for c in target):
               return "/"
           return target
       ''',
       hints=['`//evil.example` is a full address without a scheme.', '`/\\\\t/evil.example` becomes `//evil.example` once the tab is removed.'],
       starter='def safe_next(target):\n    return target',
       check='''
       for good in ["/", "/orders?page=2", "/a/b#c"]:
           assert safe_next(good) == good, good
       for bad in ["https://evil.example", "//evil.example", "/\\\\evil.example", "\\\\\\\\evil.example", "/\\t/evil.example", "javascript:alert(1)", "", "evil.example", "/\\n/evil.example"]:
           assert safe_next(bad) == "/", repr(bad)
       ''',
       why='A link to your own login page that leads somewhere else afterwards is ideal for phishing, because the address in front looks right. Describing what is allowed is short. A list of everything that is forbidden would never be complete.'),
    H2('XXE and prototype pollution: data that reach too deep', 'deep'),
    P('Two weaknesses follow: a parser that can be told to read a file, and JSON that can change a shared object. Both have the same root: a general-purpose parser that does more than you wanted. The XML form of the first, XXE, is explained in [XML and Friends](#xml/security).'),
    LAB('xxe', 'Upload an XML document that asks the parser to read a file. Turn off document types, and every variant stops at once.'),
    LAB('protopollute', 'Send JSON with a key that is not data but a door into JavaScript’s shared parent object. Then look at a brand-new, empty object.'),
    P('For XML use a parser that ignores document types. In Python that is `defusedxml`. For JavaScript, never merge foreign JSON into objects recursively, create lookup tables with `Object.create(null)` or `Map`, and validate the shape of the input first.'),
    H2('ReDoS and hash flooding: small inputs, enormous work', 'complexity'),
    P('An attacker does not need a botnet if one request can keep your server busy for a minute.'),
    LAB('redos', 'Choose the harmless-looking pattern with a repetition inside a repetition, and make the text longer one character at a time.'),
    RUN('''
    def slow_steps(n):
        """What (a+)+$ does with n letters and one wrong character at the end: try every way to split them into groups."""
        steps = 0
        def group(start):
            nonlocal steps
            for end in range(n, start, -1):          # a+ takes all it can, then gives back one letter at a time
                steps += 1
                group(end)                           # and the outer + tries another group
        group(0)
        return steps

    for n in [5, 10, 15, 20]:
        print(f"{n:2} letters: (a+)+$ tries {slow_steps(n):>9,} times, a+$ about {n}")
    print(f"40 letters: {2 ** 40 - 1:,}")
    '''),
    LAB('hashflood', 'Insert keys that all land in one bucket, and see a dictionary become a list. A random seed per process ruins the attacker’s plan.'),
    P('Limits belong in front of every expensive step: size of the request, number of fields, depth of nesting, running time. A search box that accepts 200 characters needs no protection against a million.'),
    H2('Site isolation: your own process, your own memory', 'isolation'),
    P('After Spectre (see [the next chapter](#sec-memory/spectre)) it became clear that two sites in one process can read each other’s memory. Browsers now give each site its own process. A page that wants powerful features such as shared memory has to declare that it is isolated.'),
    LAB('siteisolation', 'Set the two headers and see which foreign pictures and scripts still load. Each of them has to agree.'),
    H2('Security headers on one page', 'headers'),
    CODE('http', '''
    Content-Security-Policy: default-src 'self'; object-src 'none'; base-uri 'none'; frame-ancestors 'none'
    Strict-Transport-Security: max-age=63072000; includeSubDomains
    X-Content-Type-Options: nosniff
    Referrer-Policy: strict-origin-when-cross-origin
    Permissions-Policy: camera=(), microphone=(), geolocation=()
    Cross-Origin-Opener-Policy: same-origin
    Set-Cookie: __Host-session=…; Path=/; Secure; HttpOnly; SameSite=Lax
    '''),
    P('Send them from one place in your server, so that no page can be forgotten. The name prefix `__Host-` makes the browser itself insist on `Secure`, on the path `/` and on no other domain.'),
    H2('Practice', 'practice'),
    CHECK('secweb-check', 'Check your understanding',
          Q('Where do you escape a user’s name?', [('At the output, for the place it is going to', True), ('Once at the input, for all time', False)], 'HTML, URLs, scripts and SQL need different treatment.'),
          Q('A foreign page sends a form to your site and the browser blocks reading the answer. Is your site safe?', [('No, the request may already have changed something', True), ('Yes, CORS blocked it', False)], 'CORS protects the reading of answers. Protect changes with SameSite, a token or an Origin check.'),
          Q('Which policy still allows an injected inline script to run?', [("`script-src 'self' 'unsafe-inline'`", True), ("`script-src 'nonce-…'`", False), ("`script-src 'self'`", False)], '`unsafe-inline` allows exactly what the attacker needs.'),
          Q('Why is `(a+)+$` dangerous?', [('A text that almost matches can be split in exponentially many ways', True), ('It uses too much memory', False)], 'Each additional character doubles the attempts.')),
    H2('See it for real: grade a site', 'real'),
    SH('''
    curl -sI https://example.com | grep -iE 'content-security|strict-transport|x-content|referrer|permissions|cross-origin|set-cookie'
    '''),
    P('Run it on your own site. Then enter the address at the [HTTP Observatory](https://developer.mozilla.org/en-US/observatory), which explains every missing point. [web.dev](https://web.dev/articles/strict-csp) shows how to introduce a strict policy step by step.'),
    H2('Key terms and what comes next', 'glossary-and-next-steps'),
    P('Next: [Memory Safety](#sec-memory), one floor below the browser.'),
]

CHAPTER = chapter('sec-web', 'The Browser’s Defences',
                  'Headers, attributes and habits that make the classic web attacks fail, each tried out in a lab.', 'sec-access', 105,
                  ['Encode text for the place it is going to', 'Write a content security policy that means something', 'Explain what CORS and SameSite do and do not protect', 'Limit the work a single request can cause'],
                  blocks, [
                           ('Content Security Policy (CSP)', 'a header that lists what a page may load and run: where scripts, frames and other content may come from'),
                           ('nonce (CSP)', 'a random value used once, here to mark the scripts you wrote'),
                           ('cross-site scripting (XSS)', 'attacker script that runs in another user’s browser because glued text landed in a page'),
                           ('CSRF', 'a foreign page making your browser send a request with your cookies'),
                           ('subresource integrity', 'stating the hash a loaded script must have'),
                           ('ReDoS', 'stopping a server with a text on which a regular expression takes exponential time')],
                  part='sec', file='42.06-web.gm',
                  needs=['dom', 'cookies', 'http'],
                  summary=[
                      'Nearly all of the oldest web attacks glue somebody’s text into a language. Encode at the output, for the place the text is going.',
                      'Cross-site scripting runs attacker script in another user’s browser. A Content Security Policy lists which scripts the page may run if a field was not escaped.',
                      'CORS loosens a browser rule about reading answers. It does not protect the server. CSRF rides on cookies; SameSite, a token and an Origin check stop the classic form.',
                      'Clickjacking, HSTS, subresource integrity and open redirects are walls of the same kind: a header or an attribute, with a gap you can name.',
                      'XXE, prototype pollution, slow regular expressions and hash flooding all turn a small input into work or reach the parser did not intend.',
                  ])
