from lib import *

# Ethical Hacking, chapter 8 of 10. Uses access.log mission: hack-web-scanners (already defined).
# XSS and CSRF mechanics already have full treatment in dom/xss and sec-web; this chapter
# cross-references them rather than repeating, and spends its weight on topics the book has not yet
# covered: SQL injection, IDOR/BOLA, SSRF, and API-specific weaknesses. All code is detection/validation
# logic run on data given in the exercise, never a live exploit against a server.

blocks = [
    P('''[Spoofing and Man-in-the-Middle](#hack-spoof) was about the network layers underneath a connection. This chapter moves up to the application itself. [Active Reconnaissance](#hack-enum) found the web services and the paths worth a closer look. What follows is what happens once you look: the handful of mistakes, repeated across almost every framework and every decade, that turn an ordinary request into
    unauthorised access. Web and API weaknesses are where most real breaches happen today, not because they are exotic, but because a web application has more places to make a small trust mistake than almost anything else you will test.'''),
    WIDGET('hkhero', ch='web'),
    CALLOUT('deep', 'Protocol lens: the server\'s only job is to not trust the client',
            'HTTP was designed around a simple split: the client asks, the server decides. Every single thing a request carries, the URL, the query string, every header, every cookie, the JSON body, even a file\'s declared content type, is written by whoever sent the request, and a browser\'s address bar '
            'makes that feel safe in a way it is not. Nearly every attack in this chapter is the same sentence applied to a different field: *the server believed something only the client could have set.*'),

    H2('SQL injection: when input becomes code', 'sqli'),
    P('''A web application that builds a database query by gluing text together, rather than keeping data and structure apart, lets an attacker extend the query\'s **structure** through a field meant only to supply its **data**. This is the oldest widespread web vulnerability class and still a regular
    finding, because the fix (parameterised queries) is a habit, not a patch. Work through what happens, in a toy model that builds the query text without ever executing it, so the point is about the text, not about any particular database:'''),
    RUN('''
        def build_query(username):
            """A deliberately naive, string-built query. Never write this in real code."""
            return f"SELECT * FROM users WHERE name = '{username}' AND active = 1"

        def parameterised(username):
            """What a prepared statement sends: the text never changes, only the bound value does."""
            return "SELECT * FROM users WHERE name = ? AND active = 1", (username,)

        for name in ["alice", "alice' OR '1'='1", "alice'; DROP TABLE users; --"]:
            print("naive:  ", build_query(name))
            print("safe:   ", parameterised(name))
            print()
        '''),
    P('''Read the first naive line for `alice' OR '1'='1`: the quote the attacker supplied closes the string early, and `OR '1'='1'` is now **query logic**, not data. `AND` binds before `OR`, so the query is `name = 'alice' OR ('1'='1' AND active = 1)`. An inactive `alice` row is returned as well, and `AND active = 1` does not keep the result to active rows. The third input goes further and appends a
    second statement entirely. The parameterised version sends the text `SELECT * FROM users WHERE name = ? AND active = 1` to the database **once**, as fixed structure, with the value bound afterwards; the database never re-parses the value as part of the query, so there is no quote to close and
    no clause to inject, whatever the string contains. [SQL](#sql/transactions) shows how a program binds its values, and [Web Security](#sec-web/injection) has the same rule for HTML, the shell and addresses.'''),
    WIDGET('hksqli'),
    P('''A defender who cannot immediately fix every query still benefits from a second layer: input that *looks* like it is trying to break out of a string is worth flagging, even though, as the Practice exercise on that safety net says plainly, that is a safety net and not the fix.'''),
    P('''The same structural idea reaches past SQL. **Command injection** (user input reaching a shell command), **LDAP injection** (the same glue, against a directory service), **NoSQL injection** (a JSON operator such as `{"$ne": null}` where a plain value was expected) and **template injection** (user input evaluated as template syntax) are
    all the identical mistake in a different interpreter: data that is allowed to change the structure of a command, instead of being treated as an inert value inside one. Looking for "a place where my input and the application\'s own logic are parsed by the same interpreter" finds most of them.'''),

    H2('Cross-site scripting and forged requests: a quick recap from the other side', 'xss-csrf'),
    P('Go back to cross-site scripting (XSS), [in the page](#dom/xss) and [in its three kinds](#sec-web/injection), and to what [`HttpOnly`](#cookies/guard) and a [Content Security Policy](#sec-web/csp) stop, with the attacker’s question: *where does this application print something a user typed, without escaping it first?* One such place also beats most [defences against forged requests](#sec-web/csrf), because a script inside the real page can read the page’s own token: a site with perfect CSRF tokens and one reflected XSS bug has, for an attacker’s purposes, no CSRF protection at all.'),
    CALLOUT('deep', 'Protocol lens: a token proves possession, not intent',
            'An anti-CSRF token and a JWT answer a related question: *does this request carry proof that the user meant to send it?* The session cookie shows that the browser sent a logged-in request; it does not show that the user meant to send it. The trust questions from [Rules, Law and Your Lab](#hack-rules) and [the SSH chapter](#hack-ssh) reappear here in miniature: a token is only as good as how it was issued, '
            'how long it lives, and who else can read it. The `jwt` lab in the [APIs chapter](#apis) is worth revisiting now: notice that editing the payload breaks the signature, and ask yourself what would happen if the server never checked the `alg` field in the header at all, or accepted a signature made '
            'with a key an attacker could also obtain, which is exactly the handful of real-world JWT library bugs that this family of attack has exploited.'),

    H2('Broken access control: IDOR, BOLA and the most common finding in real tests', 'bola'),
    P('''Authentication answers "who are you?"; **authorisation** answers "are you allowed to do this, to this specific thing?" A huge share of real findings are a server that checks the first question and quietly skips the second. The classic shape is an **insecure direct object reference
    (IDOR)**: a URL or API call names a resource by an ID (`/invoices/1042`, `?user_id=88`), and changing that ID returns somebody else\'s data because nothing on the server checked that the logged-in user owns `1042`. The OWASP API Security project calls the same bug **BOLA**, broken object-level
    authorisation, which is worth knowing because API documentation and automated scanners increasingly use that name. [Authorisation and Sessions](#sec-access/authorisation) showed the same invoice from the defender’s side.'''),
    WIDGET('hkidor'),
    P('''The fix is equally simple to state and easy to skip in practice: **every** request that touches a specific resource must check, on the server, that the authenticated caller is allowed to touch that specific resource, not merely that they are logged in at all. A UI that only shows a
    "your orders" link is not a control; it is a suggestion the API itself must still enforce.'''),

    H2('Server-side request forgery: making the server fetch for you', 'ssrf'),
    P('''Many applications fetch a URL on the user\'s behalf: an "import from a link" button, a webhook, an avatar or thumbnail generator, a PDF renderer given a web page. **Server-side request forgery (SSRF)** happens when the destination is not restricted, so the attacker supplies an address the
    server can reach but the attacker could not reach directly: another service on the internal network, an admin panel with no password because "it\'s only reachable from inside", or a cloud provider\'s **instance metadata endpoint** (`169.254.169.254` on AWS, Azure and GCP), which can hand back
    temporary credentials for whatever role the server runs as. A handful of major breaches have started with exactly that one request.'''),
    P('''[Addressing & Subnetting](#addressing) already taught you the private and link-local ranges; this is where that knowledge becomes a security check rather than a networking fact. Reuse the pattern from [the DNS chapter](#hack-dns): resolve first, **then** judge the address, because judging the
    name alone tells you nothing about where it actually points.'''),
    WIDGET('hkssrf'),
    CALLOUT('why', 'Why checking the name is never enough: DNS rebinding',
            'A validator that resolves a name once, approves it, and then fetches it **separately** has left a gap exactly the width of a DNS record\'s TTL. If an attacker controls the name server for the domain they supply, they can answer the first lookup (the one the validator sees) with a public '
            'address, and the second lookup (the one the actual fetch makes, moments later) with `127.0.0.1` or an internal address, because nothing requires the two answers to match. This is **DNS rebinding**, and it is the same "first believable answer wins" trust gap from [Spoofing](#hack-spoof), applied '
            'to the validator\'s own logic rather than to a network cache. The real fix is to resolve once, validate the result, and then connect to **that resolved address directly**, never to the name a second time; some SSRF libraries get this exactly backwards.'),

    H2('API-shaped weaknesses', 'api'),
    P('''APIs are web applications with the human interface removed, which makes every mistake above still apply and adds a few of their own, because a client that is code rather than a browser is more easily made to send exactly the request an attacker wants.'''),
    TABLE(['Weakness', 'What goes wrong', 'Defence'], [
        ['**Mass assignment**', 'an endpoint blindly applies every field in a JSON body to a database object, so a client can add `"isAdmin": true` or `"role": "owner"` to a request that was only meant to update a display name', 'an explicit allow-list of fields the endpoint accepts, applied on the server, never inferred from the request'],
        ['**Excessive data exposure**', 'an endpoint returns a whole internal object (with a password hash field, an internal cost price, another user\'s email) and relies on the client UI to only display some of it', 'shape the response server-side to exactly what the caller is entitled to see'],
        ['**Lack of rate limiting**', 'a login, password-reset or search endpoint accepts unlimited requests, enabling the same brute force and spraying [the SSH chapter](#hack-ssh) covered, now against a web form', 'per-account and per-source limits, backed by the same kind of log analysis you already practised'],
        ['**Function-level access control**', 'an admin-only API route is reachable by any authenticated user because only the UI, not the server, hides the menu item', 'check role and permission on the server for every route, not only the sensitive-looking ones'],
    ], 'Common API weaknesses'),
    WIDGET('hkapi'),
    P('''Manual testing tools belong here by name, because enumeration alone does not find these bugs: an **intercepting proxy** (Burp Suite, OWASP ZAP, or `mitmproxy` on the command line) sits between your own browser and your own lab target so you can see and replay every request with small,
    deliberate changes, which is how an IDOR, a mass-assignment field or a rate-limit gap is actually confirmed rather than guessed at. Point one at the Juice Shop container from [Rules, Law and Your Lab](#hack-rules) and nothing else.'''),
    TERM('''
        $ curl -s http://127.0.0.1:3000/api/Products/1 | python3 -m json.tool | head -8
        {
            "status": "success",
            "data": {
                "id": 1,
                "name": "Apple Juice (1000ml)",
                "price": 1.99,
        $ for id in 1 2 3 4 5; do curl -s -o /dev/null -w "%{http_code} " http://127.0.0.1:3000/api/Products/$id; done; echo
        200 200 200 200 200
        '''),
    P('''That loop is a one-line, read-only version of the IDOR check: sequential IDs that all answer `200` on a **product** catalogue are expected (it is meant to be public); the same loop against `/api/Users/<id>` or an order endpoint, returning other people\'s data without you having logged in
    as them, is the finding.'''),
    P('''**HTTP request smuggling** is a different API-shaped fault: two servers on the same path read the same bytes and disagree about where one request ends. The lab below steps through the two classic disagreements, CL.TE (one server trusts `Content-Length`, the next trusts `Transfer-Encoding`) and TE.CL (the other way round), and shows the leftover bytes that land on the next visitor.'''),
    H2('File uploads: when one file is two things', 'uploads'),
    P('''An upload form is a parser decision made on the attacker's bytes. The server usually checks *something*: the extension, the `Content-Type` the browser sent (written by the client, so worthless), or the first bytes. Then another program, an image library, a browser, a PDF viewer, an unzip step, the web server deciding whether to *execute* the file, reads the same bytes and may decide differently.
    [File Formats](#formats) showed why that is so easy: readers start in different places and skip what they do not understand, so one file can be a valid PNG **and** a PDF **and** a ZIP. Each row below is a real class of finding:'''),
    TABLE(['What the check looked at', 'What got through', 'What it turned into'], [
        ['the extension `.jpg`', '`shell.php.jpg`, or `shell.php` with `Content-Type: image/jpeg`', 'a script the web server runs, when its handler matches on any `.php` in the name'],
        ['the first bytes (`GIF89a`)', '`GIF89a<?php system($_GET[c]); ?>`: a valid-looking GIF header followed by code', 'code execution if the file is ever included or executed as PHP'],
        ['"is it a valid image?"', 'a real PNG with a ZIP or an HTML page appended after `IEND`', 'an archive a later step unpacks, or a page a browser renders if served as `text/html`'],
        ['an image that is also JavaScript', 'a polyglot that parses as both', 'a script loaded from your own origin, bypassing a Content-Security-Policy that trusts it'],
        ['nothing in the archive', 'a ZIP entry named `../../app/config.py` ("zip slip")', 'files written outside the upload folder when it is extracted'],
    ], 'Upload checks and how they were bypassed'),
    ASCII('''
      upload ─▶ ⟪y:check⟫ (name? type? first bytes?) ─▶ store ─▶ ⟪r:another reader⟫ (browser, interpreter, unzip, viewer)
                  │                                             │
                  └─ ⟪d:decides "image"⟫                            └─ ⟪d:decides "script", "archive", "page"⟫
      ⟪g:the fix: one parser, re-encode, store outside the web root, serve with an explicit type and nosniff⟫
    '''),
    CALLOUT('tip', 'What a sound upload handler does',
            '''Allow only a few types, re-encode what you accept, and serve it so that no browser guesses. [Strange Files](#sec-files/defence) gives the whole list of rules.'''),

    H2('Practice', 'practice'),
    EX('hack-web-ex-sqli-detect', 'A safety net, not a fix', 'py',
       '''Write `looks_injected(text)`, returning `True` when `text` contains a single quote (`'`), a SQL comment marker (`--` or `/*`), a semicolon, or the word `union`, `or`, `drop` or `select` as a **whole word**, case-insensitive. Print each input in `INPUTS` with its verdict.''',
       '''
       import re

       INPUTS = ["alice", "O'Brien", "alice' OR '1'='1", "bob'; DROP TABLE users; --", "selection", "normal text with or without caffeine"]

       def looks_injected(text):
           if "'" in text or "--" in text or "/*" in text or ";" in text:
               return True
           return bool(re.search(r"\\b(union|or|drop|select)\\b", text, re.I))

       for text in INPUTS:
           print(f"{looks_injected(text)!s:5} {text}")
       ''',
       hints=['`\\b` in a regular expression matches a word boundary, so `\\bor\\b` matches "or" but not "doctor" or "corn".', 'Check the punctuation first; the keyword check only needs `re.search`.'],
       why='''Look at the last two lines of output. `selection` contains the letters `select`, but `\\bselect\\b` correctly leaves it alone because there is no word boundary before the `i`: one kind of blocklist mistake avoided. The ordinary sentence "with or without caffeine" is flagged `True` anyway,
       because `or` really is a whole word there: the other kind of mistake, a real user rejected for writing normal English. A blocklist like this one always risks both, which is the whole argument for parameterised queries: they make the check unnecessary instead of trying to make it perfect.''',
       starter='''
       import re

       INPUTS = ["alice", "O'Brien", "alice' OR '1'='1", "bob'; DROP TABLE users; --", "selection", "normal text with or without caffeine"]

       def looks_injected(text):
           return False

       for text in INPUTS:
           print(f"{looks_injected(text)!s:5} {text}")
       ''',
       check='''
       assert looks_injected("alice' OR '1'='1") is True
       assert looks_injected("bob'; DROP TABLE users; --") is True
       assert looks_injected("O'Brien") is True, "a blocklist cannot tell this apart from an attack either"
       assert looks_injected("selection") is False, "select is a substring here, not a whole word"
       assert looks_injected("normal text with or without caffeine") is True, "or is a genuine whole word here: a false positive on ordinary English"
       lines = out.strip().split("\\n")
       assert lines[0] == "False alice" and lines[1] == "True  O'Brien", lines
       assert lines[-1] == "True  normal text with or without caffeine", lines
       '''),
    EX('hack-web-ex-idor', 'Find the IDOR attempts in a day of API logs', 'py',
       '''`REQUESTS` is a list of dicts with `user`, `path` and `owner` (who the requested resource actually belongs to). Write `suspicious(requests)` returning the sorted list of `(user, path)` pairs where `user != owner` **and** the path does not start with `/public/`. Print each one.''',
       '''
       REQUESTS = [
           {"user": "alice", "path": "/orders/1042", "owner": "alice"},
           {"user": "alice", "path": "/orders/1043", "owner": "bob"},
           {"user": "bob",   "path": "/orders/1044", "owner": "bob"},
           {"user": "carol", "path": "/public/catalog/55", "owner": "store"},
           {"user": "carol", "path": "/invoices/310", "owner": "dave"},
       ]

       def suspicious(requests):
           found = {(r["user"], r["path"]) for r in requests if r["user"] != r["owner"] and not r["path"].startswith("/public/")}
           return sorted(found)

       for user, path in suspicious(REQUESTS):
           print(user, path)
       ''',
       hints=['A set comprehension with a condition reads almost like the sentence describing the rule.', 'Public, shared resources are supposed to be reachable by everyone, so exclude that path prefix explicitly.'],
       why='''This is the same shape of check as [the DNS chapter](#hack-dns)’s zone audit: compare a field that represents "who is asking" against a field that represents "who should be allowed", and report the mismatches. [The SSH chapter](#hack-ssh)’s log classifier compares counts, not owners. A real access-control test automates exactly this
       by replaying a logged-in user’s own requests with another user’s ID substituted in, and watching whether anything comes back.''',
       starter='''
       REQUESTS = [
           {"user": "alice", "path": "/orders/1042", "owner": "alice"},
           {"user": "alice", "path": "/orders/1043", "owner": "bob"},
           {"user": "bob",   "path": "/orders/1044", "owner": "bob"},
           {"user": "carol", "path": "/public/catalog/55", "owner": "store"},
           {"user": "carol", "path": "/invoices/310", "owner": "dave"},
       ]

       def suspicious(requests):
           return []

       for user, path in suspicious(REQUESTS):
           print(user, path)
       ''',
       check='''
       assert suspicious(REQUESTS) == [("alice", "/orders/1043"), ("carol", "/invoices/310")], suspicious(REQUESTS)
       assert out.strip().split("\\n") == ["alice /orders/1043", "carol /invoices/310"], repr(out)
       '''),
    EX('hack-web-ex-ssrf', 'Validate a fetch target the way a server should', 'py',
       '''Write `is_safe_target(host, resolve)`, where `resolve(host)` returns an IP address string. Reject (return `False` for) a loopback address, any RFC 1918 private address, any link-local address (`169.254.0.0/16`, which also covers the cloud metadata address) and any address `resolve` cannot
       resolve. Everything else is safe. Print the verdict for each name in `TARGETS`.''',
       '''
       import ipaddress

       DNS = {
           "example.com": "93.184.216.34",
           "internal-admin.corp.test": "10.0.0.9",
           "metadata.cloud.test": "169.254.169.254",
           "my-own-laptop.test": "127.0.0.1",
           "nowhere.invalid": None,
       }
       TARGETS = list(DNS)

       def resolve(host):
           return DNS.get(host)

       def is_safe_target(host, resolve):
           ip = resolve(host)
           if ip is None:
               return False
           addr = ipaddress.ip_address(ip)
           return not (addr.is_loopback or addr.is_private or addr.is_link_local)

       for host in TARGETS:
           print(f"{is_safe_target(host, resolve)!s:5} {host}")
       ''',
       hints=['`ipaddress` gives you `is_loopback`, `is_private` and `is_link_local` directly; you do not need to list the ranges by hand.', 'A name that will not resolve at all is not safe either: treat `None` as a rejection, not as "nothing to check".'],
       why='''In Python, `is_private` is true for 169.254.169.254 and for 127.0.0.1, and for the IPv4-mapped forms of those addresses and of a private address such as `::ffff:10.0.0.1`. A validator that must also refuse 100.64.0.0/10 and multicast, including when those addresses arrive IPv4-mapped, needs those checks as well. This exercise still asks for loopback, private and link-local explicitly rather than trusting one flag to mean "every bad range".''',
       starter='''
       import ipaddress

       DNS = {
           "example.com": "93.184.216.34",
           "internal-admin.corp.test": "10.0.0.9",
           "metadata.cloud.test": "169.254.169.254",
           "my-own-laptop.test": "127.0.0.1",
           "nowhere.invalid": None,
       }
       TARGETS = list(DNS)

       def resolve(host):
           return DNS.get(host)

       def is_safe_target(host, resolve):
           return True

       for host in TARGETS:
           print(f"{is_safe_target(host, resolve)!s:5} {host}")
       ''',
       check='''
       assert is_safe_target("example.com", resolve) is True
       assert is_safe_target("internal-admin.corp.test", resolve) is False
       assert is_safe_target("metadata.cloud.test", resolve) is False, "link-local, including the cloud metadata address, must be rejected"
       assert is_safe_target("my-own-laptop.test", resolve) is False
       assert is_safe_target("nowhere.invalid", resolve) is False
       lines = out.strip().split("\\n")
       assert lines[0] == "True  example.com", lines
       '''),
    EX('hack-web-ex-mass-assignment', 'Only update what should be updatable', 'py',
       '''Write `safe_update(current, patch, allowed_fields)`, returning a **new** dictionary: a copy of `current` with only the keys in `patch` that are also in `allowed_fields` applied. Any key in `patch` that is not in `allowed_fields` must be ignored, not merely warned about. Print the result for the
       example below.''',
       '''
       CURRENT = {"id": 501, "display_name": "alice", "email": "alice@lab.test", "is_admin": False}
       PATCH   = {"display_name": "Alice B.", "is_admin": True, "id": 999}
       ALLOWED = {"display_name", "email"}

       def safe_update(current, patch, allowed_fields):
           updated = dict(current)
           for key, value in patch.items():
               if key in allowed_fields:
                   updated[key] = value
           return updated

       print(safe_update(CURRENT, PATCH, ALLOWED))
       ''',
       hints=['Start from a copy of `current`, never from `patch`: that way a field that is not mentioned in `patch` keeps its old value, and a field that is not allowed never gets the chance to overwrite anything.', '`dict(current)` makes a shallow copy.'],
       why='''`PATCH` tries to escalate privilege (`is_admin`) and overwrite the primary key (`id`) in the same request that legitimately wants to change a display name. The fix is not to detect and reject the bad fields specifically (a blocklist, with the same weaknesses as the SQL injection detector earlier
       in this chapter); it is to only ever apply fields you explicitly decided are updatable, so a new dangerous field added to a model later is safe by default instead of unsafe by default.''',
       starter='''
       CURRENT = {"id": 501, "display_name": "alice", "email": "alice@lab.test", "is_admin": False}
       PATCH   = {"display_name": "Alice B.", "is_admin": True, "id": 999}
       ALLOWED = {"display_name", "email"}

       def safe_update(current, patch, allowed_fields):
           return dict(current)

       print(safe_update(CURRENT, PATCH, ALLOWED))
       ''',
       check='''
       result = safe_update(CURRENT, PATCH, ALLOWED)
       assert result == {"id": 501, "display_name": "Alice B.", "email": "alice@lab.test", "is_admin": False}, result
       assert result is not CURRENT, "return a new dict; do not mutate the original"
       assert CURRENT == {"id": 501, "display_name": "alice", "email": "alice@lab.test", "is_admin": False}, "the original must be untouched"
       '''),
    EX('hack-web-ex-upload', 'Flag an upload that is more than it claims', 'py',
       '''Write `review_upload(name, data)` for an avatar upload that only accepts PNG. Return a list of reasons to reject (an empty list means accept): `"extension"` unless the name ends in `.png` (any case) and has no other dot-separated part such as `.php`; `"signature"` unless the data starts with the PNG signature; `"trailing data"` if there are bytes after the end of the `IEND` chunk;
       `"zip"` if a ZIP end record (`PK\\x05\\x06`) appears anywhere; `"code"` if `<?php` or `<script` appears anywhere (any case). Print the result for each sample.''',
       '''
       import struct, zlib

       def chunk(t, body):
           return struct.pack(">I", len(body)) + t + body + struct.pack(">I", zlib.crc32(t + body))

       PNG = (b"\\x89PNG\\r\\n\\x1a\\n" + chunk(b"IHDR", bytes.fromhex("0000000d000000070100000000"))
              + chunk(b"IDAT", bytes.fromhex("78da63f8ff8361e60986553b1866ad60d805442780220071040ad8")) + chunk(b"IEND", b""))
       SAMPLES = [
           ("avatar.png", PNG),
           ("avatar.php.png", PNG),
           ("avatar.png", b"GIF89a<?php system($_GET['c']); ?>"),
           ("avatar.PNG", PNG + b"PK\\x05\\x06" + bytes(18)),
           ("avatar.png", PNG + b"<SCRIPT>alert(1)</SCRIPT>"),
       ]

       def review_upload(name, data):
           reasons = []
           parts = name.lower().split(".")
           if len(parts) != 2 or parts[1] != "png":
               reasons.append("extension")
           if not data.startswith(b"\\x89PNG\\r\\n\\x1a\\n"):
               reasons.append("signature")
           else:
               end = data.find(b"IEND")
               if end >= 0 and len(data) > end + 8:            # 4 bytes of type, 4 of CRC
                   reasons.append("trailing data")
           if b"PK\\x05\\x06" in data:
               reasons.append("zip")
           low = data.lower()
           if b"<?php" in low or b"<script" in low:
               reasons.append("code")
           return reasons

       for name, data in SAMPLES:
           print(name, review_upload(name, data))
       ''',
       hints=['`name.lower().split(".")` gives the parts; a clean name has exactly two.', 'The `IEND` chunk is its type (4 bytes) followed by its CRC (4 bytes); anything after that is trailing data.', 'Lower-case the data once with `data.lower()` before looking for `<?php` and `<script`.'],
       why='''This is a *review*, not a fix: a determined polyglot can hide code inside a chunk where these checks will not see it. It is useful as a tripwire and for triage, but the defence is still re-encoding the image, so that whatever this function missed is discarded rather than stored.''',
       starter='''
       import struct, zlib

       def chunk(t, body):
           return struct.pack(">I", len(body)) + t + body + struct.pack(">I", zlib.crc32(t + body))

       PNG = (b"\\x89PNG\\r\\n\\x1a\\n" + chunk(b"IHDR", bytes.fromhex("0000000d000000070100000000"))
              + chunk(b"IDAT", bytes.fromhex("78da63f8ff8361e60986553b1866ad60d805442780220071040ad8")) + chunk(b"IEND", b""))
       SAMPLES = [
           ("avatar.png", PNG),
           ("avatar.php.png", PNG),
           ("avatar.png", b"GIF89a<?php system($_GET['c']); ?>"),
           ("avatar.PNG", PNG + b"PK\\x05\\x06" + bytes(18)),
           ("avatar.png", PNG + b"<SCRIPT>alert(1)</SCRIPT>"),
       ]

       def review_upload(name, data):
           return []

       for name, data in SAMPLES:
           print(name, review_upload(name, data))
       ''',
       check='''
       assert review_upload("avatar.png", PNG) == [], "A clean PNG should be accepted"
       assert review_upload("a.php.png", PNG) == ["extension"], "A second extension must be rejected"
       assert review_upload("a.png", b"GIF89a<?php x ?>") == ["signature", "code"]
       assert review_upload("A.PNG", PNG + b"PK\\x05\\x06" + bytes(18)) == ["trailing data", "zip"]
       assert review_upload("a.png", PNG + b"<SCRIPT>") == ["trailing data", "code"], "Search for code without regard to case"
       assert review_upload("png", PNG) == ["extension"], "A name with no extension is rejected"
       '''),
    EX('hack-web-ex-headers', 'Read your own lab\'s security headers', 'terminal',
       '''Against the Juice Shop container from [Rules, Law and Your Lab](#hack-rules) (or any site you own), print the response headers for the home page, and then just the lines containing `content-security-policy`, `x-frame-options` or `strict-transport-security`, case-insensitively.''',
       '''curl -sI http://127.0.0.1:3000/ | tee /tmp/headers.txt
grep -iE 'content-security-policy|x-frame-options|strict-transport-security' /tmp/headers.txt || echo "none of the three were present"''',
       hints=['`curl -I` fetches headers only, with no body.', '`grep -i` is case-insensitive; headers are not reliably capitalised the same way by every server.'],
       why='''A missing header is not a vulnerability by itself, but it removes a layer of defence-in-depth that costs the application nothing to add. Checking for it takes one command, which is why it belongs in every quick assessment even when the real finding lies elsewhere.'''),
    CHECK('hack-web-checkpoint', 'Web and API checkpoint',
          Q('What makes a parameterised query immune to the classic SQL injection shown in this chapter?',
            [('It encrypts the query', False), ('The query text is fixed and sent once; user input is bound as data afterwards and can never change the query\'s structure', True), ('It runs faster', False), ('It blocks all special characters automatically', False)],
            'A blocklist tries to recognise dangerous input; a parameterised query removes the mechanism entirely, because the database never re-parses the bound value as part of the query text.'),
          Q('A site has a reflected XSS bug and otherwise solid anti-CSRF tokens. What is the practical result?',
            [('CSRF is still fully prevented', False), ('XSS lets an attacker\'s script read the page\'s own token and attach it to a forged request, defeating the CSRF defence', True), ('XSS and CSRF cannot occur on the same site', False), ('Only the CSRF defence is affected, not the cookie', False)],
            'A script running inside the real, logged-in page can do anything the page\'s own JavaScript could do, including reading an anti-CSRF token meant to be a secret from outsiders.'),
          Q('Changing `/orders/1043` to `/orders/1044` in a logged-in session returns a different customer\'s order. What is this called, and what is missing?',
            [('SSRF; a missing network control', False), ('IDOR/BOLA; a missing server-side object-level authorisation check', True), ('CSRF; a missing token', False), ('Mass assignment; a missing allow-list', False)],
            'The server checked that the user was logged in, but not that the logged-in user owns the specific resource being requested. That per-object check is what IDOR/BOLA testing looks for.'),
          Q('In Python, what does `is_private` cover when you validate an SSRF target?',
            [('They mean the same thing in every library', False), ('It is true for 169.254.169.254, for 127.0.0.1 and for IPv4-mapped private, loopback and link-local addresses; 100.64.0.0/10 and multicast still need their own checks', True), ('It is true only for RFC 1918 ranges, so link-local must be checked separately', False), ('is_private is false for 127.0.0.1', False)],
            'In Python, `is_private` is true for 169.254.169.254 and for 127.0.0.1, and for the IPv4-mapped forms of those addresses and of a private address. A validator that must also refuse 100.64.0.0/10 and multicast, including when those addresses arrive IPv4-mapped, needs those checks as well.'),
          Q('An endpoint accepts a JSON body and applies every field it contains to a user record. What is the risk, and the fix?',
            [('None, as long as the user is authenticated', False), ('Mass assignment; restrict updates to an explicit allow-list of fields, enforced on the server', True), ('SQL injection; escape the JSON', False), ('CSRF; add a token', False),],
            'Blindly applying a request body lets a client set fields it was never meant to touch, such as a role or admin flag. The server must decide which fields are updatable, not infer it from what the client happened to send.')),
    PROJECT('hack-web-pr-assess', 'A manual web assessment of your own lab target', 'intermediate', 90,
            ['parameterised queries', 'access control testing', 'SSRF validation', 'API testing', 'an intercepting proxy'],
            P('''Assess the OWASP Juice Shop instance from [Rules, Law and Your Lab](#hack-rules) by hand. It is deliberately vulnerable and built for exactly this; do not point any of this at a site you do not own.'''),
            H3('1. Map it'),
            P('''Browse the application through an intercepting proxy (Burp Suite Community, OWASP ZAP, or `mitmproxy`) and build a list of every endpoint you see called, with its method and parameters.'''),
            H3('2. Access control'),
            P('''Log in as one account, note the IDs that appear in requests (orders, baskets, reviews), and try each with a different account\'s session. Record every case where you see data that should not be visible.'''),
            H3('3. Injection points'),
            P('''For every text field and query parameter, try one harmless probe (a stray quote, an obviously different value) and note which responses change shape, return a database error, or behave unexpectedly, which is where a deeper, authorised test would focus.'''),
            H3('4. Headers and configuration'),
            P('''Run the header check from this chapter against every distinct response type (HTML page, JSON API, static asset) and note what is missing.'''),
            H3('5. Write it up'),
            P('''One table: finding, evidence (the request and response, redacted of anything you should not keep), impact, and fix, ranked by what you would ask the owner to address first.''')),
    H2("See it for real: the headers that defend a site", "real"),
    P("A site's defences against the attacks in this chapter are visible in its response headers."),
    SH("curl -sI https://github.com | grep -iE \"^(strict-transport|content-security|x-frame|x-content-type|referrer-policy|permissions-policy|set-cookie)\""),
    P("Each line is one defence: HSTS (stay on HTTPS), CSP (which scripts may run), `X-Frame-Options` (clickjacking), `nosniff` and the cookie flags. Try a few sites and notice which are missing. In the browser, the **Network** and **Console** tabs show CSP violations as they happen."),
    CALLOUT("warn", "Your own systems only", "Everything here only reads. Run it on your own Mac, your own network or a lab target you built, never on a system you do not have written permission to test."),

    H2('Key terms and what comes next', 'next'),
    P('''Next: [Privilege Escalation: Machines, Containers and Cloud](#hack-priv). Every attack so far answered "how do I get access"; the next chapter answers the question that follows it: once you have some access, what can you reach from there, and what should never have been reachable in the first place.'''),
]

terms = [
    ('SQL injection', 'user input that changes the structure of a database query because data and query text were never kept apart'),
    ('parameterised query / prepared statement', 'a query sent as fixed text with values bound separately, so input can never alter the query\'s structure'),
    ('IDOR', 'insecure direct object reference: a resource named by an ID that the server serves without checking the caller owns it'),
    ('BOLA', 'broken object-level authorisation: the API-specific name for the same weakness as IDOR'),
    ('SSRF', 'server-side request forgery: tricking a server into fetching a URL the attacker could not reach directly'),
    ('instance metadata endpoint', 'a cloud provider\'s internal address (often 169.254.169.254) that returns credentials for the server\'s own role'),
    ('DNS rebinding', 'answering a validator\'s lookup and the real connection\'s lookup differently, so a safety check approves a target it never actually connects to'),
    ('mass assignment', 'blindly applying every field of a request body to a stored object instead of an explicit allow-list'),
    ('excessive data exposure', 'returning more of an internal object than the caller is entitled to see'),
    ('intercepting proxy', 'a tool (Burp Suite, OWASP ZAP, mitmproxy) that sits between your browser and a target so requests can be seen and replayed with changes'),
]

CHAPTER = chapter('hack-web', 'Web and API Attacks',
                  'SQL injection as text, not magic, a short return to XSS and CSRF from the attacker\'s side, IDOR and BOLA, server-side request forgery and DNS rebinding, and mass assignment and other API weaknesses',
                  'hack-spoof', 120,
                  ['Explain SQL injection as a confusion between data and structure, and why parameterised queries remove it rather than filter it',
                   'Look for the places where a page prints unescaped input, and say why one XSS bug undoes a site\'s CSRF protection',
                   'Find IDOR/BOLA findings by comparing who is asking against who should be allowed, and state the server-side fix',
                   'Validate a fetch target against private, loopback and link-local ranges, and explain how DNS rebinding defeats a check-then-fetch design',
                   'Recognise mass assignment, excessive data exposure and missing rate limits as API-shaped versions of access-control and guessing problems already covered'],
                  blocks, terms, level='intermediate', part='hack', file='43h-09-web.gm',
                  needs=['sql', 'sec-web', 'sec-access'],
                  summary=[
                      'SQL injection is data that changes the structure of a query. A parameterised query keeps the text and the values apart.',
                      'One unescaped place on a page can undo a site’s CSRF tokens. IDOR and BOLA are a missing check that the logged-in user owns the named resource.',
                      'SSRF makes the server fetch an address the attacker could not reach. Judge the resolved address, not the name, and connect to that address.',
                      'Mass assignment, excessive data exposure and missing rate limits are API-shaped versions of the same trust mistakes.',
                      'Two servers that disagree about where a request ends can leave leftover bytes for the next visitor. That is HTTP request smuggling.',
                  ])
