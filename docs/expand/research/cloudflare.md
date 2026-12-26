# Research brief: Cloudflare

This file is a research brief for a later coding agent. It is not the finished chapter. The prose uses British spelling. Runs marked **TESTED** were run on the research machine on 25 December 2026 (America/New_York). No Cloudflare account was created. No payment details were entered. No Worker was deployed. No key was written to a file.

Access date for sources fetched for this brief: **25 December 2026** (America/New_York).

This is a **new chapter**. `data/base/` has no `cloudflare.json`. The provider-neutral chapter is `#cloud`. `#http` is useful background for headers.

The reader’s machine is a Mac. The hands-on route uses `wrangler dev`. A Cloudflare account is optional and was **NOT RUN**. The local run did not ask for a login.

The planned chapter teaches the basics of the whole platform named below. A later chapter can go deeper on rule writing and production operations. That split is proposed in section 8. No named topic is cut.

---

## 1. Goals, prerequisites and position in the book

### Position

The curriculum map has no Cloudflare chapter. Proposed `needs`: `#cloud`, `#http`.

The reading-order number is a lead decision.

### After this chapter the reader can

- Say that nameservers answer for a zone, and read a recorded NS answer.
- Tell a proxied record from a DNS-only record, and say which record types can be proxied.
- Say what CDN caching does for a proxied hostname.
- Name the TLS modes, explain Flexible, and say what each mode does with a valid, expired, self-signed or missing origin certificate.
- Say that the WAF checks requests with rulesets, custom rules, managed rules and rate limiting rules.
- Say that DDoS protection is automatic on every plan for layers 3/4 and 7.
- Say that Tunnel uses outbound-only connections from `cloudflared`.
- Say that new static and full-stack apps should start with Workers, and that Pages remains available for existing projects.
- Choose KV, R2 or D1 for a supplied need.
- Decide where a local request got its answer from `CF-Cache-Status`, `Age`, timing and the origin log.

### Before this chapter

`#cloud` and `#http`. The offline route uses the recorded headers, bodies, timings and origin log.

### What this chapter does not teach

It does not teach AWS, Google Cloud or Microsoft Foundry. It does not deploy a Worker. It does not ask the reader to create an account.

---

## 2. What stays, what changes and what is new

This is a new chapter.

### New

- Nameservers, DNS records, proxied and DNS-only records, CDN caching and TLS modes.
- WAF, rate limiting and DDoS protection.
- Tunnel, Pages, Workers, KV, R2 and D1.
- A local Worker whose responses carry no header that states the answer.
- Eight labs, two JavaScript exercises, thinking exercises, checkpoint questions, and a 90-minute project with an offline route.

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
| Opening: the name and the request | 1,200 | 0 | 0 | 1 | 0 | 0 | 0 | 11.000 |
| Nameservers, records and proxy status | 1,500 | 6 | 1 | 1 | 0 | 0 | 0 | 14.000 |
| CDN caching and TLS modes | 1,500 | 6 | 1 | 1 | 0 | 0 | 0 | 14.000 |
| WAF, rate limiting and DDoS protection | 1,400 | 6 | 0 | 1 | 0 | 0 | 0 | 13.000 |
| Tunnel, Pages and Workers | 1,500 | 12 | 1 | 1 | 0 | 0 | 0 | 15.000 |
| KV, R2 and D1 | 1,200 | 6 | 0 | 1 | 0 | 0 | 0 | 12.000 |
| Local Worker and the origin log | 1,200 | 6 | 1 | 0 | 0 | 0 | 0 | 7.500 |
| Common mistakes, See it for real, terms | 700 | 0 | 0 | 0 | 0 | 0 | 0 | 3.500 |
| Practice | 1,800 | 6 | 0 | 2 | 2 | 4 | 8 | 72.000 |
| **Sum** | **12,000** | **48** | **4** | **8** | **2** | **4** | **8** | **162** |

Word check: 1200+1500+1500+1400+1500+1200+1200+700+1800 = 12,000. Line check: 6+6+6+12+6+6+6 = 48. The exercise column is labelled Py in the earlier briefs. Here it counts JavaScript exercises.

### Chapter shape

The shape in `docs/restructure/STYLE.md`. See it for real uses `wrangler dev`. The project uses the recorded local run.

---

## 4. Research notes per section, with sources

Section 4 records the sources. The lab results are in section 5. The project results are in section 7.

### Nameservers and DNS records

A zone’s nameservers are the servers that answer for that zone. **TESTED** on 25 December 2026: `dig +short NS example.com` returned `hera.ns.cloudflare.com.` and `elliott.ns.cloudflare.com.`. `dig +short A example.com` returned `172.66.147.243` and `104.20.23.154`. `dig +short NS cloudflare.com` returned `ns3.cloudflare.com.` through `ns7.cloudflare.com.`. These lookups used public DNS. They did not use a Cloudflare account.

### Proxied and DNS-only records

The proxy-status page, accessed 25 December 2026, says only A, AAAA and CNAME records can be proxied. A proxied query is answered with Cloudflare anycast addresses. A DNS-only query is answered with the origin address. Proxied records use TTL Auto, which is 300 seconds. The page’s example marks `blog` as Proxied and `shop` as DNS only. https://developers.cloudflare.com/dns/manage-dns-records/reference/proxied-dns-records/

The public `example.com` lookup is recorded as DNS data. This brief does not label that live answer proxied or DNS-only, because the lookup did not return a proxy-status field.

### CDN caching

The cache-responses page, accessed 25 December 2026, says `CF-Cache-Status` shows whether a resource was cached. `HIT` means the resource was found in cache. `MISS` means it was eligible and was served from the origin. Cloudflare sets `Age` on `HIT`, `STALE` and `UPDATING`. It does not set `Age` on `MISS`. https://developers.cloudflare.com/cache/concepts/cache-responses/

The Cache API page says `caches.default`, `cache.match` and `cache.put` read and write the cache from a Worker. Cache API contents do not replicate outside the originating data centre. https://developers.cloudflare.com/workers/runtime-apis/cache/

A local `wrangler dev` cache is not Cloudflare’s global network. The project records the local headers.

### TLS modes

The encryption-modes page, accessed 25 December 2026, names Off, Flexible, Full, Full (strict), and Strict (SSL-Only Origin Pull). Full uses HTTPS to the origin when the visitor uses HTTPS, and does not validate the origin certificate. Full (strict) validates the origin certificate. Strict is Enterprise only. https://developers.cloudflare.com/ssl/origin-configuration/ssl-modes/

The Off page, rechecked 25 December 2026, says Off redirects any HTTPS request to plaintext HTTP. https://developers.cloudflare.com/ssl/origin-configuration/ssl-modes/off/

The Flexible page, rechecked 25 December 2026, says HTTPS requests on port 443 are encrypted between the visitor and Cloudflare. Cloudflare uses HTTP to connect to the origin for those requests, so the origin does not need an SSL certificate for that traffic. The page diagram labels the visitor-to-Cloudflare hop encrypted and the Cloudflare-to-origin hop unencrypted. If the origin redirects HTTP to HTTPS, Flexible creates a redirect loop. https://developers.cloudflare.com/ssl/origin-configuration/ssl-modes/flexible/

The mixed-content page says that when a site loads all resources over HTTPS, visitors observe a lock icon in the address bar. The visitor’s browser judges the HTTPS connection it opened to Cloudflare. In Flexible that connection is encrypted, so the lock can appear, while the later hop from Cloudflare to the origin is HTTP. https://developers.cloudflare.com/ssl/troubleshooting/mixed-content-errors/

The Full page, rechecked 25 December 2026, says the origin certificate is not validated. It can be expired, self-signed, or missing a matching name. The origin must present a certificate, or visitors may see a 525 error. https://developers.cloudflare.com/ssl/origin-configuration/ssl-modes/full/

The Full (strict) page says the certificate must be within its validity period, chain to a trusted CA, and match the hostname. Otherwise visitors may see a 526 error. https://developers.cloudflare.com/ssl/origin-configuration/ssl-modes/full-strict/

The Strict page says connections to the origin always use SSL/TLS, and the origin certificate is validated the same way as Full (strict). Strict is Enterprise only. https://developers.cloudflare.com/ssl/origin-configuration/ssl-modes/ssl-only-origin-pull/

No zone TLS setting was changed. **NOT RUN**.

### WAF, rate limiting and DDoS

The WAF overview, accessed 25 December 2026, says the WAF checks incoming requests and filters traffic with rulesets. Custom rules, managed rules and rate limiting rules are listed features. Rate limiting rules define a limit and the action when the limit is reached. https://developers.cloudflare.com/waf/

The request-rate page, rechecked 25 December 2026, uses a rule with Requests `1`. Request 1 sets the counter to 1 and is allowed, because the counter is within the limit. A later matching request that raises the counter to 2 is blocked, because the counter is above the limit. With a limit of 2, the same rule therefore allows the requests that set the counter to 1 and 2, and blocks the request that raises the counter to 3. https://developers.cloudflare.com/waf/rate-limiting-rules/request-rate/

The rate limiting rules page says counting is not designed to allow a precise number of requests to reach the origin. There may be a delay of up to a few seconds between detecting a request and updating the counters. Excess requests can still reach the origin before a block is enforced. https://developers.cloudflare.com/waf/rate-limiting-rules/

The DDoS page, accessed 25 December 2026, says Cloudflare automatically detects and mitigates DDoS attacks. Standard protection covers layers 3/4 and layer 7 on every plan in the availability table. https://developers.cloudflare.com/ddos-protection/

No WAF rule was created. **NOT RUN**.

### Tunnel, Pages and Workers

The Tunnel page, accessed 25 December 2026, says `cloudflared` creates outbound-only connections to Cloudflare. The origin does not need a publicly routable IP address. https://developers.cloudflare.com/cloudflare-one/connections/connect-networks/

The Pages overview, accessed 25 December 2026, says that for new static sites and full-stack applications, the reader should start with Workers. Pages can still deploy by Git, Direct Upload or the command line. https://developers.cloudflare.com/pages/

**TESTED** Wrangler 4.177.0. `wrangler dev` printed `Ready on http://127.0.0.1:8786`. No deploy was run.

### KV, R2 and D1

The storage-options page, accessed 25 December 2026, says Workers KV is key-value storage, R2 is object storage, and D1 is a lightweight SQL database. https://developers.cloudflare.com/workers/platform/storage-options/

No KV namespace, R2 bucket or D1 database was created. **NOT RUN**.

### What is simplified

The local Worker stands in front of a local origin. It is not a zone, a nameserver or the global cache. The project asks the reader to use the recorded headers, timing and origin log.

---

## 5. Analogy, pictures and lab specifications

### Main analogy

Nameservers are the desk that answers “where is this name?”. A proxied record sends the visitor to Cloudflare first. A DNS-only record hands out the origin address. The cache is a copy kept near the visitor. The WAF is the check at the door. Tunnel is a connection the origin opens outward, so the door on the origin can stay shut to strangers.

### Pictures

Original drawings: a proxied name and a DNS-only name; a cache HIT beside a miss that reaches the origin; Tunnel as an outbound line. Do not copy the Cloudflare dashboard.

### Accessibility rules for every lab

Offline. Keyboard. One column at about 390 px. Light and dark, state not by colour alone. Reduced motion: step buttons. Say when a result came from the local Worker and when a sentence came from a Cloudflare page.

### Lab 1 — Nameservers for the lab name (investigation)

- **Teaches:** a recorded NS answer names the servers for that zone.
- **Reader controls:** read the recorded lookup for `example.com`.
- **On screen:** the two nameserver names.
- **Rules:** the recorded answer is `hera.ns.cloudflare.com.` and `elliott.ns.cloudflare.com.`.
- **Failure to discover:** treat the A addresses as nameservers.
- **Sketch:** one name and two NS cards.
- **Simplified:** one public lookup. No account.

### Lab 2 — Proxied or DNS-only (investigation)

- **Teaches:** the documentation example answers a proxied name and a DNS-only name differently.
- **Reader controls:** read the page example. `blog` is Proxied and its content is `192.0.2.1`. `shop` is DNS only and its content is `192.0.2.2`.
- **On screen:** the address a DNS query receives for each name.
- **Rules:** `blog.example.com` is answered with Cloudflare anycast addresses. `shop.example.com` is answered with `192.0.2.2`.
- **Failure to discover:** expect `192.0.2.1` as the DNS answer for the proxied name.
- **Sketch:** two record cards.
- **Simplified:** the documentation example. No zone was edited.

### Lab 3 — Which records can be proxied (adjust)

- **Teaches:** only A, AAAA and CNAME records can be proxied.
- **Reader controls:** choose A, MX or TXT.
- **On screen:** whether that type can be proxied.
- **Rules:** A can be proxied. MX and TXT are always DNS-only.
- **Failure to discover:** proxy an MX record so mail passes through the HTTP proxy.
- **Sketch:** three record-type cards.
- **Simplified:** the proxy-status rule. No zone was edited.

### Lab 4 — Origin certificate in each TLS mode (investigation)

- **Teaches:** each TLS mode treats a valid, expired, self-signed or missing origin certificate differently.
- **Reader controls:** choose Off, Flexible, Full, Full (strict) or Strict. Then choose a valid certificate, an expired certificate, a self-signed certificate, or no certificate. The visitor request is HTTPS. The lab uses the default trust store.
- **On screen:** what the cited page says happens.
- **Rules:** Off redirects the HTTPS request to HTTP, so the origin certificate is not the connection the visitor keeps. Flexible encrypts the visitor hop and uses HTTP to the origin, so a valid, expired, self-signed or missing origin certificate is not checked on that hop; if the origin redirects HTTP to HTTPS, the Flexible page says the result is a redirect loop. Full does not validate the certificate, so a valid, expired or self-signed certificate can be used; a missing certificate can produce 525. Full (strict) accepts a valid certificate that meets the three requirements, and an expired, self-signed or missing certificate can produce 526. Strict validates the certificate the same way as Full (strict), always uses HTTPS to the origin, and is Enterprise only.
- **Failure to discover:** treat an expired certificate as a Full failure, or treat a missing certificate as acceptable in Full (strict).
- **Sketch:** five mode cards and four certificate cards.
- **Simplified:** the documentation. No certificate was checked. **NOT RUN**.

### Lab 5 — A rate limit and a DDoS rule (investigation)

- **Teaches:** with a limit of 2, the first two matching requests stay within the limit, and the third is blocked. Counting can lag by a few seconds. DDoS protection is automatic.
- **Reader controls:** read a supplied rule: path `/lab`, limit 2 requests, action block. Then read three supplied matching requests, numbered 1, 2 and 3.
- **On screen:** allow or block for each request, and whether DDoS protection needs a custom rule to be on.
- **Rules:** request 1 sets the counter to 1 and is allowed. Request 2 sets the counter to 2 and is allowed. Request 3 raises the counter above 2 and is blocked. The request-rate page uses that counter rule for a limit of 1, and the same rule with a limit of 2 allows requests 1 and 2. The rate limiting rules page says counting can lag by a few seconds, so an excess request can still reach the origin before the block. The DDoS page says protection is automatic.
- **Failure to discover:** block request 2 because the count has reached the limit, or wait for a custom rule before DDoS protection applies.
- **Sketch:** a counter and three request cards.
- **Simplified:** a supplied rule. No WAF rule was created.

### Lab 6 — Tunnel direction (investigation)

- **Teaches:** `cloudflared` opens the connection outward.
- **Reader controls:** read the Tunnel page sentence about outbound-only connections.
- **On screen:** which side starts the connection.
- **Rules:** the origin starts the connection to Cloudflare. The page says the connection is outbound-only.
- **Failure to discover:** open an inbound port on the origin and call that a Tunnel.
- **Sketch:** an origin box and an outbound arrow.
- **Simplified:** the documentation. `cloudflared` was **NOT RUN**.

### Lab 7 — KV, R2 or D1 (adjust)

- **Teaches:** the three products fit different stored shapes.
- **Reader controls:** choose a need: a short configuration value, a large file, or a table of orders.
- **On screen:** KV, R2 or D1.
- **Rules:** a short configuration value is KV. A large file is R2. A table of orders is D1.
- **Failure to discover:** store the order table in KV because KV is the first product on the page.
- **Sketch:** three need cards.
- **Simplified:** the storage-options page. No store was created.

### Lab 8 — A lab path that is not cached (investigation)

- **Teaches:** a response can come from the Worker with no cache status.
- **Reader controls:** read this supplied lab response for `/lab-note`: status 200, body `lab note`, `Cache-Control: max-age=60`, no `CF-Cache-Status`, no `Age`. The origin log is empty.
- **On screen:** the body, the headers and the origin log.
- **Rules:** the body is `lab note`. `CF-Cache-Status` is absent. `Age` is absent. The origin log is empty. The lab stops at those records.
- **Failure to discover:** call the response a cache HIT because the body arrived.
- **Sketch:** one response card and an empty log.
- **Simplified:** a supplied lab record. It is not a project path.

---

## 6. Exercises and checkpoint questions with answers

### JavaScript exercise A — Cache evidence

**Task.** `fromCache(headers)` receives a header object. Return true only when `CF-Cache-Status` is `HIT`, ignoring case, and `Age` is present. Otherwise return false.

**Starter.** Return true when any header is present.

**Hint.** A miss in the local run had neither header. A hit had both.

**Solution sketch.** Read the cache status without caring about case. Return true only when that status is `hit` and `Age` or `age` is present.

**Check values, written here and tested by the script.** `{ "CF-Cache-Status": "HIT", "Age": "0" }` is true. `{ "cf-cache-status": "hit", "age": "0" }` is true. `{ "Cache-Control": "max-age=60" }` is false. `{}` is false. `{ "CF-Cache-Status": "HIT" }` is false.

### JavaScript exercise B — Origin contact

**Task.** `originWasAsked(logLines, path)` returns true when any log line equals `origin saw` followed by a space and the path. Otherwise return false.

**Starter.** Return true when the log has any line.

**Hint.** Match the path. A line for another path does not count.

**Solution sketch.** Build the line `origin saw ${path}`. Return whether the log contains that line.

**Check values, written here and tested by the script.** Log `["origin saw /lab-item"]` and path `/lab-item` is true. The same log and path `/lab-note` is false. An empty log and path `/lab-item` is false.

### Thinking 1

**Task.** A DNS query for a DNS-only A record returns the origin address. Can Cloudflare cache the later HTTP request for that name?

**Answer.** No. The proxy-status page says a DNS-only record does not route HTTP traffic through Cloudflare, so Cloudflare cannot cache those requests.

### Thinking 2

**Task.** Full mode connects to the origin over HTTPS. Does it validate the origin certificate?

**Answer.** No. The encryption-modes page says Full does not validate the origin certificate. Full (strict) does.

### Thinking 3

**Task.** A local hit response has `CF-Cache-Status: HIT` and `Age: 0`. Does that prove the response came from Cloudflare’s global cache?

**Answer.** No. The local run used `wrangler dev`. The Cache API page says cache contents do not replicate as the global CDN does.

### Thinking 4

**Task.** The Pages overview is open, and the reader is starting a new full-stack app. Where does that page say to start?

**Answer.** With Cloudflare Workers.

### Checkpoint

1. **Which record types can be proxied?** A, AAAA and CNAME.
2. **What TTL does a proxied record use by default?** Auto, which is 300 seconds.
3. **What does `CF-Cache-Status: HIT` mean on the cache page?** The resource was found in cache.
4. **Which TLS mode validates the origin certificate and is available beyond Enterprise?** Full (strict).
5. **With a rate limit of 2, what happens to matching requests 1, 2 and 3?** Requests 1 and 2 are allowed. Request 3 is blocked. Counting can lag by a few seconds.
6. **Which side starts a Tunnel connection?** The origin, through `cloudflared`, outbound to Cloudflare.
7. **Which product fits a table of orders?** D1.
8. **In the recorded lab response for `/lab-note`, was `Age` present?** No.

---

## 7. The project

**Question.** Where did this request get its answer: the Worker, the cache, or the origin?

**Level.** Intermediate.  
**Time.** 90 minutes.  
**Needs.** This chapter. Wrangler, or the offline route. No Cloudflare account.

### Files to ship

- A Worker on port 8786. `/page` returns `page body` and stores that response. `/item` fetches `http://127.0.0.1:8798/item` and stores that response. The Worker sets `Cache-Control: max-age=60`. It sets no header that states the answer.
- An origin on port 8798 that appends `origin saw /item` to its log and returns `origin body`.
- Two requests to `/page` and two requests to `/item`, with the status, body, `CF-Cache-Status`, `Age`, timing and origin log.
- The recorded run, for the offline route.

### Loop

1. **Question.** Write the question above.
2. **Collect.** Start the origin and the Worker with an empty cache. Request each path twice.
3. **Inspect.** Read the headers, the timing and the origin log after each request.
4. **Explain.** Say where each response came from. Use the cache status, `Age`, the origin log and the timing. Say that the local cache is not the global network.
5. **Report.** The four responses, the origin log, and the four decisions.
6. **Clean up.** Stop the Worker and the origin.

### Recorded answer, for the coding agent

**TESTED** with Wrangler 4.177.0, Worker `http://127.0.0.1:8786`, origin `127.0.0.1:8798`. The cache directory was cleared before this run. No response contained a header that states the answer.

| Request | Time | Status | Body | `CF-Cache-Status` | `Age` | Origin log after the request |
| --- | ---: | --- | --- | --- | --- | --- |
| first `/page` | 25.5 ms | 200 | `page body` | absent | absent | empty |
| second `/page` | 12.0 ms | 200 | `page body` | `HIT` | `0` | empty |
| first `/item` | 13.7 ms | 200 | `origin body` | absent | absent | `origin saw /item` |
| second `/item` | 10.4 ms | 200 | `origin body` | `HIT` | `0` | still one line |

Decisions:
- first `/page`: the Worker built the body. The origin log stayed empty, and the response had no cache status.
- second `/page`: the cache. The response had `HIT` and `Age: 0`, and the origin log stayed empty.
- first `/item`: the origin. The origin log gained `origin saw /item`, and the response had no cache status.
- second `/item`: the cache. The response had `HIT` and `Age: 0`, and the origin log gained no new line.

Timing supports the cache decisions: each second request was faster than the matching first request. Timing is supporting evidence. The headers and the origin log are the definite records.

### Rubric

The report decides each of the four requests. It includes `CF-Cache-Status`, `Age`, timing and the origin log. It does not invent a header that states the answer. It does not deploy a Worker. It says whether Wrangler was run or the offline route was used.

### Offline route

Use the table above. Wrangler version 4.177.0.

### Optional account route

**NOT RUN.** If a later reader uses an account they already have, the route starts with a budget alert. It does not change nameservers for a domain the reader does not control. This brief does not create that account.

### iTERMiNAL

The terminal can run `wrangler dev`. Do not claim that a panel deploys a Worker.

---

## 8. Risks, disputed points and anything you could not verify

### Checked on the research machine

| Check | Result | Use in the chapter |
| --- | --- | --- |
| NS `example.com` | `hera.ns.cloudflare.com.` and `elliott.ns.cloudflare.com.` | Lab 1 |
| A `example.com` | `172.66.147.243` and `104.20.23.154` | Section 4 |
| Local project run | the four-row table in section 7 | Project and offline route |
| Wrangler | 4.177.0, Ready on port 8786 | Project |

### Could not verify

| Item | Why | What the chapter may say |
| --- | --- | --- |
| A Cloudflare zone | No account was used | Quote the DNS, TLS, WAF and Tunnel pages. Mark zone changes **NOT RUN**. |
| Global `CF-Cache-Status` | The run was local | Teach the cache page, and label the local headers as a local run. |
| Proxy status of `example.com` | The DNS lookup returned no proxy field | Record the addresses. Do not label that lookup proxied or DNS-only. |

### Risks

- A reader may treat the local cache as the global CDN. The chapter says the local cache is local.
- A reader may look for a header that states the answer. The rewritten Worker does not set one.

### Split

One 162-minute chapter can teach the basics named in this brief. A second chapter is the right place for writing WAF expressions and running a production zone. This brief does not cut a named topic to make room.

### Lead decisions

Do not choose file names, lab IDs or widget structure. Chapter ID `cloudflare` is proposed.

### Decisions already made

1. New chapter after `#cloud`.
2. Needs `#cloud` and `#http`.
3. Project: 90 minutes. Question: Where did this request get its answer: the Worker, the cache, or the origin?
4. Planned time: 162 minutes.
5. The Worker sets no header that states the answer.
6. No account is created by this brief.

### Still open

The coding agent recounts the finished chapter. The lead decides the reading-order number.

### Deliverables

1. **Chapter shell** in the style guide shape.
2. **Labs 1 to 8**, offline, with the rules above.
3. **JavaScript A and JavaScript B**, four thinking exercises, eight checkpoint questions.
4. **Project**, 90 minutes.
5. **Time recount** to 160–180. The plan is 162.
6. **Links** to `#cloud` and `#http`.

### Dependencies

- Labs after the sections they test.
- The project after the caching and Worker sections.
- The time recount last.

---

*End of brief. Cloudflare only.*
