from buildkit import *

blocks = [
    P('Two programs talk to each other in a “safe” internal network. One asks for the stock of apples, the other answers whoever asks. Then somebody plugs a small computer into a socket in the meeting room. Now a third one is asking, too. In this project both programs prove who they are, at every call, in both directions. The proof expires after an hour and is renewed by itself. There is no password that could be stolen, and no annual panic because a certificate has run out.'),
    TERM('''
    $ python3 authority.py init
    done. Give root.pem to every service. Put root.key away.
    $ python3 authority.py serve &
    $ python3 stock.py $(python3 authority.py invite stock) &
    $ python3 shop.py $(python3 authority.py invite shop)
    {"apples": 120, "asked by": "shop"}
    my certificate lives for another 60 minutes
    $ curl --cacert ca/root.pem https://localhost:9443/apples
    curl: (56) … tlsv13 alert certificate required
    '''),
    TABLE(['You need', 'Details'], [
        ['Time', 'two evenings'],
        ['Chapters', '[Digital Certificates and PKI](#crypto-pki), [TLS](#tls), [Python for Networking](#py-net); helpful: [Authorisation](#sec-access/authorisation)'],
        ['Tools', '`python3 -m pip install cryptography`'],
        ['You practise', 'issuing certificates, TLS in both directions, renewal without interruption, testing refusals'],
    ]),
    KIT('ca', 'An authority, two services and seven tests. Everything runs on your own computer.', 'Trust nobody'),
    H2('Both show their papers', 'mtls'),
    P('When you visit a website, only the server shows a certificate. You check it, and the server learns nothing about you. If both sides show one, it is called **mutual TLS**. [Digital Certificates and PKI](#crypto-pki/types) names the kinds of certificates. The code hardly changes. The server says that it insists on a certificate, and the client brings one along.'),
    SEQ('A call with papers on both sides', [('Shop', 'asks'), ('Stock', 'answers')], [
        (0, 1, 'req', 'ClientHello', 'As always: here are my abilities and half of a fresh key.'),
        (1, 0, 'data', 'certificate “stock”, signature', 'The shop checks that our authority signed it and that the name is right. The signature proves that the other side has the key.'),
        (1, 0, 'warn', 'certificate requested', 'This is new. The stock wants to see papers too, issued by our authority.'),
        (0, 1, 'data', 'certificate “shop”, signature', 'The shop shows its own and signs what has been said so far. Nobody can use a copied certificate without the key.'),
        (0, 1, 'req', 'GET /apples', 'Only now does a request reach the program, and the program knows for certain who is asking.'),
        (1, 0, 'ok', '120, asked by shop', 'Before answering it looks up whether “shop” **may** do this.'),
    ], ('ok', 'Who is it? May they?', 'TLS answers the first question. The second remains yours.')),
    SRC('ca', 'stock.py', '    def handle_one', '        self.answer(200', 'stock.py (part): who, and may they?'),
    H2('An authority of your own', 'authority'),
    P('Who issues these papers? You do. A certificate authority consists of a key and the discipline of using it correctly. We take two keys. The **root** signs only once a year and is on a USB stick in a drawer the rest of the time. The key for **daily work** signs the services. If the daily key is stolen, issue a new root. Every service needs the new root: a certificate signed with the stolen daily key still chains to the old root, so a service that still trusts the old root would go on accepting it.'),
    SRC('ca', 'authority.py', 'def certificate(', '    return builder.sign'),
    TABLE(['Field', 'Says'], [
        ['`BasicConstraints ca, path_length`', 'May this one sign others? How many levels deep? Without this field every service could play authority.'],
        ['`SubjectAlternativeName`', 'The names. For machines a DNS name, for services a URI such as `spiffe://home.arpa/shop`.'],
        ['`ExtendedKeyUsage`', 'What for: as a server, as a client, not for signing mail.'],
        ['`not_valid_after`', 'In an hour.'],
    ]),
    H2('Enrolment: the first certificate', 'first'),
    P('With a certificate a service gets the next certificate. But how does it get the **first**? This is the hardest question in the whole matter, and every system has to answer it. Ours is an **invitation**: a random word, valid for one service, once, for ten minutes. In a cloud the platform vouches for it (“this really is the virtual machine that I started”), in Kubernetes the cluster.'),
    SRC('ca', 'authority.py', '    def redeem', '        return cert.public_bytes', 'authority.py (part): redeem and sign'),
    CALLOUT('warn', 'Never sign wishes', 'A request for a certificate can contain anything, including “I am the authority”. That is why `sign` takes exactly one thing from it, the public key. The name comes from the invitation. One of the tests plays this out: a service that calls itself `shop` and was invited as `visitor` gets a certificate for `visitor`.'),
    H2('Renew without being noticed', 'renew'),
    P('A certificate that lives for an hour has a great advantage. An hour is the life of one certificate; a thief who still has the key and a valid certificate can ask for the next one until someone notices and runs `block`. Lists of revoked certificates, which nobody reads anyway, are unnecessary: after `block` there is no next one. The price is that renewal **must** work by itself. So the service begins when two thirds of the time are over, and has the last third for further attempts.'),
    SRC('ca', 'identity.py', '    def look_after', '                    return', 'identity.py (part)'),
    RUN('''
    # how long may the authority be out of order before a service falls silent?
    def survives(life, outage, start):
        """All times in minutes. The service tries from two thirds of the life on, then every thirtieth of the life."""
        born, now = 0.0, 0.0
        while now < 24 * 60:
            now = born + life * 2 / 3
            while start <= now < start + outage:
                now += life / 30
                if now >= born + life:
                    return False
            born = now
        return True

    for life, name in [(60, "1 hour"), (24 * 60, "1 day")]:
        for outage in [10, 19, 30, 7 * 60]:
            ok = all(survives(life, outage, s) for s in range(0, 12 * 60, 7))
            print(f"life {name:7} outage {outage:3} min: {'nobody notices' if ok else 'services stop'}")
    '''),
    P('With one hour the authority may be out of order for no longer than about a third of that time. If your authority is a small computer under the desk, a life of one day is the better choice. The number is a decision between two dangers, and now you can calculate it.'),
    P('The new certificate comes into force without a restart. The program loads it into a new TLS context, new connections use that one, and those that are open are not disturbed. A context that is in use is never loaded again, because a handshake in another thread could meet it half loaded. The key is replaced each time as well, and it never leaves the folder of the service.'),
    H2('Test the refusals', 'tests'),
    P('That the shop gets its apples is quickly tested. What matters is everything that must **not** work.'),
    TERM('''
    $ python3 -m unittest -v
    test_a_certificate_from_somebody_else ... ok
    test_an_invitation_works_once_and_not_for_ever ... ok
    test_no_certificate_no_answer ... ok
    test_renews_itself_and_dies_when_blocked ... ok
    test_secrets_are_private ... ok
    test_the_name_comes_from_the_authority_not_from_the_request ... ok
    test_the_shop_may_read_and_not_write ... ok
    '''),
    P('In the test the certificates live for three seconds. So you can watch several generations and a death without waiting for hours.'),
    EX('prca-ex-peer', 'Who is it, and may they?', 'py',
       '`cert` is what Python’s `getpeercert()` returns: a dictionary whose entry `subjectAltName` is a tuple of pairs such as `("DNS", "shop.home.arpa")` and `("URI", "spiffe://home.arpa/shop")`. Write `allowed(cert, method, rules)`. Take the name from the URI that begins exactly with `spiffe://home.arpa/` and has nothing but letters and digits after it. `rules` maps names to sets of methods. Everything unknown is refused. `cert` may be `None` or empty.',
       '''
       import re

       def allowed(cert, method, rules):
           names = [m[1] for kind, value in (cert or {}).get("subjectAltName", ()) if kind == "URI"
                    and (m := re.fullmatch(r"spiffe://home\\.arpa/([A-Za-z0-9]+)", value))]
           return len(names) == 1 and method in rules.get(names[0], set())
       ''',
       hints=['Do not look at the common name or at the DNS names.', 'What should happen if there are two matching names? Refuse.', '`re.fullmatch` prevents something from being appended.'],
       starter='def allowed(cert, method, rules):\n    for kind, value in cert["subjectAltName"]:\n        if "shop" in value:\n            return True\n    return False',
       check='''
       R = {"shop": {"GET"}, "delivery": {"GET", "PUT"}}
       san = lambda *x: {"subjectAltName": tuple(x)}
       U = lambda n: ("URI", "spiffe://home.arpa/" + n)
       assert allowed(san(("DNS", "localhost"), U("shop")), "GET", R)
       assert not allowed(san(U("shop")), "PUT", R) and allowed(san(U("delivery")), "PUT", R)
       for bad in [None, {}, san(), san(("DNS", "shop")), san(U("workshop")), san(U("shop/../delivery")), san(("URI", "spiffe://evil.example/shop")), san(("URI", "x-spiffe://home.arpa/shop")), san(("URI", "spiffe://homexarpa/shop")), san(U("shop"), U("delivery"))]:
           assert not allowed(bad, "GET", R), bad
       ''',
       why='The whole address has to match and not just its beginning, or `spiffe://home.arpa/shop/../admin` and similar inventions would come through. Exactly one name is accepted, because a certificate with two leaves open which one is meant.'),
    H2('Build it', 'build'),
    PROJECT('prca-project', 'Papers, please', 'advanced', 180, ['certificates', 'TLS', 'Python', 'zero trust'],
            H3('By hand first'), P('Issue a root and a server certificate with `openssl` alone, as in [P02](#itp-cert). Then you know what your program has to do.'),
            H3('The authority'), P('Write `certificate` and `init`. Check with `openssl verify -CAfile ca/root.pem -untrusted ca/daily.pem …` and look at every field with `openssl x509 -text`.'),
            H3('One direction, then two'), P('Let the stock answer over TLS. Then demand a certificate, and make sure that `curl` without one is refused.'),
            H3('Invitations'), P('Write `invite` and `redeem`. Try to use a word twice.'),
            H3('Renewal'), P('Set the life to ten seconds and watch. Switch the authority off. When does the service begin to complain, when does it fall silent?'),
            H3('Refusals'), P('Write a test for every sentence that begins with “nobody may”.'),
            H3('Real use'), P('Protect something of your own with it: the figures from [B09](#pr-watch), the search from [B04](#pr-search).')),
    H2('What professionals use', 'pros'),
    P('Do not run this in a company. Use it to understand what the ready-made ones do. **step-ca** is an authority for small installations and speaks the same protocol as Let’s Encrypt. **SPIRE** gives names to services in large clusters, in exactly the format used here. Istio and Linkerd put mutual TLS around programs without changing them.'),
    H2('Practice', 'practice'),
    CHECK('prca-check', 'Check your understanding',
          Q('The key of a service is copied. How long can the thief use it?', [('An hour is the life of one certificate; a thief who still has the key and a valid certificate can ask for the next one until someone notices and runs `block`', True), ('For ever', False), ('Until the list of revoked certificates is updated', False)], 'And without a valid certificate there is no renewal. If the thief renews in time, `block` helps.'),
          Q('Why does the authority ignore the name in the request?', [('Anybody can write any name into it', True), ('Names are not needed', False)], 'The name comes from the invitation or from the certificate that is still valid.'),
          Q('Both sides have shown valid certificates. What is still missing?', [('The decision whether this one may do this', True), ('A password', False)], 'Valid papers get you into the building and not into every room.')),
    H2('Key terms and what comes next', 'glossary-and-next-steps'),
    P('The [documentation of step-ca](https://smallstep.com/docs/step-ca/) and the [SPIFFE overview](https://spiffe.io/docs/latest/spiffe-about/overview/) are good next stops. The standard for certificates, [RFC 5280](https://www.rfc-editor.org/rfc/rfc5280), is worth opening at section 4.2 when a field puzzles you. Next project: [A Detective’s Desk](#pr-siem).'),
]

CHAPTER = chapter('pr-ca', 'B10: Two Services That Trust Nobody',
                  'Your own certificate authority, papers on both sides, and certificates that renew themselves every hour.', 'pr-watch', 180,
                  ['Issue certificates for services', 'Demand a certificate from both sides of a connection', 'Renew keys without interruption', 'Test what must be refused'],
                  blocks, [
                           ('enrolment', 'the first time a service receives an identity'),
                           ('SPIFFE ID', 'a name for a service in the form of a URI'),
                           ],
                  level='advanced', part='proj', file='43p-1-10-ca.gm', section=SECTION,
                  needs=['crypto-pki', 'tls', 'py-net'],
                  summary=[
                      'Mutual TLS means both sides show a certificate. The program then knows who is asking, and still has to decide whether that one may do this.',
                      'The root signs rarely and stays in a drawer. The daily key signs the services. If the daily key is stolen, issue a new root, because a certificate signed with the stolen key still chains to the old root.',
                      'An invitation is a random word, valid for one service, once, for ten minutes. The name on the certificate comes from the invitation, not from the request.',
                      'An hour is the life of one certificate. A thief who still has the key and a valid certificate can ask for the next one until someone notices and runs block.',
                      'The tests matter for everything that must not work: a foreign certificate, a reused invitation, a missing certificate, a name the service was not invited as.',
                  ])
