from more import *

RESET_TOKENS = '''
TOKENS = {
    "legacy-reset":  "A1B2C3",                                    # six characters, one case, no symbols
    "modern-reset":  "7fQ2kR9mP4xN1vZ8wL6tC3jH5bD0sA7e",           # 32 random-looking characters
    "sequential-id": "100045",                                    # looks random, is actually a counter
}
'''

blocks = [
    P('[Network Security Fundamentals](#netsec) ended with zero trust: a firewall decides which machine may connect, and it does not know which person is sitting there. Who are you? May you do this? Two questions, asked thousands of times a day by every system, and most break-ins are a wrong answer to one of them. The first is **authentication**, the second **authorisation**. This chapter is about the first. It goes from the code in your authenticator app to passkeys and compares what each factor stops. Then it looks at the ways around a good login, a weak recovery and a well-made phishing mail, and at the tickets that let one login open many doors. The second question has the next chapter to itself: [Authorisation and Sessions](#sec-access). Nothing in this chapter guesses a real credential. It asks where the design around a login is weak.'),
    H2('Authentication factors: know, have, are', 'factors'),
    TABLE(['Factor', 'Example', 'How it is stolen'], [
        ['Something you know', 'password, PIN', 'guessed, reused from a leak, typed into a false page'],
        ['Something you have', 'phone, security key', 'taken, or its code is talked out of you'],
        ['Something you are', 'fingerprint, face', 'rarely, but you cannot change it afterwards'],
    ]),
    P('Two factors of **different** kinds are much stronger than two of the same kind. A password and a security question are both things you know, and both are written in the same stolen list. How passwords are stored, and why slowness helps, is in [Hashing and MACs](#crypto-hashing/passwords).'),
    H2('One-time codes (TOTP): the six digits', 'totp'),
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
    P('The six digits of the last section still travel through a person, and a false page can ask for them. A **passkey** is a pair of keys made for one website. The private key is created on your device and is not sent to the website; a synced passkey is copied, encrypted, to your other devices, while one on a hardware key stays on that key. To log in, the site sends a random number, and your device signs it, together with **the address of the page it is really on**. The site checks the signature with the public key.'),
    LAB('webauthn', 'Register, log in, then try the same on the copied site. The person is fooled. The browser is not, because the address is part of what is signed.'),
    P('There is nothing you could type into the wrong page, and nothing worth stealing from the server’s database. This is why passkeys are called phishing-resistant. The weak spot moves to recovery: a site that lets you in with an email after “I lost my device” is as strong as that mailbox. The site [webauthn.guide](https://webauthn.guide/) explains passkeys with a live demonstration.'),

    H2('Multi-factor authentication: which factor resists which attack', 'mfa'),
    P('''Which factor stops which attack? **Multi-factor authentication** (MFA) asks for a second proof of a different kind. The kind a factor belongs to matters less in practice than **which specific attack it resists**, because the
    popular factors do not all resist the same ones, and choosing between them is a real, consequential decision rather than a checkbox.'''),
    TABLE(['Factor', 'Resists password guessing', 'Resists SIM swap', 'Resists real-time phishing', 'Resists prompt spam'], [
        ['SMS one-time code', 'yes', 'no: the code goes to whoever controls the number', 'no: a victim can be tricked into relaying it', 'n/a'],
        ['App-based TOTP code', 'yes', 'yes: not tied to a phone number', 'no: a proxying phishing site relays the code within its short validity window', 'n/a'],
        ['Push notification ("approve this login?")', 'yes', 'yes', 'partly: a basic "tap to approve" can be approved by habit', 'no, unless it requires matching a number shown on the login screen'],
        ['FIDO2 / WebAuthn hardware key or passkey', 'yes', 'yes', 'yes: a passkey is bound to an RP ID (the site name the credential belongs to), which may be the site\'s registrable domain rather than only the exact origin host', 'yes'],
    ], 'What each common factor actually resists'),
    WIDGET('hkmfa'),
    P('''The last row is the passkey from the section above. WebAuthn and FIDO2 are the names of the standards behind it, and a hardware key works the same way. The credential is bound to the real site, so a convincing look-alike domain simply cannot produce a valid signature, no matter how good the phishing
    page looks to a human. SMS and TOTP codes have no such binding; a human reads a code and types it anywhere, including into a phishing site relaying it to the real one in real time. That single structural difference, not "more factors is always better", is why phishing-resistant MFA is treated as
    a distinct, stronger category rather than just one more option on the list.'''),
    WIDGET('hkrelay'),
    P('''"**MFA fatigue**" (or prompt bombing) is the attack that the fourth column names directly: an attacker who already has a valid password sends repeated push prompts, often at an inconvenient hour, until the account holder approves one out of habit or irritation rather than genuine consent.
    **Number matching** (the login page shows a number; the prompt is only approved by entering that same number on the phone) closes this, because approving requires reading something from the real session, not just tapping "yes".'''),
    EX('hack-identity-ex-mfa', 'Which factor would stop this login?', 'py',
       '''`ATTEMPTS` lists `(method, attack)` pairs. Using the resistance facts from the table above, write `would_stop(method, attack)` returning `True` when that factor resists that attack. The table says push resists real-time phishing only partly, so that pair is `False`: push does not fully resist it. Methods: `"sms"`, `"totp"`, `"push"`, `"webauthn"`. Attacks: `"password_guess"`, `"sim_swap"`, `"realtime_phish"`,
       `"prompt_spam"` (prompt_spam only applies to `"push"`; treat it as not applicable, i.e. `True`, for every other method, since the attack does not target them). Print `METHOD vs ATTACK -> RESULT` for each.''',
       '''
       RESISTS = {
           ("sms", "password_guess"): True,  ("sms", "sim_swap"): False, ("sms", "realtime_phish"): False, ("sms", "prompt_spam"): True,
           ("totp", "password_guess"): True, ("totp", "sim_swap"): True,  ("totp", "realtime_phish"): False, ("totp", "prompt_spam"): True,
           ("push", "password_guess"): True, ("push", "sim_swap"): True,  ("push", "realtime_phish"): False, ("push", "prompt_spam"): False,
           ("webauthn", "password_guess"): True, ("webauthn", "sim_swap"): True, ("webauthn", "realtime_phish"): True, ("webauthn", "prompt_spam"): True,
       }

       ATTEMPTS = [("sms", "sim_swap"), ("totp", "realtime_phish"), ("push", "prompt_spam"), ("webauthn", "realtime_phish")]

       def would_stop(method, attack):
           return RESISTS[(method, attack)]

       for method, attack in ATTEMPTS:
           print(f"{method} vs {attack} -> {would_stop(method, attack)}")
       ''',
       hints=['A dictionary keyed by `(method, attack)` is the direct translation of the table into code.', 'Push does not fully resist real-time phishing: a basic tap to approve can be approved by habit. It also fails prompt spam unless the prompt requires a number shown on the login screen.'],
       why='''`webauthn` is the only method that comes back `True` for every attack in `ATTEMPTS`, which is the entire point of calling it phishing-resistant rather than just "another factor": its defence does not depend on a human correctly judging a page, a phone number staying in the right hands,
       or noticing a flood of prompts. Every other method has at least one gap a sufficiently motivated attacker can aim at directly.''',
       starter='''
       RESISTS = {
           ("sms", "password_guess"): True,  ("sms", "sim_swap"): False, ("sms", "realtime_phish"): False, ("sms", "prompt_spam"): True,
           ("totp", "password_guess"): True, ("totp", "sim_swap"): True,  ("totp", "realtime_phish"): False, ("totp", "prompt_spam"): True,
           ("push", "password_guess"): True, ("push", "sim_swap"): True,  ("push", "realtime_phish"): False, ("push", "prompt_spam"): False,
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
       assert would_stop("push", "realtime_phish") is False
       out_lines = out.strip().split("\\n")
       assert out_lines == ["sms vs sim_swap -> False", "totp vs realtime_phish -> False", "push vs prompt_spam -> False", "webauthn vs realtime_phish -> True"], out_lines
       '''),

    H2('Account recovery: the door built for when the main one fails', 'recovery'),
    P('''A login form is usually reviewed carefully. The "forgot your password?" flow next to it is frequently an afterthought, and that asymmetry is exactly where testers look. Yet it is **a second way into every account**, built for the case where the password or key is already lost: a backdoor
    by design, and a necessary one. The account is only as strong as the weaker of the two doors. Three concrete weaknesses cover most of what is found in practice.'''),
    TABLE(['Weakness', 'What it looks like', 'Fix'], [
        ['**Account enumeration**', 'login says "incorrect password" for a real account but "no such account" for a fake one, confirming which emails are registered before an attacker tries anything else', 'one identical message for both cases, on login and on password reset alike'],
        ['**Weak reset tokens**', 'a token that is short, predictable, or reused, instead of long, random and single-use', 'a high-entropy token generated fresh per request, invalidated after one use or a short expiry'],
        ['**Unverified recovery channel changes**', 'an attacker who briefly controls a session can add their own email or phone as a recovery method with no re-confirmation of the account owner\'s identity', 'require re-authentication, and a confirmation sent to the **old** channel, before adding a new one'],
    ], 'Recovery-flow weaknesses'),
    WIDGET('hkrecovery'),
    P('''The second row reuses a tool you already have. [Codes: Shorter, Safer, Repairable](#codes/entropy) measured **entropy**, the average surprise in each character of a text. The identical measurement answers a defensive question here: *if I were
    issuing this reset token, would it be guessable?*'''),
    RUN(RESET_TOKENS.strip() + '''

import math
from collections import Counter

def entropy(s):
    counts = Counter(s)
    return -sum(c / len(s) * math.log2(c / len(s)) for c in counts.values())

for name, token in TOKENS.items():
    bits = entropy(token) * len(token)
    print(f"{name:14} {len(token):3} chars, ~{bits:5.1f} bits from the characters in the string   {token}")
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
       hints=['Reuse the entropy function from the program above, unchanged.', '`zip(nums, nums[1:])` pairs each token with the one issued right after it.'],
       why='''`modern-reset` passes on both length and entropy; `legacy-reset` fails on both. The printed bits describe the characters in the string. A sequential id can still be easy to guess and fails the 3.5 check. `sequential-id` is the worst token of the three, which is the entire reason the second function exists: a counter is predictable in a way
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
    P('''The other way around a good login is to ask its owner. What makes a message recognisable as a forgery? Here is the answer as a short, checkable list rather than a feeling. How an attacker collects the names and addresses for such a message comes later, in
    [OSINT and Passive Reconnaissance](#hack-osint).'''),
    UL('**The visible sender name and the actual address disagree.** "IT Support" displayed over `support-noreply@mail-secure-alerts.net` is a mismatch worth reading past the friendly name for.',
       '**The link text and the real destination disagree.** Compare the whole host, not how it begins: a displayed `https://app.lab.test/reset` that actually points to `https://app.lab.test.attacker.example/reset` fails because the real host is not `app.lab.test`, it merely starts with text that looks like it.',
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
       equal to it. A check with "contains" or "starts with" would let it through. Only the comparison of the whole host finds it.''',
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
    P('**Active Directory** is Microsoft’s directory of users, computers and services for a Windows network, and it works this way; its best-known attacks are attacks on tickets. A **service account** belongs to an application, not to a person, and should never be usable for an interactive login, because a credential nobody is watching is a credential nobody notices leaking. If such an account has a weak password, anybody in the company can ask for a ticket to that service and guess the password at home (*Kerberoasting*). If somebody steals the key of the box office itself, they can print day passes for anyone (*golden ticket*). The answers are long random passwords for services, and guarding the **domain controller** (the server that issues those tickets and holds the keys that sign them) like the safe it is.'),
    H2('Remote access: SSH', 'ssh'),
    P('SSH asks “who are you?” twice in one connection. First the server proves who it is, with its host key. Then you prove who you are, with your key. Most people practise the second part and click the first away. [Remote Access with SSH](#ssh/known-hosts) already showed the first visit and the `known_hosts` file that remembers it.'),
    LAB('ssh', 'Go as far as NEWKEYS, where everything becomes encrypted. Then let somebody stand in the middle and look at the warning you would get, and at the first visit, where you get none.'),
    H2('Practice', 'practice'),
    CHECK('hack-identity-checkpoint', 'User and identity checkpoint',
          Q('Why is app-based TOTP described as not resisting real-time phishing, even though it resists SIM swapping?',
            [('TOTP codes are always six digits', False), ('A phishing proxy can relay a human-read code to the real site within its short validity window, because the code itself is not bound to the real site', True), ('TOTP requires a phone number', False), ('TOTP codes never expire', False)],
            'SIM swapping targets the phone number a code is sent to, which TOTP has no dependency on. Real-time phishing targets the fact that a human reads and retypes the code anywhere, which TOTP does nothing to prevent.'),
          Q('What single property makes FIDO2/WebAuthn resist phishing where SMS, TOTP and basic push do not?',
            [('It uses a longer code', False), ('A passkey is bound to an RP ID, which may be the site\'s registrable domain rather than only the exact origin host, so a look-alike domain cannot produce a valid signature', True), ('It requires a fingerprint', False), ('It is newer technology', False)],
            'Binding the credential to the real site removes the human judgement call entirely. On a copied page the device usually does not even offer the key.'),
          Q('A six-digit password-reset token increments by one with every request. What does measuring its entropy miss?',
            [('Nothing; entropy alone fully assesses it', False), ('Entropy measures randomness within a fixed alphabet and length; it says nothing about whether consecutive tokens are related, which a sequential counter clearly is', True), ('Entropy only applies to passwords', False), ('Six digits is always adequate', False)],
            'A counter can have non-trivial per-character entropy while being completely predictable from one issued token to the next, which is why a scheme is audited by reading how tokens are generated, not only by scoring one in isolation.'),
          Q('A phishing email\'s displayed link text is `https://app.lab.test/reset` but its real destination host is `app.lab.test.attacker.example`. What is the correct description?',
            [('A safe link, since it starts with the right domain', False), ('A mismatch: the real host only shares a prefix with the legitimate one and is not equal to it', True), ('A broken link', False), ('Irrelevant without opening it', False)],
            'A phishing link is judged by its whole host. A string beginning with the right text can still belong to an entirely different, untrusted host.')),
    PROJECT('hack-identity-pr-review', 'Review your own accounts\' identity posture', 'intermediate', 70,
            ['MFA factor selection', 'recovery-flow review', 'session rotation', 'phishing recognition'],
            P('''Apply this chapter to accounts you actually hold. Everything here is observation of your own accounts and messages; do not attempt to test anyone else\'s.'''),
            H3('1. Inventory your MFA'),
            P('''List three accounts that matter to you (email, a password manager, one financial account) and which MFA method each uses, from this chapter\'s table. Note which, if any, offer a phishing-resistant option (a hardware key or passkey) and are not yet using it.'''),
            H3('2. Read one recovery flow carefully'),
            P('''Start (but do not complete) a password reset on one account you own. Note whether the response differs for an email you know is registered versus one you are confident is not (test with an email you also own, never someone else\'s), and how long and random the reset link\'s token looks.'''),
            H3('3. Check session rotation on a site you run or administer'),
            P('''If you run or test a web application in your own lab, log in and compare the session cookie before and after authentication. The two must differ, or an ID that somebody planted before your login becomes valid with it ([Session fixation](#sec-access/fixation), next chapter). If you do not run one, use the practice shop Juice Shop, which [Rules, Law and Your Lab](#hack-rules) introduces later: `docker run --rm -d --name juice -p 127.0.0.1:3000:3000 bkimminich/juice-shop` starts it so that only your Mac can reach it.'''),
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

    H2('Key terms and what comes next', 'glossary-and-next-steps'),
    P('The system knows who you are now. Next: [Authorisation and Sessions](#sec-access) asks what you may do.'),
]

CHAPTER = chapter('sec-identity', 'Authentication: Passwords, Passkeys and Tickets',
                  'Prove who you are without handing over a secret, and keep the way back in as strong as the front door.', 'netsec', 95,
                  ['Compute a one-time code and say how it is phished',
                   'Explain why passkeys resist phishing, and match every other factor to the attacks it does and does not resist',
                   'Audit a password-reset or token scheme for low entropy or sequential predictability without ever guessing a real credential',
                   'Judge a message by its sender address and by the whole host of its link',
                   'Follow a login through Kerberos'],
                  blocks, [('authentication', 'establishing who somebody is'),
                           ('TOTP', 'one-time codes computed from a shared secret and the time'),
                           ('passkey', 'a key pair for one website; the private key is created on your device and is not sent to the website, a synced passkey is copied encrypted to your other devices, and one on a hardware key stays on that key'),
                           ('multi-factor authentication (MFA)', 'requiring more than one kind of proof of identity to authenticate'),
                           ('phishing-resistant MFA', 'a factor, such as FIDO2/WebAuthn, whose proof is bound to an RP ID (the site name the credential belongs to), which may be the site\'s registrable domain rather than only the exact origin host'),
                           ('SIM swap', 'transferring a victim\'s phone number to an attacker-controlled SIM, defeating SMS-based codes'),
                           ('MFA fatigue / prompt bombing', 'sending repeated push-approval prompts until one is approved out of habit or irritation'),
                           ('number matching', 'requiring a code shown on the real login screen to be entered in the approval prompt, defeating prompt bombing'),
                           ('account enumeration', 'learning which accounts exist from differences in a login or recovery flow\'s responses'),
                           ('service account', 'an account used by an application or automation rather than a person, which should never support interactive login')],
                  part='sec', file='42.05-identity.gm',
                  needs=['apis', 'crypto-hashing', 'cookies'],
                  summary=[
                      'Authentication asks who you are. A password is something you know; a phone or a security key is something you have; a fingerprint is something you are.',
                      'A one-time code is a keyed hash of the current half-minute. It works for whoever types it first, so a false login page can pass it on.',
                      'A passkey signs a random number together with the address of the page. A look-alike site cannot produce that signature.',
                      'Recovery is a second door into every account. A reset token that is short, predictable or sequential is as weak as a guessed password.',
                      'Kerberos lets one login open many doors with tickets. SSH asks who you are twice: first the server, then you.',
                  ])
