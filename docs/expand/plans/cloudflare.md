# Build plan: Cloudflare

This plan is for a new chapter. It is a build plan. It is not chapter text. Do not build the chapter until Gotti approves this plan.

Brief: `docs/expand/research/cloudflare.md`. Checks: `docs/expand/research/cloudflare-checks.py`. Copied from PR #98 without merging that pull request. The brief is unverified. Every claim the chapter prints is rechecked on the day of writing. Do not invent headers or timings. Run them, or mark them NOT RUN.

Access date for sources fetched for this plan: **26 December 2026** (America/New_York). The brief’s access date was 25 December 2026.

British spelling in prose. Code, commands, product names and interface labels stay as they are. Wave 1 rules in `docs/expand/PLAN.md` apply. The brief’s 162 minutes and 12,000 words are not a target.

## Identity

| Item | Value |
| --- | --- |
| ID | `cloudflare` |
| Title | Cloudflare |
| Part | Servers and Cloud (`srv`) |
| Place | After `#gcp`, before `#terraform`. See Positions. |
| Proposed file number | `0786`, after the proposed `gcp` file and before `0790` (`terraform`). The lead chooses the number. |
| Level | intermediate |
| Planned time | 120 to 180 minutes. Recount after the text exists. |
| Project time | 90 minutes, stated on the project, outside the chapter total. |

Proposed `needs`, at most three: `#cloud`, `#http`, `#dns`. Link `#tls` for certificates. `#dns` is chapter 45 and already teaches nameservers. `#http` is chapter 46 and already teaches HTTP. The dedicated `#tls` chapter is later, so this chapter links it and does not depend on it.

The brief proposed `needs`: `#cloud` and `#http`. This plan adds `#dns` because the first labs read nameserver and proxy records.

The lead places the chapter and updates Next links in the chapter-add commit. Permanent IDs stay.

Curriculum numbers on this checkout: `#dns` is 45, `#http` is 46, `#cloud` is 84, `#terraform` is 85, `#tls` is 116. The book has 198 chapters.

## Positions

Keep the suggested place, after `#gcp` and before `#terraform`. Cloudflare is an edge platform. It still belongs with the platform chapters that follow the provider-neutral cloud chapter. `#terraform` can then describe resources in files.

A place next to `#dns` would put Cloudflare before `#cloud`. The reader would meet proxy status before the cloud chapter that introduces rented networks and HTTP in front of an origin. The later place is better.

## What the reader can do

- Read an NS answer and say that nameservers answer for a zone. Link `#dns`.
- Tell a proxied record from a DNS-only record, and name the record types that can be proxied.
- Say what a cache HIT and a MISS mean, and when `Age` is set.
- Name the TLS modes, including Automatic SSL/TLS as the default and Custom SSL/TLS as the way to choose a named mode.
- Say that the WAF checks requests with rulesets, and that DDoS protection is automatic.
- Say that `cloudflared` opens an outbound connection.
- Say that a new static or full-stack app should start with Workers, and that Pages remains for existing projects.
- Choose KV, R2 or D1 for a supplied need.
- Decide where a local request got its answer from cache status, `Age`, timing and the origin log.

## Sections

1. The name and the request. Link `#dns` and `#http`.
2. Proxy status, record types and TTL.
3. Cache responses and the local cache.
4. TLS modes to the origin. Link `#tls`.
5. WAF, rate limits and DDoS protection.
6. Tunnel, Workers and Pages.
7. KV, R2 and D1.
8. The local Worker and the origin log.
9. Common mistakes, See it for real, terms. Sources sit at the end.

## Labs

Every lab control changes the evidence. Neither the lab nor the text just above it shows the answer. Teach before the lab. A wrong answer says where to look. Typed boxes are only for numbers, checksums and short names. A nameserver name may be a typed short name only if the lab does not print that name as the answer. Prefer a choice when the lookup is on screen.

| Lab | Control | Question | Answer |
| --- | --- | --- | --- |
| 1 Nameservers | Choose the NS lookup or the A lookup for `example.com`. The answer changes. | Which selected answer names the servers for the zone? | Choice. Do not print the NS names in the text above the lab. |
| 2 Proxy | Choose the proxied name or the DNS-only name from the documentation example. The DNS answer changes. | What kind of address does this query receive? | Choice: anycast, or the origin address. |
| 3 Record type | Choose A, AAAA, CNAME, MX or TXT. Whether it can be proxied changes. Also choose a name that has two A records, one of them proxied. | Can this record be proxied, and what happens when one A record on the name is proxied? | Choice. |
| 4 TLS mode | Choose the mode and the origin certificate. The documented result changes. | What does this mode do with this certificate? | Choice. Include Automatic SSL/TLS as a separate control that does not pick a named mode by itself. |
| 5 Rate limit | Change the limit, then step through matching requests. Allow or block changes. | Which request is the first one blocked? | Typed number, because the count is not printed as the answer. Or a choice of request number. Prefer the choice if the counter value is on screen. |
| 6 Tunnel | Choose inbound port or outbound `cloudflared`. | Which side starts the connection? | Choice. |
| 7 Storage | Choose the need. | Which product fits this need? | Choice: KV, R2 or D1. |
| 8 Cache record | Choose a supplied lab response. Headers and the origin log change. | Where did this response come from? | Choice: Worker, cache, or origin. The brief’s lab printed that `Age` was absent and then asked the checkpoint whether `Age` was present. Ask where the response came from. |

Do not label the live `example.com` lookup as proxied or DNS-only. The lookup returns addresses and no proxy field.

This planning pass ran `dig` on 26 December 2026. NS `example.com` returned `hera.ns.cloudflare.com.` and `elliott.ns.cloudflare.com.`. A `example.com` returned `104.20.23.154` and `172.66.147.243`. NS `cloudflare.com` returned `ns3.cloudflare.com.` through `ns7.cloudflare.com.`. The two A addresses match the brief. Their order was swapped.

## Exercises

- JavaScript A, `fromCache(headers)`. Return true only when `CF-Cache-Status` is `HIT`, ignoring case, and `Age` is present.
- JavaScript B, `originWasAsked(logLines, path)`. Return true when a log line equals `origin saw` followed by a space and the path.
- Four thinking exercises. A DNS-only name is not cached by Cloudflare. Full mode does not validate the origin certificate. A local HIT is not the global cache. A new full-stack app starts with Workers.
- Eight checkpoint questions. Rewrite checkpoint 8. Answers are choices, except a number or a short name. Proxied TTL Auto is 300 seconds, which may be a typed number if the lab does not print 300.

## Project

**Question.** Where did this request get its answer: the Worker, the cache, or the origin?

**Time.** 90 minutes. Wrangler, or the offline route. No Cloudflare account.

**Files to ship**, each downloadable from the book:

- `cloudflare-worker.mjs`, the Worker. `/page` returns `page body` and stores that response. `/item` fetches the local origin and stores that response. The Worker sets `Cache-Control: max-age=60`. It sets no header that states the answer.
- `cloudflare-origin.py`, the origin on port 8798. It appends `origin saw /item` and returns `origin body`.
- `wrangler.toml`, naming the Worker and the local port 8786.
- `cloudflare-project-recorded.txt`, the four-request record: status, body, `CF-Cache-Status`, `Age`, timing and origin log.
- A short note in the project text: unset proxy variables for the local run, or the Worker fetch to `127.0.0.1` can fail.

**Loop.** Start the origin and the Worker with an empty cache. Request each path twice. Read headers, timing and the origin log. Decide each request. Say that the local cache is not the global network. Stop both processes.

**What this pass ran, 26 December 2026.** Wrangler 4.177.0 printed `Ready on http://127.0.0.1:8786`. With an empty cache, first `/page` returned 200 and `page body`, with no `CF-Cache-Status` and no `Age`, in 28.6 ms. Second `/page` returned `HIT` and `Age` 0, in 2.9 ms. That pair matches the brief’s cache lesson for `/page`.

The `/item` pair did not complete. The Worker returned 500. A direct request to the origin on port 8798 timed out, and the origin log recorded `origin saw /` rather than `origin saw /item`. This environment sets proxy variables. The `/item` result is NOT RUN as a successful capture. Do not ship a four-row table from this pass.

The brief’s 25 December table stays the research record until the chapter captures all four requests from the shipped files, with the proxy unset, and the origin log shows `origin saw /item` only when `/item` was requested.

**Offline route.** Use the completed recorded table. The chapter writes that file only after the four requests succeed.

**Optional account route.** NOT RUN. Do not create an account, change nameservers, or deploy a Worker.

Before the chapter is reported, do this project from the built book, start to finish, using only the downloads.

## Claims checked

Confirmed on 26 December 2026:

- Only A, AAAA and CNAME records can be proxied. MX and TXT are always DNS-only.
- A proxied query is answered with anycast addresses. A DNS-only query is answered with the origin address.
- Proxied TTL Auto is 300 seconds.
- If several A or AAAA records share a name and at least one is proxied, all of them are treated as proxied.
- `HIT` means the resource was found in cache. `MISS` means it was eligible and served from the origin.
- Cloudflare sets `Age` on `HIT`, `STALE` and `UPDATING`. It does not set `Age` on `MISS`, on `EXPIRED` or `REVALIDATED` when the request revalidated, or on `DYNAMIC`, `BYPASS` and `NONE`/`UNKNOWN`. An origin `Age` on an uncacheable response can be passed through.
- A Worker response generated without a subrequest is logged as cache status `none/unknown`.
- Cache API contents do not replicate outside the originating data centre.
- Automatic SSL/TLS is the default. Custom SSL/TLS is how a named mode is chosen.
- The modes overview says Off uses no encryption and cleartext HTTP. The Off page says an HTTPS request is redirected to plaintext HTTP.
- Flexible encrypts the visitor hop and uses HTTP to the origin. An origin redirect from HTTP to HTTPS creates a loop.
- Full does not validate the origin certificate. A missing certificate can produce 525. Full (strict) validates validity, a trusted CA and the hostname, or the visitor can see 526. Strict always uses HTTPS to the origin, validates like Full (strict), and is Enterprise only.
- With a limit of 2, requests 1 and 2 are allowed and request 3 is blocked. Counting can lag by a few seconds.
- DDoS protection is automatic.
- `cloudflared` creates outbound-only connections. The fetched Tunnel page also says Cloudflare Mesh is the default connector for private access, and Tunnel is the connector for publishing a public application.
- New static and full-stack apps should start with Workers. Pages can still be deployed.
- KV holds short values, R2 holds objects, and D1 holds relational data.
- Wrangler’s current npm version on 26 December 2026 is 4.177.0.

## Corrections

1. Automatic SSL/TLS is the default. The brief taught only the named modes.
2. Off. Teach both official sentences: the overview’s cleartext HTTP, and the Off page’s redirect from HTTPS to plaintext HTTP.
3. Mixed proxy status. If one A or AAAA record on a name is proxied, every A or AAAA record on that name is treated as proxied.
4. `Age`. The brief’s HIT and MISS rule is incomplete. Include the other statuses, and the case where an origin `Age` is passed through.
5. A Worker-generated response is logged as `none/unknown`. The brief said the local first response had no cache status. Keep the local header record labelled as a local run, and use the log sentence for the Cloudflare network.
6. Tunnel. The fetched page now separates Mesh, the default for private access, from Tunnel, used to publish a public application. The outbound-only `cloudflared` claim still holds.
7. Needs. Add `#dns`. Link `#tls`.
8. Labs. Rewrite Lab 1, Lab 2 and checkpoint 8 so the answer is not printed.
9. Wrangler 4.177.0 is still current. This pass reran `/page` only. The `/item` pair is NOT RUN as a success.
10. Time. Plan 120 to 180 minutes. Do not target 162 or 12,000 words.
11. Do not label the live `example.com` addresses as proxied or DNS-only.

## What must be captured

- `dig` NS and A for `example.com`, labelled with the capture date. Do not call those addresses proxied or DNS-only.
- Wrangler version and the Ready line.
- The four project requests from the shipped files, with proxy variables unset: status, body, `CF-Cache-Status`, `Age`, timing and origin log.
- Confirmation that the Worker and the origin stop, and that both ports refuse the next request.

## What cannot be run

- A Cloudflare account, a zone change, a global cache lookup, a WAF rule, a TLS certificate check, and `cloudflared`. NOT RUN. Do not create an account or deploy a Worker.
- The `/item` half of the local project, on this planning pass. NOT RUN as a successful result.
- Pages, KV, R2 and D1 on a real account. NOT RUN. Teach them from the documentation.

## Sources to recheck on the day of writing

Proxy status, https://developers.cloudflare.com/dns/manage-dns-records/reference/proxied-dns-records/. Cache responses, https://developers.cloudflare.com/cache/concepts/cache-responses/. Encryption modes, https://developers.cloudflare.com/ssl/origin-configuration/ssl-modes/. Off, Flexible, Full, Full (strict) and Strict: the mode pages named in the brief. WAF, https://developers.cloudflare.com/waf/. Rate limiting, DDoS, Tunnel, Pages, storage options and the Cache API: the pages named in the brief. Tunnel page fetched 26 December 2026, https://developers.cloudflare.com/cloudflare-one/connections/connect-networks/.
