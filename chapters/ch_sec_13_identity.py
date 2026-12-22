from more import *

blocks = [
    P('Who are you? May you do this? Two questions, asked thousands of times a day by every system, and most break-ins are a wrong answer to one of them. The first is **authentication**, the second **authorisation**. This chapter goes from the code in your authenticator app to passkeys, then to tickets and tokens that let one login open many doors, and ends with the question that programs forget most often: is this record really yours?'),
    H2('Prove it: know, have, are', 'factors'),
    TABLE(['Factor', 'Example', 'How it is stolen'], [
        ['Something you know', 'password, PIN', 'guessed, reused from a leak, typed into a false page'],
        ['Something you have', 'phone, security key', 'taken, or its code is talked out of you'],
        ['Something you are', 'fingerprint, face', 'rarely, but you cannot change it afterwards'],
    ]),
    P('Two factors of **different** kinds are much stronger than two of the same kind. A password and a security question are both things you know, and both are written in the same stolen list. How passwords are stored, and why slowness helps, is in [Hashing and MACs](#crypto-hashing/passwords).'),
    H2('The six digits', 'totp'),
    P('Your authenticator app shows a new code every thirty seconds, without any connection. The server shows the same one. They share a secret, the one hidden in the QR code you scanned, and both have a clock. The code is a keyed hash of the current half-minute, cut down to six digits.'),
    LAB('totp', 'Move the time and watch the code change at the half-minute. Then change one character of the secret.'),
    RUN('''
    import base64, hashlib, hmac, struct

    def totp(secret, now, step=30, digits=6):
        key = base64.b32decode(secret)
        counter = struct.pack(">Q", now // step)
        mac = hmac.new(key, counter, hashlib.sha1).digest()
        at = mac[-1] & 15                                             # the last byte says where to cut
        number = struct.unpack(">I", mac[at:at + 4])[0] & 0x7FFFFFFF
        return str(number % 10 ** digits).zfill(digits)

    secret = base64.b32encode(b"12345678901234567890").decode()       # the test secret from RFC 6238
    for now in [59, 1111111109, 1234567890]:
        print(now, totp(secret, now, digits=8), totp(secret, now))
    '''),
    P('The eight-digit numbers are the test values printed in RFC 6238. Two weaknesses follow from the construction. The server has to store the secret, so whoever steals its database can make codes. And the code works for whoever types it first. A false login page simply asks for it and passes it on within the thirty seconds.'),
    H2('Passkeys: nothing to hand over', 'passkeys'),
    P('A **passkey** is a pair of keys made for one website. The private one never leaves your device. To log in, the site sends a random number, and your device signs it, together with **the address of the page it is really on**. The site checks the signature with the public key.'),
    LAB('webauthn', 'Register, log in, then try the same on the copied site. The person is fooled. The browser is not, because the address is part of what is signed.'),
    P('There is nothing you could type into the wrong page, and nothing worth stealing from the server’s database. This is why passkeys are called phishing-resistant. The weak spot moves to recovery: a site that lets you in with an e-mail after “I lost my device” is as strong as that mailbox.'),
    H2('One login for a whole network: Kerberos', 'kerberos'),
    P('In a company with a hundred servers nobody wants to log in a hundred times, and no server should see your password. **Kerberos** uses a trusted third party that issues tickets, like a cinema: you show your identity once at the box office and get a day pass, and with the day pass you fetch a ticket for each film.'),
    LAB('kerberos', 'Follow the tickets. The client carries them without being able to read them. Ask at each step who could open this message.'),
    P('Active Directory works this way, and its best-known attacks are attacks on tickets. If a service account has a weak password, anybody in the company can ask for a ticket to that service and guess the password at home (*Kerberoasting*). If somebody steals the key of the box office itself, they can print day passes for anyone (*golden ticket*). The answers are long random passwords for services, and guarding the domain controller like the safe it is.'),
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
    H2('Remote access: SSH', 'ssh'),
    P('SSH answers both questions in one connection. First the server proves who it is, with its host key. Then you prove who you are, with your key. Most people practise the second part and click the first away.'),
    LAB('ssh', 'Go as far as NEWKEYS, where everything becomes encrypted. Then let somebody stand in the middle and look at the warning you would get, and at the first visit, where you get none.'),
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

CHAPTER = chapter('sec-identity', 'Identity: Passkeys, Tickets, Tokens and Permissions',
                  'Prove who you are without handing over a secret, and check what you may do every single time.', 'sec-threat', 100,
                  ['Compute a one-time code and say how it is phished', 'Explain why passkeys resist phishing', 'Follow a login through OAuth and Kerberos', 'Verify a token and design permission checks'],
                  blocks, [('authentication', 'establishing who somebody is'),
                           ('authorisation', 'deciding what somebody may do'),
                           ('TOTP', 'one-time codes computed from a shared secret and the time'),
                           ('passkey', 'a key pair for one website, whose private half stays on your device'),
                           ('OAuth 2', 'a protocol for giving an application limited, revocable access'),
                           ('PKCE', 'proof that the one who redeems a login code is the one who asked for it'),
                           ('JWT', 'a signed, readable token made of three parts'),
                           ('ReBAC', 'permissions derived from relations between people and things')],
                  part='sec', file='42.05-identity.gm')
