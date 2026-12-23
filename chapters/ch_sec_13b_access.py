from more import *

blocks = [
    H2('“Log in with …”: OAuth and OpenID Connect', 'oauth'),
    P('A photo printing site wants your pictures from another service. The bad old way was to give it your password. **OAuth 2** gives it a limited, revocable permission instead. **OpenID Connect** adds a signed statement about who you are, which is what “Log in with …” buttons use.'),
    SEQ('Logging in with another service', [('You', 'and your browser'), ('Photo printer', 'the application'), ('Account service', 'knows your password')], [
        (0, 1, 'req', 'click “Log in with …”', 'The application makes a random secret, the **verifier**, keeps it, and computes its hash.'),
        (1, 0, 'data', 'go to the account service', 'Your browser is sent on, with the application’s ID, what it wants (`scope`), a random `state`, and the hash.'),
        (0, 2, 'req', 'log in and agree', 'You type your password at the account service and nowhere else. It shows what the application asks for.'),
        (2, 0, 'data', 'back to the application, with a code', 'A code valid for a minute and for one use. It travels through your browser, so it is not very secret.'),
        (0, 1, 'data', 'code and state', 'The application compares `state` with the one it sent. This stops others from slipping their login into your session.'),
        (1, 2, 'req', 'code + verifier', 'Now directly from server to server. A thief who saw the code does not know the verifier. This part is called **PKCE**.'),
        (2, 1, 'ok', 'access token, ID token', 'The access token opens the pictures. The ID token says who you are, and is signed.'),
    ], ('ok', 'The application never saw your password', 'It can lose only what you allowed it, and you can withdraw that without changing your password.')),
    LAB('jwt', 'Read a token: anybody can. Change a claim and see the signature fail. Then send one that says “no signature needed” to a careless server.'),
    P('Tokens are often **JWTs**: three parts, separated by dots, readable by all, forgeable by none, if the receiver does its work. It has to check five things.'),
    EX('secid-ex-jwt', 'Check a token properly', 'py',
       'Write `verify(token, key, issuer, audience, now)` for tokens signed with HS256. Return the claims as a dictionary, or raise `ValueError`. Check: three parts; the header says exactly `HS256`; the signature is right, compared with `hmac.compare_digest`; `iss` and `aud` match; `exp` lies in the future. `b64` and `unb64` are given.',
       '''
       import base64, hashlib, hmac, json

       def b64(data):
           return base64.urlsafe_b64encode(data).rstrip(b"=").decode()

       def unb64(text):
           return base64.urlsafe_b64decode(text + "=" * (-len(text) % 4))

       def verify(token, key, issuer, audience, now):
           parts = token.split(".")
           if len(parts) != 3:
               raise ValueError("not a signed token")
           head, body, signature = parts
           if json.loads(unb64(head)).get("alg") != "HS256":
               raise ValueError("wrong algorithm")
           right = hmac.new(key, f"{head}.{body}".encode(), hashlib.sha256).digest()
           if not hmac.compare_digest(right, unb64(signature)):
               raise ValueError("bad signature")
           claims = json.loads(unb64(body))
           if claims.get("iss") != issuer or claims.get("aud") != audience:
               raise ValueError("meant for somebody else")
           if claims.get("exp", 0) <= now:
               raise ValueError("expired")
           return claims
       ''',
       hints=['The algorithm is your decision, not the token’s. Never look up the method by the name in the header.', 'Check the signature before you believe any claim.', 'A token without `exp` should not be valid for ever.'],
       starter='''
       import base64, hashlib, hmac, json

       def b64(data):
           return base64.urlsafe_b64encode(data).rstrip(b"=").decode()

       def unb64(text):
           return base64.urlsafe_b64decode(text + "=" * (-len(text) % 4))

       def verify(token, key, issuer, audience, now):
           return json.loads(unb64(token.split(".")[1]))
       ''',
       check='''
       def make(claims, key=b"k", alg="HS256"):
           h, b = b64(json.dumps({"alg": alg}).encode()), b64(json.dumps(claims).encode())
           s = hmac.new(key, f"{h}.{b}".encode(), hashlib.sha256).digest() if alg == "HS256" else b""
           return f"{h}.{b}.{b64(s)}"
       good = {"iss": "accounts", "aud": "printer", "exp": 100, "sub": "dana"}
       ok = lambda t: verify(t, b"k", "accounts", "printer", 50)
       assert ok(make(good))["sub"] == "dana"
       for name, bad in {"alg none": make(good, alg="none"), "wrong key": make(good, b"x"), "expired": make({**good, "exp": 50}), "other audience": make({**good, "aud": "bank"}),
                         "other issuer": make({**good, "iss": "evil"}), "no expiry": make({"iss": "accounts", "aud": "printer"}), "two parts": "a.b"}.items():
           try:
               ok(bad)
           except ValueError:
               continue
           raise AssertionError("accepted a token with: " + name)
       ''',
       why='The algorithm is fixed by you and not taken from the token, or an attacker would choose `none`. Nothing in the claims is believed before the signature is right. And without the check of `aud`, a token for one service would open the next.'),
    P('In a real project use a maintained library and tell it which algorithm, issuer and audience to expect. The exercise shows what to look for in its settings.'),
    H3('Identity, delegated: OAuth and SSO', 'redirect-uri'),
    P('''Modern login almost never means "type a password into this one site": it means being redirected to an identity provider (Google, Microsoft, Okta, your company\'s own SSO) and coming back with a token that proves who you are. The handoff between "go there" and "come back" is itself a
    protocol with a trust question, and it is where real, repeated vulnerabilities have been found: the **redirect URI**.'''),
    P('''An OAuth client registers, in advance, which URIs it is allowed to be sent back to after login. If the identity provider checks that URI loosely, an attacker can register or control a URI that merely **starts with** an allowed value, and have authorisation codes or tokens delivered to a
    server of their own instead. The fix is the same lesson the scope checker in [Rules, Law and Your Lab](#hack-rules) taught about domain names: match **exactly**, or against an explicit, closed set, never with `startswith`.'''),
    WIDGET('hkoauth'),
    EX('hack-modern-ex-redirect', 'Validate an OAuth redirect URI correctly', 'py',
       '''Write `is_allowed(uri, registered)`, where `registered` is a set of exact redirect URIs. Return `True` only when `uri` is **exactly** one of `registered`. Then write `naive_is_allowed(uri, registered)`, which (incorrectly, for comparison) returns `True` when `uri` **starts with** any registered
       value. Print both verdicts for each URI in `ATTEMPTS`.''',
       '''
       REGISTERED = {"https://app.lab.test/auth/callback"}
       ATTEMPTS = [
           "https://app.lab.test/auth/callback",
           "https://app.lab.test/auth/callback.evil.test",
           "https://app.lab.test/auth/callback/../../steal",
           "https://evil.test/auth/callback",
       ]

       def is_allowed(uri, registered):
           return uri in registered

       def naive_is_allowed(uri, registered):
           return any(uri.startswith(r) for r in registered)

       for uri in ATTEMPTS:
           print(f"strict={is_allowed(uri, REGISTERED)!s:5} naive={naive_is_allowed(uri, REGISTERED)!s:5} {uri}")
       ''',
       hints=['`in` against a set is an exact match.', '`str.startswith` only checks a prefix, which is exactly the bug: the registered URI is a prefix of plenty of other, attacker-chosen URIs.'],
       why='''`https://app.lab.test/auth/callback.evil.test` passes the naive check because the registered URI is, character for character, a prefix of it, even though it is a completely different host once a browser parses it. This is the identical mistake as checking a scope with `"lab.test" in name`
       back in [Rules, Law and Your Lab](#hack-rules), wearing an OAuth costume. Real identity providers additionally parse the URI properly (scheme, host, path) rather than comparing raw strings at all, which closes a second family of tricks (case, encoding, trailing dots) that exact string matching alone can still miss.''',
       starter='''
       REGISTERED = {"https://app.lab.test/auth/callback"}
       ATTEMPTS = [
           "https://app.lab.test/auth/callback",
           "https://app.lab.test/auth/callback.evil.test",
           "https://app.lab.test/auth/callback/../../steal",
           "https://evil.test/auth/callback",
       ]

       def is_allowed(uri, registered):
           return False

       def naive_is_allowed(uri, registered):
           return False

       for uri in ATTEMPTS:
           print(f"strict={is_allowed(uri, REGISTERED)!s:5} naive={naive_is_allowed(uri, REGISTERED)!s:5} {uri}")
       ''',
       check='''
       assert is_allowed("https://app.lab.test/auth/callback", REGISTERED) is True
       assert is_allowed("https://app.lab.test/auth/callback.evil.test", REGISTERED) is False
       assert naive_is_allowed("https://app.lab.test/auth/callback.evil.test", REGISTERED) is True, "this is the bug naive matching has"
       assert naive_is_allowed("https://evil.test/auth/callback", REGISTERED) is False
       lines = out.strip().split("\\n")
       assert lines[1] == "strict=False naive=True  https://app.lab.test/auth/callback.evil.test", lines
       '''),
    CALLOUT('why', 'Consent phishing: the same handoff, attacked from the other side',
            'Redirect-URI validation protects the *provider\'s* side of the handoff. **Consent phishing** attacks the *user\'s* side of it: a real OAuth flow, through a real identity provider, asking a victim to grant a malicious but plausibly named third-party app permissions ("read your mail", "access your '
            'files") that look like a normal login prompt. No password or token is stolen; the user grants legitimate access to the wrong party, on purpose, because the request looked ordinary. There is no code to show for this one; the defence is entirely procedural: review what third-party apps your '
            'organisation\'s users have authorised, and treat an OAuth consent screen with the same suspicion [User and Identity Security](#hack-identity) taught for a phishing email, because it increasingly *is* one.'),
    P('''The newest holder of such tokens is not a person. An **AI agent** reads your mail or changes your calendar with whatever rights you gave it, and a text it reads on the way can talk it into something else. [AI Agents](#ai-agents/environment) shows how to limit its tools,
    and [AI Security](#ai-security/trifecta) which combination of rights is the dangerous one.'''),

    H2('And is it yours?', 'authorisation'),
    P('Dana is logged in, really is Dana, and asks for invoice 1043. The program checks the login and returns the invoice, which belongs to somebody else. This is **broken access control**, number one on the OWASP list since 2021. No library prevents it, because only you know whose invoice it is.'),
    TABLE(['Model', 'A rule looks like', 'Good for'], [
        ['Roles (RBAC)', '“support may read orders”', 'most companies, a dozen roles'],
        ['Attributes (ABAC)', '“a doctor may read records of patients on their own ward during their shift”', 'rules with conditions'],
        ['Relations (ReBAC)', '“whoever may edit a folder may edit the files in it”', 'sharing, folders, teams'],
    ]),
    RUN('''
    # relations as triples: (object, relation, subject). A subject can again be (object, relation).
    FACTS = {("folder:plans", "editor", "ari"), ("folder:plans", "viewer", ("team:crane", "member")),
             ("team:crane", "member", "leo"), ("doc:42", "parent", "folder:plans"), ("doc:42", "owner", "dana")}
    IMPLIES = {"viewer": ["editor"], "editor": ["owner"]}           # an editor may also view, an owner may also edit

    def may(user, relation, thing):
        for obj, rel, sub in FACTS:
            if obj == thing and rel == relation and (sub == user or isinstance(sub, tuple) and may(user, sub[1], sub[0])):
                return True
        if any(may(user, stronger, thing) for stronger in IMPLIES.get(relation, [])):
            return True
        return any(may(user, relation, sub) for obj, rel, sub in FACTS if obj == thing and rel == "parent")

    for user in ["dana", "ari", "leo", "kim"]:
        print(user, {r: may(user, r, "doc:42") for r in ("viewer", "editor")})
    '''),
    P('Leo may read document 42 because he is in a team that may view the folder that contains it. Three steps, and no list of names on the document itself. Google Drive and similar services work on this principle.'),
    P('Whatever the model, put the check in **one** place, let the default be no, and write a test in which every user tries every other user’s record.'),
    H2('Session fixation: stealing a seat before it is taken', 'fixation'),
    P('''[Cookies, Tracking and Privacy](#cookies) and [The DOM](#dom) covered CSRF (forging a *new* request that rides on an existing session) and XSS (stealing an existing session\'s cookie outright). **Session fixation** is a third, distinct way an account is taken over, and it needs neither: it plants a
    session identifier **before** the victim ever logs in, then waits.'''),
    P('''If an application accepts a session ID supplied by the visitor (in a URL, or a cookie set before authentication) and, critically, **keeps that same ID after login succeeds**, an attacker can hand a victim a link carrying a session ID the attacker already knows, wait for the victim to log
    in through it, and then use that same, now-authenticated ID themselves. The defence is one rule, applied without exception: **issue a brand new session identifier at every change of privilege** (anonymous to logged-in, standard user to elevated), and reject any session ID presented by the client
    that the server did not itself issue moments before.'''),
    WIDGET('hkfix'),
    EX('hack-identity-ex-fixation', 'Does this application rotate its session ID?', 'py',
       '''`FLOWS` is a list of dicts, each a full browser flow with `before_login` and `after_login` session-ID strings. Write `vulnerable(flow)`, returning `True` when the two IDs are identical (meaning the application never rotated the ID at login, which is the fixation weakness). Print each flow\'s
       label with its verdict.''',
       '''
       FLOWS = [
           {"label": "app-a", "before_login": "sid_9f2e1", "after_login": "sid_9f2e1"},
           {"label": "app-b", "before_login": "sid_7a001", "after_login": "sid_c88de"},
       ]

       def vulnerable(flow):
           return flow["before_login"] == flow["after_login"]

       for f in FLOWS:
           print(f["label"], vulnerable(f))
       ''',
       hints=['This is a direct equality check between the two fields: nothing more is needed.'],
       why='''A one-line check reflects a one-line rule: the identifier must change. Testing for this in your own application is just as simple as the check: log in, compare the session cookie before and after, and expect them to differ every time, with no exception for "convenience".''',
       starter='''
       FLOWS = [
           {"label": "app-a", "before_login": "sid_9f2e1", "after_login": "sid_9f2e1"},
           {"label": "app-b", "before_login": "sid_7a001", "after_login": "sid_c88de"},
       ]

       def vulnerable(flow):
           return False

       for f in FLOWS:
           print(f["label"], vulnerable(f))
       ''',
       check='''
       assert vulnerable(FLOWS[0]) is True
       assert vulnerable(FLOWS[1]) is False
       assert out.strip().split("\\n") == ["app-a True", "app-b False"], repr(out)
       '''),

    H2('Staying logged in', 'sessions'),
    UL('Give the session a new ID at login. Otherwise an ID that was planted before the login becomes valid with it.',
       'Put it into a cookie with `HttpOnly`, `Secure` and `SameSite=Lax`, so that scripts and foreign sites cannot use it. See [Cookies](#cookies).',
       'Short-lived tokens limit the damage of theft. Pair them with a refresh token that can be revoked and is replaced at each use.',
       'Ask again for the password or passkey before changing the address, the password or the second factor.',
       'Show people where they are logged in, with a button that ends all other sessions.'),
    H2('Practice', 'practice'),
    CHECK('secid-check', 'Check your understanding',
          Q('Why does a passkey not work on a copied login page?', [('The device signs the address it is really on', True), ('The copy looks slightly different', False), ('The passkey expires after 30 seconds', False)], 'The real site receives a signature for the wrong address and rejects it. Usually the device does not even offer the key.'),
          Q('A token’s header says `alg: none`. What should your server do?', [('Reject it, because it expects one fixed algorithm', True), ('Skip the signature check as told', False)], 'The sender of a token must not choose how it is checked.'),
          Q('A user changes `/invoice/1042` to `/invoice/1043` and sees a stranger’s invoice. What is missing?', [('Authorisation: is this invoice theirs?', True), ('Authentication: are they logged in?', False)], 'The login worked. Nobody asked the second question.'),
          Q('What does PKCE protect?', [('The code that travels through the browser', True), ('The password at the account service', False)], 'A stolen code is useless without the verifier.')),
    PROJECT('secid-project', 'Every user, every door', 'intermediate', 60, ['access control', 'testing'],
            H3('Take an application'), P('Use the practice shop from [Web and API Attacks](#hack-web), or an application of your own with at least two roles.'),
            H3('Make a table'), P('Rows are requests such as “read invoice”, “change role”. Columns are nobody, user A, user B, support, admin. Fill in what should happen.'),
            H3('Test the table'), P('Write a script that makes every request as every column and compares the result with the table. Include one request that nobody should be able to make. Keep the script: it is the test that catches the next forgotten check.')),
    H2('See it for real: look at your own tokens', 'real'),
    SH('''
    # decode the middle part of a JWT without sending it to a website
    pbpaste | cut -d. -f2 | tr '_-' '/+' | awk '{ while (length($0) % 4) $0 = $0 "="; print }' | base64 -d | jq .
    '''),
    P('Copy a token from the Network pane of your browser and run the line. Look at `exp`, `aud` and at what else the site writes into it. Never paste a real token into an online decoder: it is a key. The [OWASP cheat sheets](https://cheatsheetseries.owasp.org/) on authentication, authorisation and sessions are the best short checklists there are. The site [webauthn.guide](https://webauthn.guide/) explains passkeys with a live demonstration.'),
    H2('Glossary and next steps', 'glossary-and-next-steps'),
    P('Next: [The Browser’s Defences](#sec-web).'),
]

CHAPTER = chapter('sec-access', 'Authorisation and Sessions',
                  'Check what somebody may do every single time, and hand out access that you can take back.', 'sec-identity', 75,
                  ['Follow a login through OAuth and verify a token'],
                  blocks, [
                           ('authorisation', 'deciding what somebody may do'),
                           ('OAuth 2', 'a protocol for giving an application limited, revocable access'),
                           ('PKCE', 'proof that the one who redeems a login code is the one who asked for it'),
                           ('JWT', 'a signed, readable token made of three parts'),
                           ('ReBAC', 'permissions derived from relations between people and things'),
                           ('redirect URI', 'the address an identity provider sends a user back to after authentication; must be validated exactly, not by prefix'),
                           ('consent phishing', 'tricking a user into legitimately granting a malicious third-party app access, via a real login flow'),
                           ('session fixation', 'planting a known session identifier before a victim authenticates, then reusing it once they log in through it'),
                           ('session rotation', 'issuing a fresh session identifier whenever privilege changes, such as at login'),
                  ],
                  part='sec', file='42.055-access.gm')
