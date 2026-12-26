# Research brief: Cloudflare

This file is a research brief for a later coding agent. It is not the finished chapter. The prose uses British spelling. The Wrangler runs marked **TESTED** were run on the research machine. No Cloudflare account was created. No payment details were entered. No Worker was deployed. No key was written to a file.

Access date for sources fetched for this brief: **25 December 2026** (America/New_York).

This is a **new chapter**. `data/base/` has no `cloudflare.json`. The provider-neutral chapter is `#cloud`.

The reader’s machine is a Mac. The chapter and the project work with `wrangler dev`, which runs the Worker locally. A Cloudflare account is optional and was **NOT RUN**. The local run did not ask for a login.

---

## 1. Goals, prerequisites and position in the book

### Position

The curriculum map has no Cloudflare chapter. `#cloud` is Cloud Computing. This chapter comes after `#cloud`. `#http` is useful background for request and response headers. Proposed `needs`: `#cloud`, `#http`.

The reading-order number is a lead decision.

### After this chapter the reader can

- Say that `wrangler dev` runs a Worker in a local `workerd` process.
- Say that the Cache API can store a response and return it on a later request.
- Read `X-Answer` and `CF-Cache-Status` on a local response.
- Say that a local Wrangler cache is not Cloudflare’s global network.
- Say that `CF-Cache-Status: HIT` means the resource was found in cache.
- Say that a budget alert is informational and does not pause usage.
- Answer where a supplied request got its answer: cache, the local Worker, or the origin.

### Before this chapter

`#cloud` and `#http`. The offline route uses the recorded headers and bodies.

### What this chapter does not teach

It does not teach AWS, Google Cloud or Microsoft Foundry. It does not deploy a Worker. It does not ask the reader to create an account.

---

## 2. What stays, what changes and what is new

This is a new chapter.

### New

- Workers as request handlers, run locally with Wrangler.
- The Cache API: `caches.default`, `match` and `put`.
- Origin `fetch` from a Worker.
- `CF-Cache-Status` values from the cache documentation.
- The difference between a local `wrangler dev` cache and a deployed Cloudflare cache.
- Budget alerts for the optional account route.
- Eight labs, two Python exercises, thinking exercises, checkpoint questions, and a 90-minute project with an offline route.

---

## 3. Section outline with the time budget

### Formula

Minutes = words / 200 + lines of code / 6 + 0.5 for each runnable example + 12 for a JavaScript exercise + 5 for a terminal or thinking exercise + 1 for a checkpoint question + 5 for a lab. Command cards, pictures and the project count as 0.

### Mix

| Item | Count | Minutes |
| --- | ---: | ---: |
| Prose | 12,000 words | 12,000 / 200 = **60** |
| Code | 48 lines | 48 / 6 = **8** |
| Runnable examples | 4 | 4 × 0.5 = **2** |
| Labs | 8 | 8 × 5 = **40** |
| JavaScript exercises | 2 | 2 × 12 = **24** |
| Terminal or thinking | 4 | 4 × 5 = **20** |
| Checkpoint questions | 8 | 8 × 1 = **8** |
| **Total** | | **162** |

**60 + 8 + 2 + 40 + 24 + 20 + 8 = 162 minutes.** The 12,000 words are the planned chapter. This brief is the research note the chapter is written from. Every lab named in the table is in section 5.

### Section budgets (must sum to 162)

| Section | Words | Code lines | Runnables | Labs | Py | Term | Q | Minutes |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Opening: where the answer came from | 1,200 | 0 | 0 | 1 | 0 | 0 | 0 | 11.000 |
| A Worker and `wrangler dev` | 1,500 | 12 | 1 | 1 | 0 | 0 | 0 | 15.000 |
| The Cache API | 1,600 | 12 | 1 | 1 | 0 | 0 | 0 | 15.500 |
| Fetching an origin | 1,400 | 6 | 1 | 1 | 0 | 0 | 0 | 13.500 |
| Cache status headers | 1,500 | 6 | 1 | 1 | 0 | 0 | 0 | 14.000 |
| Local cache and the global network | 1,300 | 6 | 0 | 1 | 0 | 0 | 0 | 12.500 |
| Optional account: budget alert and teardown | 1,000 | 0 | 0 | 1 | 0 | 0 | 0 | 10.000 |
| Common mistakes, See it for real, terms | 700 | 0 | 0 | 0 | 0 | 0 | 0 | 3.500 |
| Practice | 1,800 | 6 | 0 | 1 | 2 | 4 | 8 | 67.000 |
| **Sum** | **12,000** | **48** | **4** | **8** | **2** | **4** | **8** | **162** |

Word check: 1200+1500+1600+1400+1500+1300+1000+700+1800 = 12,000. Line check: 12+12+6+6+6+6 = 48.

The exercise column is labelled Py in the earlier briefs. Here the two exercises are JavaScript, and each still counts as 12 minutes.

### Chapter shape

The shape in `docs/restructure/STYLE.md`. See it for real uses `wrangler dev` and `curl`. The project uses the supplied Worker.

---

## 4. Research notes per section, with sources

### Local development

The local development page, accessed 25 December 2026, says a Worker can be run on the local machine with Wrangler. Miniflare starts a local `workerd` process. By default, `wrangler dev` runs the Worker locally, and bindings use local simulations where supported. `wrangler dev --local` disables remote bindings. https://developers.cloudflare.com/workers/local-development/

The Wrangler `dev` page says that with `wrangler dev` running, requests to `localhost:8787` execute the Worker. https://developers.cloudflare.com/workers/wrangler/commands/workers/

**TESTED.** `npx wrangler@4 dev --ip 127.0.0.1 --port 8787` printed `Ready on http://127.0.0.1:8787`. Wrangler version `4.177.0`. No login prompt appeared. A deploy was **NOT RUN**.

### Cache API

The Cache API page, accessed 25 December 2026, says the Cache API reads and writes the cache from inside a Worker. `cache.match()` returns a matching response or `undefined`. `cache.put()` stores a response. The Cache API is separate from Workers Caching, which can return a response without executing the Worker. Cache contents do not replicate outside the originating data centre. `cache.put` can throw if `Cache-Control` instructs not to cache. https://developers.cloudflare.com/workers/runtime-apis/cache/

### Cache status

The cache-responses page, accessed 25 December 2026, says `CF-Cache-Status` indicates whether a resource is cached. `HIT` means the resource was found in Cloudflare’s cache. `MISS` means the response was eligible for cache and was not present, so it was served from the origin. `Age` is set on `HIT`, `STALE` and `UPDATING`. A Worker that generates a response without a subrequest can be logged as `none/unknown`, because the response did not come from cache. https://developers.cloudflare.com/cache/concepts/cache-responses/

Those status meanings describe Cloudflare’s cache. The local run below also printed `CF-Cache-Status: HIT` on the second request. The chapter says the local header is what Wrangler printed. It does not treat the laptop as a Cloudflare data centre.

### Project Worker run

**TESTED** on 25 December 2026. The Worker checked `caches.default`. On a hit it returned the cached body and set `X-Answer` to `cache`. On a miss, path `/edge` returned body `edge answer` and `X-Answer: edge`, then stored the response. Any other path fetched `http://127.0.0.1:8799/origin`, returned body `origin answer` and `X-Answer: origin`, then stored the response. Stored responses used `Cache-Control: max-age=60`.

Recorded requests:

- First `GET /edge`: status `200`, body `edge answer`, `X-Answer: edge`, `Cache-Control: max-age=60`. No `CF-Cache-Status` header.
- Second `GET /edge`: status `200`, body `edge answer`, `x-answer: cache`, `CF-Cache-Status: HIT`, `Age: 0`.
- First `GET /from-origin`: status `200`, body `origin answer`, `X-Answer: origin`. No `CF-Cache-Status` header.
- Second `GET /from-origin`: status `200`, body `origin answer`, `x-answer: cache`, `CF-Cache-Status: HIT`, `Age: 0`.

Header names were printed in the case Wrangler used. The first response used `X-Answer`. The cached response used `x-answer`.

### Lab runs that are not the project paths

**TESTED.** A separate Worker on port `8788`:

- `GET /plain` twice: both responses had body `lab plain` and `X-Lab: plain`. No `CF-Cache-Status`.
- `GET /nostore` twice: both responses had body `lab store`, `Cache-Control: no-store` and `X-Lab: fresh`. The second response did not say `cache`. The local `put` did not turn the second response into a cache hit.

**TESTED.** The origin on port `8799` was stopped. `GET /origin-down-lab` on the project Worker returned status `500` and the text `Error: Network connection lost.` The origin was started again. The same path then returned status `200`, body `origin answer` and `X-Answer: origin`.

### Fetch

The Fetch page, accessed 25 December 2026, says a Worker can call `fetch` to request a resource. A deployed Worker’s fetch to a private or loopback address is blocked. Local `workerd` is a different environment: the research Worker successfully fetched `127.0.0.1:8799`. The chapter says the origin fetch worked locally. It does not say a deployed Worker may fetch a loopback address. A deployed fetch was **NOT RUN**. https://developers.cloudflare.com/workers/runtime-apis/fetch/

### Budgets

The budget alerts page, accessed 25 December 2026, says a budget alert emails recipients when usage-based spend crosses a dollar threshold. Budget alerts are informational only. They do not pause or limit usage. They are available to Pay-as-you-go accounts. https://developers.cloudflare.com/billing/manage/budget-alerts/

The optional account route starts with a budget alert and a token that can edit only the Worker used for the lesson. That route was **NOT RUN**. No token was created.

### What is simplified

The project Worker sets `X-Answer` so the reader can see cache, Worker, or origin. A normal website may not set that header. The reader then uses the body, the cache status and whether the origin was contacted. The local run has one process. A deployed Worker runs on Cloudflare’s network, and that deploy was **NOT RUN**.

---

## 5. Analogy, pictures and lab specifications

### Main analogy

The Worker is a clerk at a desk. The cache is a shelf beside the desk. The origin is the stockroom down the corridor. The first caller may be answered from the desk or from the stockroom. The next caller may be answered from the shelf. `X-Answer` is the slip the clerk writes. On this laptop the shelf is Wrangler’s local cache.

### Pictures

Original drawings: first request to the Worker, second request from the shelf; a miss that walks to the origin; a local process beside a cloud that was not deployed. Do not copy the Cloudflare dashboard.

### Accessibility rules for every lab

Offline after Wrangler is installed. Keyboard. One column at about 390 px. Light and dark, state not by colour alone. Reduced motion: step buttons. Say when a header came from local Wrangler.

### Lab 1 — A Worker that does not cache (investigation)

- **Teaches:** a Worker can answer without storing the response.
- **Reader controls:** request `/plain` twice on the lab Worker.
- **On screen:** both bodies and both `X-Lab` values.
- **Rules:** both recorded responses were `lab plain` with `X-Lab: plain`. Neither printed `CF-Cache-Status`.
- **Failure to discover:** assume every second request is a cache hit.
- **Sketch:** two identical responses.
- **Simplified:** one path. This lab does not use the project paths.

### Lab 2 — Start `wrangler dev` (build)

- **Teaches:** the local server prints the address it is ready on.
- **Reader controls:** start the lab Worker; read the ready line; request `/plain` once.
- **On screen:** the ready address and the body.
- **Rules:** the research lab server printed `Ready on http://127.0.0.1:8788`. The body was `lab plain`.
- **Failure to discover:** request the Worker before the ready line.
- **Sketch:** the ready line and one response.
- **Simplified:** local Wrangler. No login was required for this run.

### Lab 3 — `no-store` on the lab path (adjust)

- **Teaches:** a cache write still has to be checked with a second request.
- **Reader controls:** request `/nostore` twice.
- **On screen:** `X-Lab` on both responses.
- **Rules:** both recorded responses printed `X-Lab: fresh` and `Cache-Control: no-store`. The second response did not print `cache`.
- **Failure to discover:** assume `no-store` always throws, or assume the second response must be a hit.
- **Sketch:** two fresh responses.
- **Simplified:** local Wrangler. The Cache API page says `put` can throw when `Cache-Control` instructs not to cache. This run did not print a throw to the client.

### Lab 4 — Stop the origin (investigation)

- **Teaches:** a path that fetches the origin fails when the origin is down, and works again when the origin returns.
- **Reader controls:** stop the lab origin; request a path that has not been cached; start the origin; request again.
- **On screen:** the status and the body.
- **Rules:** with the origin stopped, the recorded response was status `500` and `Error: Network connection lost.` After the restart, the response was status `200` and the origin body.
- **Failure to discover:** treat a `500` as a cache hit.
- **Sketch:** origin down, then origin up.
- **Simplified:** one local origin. Use a path that is not already in the cache.

### Lab 5 — Read `HIT` (investigation)

- **Teaches:** `CF-Cache-Status: HIT` means the response was found in cache.
- **Reader controls:** read the cache-status sentences; match `HIT` and `MISS` to those sentences.
- **On screen:** the meaning of each status.
- **Rules:** the cache page says `HIT` means the resource was found in cache. `MISS` means it was eligible and was served from the origin. The project’s own headers stay in the project.
- **Failure to discover:** read `HIT` as “the origin answered just now”.
- **Sketch:** two status cards.
- **Simplified:** two status values. The page lists more.

### Lab 6 — Header case (adjust)

- **Teaches:** HTTP header names can be printed in different cases.
- **Reader controls:** compare `X-Lab` and `x-lab`.
- **On screen:** whether the two names are the same header.
- **Rules:** HTTP header names are case-insensitive. `X-Lab` and `x-lab` are the same header. The lab uses those two spellings as strings.
- **Failure to discover:** treat `x-lab` as a different header from `X-Lab`.
- **Sketch:** two spellings.
- **Simplified:** one header name.

### Lab 7 — Local cache and a deployed Worker (investigation)

- **Teaches:** `wrangler dev` uses a local cache. A deployed Worker uses Cloudflare’s network.
- **Reader controls:** list what the local run showed, and what a deploy would add.
- **On screen:** local facts beside deploy facts marked not run.
- **Rules:** the local run printed `HIT` and `Age: 0`. No Worker was deployed. **NOT RUN**. The Cache API page says cache contents do not replicate outside the originating data centre.
- **Failure to discover:** describe the laptop run as a measurement of a distant Cloudflare data centre.
- **Sketch:** two columns.
- **Simplified:** no account.

### Lab 8 — Stop the lab Worker (build)

- **Teaches:** clean-up stops the local server and checks that the port no longer answers.
- **Reader controls:** stop the lab Worker on port `8788`; request `/plain`; record the failure.
- **On screen:** refused or still answering.
- **Rules:** a stopped server fails the request. The project ports stay outside this lab. The reader records their own check.
- **Failure to discover:** close the terminal window and leave `workerd` running.
- **Sketch:** stop and request.
- **Simplified:** one local port.

---

## 6. Exercises and checkpoint questions with answers

### JavaScript exercise A — Where the answer came from

**Task.** `sourceOf(headers)` reads `x-answer` without regard to case. Return `cache`, `edge` or `origin` when that header has one of those values. Otherwise return `unknown`.

**Starter.** Always return `origin`.

**Hint.** Look up the header by lower-case name.

**Solution sketch.** Find the header whose name lower-cases to `x-answer`. Return its value when it is one of the three words.

**Check values, written here and tested by the script.** `{ "X-Answer": "edge" }` returns `edge`. `{ "x-answer": "cache" }` returns `cache`. `{ "X-Answer": "origin" }` returns `origin`. `{}` returns `unknown`.

### JavaScript exercise B — Cache hit

**Task.** `isHit(headers)` returns true when `cf-cache-status` is `HIT`, ignoring case.

**Starter.** Return true when any header contains `HIT`.

**Hint.** Read the one header.

**Solution sketch.** Return true only when the cache-status header equals `HIT` after upper-casing.

**Check values, written here and tested by the script.** `{ "CF-Cache-Status": "HIT" }` is true. `{ "cf-cache-status": "hit" }` is true. `{ "CF-Cache-Status": "MISS" }` is false. `{}` is false.

### Thinking 1

**Task.** The first response has no `CF-Cache-Status` and the body came from the Worker. Does the missing header mean the request failed?

**Answer.** No. The recorded first response was status `200`. The cache-status page says a Worker-generated response can be logged without a cache hit.

### Thinking 2

**Task.** A local request printed `CF-Cache-Status: HIT`. Does that prove a user in another country was served from a Cloudflare data centre?

**Answer.** No. The run was local Wrangler. No Worker was deployed.

### Thinking 3

**Task.** `cache.put` is documented to throw when `Cache-Control` says not to cache. The `/nostore` run returned `fresh` twice. What should the reader trust?

**Answer.** The recorded responses. Both were `fresh`. The client did not see a throw. The documentation sentence and the local result are both reported.

### Thinking 4

**Task.** A budget alert email arrives. Does usage stop?

**Answer.** No. The budget alerts page says the alerts are informational only and do not pause or limit usage.

### Checkpoint

1. **What does `wrangler dev` start?** A local server that runs the Worker in `workerd`.
2. **What does `cache.match` return when nothing is stored?** `undefined`.
3. **What does `HIT` mean on the cache-status page?** The resource was found in cache.
4. **What did the first lab request to `/plain` return?** `lab plain`.
5. **What did `/nostore` return on the second request?** `X-Lab: fresh`.
6. **What happened when the origin was stopped?** Status `500` and `Network connection lost`.
7. **Does a budget alert pause usage?** No.
8. **What must the optional account route do first?** Create a budget alert, and use least privilege.

---

## 7. The project

**Question.** Where did this request get its answer: cache, edge or origin?

**Level.** Intermediate.  
**Time.** 90 minutes.  
**Needs.** This chapter. Node.js and Wrangler, or the offline route. No Cloudflare account.

### Files to ship

- The Worker that sets `X-Answer` to `edge`, `origin` or `cache`.
- A local origin that returns `origin answer`.
- `wrangler.jsonc` for local dev.
- Two `curl` requests to `/edge` and two to `/from-origin`, with headers and bodies.
- A clean-up step that stops Wrangler and the origin and checks both ports.
- The recorded results, for the offline route.

### Loop

1. **Question.** Write the question above.
2. **Collect.** Start the origin and `wrangler dev`. Request `/edge` twice and `/from-origin` twice. Record status, body, `X-Answer` and `CF-Cache-Status`.
3. **Inspect.** For each request, say whether the answer came from the cache, from the Worker, or from the origin.
4. **Explain.** Say what the second request used. Say that this cache was Wrangler’s local cache. Say that a deploy was not run.
5. **Report.** The question, the four records, the four answers, the clean-up check, and the limits.
6. **Clean up.** Stop Wrangler and the origin. Check that ports `8787` and `8799` no longer answer.

### Recorded answer, for the coding agent

- First `/edge`: edge. Body `edge answer`. `X-Answer: edge`.
- Second `/edge`: cache. Body `edge answer`. `x-answer: cache`. `CF-Cache-Status: HIT`.
- First `/from-origin`: origin. Body `origin answer`. `X-Answer: origin`.
- Second `/from-origin`: cache. Body `origin answer`. `x-answer: cache`. `CF-Cache-Status: HIT`.

### Rubric

The report answers the question for each of the four requests. It includes the clean-up check. It does not include a token. It does not deploy. It says whether Wrangler was run or the offline route was used.

### Offline route

Use the four recorded requests above.

### Optional account route

**NOT RUN.** If a later reader uses an account they already have, the route starts with a budget alert and a least-privilege token. It ends by deleting the Worker it deployed and checking that the Worker list no longer contains it. This brief does not create that account. The local project does not need it.

### iTERMiNAL

The terminal can run `wrangler dev` and `curl`. Do not claim that a panel deploys a Worker.

---

## 8. Risks, disputed points and anything you could not verify

### Checked on the research machine

| Check | Result | Use in the chapter |
| --- | --- | --- |
| Wrangler | `4.177.0`, ready on `127.0.0.1:8787`, no login | Project |
| `/edge` twice | `edge`, then `cache` and `HIT` | Project |
| `/from-origin` twice | `origin`, then `cache` and `HIT` | Project |
| `/plain` twice | `lab plain` both times | Lab 1 |
| `/nostore` twice | `fresh` both times | Lab 3 |
| Origin stopped | status `500`, `Network connection lost` | Lab 4 |

### Could not verify

| Item | Why | What the chapter may say |
| --- | --- | --- |
| A deployed Worker | No account, and deploy was not requested | Mark deploy **NOT RUN**. |
| Cache behaviour in a Cloudflare data centre | Only local Wrangler ran | Say the headers came from local Wrangler. |
| A deployed fetch to a loopback origin | No deploy | Say the local fetch worked. Quote the deployed restriction. |
| Budget alert | No account | Quote the billing page. |

### Risks

- A reader may treat local `HIT` as a global cache measurement.
- The project header `X-Answer` is added by the teaching Worker. A real site may not send it.
- `no-store` did not produce a client-visible throw in the lab run. The chapter reports the run and the documentation sentence.
- Wrangler printed a proxy warning because proxy environment variables were set. The requests to `127.0.0.1` still succeeded.

### Lead decisions

Chapter ID `cloudflare` is proposed. This is a new chapter.

### Decisions already made

1. New chapter after `#cloud`.
2. Needs `#cloud` and `#http`.
3. Project: 90 minutes. Question: Where did this request get its answer: cache, edge or origin? Offline route required. The hands-on route uses `wrangler dev`.
4. Planned time: 162 minutes.
5. No account is created by this brief.

### Still open

The coding agent recounts the finished chapter. The lead decides the reading-order number. `#http` as a second need is proposed because the project reads response headers.

### Deliverables

1. **Chapter shell**.
2. **Labs 1 to 8**.
3. **JavaScript A and JavaScript B**, four thinking exercises, eight checkpoint questions.
4. **Project**, 90 minutes.
5. **Time recount** to 160–180. The plan is 162.
6. **Links** to `#cloud` and `#http`.

### Dependencies

- Labs after the Wrangler and cache sections.
- The project after the cache and origin sections.
- The time recount last.

---

*End of brief. Cloudflare only.*
