# Sceptic, group P

Report of the agent that tried to refute these proposals (Tasks 1.2 and 1.3). What the blueprint says wins.

**Chapters:** sec-identity, hack-identity, hack-modern, hack-priv, sec-supply, apis/auth, cloud/iam

**Tested:**

- P1 C15. P2 S3. P3 C16. P4 Checkpoints that exchange questions. P5 `least-priv`: one sentence, or merged. P6 Login flow and JWT: home `apis/auth`. P7 `hack-identity/real` to `sec-identity` under a new ID.

**Result:**

**P1 (C15)** KEEP. `mfa`, `recovery`, `phishing` to `sec-identity` after `passkeys`; `fixation` to `sec-access` before `sessions`; `hack-modern/oauth` to `sec-access/oauth`. For `least-priv` see P5.
Correct the reason. "About 200 minutes, so it needs both chapters" is not what the formula gives: 57 + 95 + 24 = 176 before trims, so rule 6 does not force the split (see P2).
Not listed: `chapters/ch_hack_07_ssh.py` has `'hack-identity'` as its `after` argument. `tools/build.py` stops with "missing after dependency" once the chapter is gone.

**P2 (S3)** KEEP, with another reason. One chapter would take about 170 minutes, which rule 6 allows. D1 decides: it does not want "three-hour chapters". The opening also names the cut: "The first is **authentication**, the second **authorisation**." Tell Gotti at the gate that this split is a choice.
After P1, `sec-identity` has about 100 minutes and `sec-access` about 75. Without C15 both halves would be under 45, so do S3 and C15 together.
Not listed: "[webauthn.guide] explains passkeys with a live demonstration" stands in `sec-identity/real`, which moves. That sentence stays in `sec-identity`.

**P3 (C16)** KEEP in U23b's form: `iam`, `containers`, checkpoint and project to `hack-priv`; `supply` merged into `sec-supply/less`, `/lock` and `/pipeline`. `real`: see P8.
`iam` cannot stand earlier: its table leans on `hack-enum`, `hack-osint` and `hack-ssh`. `sec-sandbox/containers` lists safe flags, this one audits risky ones (rule 4).
`hack-priv` rises from 62 to about 110 minutes by the formula, not 150. `sec-supply` rises from 41 to about 47, so it is no longer under 45 (Q4).
Not listed: `ch_hack_12_blue.py` has `'hack-modern'` as `after`.

**P4** KEEP. `hack-identity-checkpoint` (`sec-identity`): TOTP, WebAuthn, counter, phishing link. `secid-check` (`sec-access`): `alg: none`, invoice, PKCE, session fixation, `startswith`. The fixation question has to move, because its section now comes a chapter later. The passkey question goes as a double, but "Usually the device does not even offer the key" stands only in its answer: add it to the WebAuthn answer.
Not listed: `src/engine.js` stores the score and prints `'best: ' + best + '/' + b.questions.length`. A reader with 5 of 5 would see "best: 5/4", in `hack-modern-checkpoint` "5/3". Cap the display.

**P5** CHANGE. One sentence, but in `sec-identity/kerberos`, not in `sec-access/authorisation`: a service account belongs to an application, not a person, and must never be usable for an interactive login.
Deciding text: "If a service account has a weak password" in `kerberos` is the first use of the term in the new order, and U20 wants it explained there anyway. The rest is in `sec-threat/principles`, `cloud/iam` and `defend/audit` ("a separate admin account and a standard account for daily use").
Follows: redirect `/least-priv` to `sec-identity/kerberos`, glossary entry to `sec-identity`, goal 5 goes.

**P6** CHANGE. Home of the JWT's parts and the PKCE flow is `apis/auth`. The two paragraphs of `sec-identity/oauth` stay and get a link to it. Only the first paragraph of `hack-modern/oauth` shrinks.
Deciding text: "**OpenID Connect** adds a signed statement about who you are". `apis/auth` never mentions OpenID Connect, so a trim would lose its only explanation. The JWT paragraph is already two sentences, as rule 3 allows.
Follows: `hack-modern/oauth` cannot keep its heading ID, because `oauth` exists in `sec-access`. Give that half a subheading with a new ID, such as `redirect-uri`, and point the redirect there.

**P7** KEEP. `hack-identity/real` to `sec-identity` as `real-accounts`, with its locked box unchanged. `sec-identity/real` moves to `sec-access/real`, so the ID `real` must not be reused for other text.
The commands are not new (`id` in `files`, `dscl` and `last` in `defend`, `sudo -l` in `hack-priv`), but together they answer "who and what is on this Mac", which no other section does.
Redirects: `sec-identity/real` to `sec-access/real`, `hack-identity/real` to `sec-identity/real-accounts`.

**P8** CHANGE. `real-containers` and `secrets-in-history` to `hack-priv/real`, `packages` to `sec-supply/real`. Do not drop `secrets-in-history`.
Deciding text: `hack-priv/post` teaches "**Local credential hunting** is OSINT's secret-scanning technique turned inward" and has no command for it. This is one, and `--all` searches every branch, which `hack-osint/leaks` does not. One command and two sentences are within rule 3, and it saves a ledger line and a redirect.
`packages` leaves, because `hack-priv` will not treat dependencies. It needs one redirect. Both locked boxes stay until Gotti answers.

**P9** CHANGE. Replace the scope checker by `sec-identity/phishing`, which comes just before, but not as "the same lesson". `hack-identity-ex-phish` says "compare the host portion only, ignoring the path". That check would accept `https://app.lab.test/auth/callback.evil.test`, whose host is `app.lab.test`.
Text for all four places: "A phishing link is judged by its host. A redirect URI must match as a whole, because a different path on the right host is already wrong."
Places: second paragraph, solution text, `startswith` answer, verdict in `hkoauth`. `hack-rules` stays unchanged. The solution's "completely different host" is false (errata).
