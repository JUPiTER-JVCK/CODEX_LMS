from lib import *
import base64, hashlib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def shipped(rel, name):
    data = (ROOT / rel).read_bytes()
    return {'name': name, 'sha': hashlib.sha256(data).hexdigest(), 'b64': base64.b64encode(data).decode()}


def lab(name, ident, title, about):
    return WIDGET(name, id=ident, title=title, about=about)


files = [
    shipped('labs/cloudflare/cloudflare-worker.mjs', 'cloudflare-worker.mjs'),
    shipped('labs/cloudflare/cloudflare-origin.py', 'cloudflare-origin.py'),
    shipped('labs/cloudflare/wrangler.toml', 'wrangler.toml'),
    shipped('labs/cloudflare/cloudflare-project-recorded.txt', 'cloudflare-project-recorded.txt'),
]

store_files = [
    shipped('labs/cloudflare/cloudflare-stores.toml', 'cloudflare-stores.toml'),
    shipped('labs/cloudflare/cloudflare-stores.mjs', 'cloudflare-stores.mjs'),
]

blocks = [
    P('[Google Cloud](#gcp) left you with a project, a port and a leftover build. [DNS](#dns) already taught nameservers. [HTTP](#http) already taught a request and a response. This chapter follows a name to Cloudflare. You do not need a Cloudflare account. `dig` runs on your Mac. Wrangler 4.177.0 runs a Worker on your Mac. A real zone, a real certificate and a real deploy stay outside this path.'),
    P('Nameservers are the desk that answers where this name is. A proxied record sends the visitor to Cloudflare first. A DNS-only record hands out the origin address. The cache is a copy kept near the visitor. The WAF is the check at the door. Tunnel is a connection the origin opens outward, so the door on the origin can stay shut to strangers.'),
    P('Clear proxy variables before the local Wrangler commands, so a proxy warning does not sit in front of the recorded lines. Install Wrangler 4.177.0 in the folder you will use.'),
    SH('unset HTTP_PROXY HTTPS_PROXY http_proxy https_proxy ALL_PROXY all_proxy\nnpm install wrangler@4.177.0\n./node_modules/.bin/wrangler --version'),
    CODE('text', '''
4.177.0
'''),
    TABLE(['Cloudflare name', 'What it is', 'What this chapter shows'], [
        ['Nameserver', 'The server that answers for a zone', '`dig NS example.com`'],
        ['Proxied record', 'A record that sends the visitor to Cloudflare first', 'A, AAAA or CNAME'],
        ['DNS-only record', 'A record that hands out the origin address', 'MX and TXT stay DNS-only'],
        ['Cache HIT', 'The copy answered the request', '`CF-Cache-Status: HIT` and `Age`'],
        ['Tunnel', 'An outbound connection from the origin', '`cloudflared`'],
        ['Worker', 'Code that answers a request', '`wrangler dev`'],
    ], 'Cloudflare names in this chapter'),

    H2('The name and the request', 'name'),
    P('Ask for the nameservers of `example.com`, then for its addresses. The NS answer names the servers that answer for that zone. The A answer returns addresses. This lookup has no proxy field, so these addresses are not labelled proxied or DNS-only here. The time-to-live numbers change between lookups. The order of the two A addresses can also change.'),
    SH('dig +noall +answer NS example.com\ndig +noall +answer A example.com'),
    CODE('text', '''
example.com.		4178	IN	NS	hera.ns.cloudflare.com.
example.com.		4178	IN	NS	elliott.ns.cloudflare.com.
example.com.		172	IN	A	104.20.23.154
example.com.		172	IN	A	172.66.147.243
'''),
    P('Choose the NS lookup or the A lookup. The selected answer appears at once. Then answer the question.'),
    lab('cfns', 'lab-cf-ns', 'Nameserver lookup and address lookup', 'Choose a lookup. The recorded answer appears at once. Then say whether those nameservers answer for a second zone.'),

    H2('Proxy status, record types and TTL', 'proxy'),
    P('Cloudflare proxies traffic only on A, AAAA and CNAME records; other DNS record types stay unproxied. A proxied query is answered with anycast addresses, and Proxied TTL Auto is 300 seconds. A DNS-only query is answered with the origin address.'),
    P('Choose the proxied name or the DNS-only name. The DNS answer appears at once. Then answer the question.'),
    lab('cfproxy', 'lab-cf-proxy', 'A proxied name and a DNS-only name', 'Choose a name. The DNS answer appears at once. Then say where a DNS-only visitor goes.'),
    P('If several A or AAAA records share a name and at least one is proxied, all of those address records are treated as proxied. Choose a record type, or the mixed A-record name. Whether that record can be proxied appears at once. Then answer the question.'),
    lab('cfrecord', 'lab-cf-record', 'Which record types can be proxied', 'Choose a record. The proxy result appears at once. Then say whether an MX record on a proxied name is proxied.'),
    P('Changing a real DNS record needs an account. This needs an account.'),

    H2('Cache responses and the local cache', 'cache'),
    P('`HIT` means the resource was found in cache. `MISS` means it was eligible and served from the origin. Cloudflare sets `Age` on `HIT`, `STALE` and `UPDATING`. It does not set `Age` on `MISS`, on `EXPIRED` or `REVALIDATED` when the request revalidated, or on `DYNAMIC`, `BYPASS` and `NONE`/`UNKNOWN`. A Worker response generated without a subrequest is logged as cache status `none/unknown`. Cache API contents do not replicate outside the originating data centre. The local cache in this chapter is not the global network.'),
    WIDGET('cfcachefig', title='A cache HIT beside a miss that reaches the origin', about='A HIT is answered from the copy. A miss asks the origin.'),
    P('The project later sends four local requests. On the recorded run, the first request to each path had no `CF-Cache-Status` and no `Age`. The second request had `CF-Cache-Status: HIT` and `Age: 0`. The local run is the record of that local cache.'),
    P('Choose a supplied response. The headers and the origin log appear at once. Then answer the question.'),
    lab('cfcache', 'lab-cf-cache', 'A supplied cache response', 'Choose a supplied response. The headers appear at once. Then say where a later HIT with no new origin line came from.'),

    H2('TLS modes to the origin', 'tls'),
    P('[TLS](#tls) is the later home of certificates. Automatic SSL/TLS is the default. Custom SSL/TLS is how a named mode is chosen. The modes overview says Off uses no encryption and cleartext HTTP. The Off page says an HTTPS request is redirected to plaintext HTTP. Flexible encrypts the visitor hop and uses HTTP to the origin. Full does not validate the origin certificate. Full (strict) validates validity, a trusted CA and the hostname. Strict is Enterprise only. Checking a real origin certificate needs an account. This needs an account.'),
    P('Choose the mode and the origin certificate. What the cited page says appears at once. Then answer the question.'),
    lab('cftls', 'lab-cf-tls', 'TLS mode and the origin certificate', 'Choose a mode and a certificate. The result appears at once. Then say whether Full refuses an expired origin certificate.'),

    H2('WAF, rate limits and DDoS protection', 'waf'),
    P('The WAF checks requests with rulesets. DDoS protection is automatic. A rate limit counts requests. With a limit of 2, requests 1 and 2 are allowed and request 3 is blocked. Counting can lag by a few seconds. Creating a real WAF rule needs an account. This needs an account.'),
    P('Set the limit, then step the requests. Allow or block appears at once. Then answer the question.'),
    lab('cfrate', 'lab-cf-rate', 'A request limit', 'Set the limit, then step the requests. Each request shows allow or block at once. Then say which request is first blocked when the limit is 3.'),

    H2('Tunnel, Workers and Pages', 'tunnel'),
    P('`cloudflared` creates outbound-only connections. Mesh is the default for private access. Tunnel publishes a public application. New static and full-stack apps should start with Workers. Pages remains for existing projects, and Pages can still be deployed. Starting `cloudflared` against a real account needs an account. This needs an account.'),
    WIDGET('cftunnelfig', title='Tunnel is an outbound line', about='The origin opens the connection outward. The inbound door can stay shut.'),
    P('Choose an inbound port or outbound `cloudflared`. Which side starts the connection appears at once. Then answer the question.'),
    lab('cftunnel', 'lab-cf-tunnel', 'Which side starts the connection', 'Choose a path. The side that starts appears at once. Then say whether Tunnel works with no outbound connection.'),

    H2('KV, R2 and D1', 'stores'),
    P('KV holds short values. R2 holds objects. D1 holds relational data. The commands below use local Wrangler and no account. Make an empty folder. Download `cloudflare-stores.toml` and `cloudflare-stores.mjs` into it. Copy the toml file to `wrangler.toml`, and keep the Worker file beside it. Install Wrangler 4.177.0 in that folder, the same way as at the start of the chapter.'),
    WIDGET('wavedl', title='Local store files', about='Each download keeps its name and SHA-256.', files=store_files),
    SH('./node_modules/.bin/wrangler kv key put greeting "hello from kv" --binding NOTES --local\n./node_modules/.bin/wrangler kv key get greeting --binding NOTES --local'),
    CODE('text', '''
 ⛅️ wrangler 4.177.0
────────────────────
Resource location: local 

Use --remote if you want to access the remote instance.

Writing the value "hello from kv" to key "greeting" on namespace binding: "NOTES" (id: "codex-lab-notes").
hello from kv
'''),
    P('The put command printed the version banner and the local lines. The get command printed `hello from kv`.'),
    SH('./node_modules/.bin/wrangler d1 execute codex-lab-db --local --command "CREATE TABLE notes (id INTEGER PRIMARY KEY, body TEXT);"\n./node_modules/.bin/wrangler d1 execute codex-lab-db --local --command "INSERT INTO notes (id, body) VALUES (1, \'hello from d1\');"\n./node_modules/.bin/wrangler d1 execute codex-lab-db --local --command "SELECT body FROM notes WHERE id = 1;"'),
    CODE('text', '''
 ⛅️ wrangler 4.177.0
────────────────────
Resource location: local 

Use --remote if you want to access the remote instance.

🌀 Executing on local database codex-lab-db (codex-lab-db) from .wrangler/state/v3/d1:
🌀 To execute on your remote database, add a --remote flag to your wrangler command.
🚣 1 command executed successfully.
[
  {
    "results": [],
    "success": true,
    "meta": {
      "duration": 0
    }
  }
]

 ⛅️ wrangler 4.177.0
────────────────────
Resource location: local 

Use --remote if you want to access the remote instance.

🌀 Executing on local database codex-lab-db (codex-lab-db) from .wrangler/state/v3/d1:
🌀 To execute on your remote database, add a --remote flag to your wrangler command.
🚣 1 command executed successfully.
[
  {
    "results": [],
    "success": true,
    "meta": {
      "duration": 0
    }
  }
]

 ⛅️ wrangler 4.177.0
────────────────────
Resource location: local 

Use --remote if you want to access the remote instance.

🌀 Executing on local database codex-lab-db (codex-lab-db) from .wrangler/state/v3/d1:
🌀 To execute on your remote database, add a --remote flag to your wrangler command.
🚣 1 command executed successfully.
[
  {
    "results": [
      {
        "body": "hello from d1"
      }
    ],
    "success": true,
    "meta": {
      "duration": 0
    }
  }
]
'''),
    P('The create and the insert printed an empty `results` list. The select printed `hello from d1`. The `duration` number can change.'),
    SH('printf \'hello from r2\\n\' > note.txt\n./node_modules/.bin/wrangler r2 object put codex-lab-files/note.txt --file note.txt --local\n./node_modules/.bin/wrangler r2 object get codex-lab-files/note.txt --local --pipe'),
    CODE('text', '''
 ⛅️ wrangler 4.177.0
────────────────────
Resource location: local 

Use --remote if you want to access the remote instance.

Creating object "note.txt" in bucket "codex-lab-files".
Upload complete.
hello from r2
'''),
    P('Start the Worker that reads all three stores, then ask it for a page.'),
    SH('./node_modules/.bin/wrangler dev --local'),
    CODE('text', '''
 ⛅️ wrangler 4.177.0
────────────────────
Your Worker has access to the following bindings:
Binding                          Resource          Mode
env.NOTES (codex-lab-notes)      KV Namespace      local
env.DB (codex-lab-db)            D1 Database       local
env.FILES (codex-lab-files)      R2 Bucket         local

⎔ Starting local server...
[wrangler:info] Ready on http://127.0.0.1:8787
'''),
    SH('curl -sS http://127.0.0.1:8787/'),
    CODE('text', '''
kv hello from kv
d1 hello from d1
r2 hello from r2
'''),
    P('Press Control-C in the Worker window. Using KV, R2 or D1 on a real account needs an account. This needs an account.'),
    P('Choose the need. The product that fits appears at once. Then answer the question.'),
    lab('cfstore', 'lab-cf-store', 'KV, R2 or D1', 'Choose a need. The product appears at once. Then say which product holds rows read with SQL.'),

    H2('The local Worker and the origin log', 'local'),
    P('The project Worker answers `/page` with `page body` and fetches `/item` from `http://127.0.0.1:8798/item`. The origin logs `origin saw` and the path, sends `Content-Length`, and returns `origin body`. Make an empty folder. Download `cloudflare-worker.mjs`, `cloudflare-origin.py`, `wrangler.toml` and `cloudflare-project-recorded.txt` into it. Install Wrangler 4.177.0 in that folder. A folder with no `.wrangler` starts with an empty cache. If `.wrangler` is already there, stop the Worker and delete `.wrangler/state/v3/cache` before you start it. Start the origin in one window. It keeps running. Start the Worker in a second window. The Worker printed that it was ready on `http://127.0.0.1:8786`.'),
    WIDGET('wavedl', title='Cloudflare project files', about='Each download keeps its name and SHA-256.', files=files),
    SH('python3 cloudflare-origin.py'),
    SH('./node_modules/.bin/wrangler dev --local'),
    CODE('text', '''
origin on 127.0.0.1:8798
[wrangler:info] Ready on http://127.0.0.1:8786
'''),
    P('Ask for each path twice. On the recorded run, the first `/page` returned `page body` with no `CF-Cache-Status` and no `Age`, and the origin log had no request line. The second `/page` returned `page body` with `CF-Cache-Status: HIT` and `Age: 0`. The first `/item` returned `origin body`, and the origin logged `origin saw /item`. The second `/item` returned `origin body` with `HIT` and `Age: 0`, and the origin log still had that one line. The `Date` header and the milliseconds change on a new run.'),
    SH('curl -sS -D - http://127.0.0.1:8786/page\ncurl -sS -D - http://127.0.0.1:8786/page\ncurl -sS -D - http://127.0.0.1:8786/item\ncurl -sS -D - http://127.0.0.1:8786/item'),
    CODE('text', '''
HTTP/1.1 200 OK
Content-Length: 9
Content-Type: text/plain
Cache-Control: max-age=60

page body

HTTP/1.1 200 OK
Content-Length: 9
Date: Sun, 27 Dec 2026 02:29:37 GMT
Content-Type: text/plain
Age: 0
Cache-Control: max-age=60
CF-Cache-Status: HIT

page body

HTTP/1.1 200 OK
Content-Length: 11
Content-Type: text/plain
Cache-Control: max-age=60

origin body

HTTP/1.1 200 OK
Content-Length: 11
Date: Sun, 27 Dec 2026 02:29:37 GMT
Content-Type: text/plain
Age: 0
Cache-Control: max-age=60
CF-Cache-Status: HIT

origin body
'''),
    P('After those four requests, the origin log held one line: `origin saw /item`. Starting local Wrangler can probe `/` first (`origin saw /`), while the two `/item` requests still add only one `origin saw /item` line.'),
    P('When you finish, press Control-C in the Worker window and in the origin window. The next request to each port fails.'),

    H2('Common mistakes', 'mistakes'),
    UL('Reading a live address lookup as proof that a name is proxied.',
       'Treating an MX record as proxied because the A record on the same name is proxied.',
       'Expecting Full to refuse an expired origin certificate.',
       'Reading a local HIT as the global cache.',
       'Expecting Tunnel to work when the origin opens no outbound connection.',
       'Starting a new full-stack app on Pages when Workers is the starting place.',
       'Choosing KV for a table of rows read with SQL.'),

    H2('Practice', 'practice'),
    EX('cf-ex-cache', 'A cache HIT with Age', 'js',
       'Write `fromCache(headers)`. `headers` is an object. Return true only when `CF-Cache-Status` is `HIT`, ignoring case, and `Age` is present.',
       '''
function fromCache(headers) {
  const status = headers["CF-Cache-Status"] || headers["cf-cache-status"] || "";
  const age = headers["Age"] ?? headers["age"];
  return String(status).toUpperCase() === "HIT" && age !== undefined && age !== null && age !== "";
}
''',
       hints=['Compare the status without caring about letter case.', 'Age must be present.'],
       why='A HIT sets Age. A first local response in this chapter had neither header.',
       starter='''
function fromCache(headers) {
  return headers["CF-Cache-Status"] === "HIT";
}
''',
       check='''
if (!fromCache({"CF-Cache-Status": "HIT", "Age": "0"})) throw new Error("hit");
if (!fromCache({"cf-cache-status": "hit", "age": "0"})) throw new Error("case");
if (fromCache({"CF-Cache-Status": "HIT"})) throw new Error("age");
if (fromCache({"CF-Cache-Status": "MISS", "Age": "0"})) throw new Error("miss");
'''),
    EX('cf-ex-origin', 'The origin log line', 'js',
       'Write `originWasAsked(logLines, path)`. Return true when a log line equals `origin saw` followed by a space and the path.',
       '''
function originWasAsked(logLines, path) {
  return logLines.includes("origin saw " + path);
}
''',
       hints=['The origin writes one line for each path it saw.'],
       why='A cache HIT leaves the origin log unchanged.',
       starter='''
function originWasAsked(logLines, path) {
  return logLines.length > 0;
}
''',
       check='''
if (!originWasAsked(["origin saw /item"], "/item")) throw new Error("seen");
if (originWasAsked(["origin saw /item"], "/page")) throw new Error("other");
if (originWasAsked([], "/item")) throw new Error("empty");
'''),
    EX('cf-ex-dnsonly', 'A DNS-only name', 'think',
       'A name is DNS-only. Does Cloudflare cache the response that the visitor fetches from the origin?',
       'No. A DNS-only name is not cached by Cloudflare. The visitor is handed the origin address.',
       hints=['Read the proxy section.'],
       why='Caching sits on the proxied path.'),
    EX('cf-ex-full', 'Full and an expired certificate', 'think',
       'The TLS mode is Full. The origin certificate is expired. Does Full refuse the origin?',
       'No. Full does not validate the origin certificate.',
       hints=['Compare Full with Full (strict).'],
       why='Full encrypts the hop and does not validate the certificate.'),
    EX('cf-ex-local', 'A local HIT', 'think',
       'The local Worker returns `CF-Cache-Status: HIT`. Is that the global Cloudflare cache?',
       'No. The local cache is not the global network.',
       hints=['Read the cache section.'],
       why='Cache API contents do not replicate outside the originating data centre.'),
    EX('cf-ex-workers', 'A new full-stack app', 'think',
       'You are starting a new full-stack app. Where should it start?',
       'With Workers. Pages remains for existing projects.',
       hints=['Read the Tunnel, Workers and Pages section.'],
       why='New static and full-stack apps should start with Workers.'),
    CHECK('cf-check', 'Cloudflare checkpoint',
          Q('Which nameservers answer for a zone?',
            [('The nameservers of that zone', True),
             ('Every Cloudflare nameserver', False),
             ('The origin address', False),
             ('The Worker port', False)],
            'Nameservers answer for their own zone.'),
          Q('Which record types can be proxied?',
            [('MX and TXT', False),
             ('A, AAAA and CNAME', True),
             ('Every record type', False),
             ('Only TXT', False)],
            'Only A, AAAA and CNAME records can be proxied.'),
          Q('What is the proxied TTL when TTL is Auto?',
            [('300', True),
             ('30', False),
             ('0', False),
             ('86400', False)],
            'Proxied TTL Auto is 300 seconds.',
            ['300']),
          Q('Full (strict) checks the origin certificate. What does Full do?',
            [('It refuses an expired certificate', False),
             ('It uses HTTP to the origin', False),
             ('It does not validate the origin certificate', True),
             ('It turns encryption off', False)],
            'Full does not validate the origin certificate.'),
          Q('With a limit of 2, which request is the first one blocked?',
            [('Request 1', False),
             ('Request 2', False),
             ('Request 3', True),
             ('Request 4', False)],
            'Requests 1 and 2 are allowed. Request 3 is blocked.'),
          Q('Who starts a Tunnel connection?',
            [('The visitor opens the inbound port', False),
             ('The origin opens an outbound connection', True),
             ('The DNS-only record opens the port', False),
             ('The cache opens the connection', False)],
            'cloudflared creates outbound-only connections.'),
          Q('A need is a short value. Which product fits?',
            [('D1', False),
             ('R2', False),
             ('KV', True),
             ('A log bucket', False)],
            'KV holds short values.'),
          Q('A local response has `CF-Cache-Status: HIT`, and the origin log has no new line. Where did the answer come from?',
            [('The origin', False),
             ('The cache', True),
             ('A DNS-only record', False),
             ('The WAF', False)],
            'HIT means the resource was found in cache. The origin was not asked again.')),
    PROJECT('cf-project', 'Where did this request get its answer?', 'intermediate', 90,
            ['cache', 'origin log', 'changed Worker'],
            P('The question is where each request got its answer: the Worker, the cache, or the origin. You send four requests, then change the Worker and prove the new body. No Cloudflare account.'),
            WIDGET('wavedl', title='Cloudflare project files', about='Each download keeps its name and SHA-256.', files=files),
            H3('Question'),
            P('Write the question. Say that the local cache is not the global network.'),
            H3('Collect'),
            P('Download the four files into an empty folder. Check each SHA-256 with `shasum -a 256`. Install Wrangler 4.177.0 in that folder. Start `python3 cloudflare-origin.py` in one window. It keeps running. Start `./node_modules/.bin/wrangler dev --local` in a second window. Request `/page` twice and `/item` twice. Read the status, the body, `CF-Cache-Status`, `Age` and the origin log. Offline route: read `cloudflare-project-recorded.txt` and say that the offline route was used.'),
            H3('Inspect'),
            P('Change the response in `cloudflare-worker.mjs` so `/page` returns `page body changed`. The comment at the top is not the response. Stop the Worker. Delete the folder `.wrangler/state/v3/cache`. Start the Worker again and request `/page`. Show that the body is `page body changed`. Then request `/page` again and show the HIT. Offline route: show the edited response line in `cloudflare-worker.mjs`, explain why `.wrangler/state/v3/cache` would have to be cleared before a live restart, and note that Wrangler was not run.'),
            H3('Explain'),
            P('Say where each of the four requests got its answer. Say why the second `/item` did not add an origin line. Say that the changed body proves the Worker file you edited is the one that answered.'),
            H3('Report'),
            P('The report holds the question, the four requests, the changed `/page` body (or the edited line on the offline route), and whether you ran Wrangler or used the offline route. Pass: the report names the cache on each second request, names the origin on the first `/item`, and shows the changed `/page` response.'),
            P('Stop both processes and check that ports 8786 and 8798 refuse the next request.')),

    H2('See it for real', 'real'),
    P('Run `dig` and the local Worker from the downloads. You do not need a Cloudflare account. Changing a zone, deploying a Worker, or starting `cloudflared` needs an account. Do not create an account for this chapter. The Worker keeps its window, so start it after `dig` returns.'),
    SH('dig +noall +answer NS example.com'),
    SH('./node_modules/.bin/wrangler dev --local'),

    H2('Key terms and what comes next', 'glossary-and-next-steps'),
    P('Sources and captures, 26 December 2026.'),
    UL('[Proxied DNS records](https://developers.cloudflare.com/dns/manage-dns-records/reference/proxied-dns-records/)',
       '[Cache responses](https://developers.cloudflare.com/cache/concepts/cache-responses/)',
       '[SSL modes](https://developers.cloudflare.com/ssl/origin-configuration/ssl-modes/)',
       '[WAF](https://developers.cloudflare.com/waf/)',
       '[Tunnel](https://developers.cloudflare.com/cloudflare-one/connections/connect-networks/)'),
    P('Next: [Terraform and OpenTofu: Infrastructure as Code](#terraform) describes resources in files. Review [DNS](#dns) and [HTTP](#http).'),
]

terms = [
    ('proxied record', 'a DNS record that sends the visitor to Cloudflare first'),
    ('DNS-only record', 'a DNS record that hands out the origin address'),
    ('CF-Cache-Status', 'the header that says whether a response was a cache HIT'),
    ('cloudflared', 'the program that opens an outbound Tunnel connection from the origin'),
]

CHAPTER = chapter('cloudflare', 'Cloudflare',
                  'Follow a name to the edge, then say whether a local request came from the cache or the origin.',
                  'gcp', 140,
                  ['Read an NS answer and say that nameservers answer for a zone',
                   'Tell a proxied record from a DNS-only record',
                   'Say what a cache HIT and Age mean on the local run',
                   'Choose KV, R2 or D1 for a supplied need',
                   'Change the Worker and prove the new body'],
                  blocks, terms, part='srv', file='0786-cloudflare.gm', needs=['cloud', 'http', 'dns'],
                  summary=['Nameservers answer for their own zone. Only A, AAAA and CNAME can be proxied.',
                           'A DNS-only name hands out the origin address. Full does not validate the origin certificate.',
                           'A local HIT with Age and no new origin line came from the cache.',
                           'KV holds short values, R2 holds objects, and D1 holds rows read with SQL.'])
