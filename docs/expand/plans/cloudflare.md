# Build plan: Cloudflare

This plan is for a new chapter. Gotti approved it on 26 December 2026, with the corrections in that approval. Do not build this chapter until the aws chapter is reported. This pull request corrects the plan only.

Brief: `docs/expand/research/cloudflare.md`. Checks: `docs/expand/research/cloudflare-checks.py`. Copied from PR #98 without merging that pull request. The brief is unverified. Every claim the chapter prints is rechecked on the day of writing. Do not invent headers or timings. Run them, or mark them NOT RUN in this plan. The reader's text never says NOT RUN. Where a step needs an account, the chapter writes "This needs an account".

Access date for sources fetched for this plan: **26 December 2026** (America/New_York). The brief’s access date was 25 December 2026.

British spelling in prose. Code, commands, product names and interface labels stay as they are. Wave 1 rules in `docs/expand/PLAN.md` apply. The brief’s 162 minutes and 12,000 words are not a target.

Gotti approved the position and the needs.

## Identity

| Item | Value |
| --- | --- |
| ID | `cloudflare` |
| Title | Cloudflare |
| Part | Servers and Cloud (`srv`) |
| Place | After `#gcp`, before `#terraform`. Approved. |
| File number | `0786`, after the `gcp` file and before `0790` (`terraform`). |
| Level | intermediate |
| Planned time | 120 to 180 minutes. Recount after the text exists. |
| Project time | 90 minutes, stated on the project, outside the chapter total. |

`needs`, at most three: `#cloud`, `#http`, `#dns`. Approved. Link `#tls` for certificates. `#dns` already teaches nameservers. `#http` already teaches HTTP. The dedicated `#tls` chapter is later, so this chapter links it and does not depend on it.

The lead places the chapter and updates Next links in the chapter-add commit. Permanent IDs stay.

## Positions

Approved: after `#gcp` and before `#terraform`. Cloudflare is an edge platform. It still belongs with the platform chapters that follow the provider-neutral cloud chapter.

## Analogy and pictures

Main analogy, from the brief. Nameservers are the desk that answers “where is this name?”. A proxied record sends the visitor to Cloudflare first. A DNS-only record hands out the origin address. The cache is a copy kept near the visitor. The WAF is the check at the door. Tunnel is a connection the origin opens outward, so the door on the origin can stay shut to strangers.

Opening picture: a proxied name and a DNS-only name. The reader sees the visitor go to Cloudflare first, or receive the origin address. The reader does not control this drawing.

Other pictures, all original drawings. Do not copy the Cloudflare dashboard.

- A cache HIT beside a miss that reaches the origin. The reader does not control this drawing. Lab 8 is the control that chooses a supplied response.
- Tunnel as an outbound line. The reader does not control this drawing. Lab 6 is the control that chooses which side starts the connection.

The reader controls the eight labs. The reader does not control the three drawings.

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

1. The name and the request. Link `#dns` and `#http`. Opening picture: a proxied name and a DNS-only name.
2. Proxy status, record types and TTL.
3. Cache responses and the local cache.
4. TLS modes to the origin. Link `#tls`.
5. WAF, rate limits and DDoS protection.
6. Tunnel, Workers and Pages.
7. KV, R2 and D1.
8. The local Worker and the origin log.
9. Common mistakes, See it for real, terms. Sources sit at the end.

## Labs

Every lab control changes the evidence. Neither the lab nor the text just above it shows the answer. Before Check, the lab shows only the setup. After Check, the lab may show the outcome. Teach before the lab. A wrong answer says where to look. Typed boxes are only for numbers, checksums and short names. Prefer a choice when the lookup is on screen.

| Lab | Before Check | After Check | Question | Answer |
| --- | --- | --- | --- | --- |
| 1 Nameservers | Choose the NS lookup or the A lookup. Show the selected answer. Do not say which answer names the servers. | The selected answer stays the evidence. | Which selected answer names the servers for the zone? | Choice. Do not print the NS names in the text above the lab. |
| 2 Proxy | Choose the proxied name or the DNS-only name. Show the DNS answer. Do not name the kind of address. | The address stays the evidence. | What kind of address does this query receive? | Choice: anycast, or the origin address. |
| 3 Record type | Choose A, AAAA, CNAME, MX or TXT, and the mixed A-record name. Show the type. Do not say whether it can be proxied. | Show whether that type can be proxied, and what the mixed name does. | Can this record be proxied, and what happens when one A record on the name is proxied? | Choice. |
| 4 TLS mode | Choose the mode and the origin certificate. Show the mode and the certificate. Do not show the documented result. Include Automatic SSL/TLS as a separate control. | Show what the cited page says happens. | What does this mode do with this certificate? | Choice. |
| 5 Rate limit | Change the limit, then step through matching requests. Show the limit and the request numbers. Do not show allow or block. | Show allow or block for the requests already stepped. | Which request is the first one blocked? | Choice of request number. |
| 6 Tunnel | Choose inbound port or outbound `cloudflared`. Show the choice. Do not say which side starts the connection. | Show which side started it. | Which side starts the connection? | Choice. |
| 7 Storage | Choose the need. Show the need. Do not name the product. | Show the product after Check, or leave the reader to choose. | Which product fits this need? | Choice: KV, R2 or D1. |
| 8 Cache record | Choose a supplied lab response. Show the path. Do not show the headers or the origin log. | Show the headers and the origin log. | Where did this response come from? | Choice: Worker, cache, or origin. |

Do not label the live `example.com` lookup as proxied or DNS-only. The lookup returns addresses and no proxy field.

This planning pass ran `dig` on 26 December 2026. NS `example.com` returned `hera.ns.cloudflare.com.` and `elliott.ns.cloudflare.com.`. A `example.com` returned `104.20.23.154` and `172.66.147.243`. NS `cloudflare.com` returned `ns3.cloudflare.com.` through `ns7.cloudflare.com.`. The two A addresses match the brief. Their order was swapped.

Other labs were checked for the same fault. Labs 1, 2, 6, 7 and 8 keep the verdict off the screen until Check. Labs 3, 4 and 5 now hide the outcome until Check.

## Exercises

- JavaScript A, `fromCache(headers)`. Return true only when `CF-Cache-Status` is `HIT`, ignoring case, and `Age` is present.
- JavaScript B, `originWasAsked(logLines, path)`. Return true when a log line equals `origin saw` followed by a space and the path.
- Four thinking exercises. A DNS-only name is not cached by Cloudflare. Full mode does not validate the origin certificate. A local HIT is not the global cache. A new full-stack app starts with Workers.
- Eight checkpoint questions. Rewrite checkpoint 8. Answers are choices, except a number or a short name. Proxied TTL Auto is 300 seconds, which may be a typed number if the lab does not print 300.

## Project

**Question.** Where did this request get its answer: the Worker, the cache, or the origin?

**Time.** 90 minutes. Wrangler, or the offline route. No Cloudflare account.

**Files to ship**, each downloadable from the book:

- `cloudflare-worker.mjs`, the Worker. `/page` returns `page body` and stores that response. `/item` fetches `http://127.0.0.1:8798/item` and stores that response. The Worker sets `Cache-Control: max-age=60`. It sets no header that states the answer.
- `cloudflare-origin.py`, the origin on `127.0.0.1` port 8798. It logs the request path as `origin saw` followed by a space and the path. It answers 200, sends `Content-Length`, and returns `origin body`. The default `HTTPServer.server_bind` calls `socket.getfqdn`. On this planning Mac that call took 35.01 seconds and returned `localhost`, so a request sent before it finished timed out. The shipped origin sets its own server name and listens at once. It does not wait on that lookup.
- `wrangler.toml`, naming the Worker and the local port 8786.
- `cloudflare-project-recorded.txt`, the four-request record: status, body, `CF-Cache-Status`, `Age`, timing and origin log.

**Loop.** Start the origin and the Worker with an empty cache. Request each path twice. Read headers, timing and the origin log. Decide each request. Say that the local cache is not the global network. Stop both processes.

**What this pass ran, 26 December 2026.** Wrangler 4.177.0. The origin logged the request path, sent `Content-Length: 11`, and answered 200 with `origin body`. A direct request to `/item` logged `origin saw /item`.

With proxy variables set, and again with them unset, the four requests matched:

| Request | Status | Body | `CF-Cache-Status` | `Age` | Origin log after the request |
| --- | --- | --- | --- | --- | --- |
| first `/page` | 200 | `page body` | absent | absent | empty |
| second `/page` | 200 | `page body` | `HIT` | `0` | empty |
| first `/item` | 200 | `origin body` | absent | absent | `origin saw /item` |
| second `/item` | 200 | `origin body` | `HIT` | `0` | still one line |

Proxy variables set: first `/page` 18.9 ms, second `/page` 4.1 ms, first `/item` 5.9 ms, second `/item` 3.7 ms. Proxy variables unset: first `/page` 29.1 ms, second `/page` 3.1 ms, first `/item` 5.6 ms, second `/item` 2.5 ms. Timing is supporting evidence. The headers and the one origin-log line are the definite records.

An earlier origin on this Mac did not answer. The cause was the origin not listening yet, because `socket.getfqdn('127.0.0.1')` took 35 seconds. The proxy was not the cause. Wrangler printed a proxy warning when the variables were set, and the four requests still succeeded.

The chapter recaptures the four-request table from the shipped files on the day of writing.

**Offline route.** Use the completed recorded table, after the chapter recaptures it.

**Optional account route.** This needs an account. Do not create an account, change nameservers, or deploy a Worker.

Before the chapter is reported, do this project from the built book, start to finish, using only the downloads.

## Claims checked

Confirmed on 26 December 2026:

- Only A, AAAA and CNAME records can be proxied. MX and TXT are always DNS-only.
- A proxied query is answered with anycast addresses. A DNS-only query is answered with the origin address.
- Proxied TTL Auto is 300 seconds.
- If several A or AAAA records share a name and at least one is proxied, all of them are treated as proxied.
- `HIT` means the resource was found in cache. `MISS` means it was eligible and served from the origin.
- Cloudflare sets `Age` on `HIT`, `STALE` and `UPDATING`. It does not set `Age` on `MISS`, on `EXPIRED` or `REVALIDATED` when the request revalidated, or on `DYNAMIC`, `BYPASS` and `NONE`/`UNKNOWN`.
- A Worker response generated without a subrequest is logged as cache status `none/unknown`.
- Cache API contents do not replicate outside the originating data centre.
- Automatic SSL/TLS is the default. Custom SSL/TLS is how a named mode is chosen.
- The modes overview says Off uses no encryption and cleartext HTTP. The Off page says an HTTPS request is redirected to plaintext HTTP.
- Flexible encrypts the visitor hop and uses HTTP to the origin. Full does not validate the origin certificate. Full (strict) validates validity, a trusted CA and the hostname. Strict is Enterprise only.
- With a limit of 2, requests 1 and 2 are allowed and request 3 is blocked. Counting can lag by a few seconds.
- DDoS protection is automatic.
- `cloudflared` creates outbound-only connections.
- New static and full-stack apps should start with Workers. Pages can still be deployed.
- KV holds short values, R2 holds objects, and D1 holds relational data.
- Wrangler’s current npm version on 26 December 2026 is 4.177.0.
- The four-request local run works with that Wrangler version when the origin logs the path, sends `Content-Length` and answers 200.

## Corrections

1. Automatic SSL/TLS is the default. The brief taught only the named modes.
2. Off. Teach both official sentences.
3. Mixed proxy status. If one A or AAAA record on a name is proxied, every A or AAAA record on that name is treated as proxied.
4. `Age`. Include the other statuses, and the case where an origin `Age` is passed through.
5. A Worker-generated response is logged as `none/unknown`. Keep the local header record labelled as a local run.
6. Tunnel. Mesh is the default for private access. Tunnel publishes a public application. The outbound-only `cloudflared` claim still holds.
7. Needs. `#cloud`, `#http` and `#dns`. Link `#tls`.
8. Labs. Before Check, show only the setup. Labs 3, 4 and 5 do not print the outcome first.
9. The origin script logs the request path, sends `Content-Length` and answers 200. The four-request run works with Wrangler 4.177.0, with proxy variables set and unset. The proxy is not the cause of a failed origin.
10. Time. Plan 120 to 180 minutes. Do not target 162 or 12,000 words.
11. Do not label the live `example.com` addresses as proxied or DNS-only.
12. The analogy and the three pictures are in the chapter. The opening picture is a proxied name and a DNS-only name. The reader controls the labs, not the drawings.
13. The reader’s text says "This needs an account". It does not say NOT RUN.

## What must be captured

- `dig` NS and A for `example.com`, labelled with the capture date. Do not call those addresses proxied or DNS-only.
- Wrangler version and the Ready line.
- The four project requests from the shipped files: status, body, `CF-Cache-Status`, `Age`, timing and origin log.
- Confirmation that the origin logged `origin saw /item`, sent `Content-Length`, and answered 200.
- Confirmation that the Worker and the origin stop, and that both ports refuse the next request.

## What cannot be run

- A Cloudflare account, a zone change, a global cache lookup, a WAF rule, a TLS certificate check, and `cloudflared`. NOT RUN. Do not create an account or deploy a Worker. The chapter says "This needs an account".
- Pages, KV, R2 and D1 on a real account. NOT RUN. Teach them from the documentation.

## Sources to recheck on the day of writing

Proxy status, https://developers.cloudflare.com/dns/manage-dns-records/reference/proxied-dns-records/. Cache responses, https://developers.cloudflare.com/cache/concepts/cache-responses/. Encryption modes, https://developers.cloudflare.com/ssl/origin-configuration/ssl-modes/. Off, Flexible, Full, Full (strict) and Strict: the mode pages named in the brief. WAF, https://developers.cloudflare.com/waf/. Rate limiting, DDoS, Tunnel, Pages, storage options and the Cache API: the pages named in the brief. Tunnel page, https://developers.cloudflare.com/cloudflare-one/connections/connect-networks/.
