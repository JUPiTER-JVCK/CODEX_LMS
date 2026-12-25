# Sceptic, group M

Report of the agent that tried to refute these proposals (Tasks 1.2 and 1.3). What the blueprint says wins.

**Chapters:** cloud, containers, terraform, servers, apis, reliability

**Tested:**

- M1 C10 with `docker` as a section of its own in `containers`. M2 Split `cloud/real`. M3 Lab "Retry & circuit breaker" from `apis/limits` to `reliability/bulkheads`. M4 The trims in `typescript` and `react` inside one chapter (U14b): real repetitions or two steps of one explanation?

**Result:**

**M1** CHANGE. C10, containers half only. Home `containers`: `cloud/containers` moves in with card, locked gotcha and question on `0.0.0.0`, as a section between `byhand` and `images`. `cloud/iac` stays where it is.
- Against U15: the image definition ("read-only filesystem layers plus metadata") must move too. `images` never defines "image".
- Why `iac` stays: `cloud/cost`, `/homelab`, the checkpoint and the project use `terraform destroy` and `plan`. Moving it puts them before their explanation. `terraform` follows directly, so install and motive are already known.

Not listed: `terraform`'s opening links back to `cloud/iac`.

**M2** CHANGE. Follows from M1. The five nginx commands go to `containers/real`; `your-cloud-account` stays under `cloud/real` with its ID.
- Order: `docker run`, `curl`, `docker ps`, `docker exec` first, then today's block, `docker stop web` last.
- Deciding words: `containers/real` has `docker inspect … web`, but nothing in that chapter creates a container named `web`. The moved `--name web` does, and `--rm` deletes it on stop.

Not listed: for `errata.md`, `-p 8080:80` publishes on every interface, against the card's "Without the address, Docker publishes on every interface".

**M3** KEEP. Lab `retry` goes from `apis/limits` to `reliability/bulkheads`. This decides for U14b against U15's "Nothing moves".
- Deciding words: "A **circuit breaker** goes further … lets a single request through as a test" stands only in `bulkheads`, without a lab for it. `apis` never names the breaker in its text.
- U14b is wrong that backoff has nothing to try there: `overload` has the runnable `wave` (1000 against 167).
- `apis/limits` keeps the bucket lab, `fetchWithRetry` and the exercise.

Not listed: `placements.json` would put the lab at the section's end, after "Request coalescing". Delete that entry and write `LAB('retry', …)` directly after the breaker paragraph.

**M4** CHANGE. Three real repetitions, one second step. Move whole subsections with their IDs inside the chapter: no redirects, programs stay.
- `compare-shapes…` to `assignability`, before "Why a literal…". Its last two sentences go, because that subsection says them.
- `inspect-an-array-lookup` to `missing-values`, after the `display` program. Today the experiment precedes its explanation.
- `draw-a-race…` to the end of `effect-race`. Only the retold East/West story goes; drawing, abort warning and links stay.
- `state-union`: REJECT the trim. `narrowing` teaches the mechanism, this section the design ("decide what a person should see during refresh"). Only "The type `never` expresses that empty set" is also needed in `narrowing`.

Not listed: "Read the effect above" must name `useDevice`.
