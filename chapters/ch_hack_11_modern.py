from lib import *

# Ethical Hacking, chapter 11 of 12. No lab fixtures or sim missions; every exercise audits given
# configuration (an IAM policy, a container spec, an OAuth redirect list), never a live cloud account.

blocks = [
    P('''Every chapter so far has been about one host, one protocol, one application. Most organisations today do not run a rack of servers you could point `nmap` at; they run identity providers, cloud consoles, container platforms and a supply chain of other people\'s code, stitched together by
    APIs and automation. The attack surface moved there with them, and so did real breaches: a leaked cloud key, an over-broad permission, a poisoned dependency and a stolen SSO session now cause more damage, more often, than a classic network exploit. This chapter is a map of that surface, built
    entirely from ideas the course has already given you, pointed at a bigger target.'''),
    WIDGET('hkhero', ch='modern'),
    CALLOUT('deep', 'Protocol lens: delegation is new surface',
            'Single sign-on, OAuth and federated cloud identity all solve a real problem (one login instead of a hundred passwords) by **delegating trust**: a user authenticates once, and a token stands in for them everywhere they go next. [SSH\'s host keys and certificates](#hack-ssh) asked who proves identity '
            'and for how long; [Web and API Attacks](#hack-web) showed a token proves possession, not intent. Delegated identity multiplies both questions: a stolen token is not one door, it is every door the token was scoped to, and a validation mistake in the handoff (as you will see with OAuth redirects) '
            'is a new, purely administrative way to steal one.'),

    H2('Cloud IAM: the SUID binary of the cloud', 'iam'),
    P('''[Privilege Escalation](#hack-priv) spent a chapter on file permissions that quietly grant more than intended. Cloud **identity and access management (IAM)** is the same idea at the scale of an entire account: a **role** or **policy** names who (a user, a service, another cloud account) may do
    what (an **action**, such as `s3:GetObject` or `ec2:*`) to which **resource**. A policy that grants a wildcard action, a wildcard resource, or both, to anything other than a tightly controlled administrator role is the cloud\'s equivalent of a world-writable SUID binary: convenient when it was written,
    and a standing invitation the day any credential that holds it leaks.'''),
    RUN('''
        POLICIES = [
            {"sid": "ReadOwnBucket",  "effect": "Allow", "action": "s3:GetObject",     "resource": "arn:aws:s3:::app-uploads/*"},
            {"sid": "ListAllBuckets", "effect": "Allow", "action": "s3:ListAllMyBuckets", "resource": "*"},
            {"sid": "AdminEverything","effect": "Allow", "action": "*",                "resource": "*"},
            {"sid": "DenyDelete",     "effect": "Deny",  "action": "s3:DeleteObject",  "resource": "*"},
        ]

        def is_overbroad(stmt):
            return stmt["effect"] == "Allow" and (stmt["action"] == "*" or stmt["resource"] == "*") and stmt["action"] != "s3:ListAllMyBuckets"

        for p in POLICIES:
            print(p["sid"], "-- overbroad" if is_overbroad(p) else "-- ok")
        '''),
    P('''`ListAllBuckets` is a deliberately easy case that the function above still has to special-case out: a wildcard **resource** is normal and harmless for an action like `s3:ListAllMyBuckets` that does not operate on any one bucket, which is exactly why real IAM auditing tools (AWS\'s own IAM Access
    Analyzer, or the open-source Prowler and ScoutSuite) maintain large tables of which actions are dangerous *in combination with* which scope, rather than a single blanket rule. Build a closer approximation yourself:'''),
    EX('hack-modern-ex-iam', 'Audit an IAM policy for over-broad grants', 'py',
       '''Write `audit(policy)`, where `policy` is a list of statement dicts with `sid`, `effect`, `action` (a list of action strings) and `resource` (a list of resource strings). Flag a statement when `effect` is `"Allow"` **and** either `action` contains `"*"` **or** `resource` contains `"*"`,
       **unless** every action in the statement is in the harmless set `{"s3:ListAllMyBuckets", "iam:ListUsers", "sts:GetCallerIdentity"}` (read-only, account-wide, never resource-scoped actions). Return the sorted list of flagged `sid`s, and print them.''',
       '''
       HARMLESS_WILDCARD_ACTIONS = {"s3:ListAllMyBuckets", "iam:ListUsers", "sts:GetCallerIdentity"}

       POLICY = [
           {"sid": "ReadUploads",    "effect": "Allow", "action": ["s3:GetObject"],                      "resource": ["arn:aws:s3:::app-uploads/*"]},
           {"sid": "ListBuckets",    "effect": "Allow", "action": ["s3:ListAllMyBuckets"],                "resource": ["*"]},
           {"sid": "FullAdmin",      "effect": "Allow", "action": ["*"],                                  "resource": ["*"]},
           {"sid": "WideDeploy",     "effect": "Allow", "action": ["ec2:RunInstances", "ec2:TerminateInstances"], "resource": ["*"]},
           {"sid": "DenyProd",       "effect": "Deny",  "action": ["*"],                                  "resource": ["arn:aws:s3:::prod-*"]},
       ]

       def audit(policy):
           flagged = []
           for stmt in policy:
               if stmt["effect"] != "Allow":
                   continue
               wildcard = "*" in stmt["action"] or "*" in stmt["resource"]
               if wildcard and not set(stmt["action"]) <= HARMLESS_WILDCARD_ACTIONS:
                   flagged.append(stmt["sid"])
           return sorted(flagged)

       for sid in audit(POLICY):
           print(sid)
       ''',
       hints=['`set(stmt["action"]) <= HARMLESS_WILDCARD_ACTIONS` is true only when every action in the statement is in the harmless set.', 'A `Deny` statement is never a privilege risk by itself, however broad it is: skip it before checking for wildcards.'],
       why='''`WideDeploy` is the finding most beginners miss: it names specific actions, not `*`, but a wildcard **resource** lets it start or terminate *any* instance in the account, which is exactly as broad in practice as `ec2:*` would be. Reading "no wildcard action" as "this is fine" is the IAM
       equivalent of trusting a sudo rule because it only names one program, from [Privilege Escalation](#hack-priv): the scope the privilege applies to matters exactly as much as the privilege itself.''',
       starter='''
       HARMLESS_WILDCARD_ACTIONS = {"s3:ListAllMyBuckets", "iam:ListUsers", "sts:GetCallerIdentity"}

       POLICY = [
           {"sid": "ReadUploads",    "effect": "Allow", "action": ["s3:GetObject"],                      "resource": ["arn:aws:s3:::app-uploads/*"]},
           {"sid": "ListBuckets",    "effect": "Allow", "action": ["s3:ListAllMyBuckets"],                "resource": ["*"]},
           {"sid": "FullAdmin",      "effect": "Allow", "action": ["*"],                                  "resource": ["*"]},
           {"sid": "WideDeploy",     "effect": "Allow", "action": ["ec2:RunInstances", "ec2:TerminateInstances"], "resource": ["*"]},
           {"sid": "DenyProd",       "effect": "Deny",  "action": ["*"],                                  "resource": ["arn:aws:s3:::prod-*"]},
       ]

       def audit(policy):
           return []

       for sid in audit(POLICY):
           print(sid)
       ''',
       check='''
       assert audit(POLICY) == ["FullAdmin", "WideDeploy"], audit(POLICY)
       assert "ListBuckets" not in audit(POLICY), "a wildcard resource is harmless for an account-wide, non-scoped action"
       assert "DenyProd" not in audit(POLICY), "a Deny statement is not a privilege-escalation risk"
       assert out.strip().split("\\n") == ["FullAdmin", "WideDeploy"], repr(out)
       '''),
    TABLE(['Cloud mistake', 'Analogue from an earlier chapter', 'Standard check'], [
        ['Wildcard IAM policy', 'a general-purpose SUID binary ([Privilege Escalation](#hack-priv))', 'AWS IAM Access Analyzer, Prowler, ScoutSuite'],
        ['Public storage bucket/blob', 'a world-readable share ([SMB enumeration](#hack-enum))', 'provider console\'s own public-access warnings; S3 bucket names are also guessable from a company\'s naming convention, the same [OSINT](#hack-osint) habit that finds subdomains'],
        ['Long-lived access keys on a laptop or in CI', 'a leaked SSH private key ([OSINT](#hack-osint), [SSH](#hack-ssh))', 'short-lived credentials via OIDC federation instead of a stored key; secret scanning on every push'],
        ['An exposed management API or dashboard with default credentials', 'the enumeration checklist in [Active Reconnaissance](#hack-enum)', 'authenticate every management surface; never expose it to the public Internet at all if a VPN or bastion will do'],
    ], 'Cloud weaknesses, read as familiar ideas at scale'),

    WIDGET('hkiam'),
    H2('Containers: one misconfigured flag, the whole host', 'containers'),
    P('''In [Rules, Law and Your Lab](#hack-rules) you ran a deliberately vulnerable container with `-p 127.0.0.1:3000:3000` specifically so it could not reach the rest of your network. The flags that make a container **safer by default** also have risky opposites, and they appear constantly in real manifests because
    they are also the flags that make something "just work" fastest during development.'''),
    TABLE(['Setting', 'Risky value', 'Why it matters', 'Safer default'], [
        ['`privileged`', '`true`', 'the container gets nearly all of the host kernel\'s capabilities: a process that escapes the application can often escape the container entirely', '`false`; grant individual capabilities only if genuinely needed'],
        ['Linux capabilities', '`CAP_SYS_ADMIN`, `CAP_NET_ADMIN` added', 'each one hands back a specific slice of what `privileged` grants wholesale', 'drop all, add back only the one or two actually required'],
        ['`hostNetwork` / `hostPID`', '`true`', 'the container shares the host\'s network namespace or process table, seeing (and reachable from) far more than its own traffic and processes', '`false`: keep the container in its own namespace'],
        ['Volume mounts', 'the Docker socket (`/var/run/docker.sock`) or `/` mounted in', 'a container with the Docker socket can create a new, privileged container and effectively control the whole host', 'mount only the specific paths a container needs, never the socket or the root filesystem'],
        ['Image tag', '`:latest`, or no tag', 'the exact code running is whatever `latest` happened to mean at pull time, which can silently change and cannot be reproduced for an audit', 'pin an exact version or, better, a content digest (`image@sha256:...`)'],
    ], 'Container configuration: safe default vs. risky value'),
    WIDGET('hkcontainer'),
    EX('hack-modern-ex-container', 'Audit a set of container specs', 'py',
       '''`SPECS` is a list of dicts with `name`, `privileged` (bool), `capabilities` (list of strings), `host_network` (bool), `volumes` (list of host-path strings) and `image` (a string, possibly ending `:latest` or with no tag at all, i.e. no colon). Write `findings(spec)` returning a list of short
       strings for one spec, using these rules: `"privileged"` if `privileged` is true; `"capability: X"` for each capability in `{"SYS_ADMIN", "NET_ADMIN"}` that appears; `"host network"` if `host_network` is true; `"docker socket mounted"` if `/var/run/docker.sock` is among `volumes`; `"unpinned image"`
       if the image has no tag or is tagged `latest`. Print `NAME: finding1, finding2, ...` for every spec that has at least one finding, in the order given.''',
       '''
       SPECS = [
           {"name": "web",      "privileged": False, "capabilities": [],               "host_network": False, "volumes": ["/app/data"],              "image": "nginx:1.27"},
           {"name": "ci-agent", "privileged": True,  "capabilities": ["SYS_ADMIN"],     "host_network": False, "volumes": ["/var/run/docker.sock"],   "image": "ci-runner:latest"},
           {"name": "metrics",  "privileged": False, "capabilities": ["NET_ADMIN"],     "host_network": True,  "volumes": [],                         "image": "metrics-agent"},
           {"name": "cache",    "privileged": False, "capabilities": [],                "host_network": False, "volumes": ["/tmp/cache"],              "image": "redis:7.4"},
       ]

       def findings(spec):
           out = []
           if spec["privileged"]:
               out.append("privileged")
           for cap in ("SYS_ADMIN", "NET_ADMIN"):
               if cap in spec["capabilities"]:
                   out.append(f"capability: {cap}")
           if spec["host_network"]:
               out.append("host network")
           if "/var/run/docker.sock" in spec["volumes"]:
               out.append("docker socket mounted")
           tag = spec["image"].split(":")[-1] if ":" in spec["image"] else None
           if tag is None or tag == "latest":
               out.append("unpinned image")
           return out

       for spec in SPECS:
           f = findings(spec)
           if f:
               print(f"{spec['name']}: {', '.join(f)}")
       ''',
       hints=['Check each rule independently and append to a list; a spec can have several findings.', 'An image with no colon at all (`"metrics-agent"`) has no tag either, which should count the same as `:latest`.'],
       why='''`ci-agent` collects three separate findings from one spec, and that is realistic: a build agent is exactly the kind of container that accumulates "just this once" permissions, because something in a build pipeline always seems to need one more capability. Each finding on its own might be
       defensible with a reason; three together on one container, holding the Docker socket, is a single compromised build step away from full control of the host it runs on.''',
       starter='''
       SPECS = [
           {"name": "web",      "privileged": False, "capabilities": [],               "host_network": False, "volumes": ["/app/data"],              "image": "nginx:1.27"},
           {"name": "ci-agent", "privileged": True,  "capabilities": ["SYS_ADMIN"],     "host_network": False, "volumes": ["/var/run/docker.sock"],   "image": "ci-runner:latest"},
           {"name": "metrics",  "privileged": False, "capabilities": ["NET_ADMIN"],     "host_network": True,  "volumes": [],                         "image": "metrics-agent"},
           {"name": "cache",    "privileged": False, "capabilities": [],                "host_network": False, "volumes": ["/tmp/cache"],              "image": "redis:7.4"},
       ]

       def findings(spec):
           return []

       for spec in SPECS:
           f = findings(spec)
           if f:
               print(f"{spec['name']}: {', '.join(f)}")
       ''',
       check='''
       assert findings(SPECS[0]) == [], "a pinned, unprivileged, unmounted container has nothing to flag"
       assert findings(SPECS[1]) == ["privileged", "capability: SYS_ADMIN", "docker socket mounted", "unpinned image"], findings(SPECS[1])
       assert findings(SPECS[2]) == ["capability: NET_ADMIN", "host network", "unpinned image"], findings(SPECS[2])
       assert out.strip().split("\\n") == [
           "ci-agent: privileged, capability: SYS_ADMIN, docker socket mounted, unpinned image",
           "metrics: capability: NET_ADMIN, host network, unpinned image",
       ], repr(out)
       '''),
    P('''At the orchestration layer (Kubernetes), the same questions grow a cluster-sized vocabulary: a **pod security standard** restricts the settings above at the cluster level rather than trusting every manifest\'s author to get them right; **RBAC** governs which users and service accounts may
    read secrets, create pods or exec into a running container; and an exposed, unauthenticated **API server** or **etcd** store is a single misrouted firewall rule away from the keys to everything the cluster runs. Tools such as `kube-bench` and `kube-hunter` automate exactly the kind of checklist this
    chapter has been building by hand, against your own cluster.'''),

    H2('Identity, delegated: OAuth and SSO', 'oauth'),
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

    H2('The software supply chain', 'supply'),
    P('''[Node.js](#node) already taught you to read a `package.json` version range, and its semver-ranges lab showed exactly what `^`, `~` and a bare comparator each allow. Read that lesson again as a security control: every one of those ranges is a promise that **whoever
    publishes the next matching version is trusted as much as the one you reviewed**. A supply-chain attack breaks that promise in one of a few well-known ways.'''),
    TABLE(['Attack', 'What happens', 'Defence'], [
        ['**Typosquatting**', 'a malicious package is published under a name one keystroke away from a popular one (`reqeusts` for `requests`), hoping for a typo in someone\'s install command', 'install from a reviewed, pinned list; a lockfile catches an unreviewed name even if someone tries to add one'],
        ['**Dependency confusion**', 'an internal package name also exists, published publicly, with a higher version number; a misconfigured build pulls the public, attacker-controlled one instead of the private one it meant', 'scope internal packages to a private registry explicitly; never resolve an internal name against the public registry at all'],
        ['**Compromised maintainer account or build pipeline**', 'a real, previously trustworthy package starts shipping malicious code in a routine update, because its publishing credentials or CI pipeline were taken over, not because the source code review failed', 'pin exact versions or digests for anything security-sensitive; review dependency updates, not just initial additions; the semver lesson applies in reverse: a wide range (`^1.0.0`) accepts this update automatically and silently'],
        ['**Unsigned or unverifiable releases**', 'there is no way to confirm a downloaded package matches what its source actually built', 'provenance and SBOM efforts (Sigstore, SLSA, a signed Software Bill of Materials) aim to make "this binary came from this exact source commit" checkable, the same ambition certificate transparency has for TLS'],
    ], 'Supply-chain attack shapes'),
    WIDGET('hksupply'),
    P('''`npm audit`, GitHub\'s Dependabot and similar tools compare your lockfile against a database of known-vulnerable versions, which is a read-only check you should already be running; they do not, by themselves, catch a brand-new malicious release of a package that has no known vulnerability yet,
    which is exactly what the harder attacks above rely on.'''),
    P('''**CI/CD pipelines** deserve one closing note because they combine nearly every theme in this chapter: a pipeline typically holds long-lived cloud credentials (the leaked-key risk from the IAM section), runs containers to build and test code (the container risks above), and pulls dependencies
    from the public internet on every run (the supply-chain risks just covered). [SSH\'s](#hack-ssh) lesson about short-lived certificates beating long-lived keys applies here directly: modern cloud providers support **OIDC federation**, where a pipeline proves its identity cryptographically for each run
    and receives a credential that expires in minutes, instead of a permanent access key sitting in a secrets store waiting to be the one that leaks.'''),
    CHECK('hack-modern-checkpoint', 'Modern attack surface checkpoint',
          Q('An IAM statement grants two specific EC2 actions, but its resource field is `"*"`. Why is this still a serious finding?',
            [('It is not a finding; only wildcard actions matter', False), ('A wildcard resource lets those actions apply to every instance in the account, which is as broad in effect as granting all EC2 actions', True), ('Resource wildcards are always ignored by cloud providers', False), ('Only Deny statements use resource wildcards', False)],
            'Scope matters as much as the action list. Two named actions applied to everything in the account is still an account-wide capability, which is easy to miss when scanning for the word "wildcard" only in the action field.'),
          Q('A build-agent container mounts `/var/run/docker.sock` and runs as `privileged: true`. What does this combination most directly enable?',
            [('Faster builds, with no added risk', False), ('A compromised build step can create a new privileged container and effectively control the host the container runs on', True), ('Nothing beyond what any container can already do', False), ('It only affects network traffic', False)],
            'The Docker socket lets a container control the Docker daemon itself, and privileged mode removes most of the isolation that would otherwise limit the damage, together amounting to host-level control from inside a single build job.'),
          Q('Why is checking a redirect URI with `uri.startswith(registered_value)` a security bug rather than a convenience?',
            [('It is slower than an exact match', False), ('A registered URI that is a prefix of a longer, attacker-chosen URI passes the check even though the host or path differs entirely', True), ('startswith does not work on URLs', False), ('It only affects HTTP, never HTTPS', False)],
            'A string that merely begins with the registered value can belong to a completely different host once properly parsed, exactly the "contains" versus "exact match" mistake from the scope checker in [Rules, Law and Your Lab](#hack-rules), here deciding where an OAuth token is delivered.'),
          Q('What makes dependency confusion different from a typosquatting attack?',
            [('They are the same attack', False), ('Typosquatting relies on a misspelled name; dependency confusion exploits name resolution between a private and public registry with the identical, correct name', True), ('Dependency confusion only affects Python', False), ('Typosquatting requires compromising the real maintainer', False)],
            'Dependency confusion needs no typo at all: a build system that is not told to prefer its private registry for a given name can pull a same-named public package instead, purely from how resolution is configured.'),
          Q('Why does OIDC federation for a CI/CD pipeline reduce risk compared with a stored long-lived cloud access key?',
            [('It makes builds run faster', False), ('The pipeline receives a credential that expires in minutes and is issued fresh per run, instead of a permanent key that is valuable for as long as it remains unnoticed in a secrets store', True), ('It removes the need for any cloud permissions', False), ('It encrypts the build logs', False)],
            'This is the SSH certificate lesson again: a credential that expires quickly bounds how long a leak matters, whereas a long-lived key is a standing risk from the moment it is created until someone notices it leaked.')),
    PROJECT('hack-modern-pr-audit', 'Audit a cloud or container setup you control', 'intermediate', 90,
            ['IAM review', 'container configuration', 'OAuth app review', 'dependency review'],
            P('''Pick whichever of these you actually have: a personal cloud account, a container you run at home, or a project with real dependencies. Apply this chapter\'s checklists to it and write down what you find, exactly as earlier projects asked you to for a network or a host.'''),
            H3('1. Identity and access'),
            P('''List every IAM user, role or policy in your account (or, if you have none, use the `audit` function on a policy you write yourself to describe what you *think* a small application should be allowed to do). Flag anything wildcard, and narrow it.'''),
            H3('2. Containers'),
            P('''Run `docker inspect` on every container you have running and extract `Privileged`, `CapAdd` and `Mounts`. Apply the `findings` function\'s rules by hand, and fix anything that is not strictly required.'''),
            H3('3. Third-party app access'),
            P('''Open the connected-apps or third-party-access page for one account you use real SSO with (Google, Microsoft, GitHub all have one) and read the permission every connected app actually holds. Revoke anything you do not recognise or no longer use.'''),
            H3('4. Dependencies'),
            P('''Run `npm audit` (or the equivalent for your language) on a real project, read every finding rather than only the summary count, and update or replace the one dependency you are least confident about, pinning its version explicitly afterward.''')),
    H2("See it for real: containers, packages and secrets", "real"),
    P("The modern attack surface is mostly things you already use. Look at them."),
    H3("Containers", "real-containers"),
    SH("docker run --rm alpine id"),
    SH("docker image history alpine"),
    P("The first shows the user a container runs as by default (root); the second lists every layer that went into the image."),
    H3("Packages"),
    SH("pip list --outdated | head"),
    SH("npm audit"),
    P("The second needs a project folder with a `package.json`."),
    H3("Secrets in history"),
    SH("git log -p -S'password' --all | head -40"),
    P("Search your own repository's whole history for a word. A secret deleted from a file still sits in earlier commits."),
    CALLOUT("warn", "Your own systems only", "Everything here only reads. Run it on your own Mac, your own network or a lab target you built, never on a system you do not have written permission to test."),

    H2('Glossary and next steps', 'next'),
    P('''Next, and last: [Defence and Reporting](#hack-blue) turns everything this course has covered around one more time, toward detection and response, and asks you to write the one document that makes a test worth having done: the report.'''),
]

terms = [
    ('IAM (identity and access management)', 'a cloud provider\'s system of users, roles and policies that decide who may do what to which resource'),
    ('least privilege', 'granting only the access a role actually needs, nothing broader "just in case"'),
    ('privileged container', 'a container run with nearly all of the host kernel\'s capabilities, removing most of the isolation containers normally provide'),
    ('Linux capability', 'one specific slice of root\'s power, grantable to a process without granting all of it'),
    ('image digest', 'a cryptographic hash identifying an exact container image, unlike a mutable tag such as latest'),
    ('RBAC (role-based access control)', 'in Kubernetes, the rules governing which users and service accounts may act on which cluster resources'),
    ('OAuth', 'a protocol for delegating limited access to an account without sharing its password'),
    ('redirect URI', 'the address an identity provider sends a user back to after authentication; must be validated exactly, not by prefix'),
    ('consent phishing', 'tricking a user into legitimately granting a malicious third-party app access, via a real login flow'),
    ('typosquatting', 'publishing a malicious package under a name close to a popular one'),
    ('dependency confusion', 'a build pulling a public package instead of an internal one of the same name, due to registry resolution order'),
    ('SBOM', 'software bill of materials: a declared list of a build\'s exact components, used to check provenance'),
    ('OIDC federation', 'issuing a short-lived credential to a workload (such as a CI pipeline) based on a verified identity, instead of a long-lived stored key'),
]

CHAPTER = chapter('hack-modern', 'The Modern Attack Surface',
                  'Cloud IAM read as the SUID binary of the cloud, container and Kubernetes misconfiguration, OAuth redirect validation and consent phishing, and supply-chain and CI/CD risk',
                  'hack-priv', 100,
                  ['Audit an IAM policy for over-broad grants, including a wildcard resource paired with named actions',
                   'Recognise the container flags (privileged, host namespaces, socket mounts, unpinned images) that turn a sandbox into a path to the host',
                   'Validate a redirect URI exactly rather than by prefix, and recognise consent phishing as an attack on the same handoff from the user\'s side',
                   'Name the supply-chain attack shapes behind a semver range or a trusted package suddenly being dangerous',
                   'Explain why short-lived, federated credentials reduce risk compared with long-lived stored keys, across SSH, cloud and CI/CD alike'],
                  blocks, terms, level='intermediate', part='hack', file='43h-11-modern.gm')
