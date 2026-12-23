from more import *

RESET_TOKENS = '''
TOKENS = {
    "legacy-reset":  "A1B2C3",                                    # six characters, one case, no symbols
    "modern-reset":  "7fQ2kR9mP4xN1vZ8wL6tC3jH5bD0sA7e",           # 32 random-looking characters
    "sequential-id": "100045",                                    # looks random, is actually a counter
}
'''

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
    P('''[Physical Access](#hack-physical) closed the hardware half of "how do you get access". This chapter closes the human half: the account itself, independent of how it is reached. [Rules, Law and Your Lab](#hack-rules) asked you to drop password cracking from your toolkit on purpose, and that choice holds here
    too: nothing in this chapter guesses a real credential. Instead it asks a more useful question for both sides of a test: **once an account exists, what makes it hard to take over regardless of how strong its password is, and where does the design around it quietly weaken that?**'''),
    WIDGET('hkhero', ch='identity'),
    CALLOUT('deep', 'Protocol lens: a session is a temporary password, and recovery is a backdoor by design',
            '[Cookies, Tracking and Privacy](#cookies) said it plainly: a stolen session cookie works like a password that skips the prompt. Carry that one step further: **every account also has a second way in**, a password reset or account-recovery flow, built specifically for the case where the '
            'primary credential is already lost. That is a deliberate, necessary backdoor, and precisely because it is designed to work when the normal path has failed, it is tested, phished and abused far less carefully than login itself. Nearly everything below is one of these two ideas examined closely: '
            'how a session is kept alive and verified, and how a recovery path can be weaker than the door it stands next to.'),

    H2('Multi-factor authentication: which factor resists which attack', 'mfa'),
    P('''Multi-factor authentication adds a second kind of proof: something you know (a password), something you have (a phone, a hardware key), something you are (a fingerprint). The category a factor belongs to matters less in practice than **which specific attack it resists**, because the
    popular factors do not all resist the same ones, and choosing between them is a real, consequential decision rather than a checkbox.'''),
    TABLE(['Factor', 'Resists password guessing', 'Resists SIM swap', 'Resists real-time phishing', 'Resists prompt spam'], [
        ['SMS one-time code', 'yes', 'no: the code goes to whoever controls the number', 'no: a victim can be tricked into relaying it', 'n/a'],
        ['App-based TOTP code', 'yes', 'yes: not tied to a phone number', 'no: a proxying phishing site relays the code within its short validity window', 'n/a'],
        ['Push notification ("approve this login?")', 'yes', 'yes', 'partly: a basic "tap to approve" can be approved by habit', 'no, unless it requires matching a number shown on the login screen'],
        ['FIDO2 / WebAuthn hardware key or passkey', 'yes', 'yes', 'yes: the cryptographic challenge is bound to the real site\'s exact origin', 'yes'],
    ], 'What each common factor actually resists'),
    WIDGET('hkmfa'),
    P('''The last row is worth slowing down for, because it previews a lesson from later in this course. [The Modern Attack Surface](#hack-modern/oauth) shows that an OAuth redirect URI must be checked by **exact match**, never by prefix, because a string that merely starts the same way can belong to an
    entirely different host. A FIDO2/WebAuthn credential enforces that same exact-match idea cryptographically, at the browser level, for every login: the credential is bound to one real origin, so a convincing look-alike domain simply cannot produce a valid signature, no matter how good the phishing
    page looks to a human. SMS and TOTP codes have no such binding; a human reads a code and types it anywhere, including into a phishing site relaying it to the real one in real time. That single structural difference, not "more factors is always better", is why phishing-resistant MFA is treated as
    a distinct, stronger category rather than just one more option on the list.'''),
    WIDGET('hkrelay'),
    P('''"**MFA fatigue**" (or prompt bombing) is the attack that the fourth column names directly: an attacker who already has a valid password sends repeated push prompts, often at an inconvenient hour, until the account holder approves one out of habit or irritation rather than genuine consent.
    **Number matching** (the login page shows a number; the prompt is only approved by entering that same number on the phone) closes this, because approving requires reading something from the real session, not just tapping "yes".'''),
    EX('hack-identity-ex-mfa', 'Which factor would stop this login?', 'py',
       '''`ATTEMPTS` lists `(method, attack)` pairs. Using the resistance facts from the table above, write `would_stop(method, attack)` returning `True` when that factor resists that attack. Methods: `"sms"`, `"totp"`, `"push"`, `"webauthn"`. Attacks: `"password_guess"`, `"sim_swap"`, `"realtime_phish"`,
       `"prompt_spam"` (prompt_spam only applies to `"push"`; treat it as not applicable, i.e. `True`, for every other method, since the attack does not target them). Print `METHOD vs ATTACK -> RESULT` for each.''',
       '''
       RESISTS = {
           ("sms", "password_guess"): True,  ("sms", "sim_swap"): False, ("sms", "realtime_phish"): False, ("sms", "prompt_spam"): True,
           ("totp", "password_guess"): True, ("totp", "sim_swap"): True,  ("totp", "realtime_phish"): False, ("totp", "prompt_spam"): True,
           ("push", "password_guess"): True, ("push", "sim_swap"): True,  ("push", "realtime_phish"): True,  ("push", "prompt_spam"): False,
           ("webauthn", "password_guess"): True, ("webauthn", "sim_swap"): True, ("webauthn", "realtime_phish"): True, ("webauthn", "prompt_spam"): True,
       }

       ATTEMPTS = [("sms", "sim_swap"), ("totp", "realtime_phish"), ("push", "prompt_spam"), ("webauthn", "realtime_phish")]

       def would_stop(method, attack):
           return RESISTS[(method, attack)]

       for method, attack in ATTEMPTS:
           print(f"{method} vs {attack} -> {would_stop(method, attack)}")
       ''',
       hints=['A dictionary keyed by `(method, attack)` is the direct translation of the table into code.', 'Push without number matching is exactly the one gap in the table: it resists everything except the attack built specifically to exploit a plain approve-button.'],
       why='''`webauthn` is the only method that comes back `True` for every attack in `ATTEMPTS`, which is the entire point of calling it phishing-resistant rather than just "another factor": its defence does not depend on a human correctly judging a page, a phone number staying in the right hands,
       or noticing a flood of prompts. Every other method has at least one gap a sufficiently motivated attacker can aim at directly.''',
       starter='''
       RESISTS = {
           ("sms", "password_guess"): True,  ("sms", "sim_swap"): False, ("sms", "realtime_phish"): False, ("sms", "prompt_spam"): True,
           ("totp", "password_guess"): True, ("totp", "sim_swap"): True,  ("totp", "realtime_phish"): False, ("totp", "prompt_spam"): True,
           ("push", "password_guess"): True, ("push", "sim_swap"): True,  ("push", "realtime_phish"): True,  ("push", "prompt_spam"): False,
           ("webauthn", "password_guess"): True, ("webauthn", "sim_swap"): True, ("webauthn", "realtime_phish"): True, ("webauthn", "prompt_spam"): True,
       }

       ATTEMPTS = [("sms", "sim_swap"), ("totp", "realtime_phish"), ("push", "prompt_spam"), ("webauthn", "realtime_phish")]

       def would_stop(method, attack):
           return True

       for method, attack in ATTEMPTS:
           print(f"{method} vs {attack} -> {would_stop(method, attack)}")
       ''',
       check='''
       assert would_stop("sms", "sim_swap") is False
       assert would_stop("webauthn", "realtime_phish") is True
       out_lines = out.strip().split("\\n")
       assert out_lines == ["sms vs sim_swap -> False", "totp vs realtime_phish -> False", "push vs prompt_spam -> False", "webauthn vs realtime_phish -> True"], out_lines
       '''),

    H2('Account recovery: the door built for when the main one fails', 'recovery'),
    P('''A login form is usually reviewed carefully. The "forgot your password?" flow next to it is frequently an afterthought, and that asymmetry is exactly where testers look. Three concrete weaknesses cover most of what is found in practice.'''),
    TABLE(['Weakness', 'What it looks like', 'Fix'], [
        ['**Account enumeration**', 'login says "incorrect password" for a real account but "no such account" for a fake one, confirming which emails are registered before an attacker tries anything else', 'one identical message for both cases, on login and on password reset alike'],
        ['**Weak reset tokens**', 'a token that is short, predictable, or reused, instead of long, random and single-use', 'a high-entropy token generated fresh per request, invalidated after one use or a short expiry'],
        ['**Unverified recovery channel changes**', 'an attacker who briefly controls a session can add their own email or phone as a recovery method with no re-confirmation of the account owner\'s identity', 'require re-authentication, and a confirmation sent to the **old** channel, before adding a new one'],
    ], 'Recovery-flow weaknesses'),
    WIDGET('hkrecovery'),
    P('''The second row reuses a tool you already have. [OSINT and Passive Reconnaissance](#hack-osint) measured **entropy** to decide whether a string found in a code repository looked like a real secret or an ordinary word. The identical measurement answers a different, equally defensive question here: *if I were
    issuing this reset token, would it be guessable?*'''),
    RUN(RESET_TOKENS.strip() + '''

import math
from collections import Counter

def entropy(s):
    counts = Counter(s)
    return -sum(c / len(s) * math.log2(c / len(s)) for c in counts.values())

for name, token in TOKENS.items():
    bits = entropy(token) * len(token)
    print(f"{name:14} {len(token):3} chars, ~{bits:5.1f} bits total   {token}")
'''),
    P('''`sequential-id` is the instructive one: its **per-character** entropy is low because digits repeat the same small alphabet, but the more important flaw does not show up in the entropy number at all. A six-digit counter is not merely short; it is **predictable**, because the next token
    issued is one more than the last. Entropy measures randomness within a fixed alphabet and length; it says nothing about whether the generation process itself is random, which is exactly why a security review reads the code that produces a token, and treats a raw entropy number as one input to
    that judgement rather than the whole answer.'''),
    EX('hack-identity-ex-tokens', 'Audit a reset-token scheme, not a real token', 'py',
       '''Write `assess(name, token)`, returning `"adequate"` when the token is at least 20 characters **and** has at least 3.5 bits of entropy per character; otherwise `"weak"`. Then write `likely_sequential(samples)`, which takes a list of tokens **issued in order** and returns `True` when every
       consecutive pair differs by exactly 1 when read as integers (a dead giveaway of a counter, regardless of entropy). Print the assessment for each entry in `TOKENS`, then whether `SEQUENCE` looks sequential.''',
       RESET_TOKENS.strip() + '''

import math
from collections import Counter

SEQUENCE = ["100045", "100046", "100047"]

def entropy(s):
    return -sum(c / len(s) * math.log2(c / len(s)) for c in Counter(s).values())

def assess(name, token):
    return "adequate" if len(token) >= 20 and entropy(token) >= 3.5 else "weak"

def likely_sequential(samples):
    nums = [int(s) for s in samples]
    return all(b - a == 1 for a, b in zip(nums, nums[1:]))

for name, token in TOKENS.items():
    print(name, assess(name, token))
print("SEQUENCE sequential:", likely_sequential(SEQUENCE))
''',
       hints=['Reuse the entropy function from OSINT and Passive Reconnaissance, unchanged.', '`zip(nums, nums[1:])` pairs each token with the one issued right after it.'],
       why='''`modern-reset` passes on both length and entropy; `legacy-reset` fails on both; `sequential-id` could pass a naive entropy-only check (digits still vary) and still be the worst token of the three, which is the entire reason the second function exists: a counter is predictable in a way
       entropy alone cannot see, because entropy only looks at one token at a time, never at the relationship between tokens issued in sequence.''',
       starter=RESET_TOKENS.strip() + '''

import math
from collections import Counter

SEQUENCE = ["100045", "100046", "100047"]

def entropy(s):
    return -sum(c / len(s) * math.log2(c / len(s)) for c in Counter(s).values())

def assess(name, token):
    return "weak"

def likely_sequential(samples):
    return False

for name, token in TOKENS.items():
    print(name, assess(name, token))
print("SEQUENCE sequential:", likely_sequential(SEQUENCE))
''',
       check='''
       assert assess("modern-reset", TOKENS["modern-reset"]) == "adequate"
       assert assess("legacy-reset", TOKENS["legacy-reset"]) == "weak"
       assert likely_sequential(SEQUENCE) is True
       assert likely_sequential(["5", "9", "14"]) is False
       lines = out.strip().split("\\n")
       assert lines[-1] == "SEQUENCE sequential: True", lines
       '''),

    H2('Phishing, read from the receiving end', 'phishing'),
    P('''[OSINT and Passive Reconnaissance](#hack-osint) built a phishing target list from the *attacker\'s* side: names, email conventions, the technology a company advertises. This section is the same subject from the other side of the inbox: what makes a message recognisable as a forgery, stated as a short,
    checkable list rather than a feeling.'''),
    UL('**The visible sender name and the actual address disagree.** "IT Support" displayed over `support-noreply@mail-secure-alerts.net` is a mismatch worth reading past the friendly name for.',
       '**The link text and the real destination disagree.** This is the same exact-match lesson again: a displayed `https://app.lab.test/reset` that actually points to `https://app.lab.test.attacker.example/reset` fails because the real host is not `app.lab.test`, it merely starts with text that looks like it.',
       '**Urgency and consequence are stacked together.** "Act within 2 hours or your account will be suspended" exists to make a careful second look feel too slow to afford.',
       '**The request is one a legitimate recovery flow would not need to make.** A real password reset never asks you to read a code back over the phone to a stranger who called you; that is the exact shape of a real-time MFA relay attack from earlier in this chapter, run against a human instead of a browser.'),
    WIDGET('hkphish'),
    EX('hack-identity-ex-phish', 'Flag the mismatch, not the vibe', 'py',
       '''`MESSAGES` lists dicts with `display_name`, `from_domain`, `link_text` (a URL as shown) and `link_href` (where it really goes). Write `flags(msg)`, returning a sorted list of short strings: `"domain-mismatch"` when the host in `link_href` is not exactly the host shown in `link_text`
       (compare the host portion only, ignoring the path); `"display-name-mismatch"` when `display_name` contains a company or product word (`"Lab"`, `"Support"`, `"Bank"`) but `from_domain` is unrelated to `lab.test`. Use a simple helper `host_of(url)` that takes everything between `https://` and
       the next `/`. Print each message\'s flags.''',
       '''
       MESSAGES = [
           {"display_name": "Lab Support", "from_domain": "lab.test",
            "link_text": "https://app.lab.test/reset", "link_href": "https://app.lab.test/reset?token=abc"},
           {"display_name": "Lab Support", "from_domain": "mail-secure-alerts.net",
            "link_text": "https://app.lab.test/reset", "link_href": "https://app.lab.test.attacker.example/reset"},
       ]

       def host_of(url):
           return url.split("://", 1)[1].split("/", 1)[0]

       def flags(msg):
           out = []
           if host_of(msg["link_href"]) != host_of(msg["link_text"]):
               out.append("domain-mismatch")
           if any(w in msg["display_name"] for w in ("Lab", "Support", "Bank")) and "lab.test" not in msg["from_domain"]:
               out.append("display-name-mismatch")
           return sorted(out)

       for msg in MESSAGES:
           print(msg["display_name"], "->", flags(msg))
       ''',
       hints=['`host_of` should ignore the query string and path entirely, since a mismatch in those is normal and expected.', 'The first message\'s `link_href` adds a query string but keeps the same host: that must not count as a mismatch.'],
       why='''The first message is a deliberately clean negative case: its link adds a `?token=` parameter, which is completely normal, and `host_of` correctly ignores it. The second message\'s `link_href` host is `app.lab.test.attacker.example`, which **contains** the real host as a prefix but is not
       equal to it, exactly the "contains versus exact match" mistake this course has returned to in the scope checker, the OAuth redirect check, and now a phishing link.''',
       starter='''
       MESSAGES = [
           {"display_name": "Lab Support", "from_domain": "lab.test",
            "link_text": "https://app.lab.test/reset", "link_href": "https://app.lab.test/reset?token=abc"},
           {"display_name": "Lab Support", "from_domain": "mail-secure-alerts.net",
            "link_text": "https://app.lab.test/reset", "link_href": "https://app.lab.test.attacker.example/reset"},
       ]

       def host_of(url):
           return url.split("://", 1)[1].split("/", 1)[0]

       def flags(msg):
           return []

       for msg in MESSAGES:
           print(msg["display_name"], "->", flags(msg))
       ''',
       check='''
       assert flags(MESSAGES[0]) == [], "a query string added to the same host is not a mismatch"
       assert flags(MESSAGES[1]) == ["display-name-mismatch", "domain-mismatch"], flags(MESSAGES[1])
       assert out.strip().split("\\n") == ["Lab Support -> []", "Lab Support -> ['display-name-mismatch', 'domain-mismatch']"], repr(out)
       '''),

    H2('One login for a whole network: Kerberos', 'kerberos'),
    P('In a company with a hundred servers nobody wants to log in a hundred times, and no server should see your password. **Kerberos** uses a trusted third party that issues tickets, like a cinema: you show your identity once at the box office and get a day pass, and with the day pass you fetch a ticket for each film.'),
    LAB('kerberos', 'Follow the tickets. The client carries them without being able to read them. Ask at each step who could open this message.'),
    P('Active Directory works this way, and its best-known attacks are attacks on tickets. If a service account has a weak password, anybody in the company can ask for a ticket to that service and guess the password at home (*Kerberoasting*). If somebody steals the key of the box office itself, they can print day passes for anyone (*golden ticket*). The answers are long random passwords for services, and guarding the domain controller like the safe it is.'),
    H2('Remote access: SSH', 'ssh'),
    P('SSH answers both questions in one connection. First the server proves who it is, with its host key. Then you prove who you are, with your key. Most people practise the second part and click the first away.'),
    LAB('ssh', 'Go as far as NEWKEYS, where everything becomes encrypted. Then let somebody stand in the middle and look at the warning you would get, and at the first visit, where you get none.'),
    H2('Least privilege, at the account level', 'least-priv'),
    P('''[Defending Your Mac and Servers](#defend/audit) recommends a separate standard account for daily use and an admin account only for administration, and [The Modern Attack Surface](#hack-modern) generalises the same idea to cloud IAM as **least privilege**. The identity version of
    the rule is the same sentence again: an account should hold the smallest set of standing privileges that lets its owner do their actual job, with anything beyond that requested and granted only when needed, not kept "just in case". A **service account** (one used by an application, not a person)
    deserves the same discipline doubled: it should never be usable for an interactive login at all, because a credential nobody is watching is a credential nobody notices leaking.'''),
    H2('Practice', 'practice'),
    CHECK('hack-identity-checkpoint', 'User and identity checkpoint',
          Q('Why is app-based TOTP described as not resisting real-time phishing, even though it resists SIM swapping?',
            [('TOTP codes are always six digits', False), ('A phishing proxy can relay a human-read code to the real site within its short validity window, because the code itself is not bound to the real site', True), ('TOTP requires a phone number', False), ('TOTP codes never expire', False)],
            'SIM swapping targets the phone number a code is sent to, which TOTP has no dependency on. Real-time phishing targets the fact that a human reads and retypes the code anywhere, which TOTP does nothing to prevent.'),
          Q('What single property makes FIDO2/WebAuthn resist phishing where SMS, TOTP and basic push do not?',
            [('It uses a longer code', False), ('The cryptographic proof is bound to the exact origin of the real site, so a look-alike domain cannot produce a valid signature', True), ('It requires a fingerprint', False), ('It is newer technology', False)],
            'Binding the credential to an exact origin removes the human judgement call entirely, which is the same "exact match, not prefix" principle used to validate OAuth redirect URIs.'),
          Q('A six-digit password-reset token increments by one with every request. What does measuring its entropy miss?',
            [('Nothing; entropy alone fully assesses it', False), ('Entropy measures randomness within a fixed alphabet and length; it says nothing about whether consecutive tokens are related, which a sequential counter clearly is', True), ('Entropy only applies to passwords', False), ('Six digits is always adequate', False)],
            'A counter can have non-trivial per-character entropy while being completely predictable from one issued token to the next, which is why a scheme is audited by reading how tokens are generated, not only by scoring one in isolation.'),
          Q('An application keeps the same session ID before and after a user logs in. What attack does this enable?',
            [('CSRF', False), ('Session fixation: an attacker who already knows that ID can hand it to a victim and inherit the authenticated session once the victim logs in through it', True), ('SQL injection', False), ('DNS tunnelling', False)],
            'Fixation plants a known identifier before authentication; failing to issue a fresh one at login lets that planted identifier become valid once the victim signs in.'),
          Q('A phishing email\'s displayed link text is `https://app.lab.test/reset` but its real destination host is `app.lab.test.attacker.example`. What is the correct description?',
            [('A safe link, since it starts with the right domain', False), ('A mismatch: the real host only shares a prefix with the legitimate one and is not equal to it', True), ('A broken link', False), ('Irrelevant without opening it', False)],
            'The same contains-versus-exact-match mistake appears here as in a scope checker or a redirect-URI check: a string beginning with the right text can still belong to an entirely different, untrusted host.')),
    PROJECT('hack-identity-pr-review', 'Review your own accounts\' identity posture', 'intermediate', 70,
            ['MFA factor selection', 'recovery-flow review', 'session rotation', 'phishing recognition'],
            P('''Apply this chapter to accounts you actually hold. Everything here is observation of your own accounts and messages; do not attempt to test anyone else\'s.'''),
            H3('1. Inventory your MFA'),
            P('''List three accounts that matter to you (email, a password manager, one financial account) and which MFA method each uses, from this chapter\'s table. Note which, if any, offer a phishing-resistant option (a hardware key or passkey) and are not yet using it.'''),
            H3('2. Read one recovery flow carefully'),
            P('''Start (but do not complete) a password reset on one account you own. Note whether the response differs for an email you know is registered versus one you are confident is not (test with an email you also own, never someone else\'s), and how long and random the reset link\'s token looks.'''),
            H3('3. Check session rotation on a site you run or administer'),
            P('''If you run or test a web application in your own lab, log in and compare the session cookie before and after authentication, the way the exercise did. If you do not run one, use the Juice Shop container from [Rules, Law and Your Lab](#hack-rules) instead.'''),
            H3('4. Audit one real message'),
            P('''Find a genuine marketing or notification email in your own inbox (not a test, a real one) and run it through this chapter\'s checklist: sender address versus display name, link text versus real destination. Write down what you found either way, including "no mismatch, and here is why I checked".''')),
    H2("See it for real: who and what is on this Mac", "real-accounts"),
    P("See your own identity as the system does."),
    SH("id"),
    SH("dscl . -list /Users | grep -v '^_'"),
    SH("dscl . -read /Groups/admin GroupMembership"),
    SH("sudo -l"),
    SH("last | head"),
    P("Your user and groups, the people with accounts, who is an administrator, what you may run with `sudo` and the recent logins."),
    CALLOUT("warn", "Your own systems only", "Everything here only reads. Run it on your own Mac, your own network or a lab target you built, never on a system you do not have written permission to test."),

    H2('Glossary and next steps', 'glossary-and-next-steps'),
    P('Next: [The Browser’s Defences](#sec-web).'),
]

CHAPTER = chapter('sec-identity', 'Identity: Passkeys, Tickets, Tokens and Permissions',
                  'Prove who you are without handing over a secret, and check what you may do every single time.', 'sec-threat', 100,
                  ['Compute a one-time code and say how it is phished', 'Explain why passkeys resist phishing', 'Follow a login through OAuth and Kerberos', 'Verify a token and design permission checks'],
                  blocks, [('authentication', 'establishing who somebody is'),
                           ('TOTP', 'one-time codes computed from a shared secret and the time'),
                           ('passkey', 'a key pair for one website, whose private half stays on your device'),
                           ('multi-factor authentication (MFA)', 'requiring more than one kind of proof of identity to authenticate'),
                           ('phishing-resistant MFA', 'a factor, such as FIDO2/WebAuthn, whose proof is cryptographically bound to the real site\'s exact origin'),
                           ('SIM swap', 'transferring a victim\'s phone number to an attacker-controlled SIM, defeating SMS-based codes'),
                           ('MFA fatigue / prompt bombing', 'sending repeated push-approval prompts until one is approved out of habit or irritation'),
                           ('number matching', 'requiring a code shown on the real login screen to be entered in the approval prompt, defeating prompt bombing'),
                           ('account enumeration', 'learning which accounts exist from differences in a login or recovery flow\'s responses'),
                           ('service account', 'an account used by an application or automation rather than a person, which should never support interactive login')],
                  part='sec', file='42.05-identity.gm')
