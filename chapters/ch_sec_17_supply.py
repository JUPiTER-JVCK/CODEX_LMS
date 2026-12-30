from more import *

blocks = [
    P('[Sandboxes](#sec-sandbox) asked what if the program was malicious before you installed it. You wrote 400 lines of code. Your program contains 400,000, written by people you have never met and delivered by a robot this morning. In 2020 attackers broke into the build system of a company called SolarWinds and shipped their code, correctly signed, to 18,000 customers. In 2024 a patient stranger spent two years becoming co-maintainer of `xz`, a compression tool on nearly every Linux system, and hid a back door in it. In 2025 a worm called Shai-Hulud stole the publishing keys of npm developers and used them to infect hundreds of packages. None of these attacks touched a single line written by the victims.'),
    H2('Supply chain attacks: where can it go wrong?', 'chain'),
    ASCII('''
     you ──▶ source code ──▶ build machine ──▶ package ──▶ registry ──▶ your customer
                 ▲                ▲               ▲            ▲
                 │                │               │            │
          stolen account    changed tools    stolen key    look-alike name
          bad co-author     poisoned cache                 taken-over package
                 ▲
                 └────── the same picture again, for each of your 900 dependencies
    '''),
    P('The OWASP Top 10 of 2025 gave software supply chain failures third place; the same risk has been its own category since 2013 and was sixth in 2021 as Vulnerable and Outdated Components. The defences fall into three groups: take in less, check what you take in, and prove what you ship.'),
    H2('Choosing packages: take in less, and slowly', 'less'),
    TABLE(['Attack', 'How it works', 'What helps'], [
        ['Typosquatting', '`reqeusts` instead of `requests`', 'copy names from the project’s page, look twice; install from a reviewed list, so that the lock file catches a name nobody reviewed'],
        ['Dependency confusion', 'A public package with the name of your internal one and a higher version number', 'reserve the names, tell the tool which registry each scope (a named group of packages, such as `@acme`) comes from, and never let it look up an internal name in the public registry'],
        ['Invented names', 'A language model suggests a package that does not exist, and somebody registers it', 'check that the package is old, used and linked from its source'],
        ['Hijacked maintainer', 'A real package, a new and evil version, because the publishing key or the build pipeline was taken over', 'lock files, a waiting period of some days for new versions, a look at every update and not only at new packages'],
        ['Install scripts', 'Code runs during installation, before you ever import anything', 'switch them off, allow them by name'],
    ]),
    RUN('''
    def distance(a, b):
        """Typing mistakes between two names, a swap of neighbours counts once."""
        d = [[max(i, j) if min(i, j) == 0 else 0 for j in range(len(b) + 1)] for i in range(len(a) + 1)]
        for i in range(1, len(a) + 1):
            for j in range(1, len(b) + 1):
                d[i][j] = min(d[i-1][j] + 1, d[i][j-1] + 1, d[i-1][j-1] + (a[i-1] != b[j-1]))
                if i > 1 and j > 1 and a[i-1] == b[j-2] and a[i-2] == b[j-1]:
                    d[i][j] = min(d[i][j], d[i-2][j-2] + 1)
        return d[-1][-1]

    popular = ["requests", "numpy", "pandas", "urllib3", "python-dateutil", "cryptography"]
    for wanted in ["reqeusts", "numpy", "pandas2", "dateutil", "flask-helper"]:
        near = [p for p in popular if 0 < distance(wanted, p) <= 1]
        print(f"{wanted:13}", "looks like " + near[0] if near else "ok" if wanted in popular else "unknown: look it up before installing")
    '''),
    P('The program above measures edit distance: how many single-letter changes, including a swap of two neighbours, turn one name into another. A distance of 1 is a typing mistake. `dateutil` is a real trap: the package that provides `import dateutil` is called `python-dateutil`. The name you import and the name you install are not always the same, and attackers know the list of differences.'),
    P('The version range in a `package.json` ([Node.js Fundamentals](#node/semantic-versions-and-ranges) explains `^`, `~` and the rest) is a question of security too. Every range is a promise that **whoever publishes the next matching version is trusted as much as the one you reviewed**. A wide range such as `^1.0.0` takes in the update of a hijacked maintainer automatically and silently. For anything that matters to security, name the exact version or digest.'),
    P('The lab shows five attacks on one pipeline and lets you switch on the controls that close them. The table above and the next sections explain the controls.'),
    WIDGET('hksupply'),
    H2('Lock files: write down exactly what you use', 'lock'),
    P('A **lock file** records every package, direct and indirect, with its version and the hash of its file. Installing from it gives the same bytes on every machine, or fails. The second danger is that a package may run a program of its own while it is being installed. npm 12 blocks these install scripts until you approve a package by name, and writes your approval into `package.json` under `allowScripts`. npm 11, which comes with Node 26, still runs them, so switch them off yourself:'),
    SH('''
    npm ci --ignore-scripts                               # exactly package-lock.json, no install scripts
    uv sync --locked                                      # exactly uv.lock
    python3 -m pip install --require-hashes -r requirements.txt
    '''),
    P('''The same risk appears in system installers, not only npm: `dpkg` runs a Debian package's maintainer scripts with root privileges, and Windows Installer, though MSI custom actions default to the user's privileges, may run deferred custom actions with elevated system privileges during a managed install. [File Formats](#formats/packages) opens a package to show where those actions live.'''),
    EX('secsup-ex-lock', 'Check a delivery', 'py',
       'A lock file is a dictionary `{name: (version, sha256)}`. A delivery is a list of `(name, version, data)`, with `data` as bytes. Write `problems(lock, delivery)`, which returns a sorted list of messages: `"NAME: not in lock"`, `"NAME: wrong version"`, `"NAME: hash mismatch"` or `"NAME: missing"` for what was promised and not delivered. Report only the first problem per package.',
       '''
       import hashlib

       def problems(lock, delivery):
           found, seen = [], set()
           for name, version, data in delivery:
               seen.add(name)
               if name not in lock:
                   found.append(f"{name}: not in lock")
               elif version != lock[name][0]:
                   found.append(f"{name}: wrong version")
               elif hashlib.sha256(data).hexdigest() != lock[name][1]:
                   found.append(f"{name}: hash mismatch")
           found += [f"{name}: missing" for name in lock if name not in seen]
           return sorted(found)
       ''',
       hints=['An extra package is as suspicious as a changed one.', 'Remember which names you have seen, for the last check.'],
       starter='import hashlib\n\ndef problems(lock, delivery):\n    return []',
       check='''
       h = lambda d: hashlib.sha256(d).hexdigest()
       lock = {"a": ("1.0", h(b"aa")), "b": ("2.1", h(b"bb")), "c": ("0.3", h(b"cc"))}
       assert problems(lock, [("a","1.0",b"aa"),("b","2.1",b"bb"),("c","0.3",b"cc")]) == []
       assert problems(lock, [("a","1.0",b"aX"),("b","2.2",b"bb"),("z","1",b"")]) == ["a: hash mismatch","b: wrong version","c: missing","z: not in lock"]
       ''',
       why='The version alone proves nothing, since the same number can be delivered with other contents. The hash fixes the contents. A package that is missing matters as well: perhaps somebody removed the one that would have complained.'),
    P('A lock file has a price: nothing gets better by itself any more. Let a robot such as Dependabot or Renovate propose updates, with a delay of a few days, and let your tests decide. Most malicious versions are discovered and removed within hours or days. You do not have to be the one who discovers them.'),
    P('`npm audit`, Dependabot and similar tools compare your lock file with a database of versions that are known to be vulnerable. That check only reads, so run it regularly. It does not, by itself, catch a brand-new malicious release of a package that has no known vulnerability yet, and this is exactly what the harder attacks rely on.'),
    H2('Know what is inside: SBOM', 'sbom'),
    P('When a weakness in a widely used library becomes known, the first question is “do we use it, and where?”. A **software bill of materials** is a list of ingredients in a fixed format, made at every build. With it the answer takes seconds, not weeks.'),
    RUN('''
    import json

    sbom = json.loads("""{"bomFormat": "CycloneDX", "components": [
      {"name": "openssl", "version": "3.0.13", "purl": "pkg:generic/openssl@3.0.13"},
      {"name": "log4j-core", "version": "2.14.1", "purl": "pkg:maven/org.apache.logging.log4j/log4j-core@2.14.1"},
      {"name": "zlib", "version": "1.3.1", "purl": "pkg:generic/zlib@1.3.1"}]}""")
    advisories = [{"id": "CVE-2021-44228", "package": "log4j-core", "fixed": "2.15.0"}]

    number = lambda v: tuple(int(p) for p in v.split("."))
    for a in advisories:
        for c in sbom["components"]:
            if c["name"] == a["package"] and number(c["version"]) < number(a["fixed"]):
                print(f"{a['id']}: {c['name']} {c['version']} is affected, update to {a['fixed']} or later")
    '''),
    P('Compare versions as numbers, never as text. As text, 2.9 is newer than 2.17.'),
    P('Finding a vulnerable library is not the same as being vulnerable. Is the bad function ever called? Can an attacker reach it? Sort by that, otherwise you will drown in warnings and miss the one that counts.'),
    H2('Sigstore and provenance: who built this?', 'sigstore'),
    P('A signature with a private key proves that somebody had the key. Keys get stolen, as we saw. **Sigstore** replaces the long-lived key by an identity: the build service proves who it is, receives a certificate that is valid for ten minutes, signs, throws the key away, and writes everything into a public log, as certificate transparency does for TLS. You check not “signed with key X” but “built by this workflow in this repository”.'),
    LAB('sigstore', 'Verify a genuine package. Then change the identity, and then remove the log entry. Ask why an expired certificate is no problem here.'),
    P('npm, PyPI and container registries support this today. The signed statement is called **provenance**: which source, which commit, which build. SLSA describes in levels how far you may trust such a statement.'),
    SH('''
    npm audit signatures                                  # checks signatures and provenance of installed packages
    gh attestation verify app.tar.gz --repo OWNER/REPO    # was this file built by that repository?
    '''),
    H2('Reproducible builds: same source, same bytes', 'reproducible'),
    P('Provenance says where a file was built. A **reproducible build** lets you check it: build the same source yourself and compare the result, bit for bit. Mostly this fails at first, because of details such as the date in an archive.'),
    RUN('''
    import hashlib, io, zipfile

    def build(files, when):
        out = io.BytesIO()
        with zipfile.ZipFile(out, "w") as z:
            for name, text in files:
                z.writestr(zipfile.ZipInfo(name, when), text)
        return hashlib.sha256(out.getvalue()).hexdigest()[:16]

    files = [("b.py", "print(2)"), ("a.py", "print(1)")]
    print("today      ", build(files, (2026, 12, 22, 10, 0, 0)))
    print("tomorrow   ", build(files, (2026, 12, 23, 10, 0, 0)))
    fixed = (1980, 1, 1, 0, 0, 0)
    print("fixed date ", build(sorted(files), fixed), build(sorted(reversed(files)), fixed))
    '''),
    P('Fix the date, sort the files, pin the compiler. Debian builds most of its packages this way, and independent people check them.'),
    H2('Remote attestation: is the machine itself genuine?', 'attest'),
    P('The last link is the computer on which all this runs. **Remote attestation** lets a processor sign a statement about which software was started on it. With that a phone proves that it has not been tampered with, and a cloud provider proves that it cannot look into your virtual machine.'),
    LAB('attest', 'Let three liars try their luck: a fake processor, changed software, and an old answer played back.'),
    H2('CI/CD: your own pipeline', 'pipeline'),
    P('The robot that builds and publishes your software holds more power than any of your colleagues. Treat it accordingly.'),
    UL('Give the workflow only the rights it needs: `permissions: contents: read` at the top, more only in the one job that publishes.',
       'Refer to foreign actions by their full commit hash, not by a tag. Tags can be moved.',
       'Publish with short-lived identity tokens (trusted publishing). A key that does not exist cannot be stolen.',
       'Never run code from a stranger’s pull request in a job that can see secrets.',
       'Require a second person for changes to the workflow files.'),
    P('A pipeline typically also holds credentials for the cloud. It runs [containers](#sec-sandbox/containers) to build and test, and pulls dependencies from the internet on every run, so these risks meet in one place. With **OIDC federation** it proves its identity cryptographically for each run and receives a credential that expires in minutes. The alternative is a permanent access key sitting in a secrets store, waiting to be the one that leaks. It is the idea of [Sigstore](#sec-supply/sigstore) once more: an identity instead of a long-lived key.'),
    H2('Practice', 'practice'),
    CHECK('secsup-check', 'Check your understanding',
          Q('What does a hash in a lock file protect against?', [('A changed file under the same version number', True), ('A weakness in the original file', False)], 'It guarantees the same bytes as before. If those were bad, they remain bad.'),
          Q('Your internal package is called `acme-utils`. Somebody publishes `acme-utils` 99.0 on the public registry. What is this?', [('Dependency confusion', True), ('Typosquatting', False)], 'The tool finds two sources and takes the higher version. No typing mistake is needed: the name is right, the source is wrong.'),
          Q('What does provenance tell you that a plain signature does not?', [('From which source and by which build a file was made', True), ('That the code is free of mistakes', False)], 'It describes the origin. The quality is a separate question.'),
          Q('A new version of a popular package appeared an hour ago. What is a sensible policy?', [('Wait a few days unless it fixes a weakness you are exposed to', True), ('Install it at once', False)], 'Most malicious releases are found quickly. Urgent security fixes are the exception.')),
    PROJECT('secsup-project', 'Take stock of one project', 'basics', 60, ['dependencies', 'SBOM', 'CI'],
            H3('Count'), P('Choose a project of yours or a small public one. Count direct and indirect dependencies. Which five would hurt most if they were taken over?'),
            H3('Make a list of ingredients'), P('Create an SBOM with `syft` and check it with `grype`. For each finding of level high, decide whether the affected function can be reached.'),
            H3('Tighten the pipeline'), P('Pin the actions by hash, set `permissions`, switch install scripts off, and add the update robot with a waiting period.')),
    H2('See it for real: syft, grype and osv-scanner', 'real'),
    SH('''
    brew install syft grype osv-scanner
    syft dir:. -o cyclonedx-json > sbom.json
    grype sbom:sbom.json --only-fixed
    osv-scanner scan source -r .
    '''),
    P('The database behind the last tool, [osv.dev](https://osv.dev/), is open and can be searched by package. [slsa.dev](https://slsa.dev/) explains the levels of build security, and [OpenSSF Scorecard](https://scorecard.dev/) rates a repository by its habits.'),
    H3("Packages"),
    SH("pip list --outdated | head"),
    SH("npm audit"),
    P("The second needs a project folder with a `package.json`."),
    H2('Key terms and what comes next', 'glossary-and-next-steps'),
    P('Next: [Strange Files](#sec-files), where one download is two things at once.'),
]

CHAPTER = chapter('sec-supply', 'The Software Supply Chain',
                  'Most of your program was written by strangers. Take in less, check it, and prove what you ship.', 'sec-sandbox', 50,
                  ['Name the points at which software is tampered with, and say why a version range or a trusted package can suddenly be dangerous',
                   'Install reproducibly from a lock file', 'Use an SBOM to answer “are we affected?”', 'Verify where a file was built',
                   'Explain why short-lived, federated credentials reduce risk compared with long-lived stored keys'],
                  blocks, [('supply chain attack', 'reaching a victim through software or services it trusts'),
                           ('lock file', 'an exact record of all dependencies with versions and hashes'),
                           ('typosquatting', 'publishing a harmful package under a name that is easily mistyped'),
                           ('dependency confusion', 'a build pulling a public package instead of an internal one of the same name, due to registry resolution order'),
                           ('OIDC federation', 'issuing a short-lived credential to a workload (such as a CI pipeline) based on a verified identity, instead of a long-lived stored key'),
                           ('SBOM', 'a machine-readable list of the components in a piece of software'),
                           ('provenance', 'a signed statement of how, where and from what a file was built'),
                           ('reproducible build', 'a build that gives identical bytes from the same source'),
                           ('attestation', 'a signed statement by hardware or a service about what is running')],
                  part='sec', file='42.09-supply.gm',
                  needs=['node', 'github', 'crypto-signatures'],
                  summary=[
                      'Most of a program was written by strangers. Software can be tampered with on the way from source to your customer, without touching a line you wrote.',
                      'Take in less, and slowly. A version range trusts whoever publishes the next matching version. A look-alike name or a public package with an internal name is enough.',
                      'A lock file records every package with its version and the hash of its file. The hash fixes the contents; the version alone does not.',
                      'An SBOM answers “do we use it, and where?”. Provenance says from which source and by which build a file was made. A reproducible build lets you check that yourself.',
                      'A pipeline holds more power than a colleague. Short-lived, federated credentials reduce the risk of a long-lived stored key.',
                  ])
