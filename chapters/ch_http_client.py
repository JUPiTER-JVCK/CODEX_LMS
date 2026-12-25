from lib import *

# Web Studio: Requests. The other half of the pane is in ch_http_explore.py.
# Source: iTERMiNAL Web Studio (https://github.com/JUPiTER-JVCK/iTERMiNAL, v7.3.3 at 108f351): checked against the
# chapter and the labs. The rules the labs apply are in src/ws-9-httpclient-engine.js (window.__hc) and are checked by test/httpclientviz.py.
# Widgets (src/ws-9-httpclient.js): hcpolicy, hcresolve, hcheaders.


def _pane():
    """The pane drawn on the monospace grid. Built from widths so every border lines up (tools/lint_ascii.py checks it)."""
    left, right = 20, 53
    width = left + 1 + right

    def full(text):
        return '│' + text.ljust(width) + '│'

    def split(library, request):
        return '│' + library.ljust(left) + '│' + request.ljust(right) + '│'

    rows = [
        '┌' + '─' * width + '┐',
        full(' Requests     Site Explorer     Network'),
        '├' + '─' * width + '┤',
        full(' [Library]   GET https://api.example.com/users   [Send]'),
        '├' + '─' * left + '┬' + '─' * right + '┤',
        split(' Library', ' Headers | Params | Authorization'),
        split(' Collections', ' Accept: application/json'),
        split(' Request History', ' Body: JSON'),
        split(' Browser Visits', ' {"name": "Sam"}'),
        '│' + ' ' * left + '├' + '─' * right + '┤',
        split('', ' 200   184 ms   2.1 KB   TLS 1.3'),
        split('', ' [Body] [Headers] [Extract] [Connection]'),
        split('', ' { "users": [ ... ] }'),
        '└' + '─' * left + '┴' + '─' * right + '┘',
    ]
    for r in rows:
        assert len(r) == width + 2, (len(r), r)
    return '\n'.join(rows)


blocks = [
    P('''[Field Projects: How They Work](#itp-intro) gave every project one loop and one report. Most of the network questions in those projects are answered by asking a service. A web service is a conversation, and most of your work with one is asking it questions. What do you return for *this* request? Who are you, really?
    Which certificate do you present? In [HTTP and TLS](#http) you asked with `curl`. This chapter is the next step:
    a **workbench** where the request, the response and the connection behind it are in front of you at once, and where the useful requests can be saved, shared and repeated.'''),
    CALLOUT('note', 'About the tool in this chapter',
            'The workbench is the **Web Studio** pane of iTERMiNAL v7.3.3 (source at commit `108f351`). Its three modes are **Requests**, **Site Explorer** and **Network**. '
            'The book teaches the ideas, so they carry over: here and in [the next chapter](#httpclient-explore), each feature is set beside the `curl`, `dig` or `openssl` command that does the same job, and the three labs are models of the client’s rules that run in this page and send nothing. '
            'If you use Postman, Insomnia, Bruno, the JetBrains HTTP Client or a browser’s DevTools you will recognise most of it. Where the program and this chapter ever disagree, the program is right and the chapter is out of date.'),
    CALLOUT('danger', 'Use it on what is yours',
            'Requests, Extract and Host Lookup talk to other people’s computers. Send requests only to systems you own or are allowed to test. **Site Explorer → Crawl** and **Download** send many requests, and Host Lookup asks your resolver, and sometimes a third party, about an address. '
            'The rules in [Rules, Law and Your Lab](#hack-rules) apply here exactly as they do to nmap. Every example in this chapter uses a made-up site, `localhost`, or a site name that exists to be used as an example.'),

    H2('An HTTP workbench: what a client is for', 'why'),
    P('''`curl` is the best tool there is for a request you will repeat in a script. A workbench is better for the other kind of work, which is **finding out**: you do not yet know what the request should be, so you change one thing, send it, read the answer, and change another.
    What helps then is the state in front of you (headers as a table you can switch on and off, a body that checks itself, a history), the answer laid out for reading (formatted, searchable, with the timing and the certificate one tab away), and a way to keep what you learned so a colleague can repeat it.
    What a client should *not* do is surprise you, and a good deal of this chapter is about the rules that keep it from doing so.'''),
    TABLE(['You are…', 'The question you are asking', 'Where it is answered', 'The same job with'], [
        ['building or fixing an API', 'What exactly comes back for this body, these headers, this token?', 'Requests', '`curl`, Postman, Insomnia, Bruno'],
        ['on call during an incident', 'Is it us or them? Is the time going to DNS, the connection, TLS, or the server?', 'Connection tab and Network → Host Lookup', '`curl -w`, `dig`, `openssl s_client`'],
        ['testing staging against production', 'Is it the same request in another environment, and does it behave the same?', 'Requests with environments', 'collections and environment files'],
        ['reviewing a site’s security', 'What does it tell the world: headers, cookies, certificate, published paths?', 'Connection tab, Site Explorer, Host Lookup', 'DevTools, `curl -I`, passive OSINT'],
        ['owning a site’s content or search ranking', 'Which pages are declared, which are only reachable by links, which links are broken?', 'Site Explorer, Extract', 'desktop crawlers, `wget --spider`'],
        ['keeping certificates and names healthy', 'When does the certificate expire? Does it cover this name? Where does the name point now?', 'Host Lookup, Connection tab', '`openssl s_client`, `dig`'],
        ['turning pages and feeds into data', 'Give me the table in this page, the items in this feed, the links in this document.', 'Extract', '`jq`, `xmllint`, Python with a parser'],
        ['looking at a link you do not trust', 'What is this name, what kind of address, whose network?', 'Host Lookup (and, with care, Requests)', '`dig`, `whois`, ASN lookups'],
    ], 'Eight people and what they ask'),
    H3('Three modes, three questions', 'modes'),
    P('''The pane has three modes, chosen from an underlined bar at the top. The bar’s tooltip puts each in a line: *Requests: build and send a request. Site Explorer: read published paths. Network: inspect hosts, interfaces and connections.* This chapter teaches **Requests**. The **Extract** tab, **Site Explorer** and **Network** have the next one, [Web Studio: Extract, Site Explorer and Host Lookup](#httpclient-explore).'''),
    TABLE(['Mode', 'What it is', 'It sends a request when…'], [
        ['**Requests**', 'Build one HTTP request, send it, read the response. The response has four tabs: **Body**, **Headers**, **Extract**, **Connection**.', 'you press **Send** or [[⌘Return]], press [[Return]] in the address field, press **Map**, or press **Fetch again** on a Browser Visit'],
        ['**Site Explorer**', 'A command line over one website’s published paths: `robots.txt`, the sitemaps it names, and, only when Add links from pages I fetch to the map is on, links in pages you fetch.', 'you run `open`, `refresh` or `get`, or type a bare address when no site is open. `open` and `refresh` read `robots.txt` and the sitemaps that file names, and fetch the page only when Add links from pages I fetch to the map is on. `get` fetches the path you name, or the current directory when you name no path. `ls`, `cd`, `tree` and `find` read the map and send nothing'],
        ['**Network**', 'What a name or an IP address is: its addresses, the name behind each address, what kind of address it is, its DNS records, a TLS certificate probe and, if you choose, who runs the network and which country.', 'you press **Look Up**, or [[Return]] in the lookup field (your own resolver answers), or **Check Certificate** (a TLS handshake, no HTTP). After a lookup, with IPinfo Lite and a stored token, a public address that is not already cached is sent over HTTPS to `api.ipinfo.io`. Changing the provider while public addresses are on screen asks again, unless the new provider is Disabled. A network or country lookup happens only if you chose a provider'],
    ]),
    P('''You open the pane as a split from the command palette ([[⌘K]], then *Split with Web Studio*), or as a right-hand panel with [[⌥⌘R]]. It is the same view either way. Each split pane keeps its own history. This is how it is laid out:'''),
    ASCII(_pane()),
    CALLOUT('why', 'Why the three are in one pane',
            'The questions follow each other. A request fails, so you look up the name; the name looks right, so you check the certificate; the certificate is fine, so you map what the site publishes to see whether you are on the right path at all. '
            'Doing that in four tools means retyping the address four times and losing the thread. In one pane, the **Map** button next to the address sends the address to Site Explorer, and the Site Explorer console’s `req` command sends a path back to Requests. The Map button runs `open`, and `open` fetches the site’s robots.txt and the sitemaps that file names. Only when Settings → Web Studio → Add links from pages I fetch to the map is on does `open` also fetch the one page that was typed. The default is on.'),

    H2('Safety rules: what the client keeps', 'rules'),
    P('''Every network tool has a personality, and this one’s is **cautious by default**. The rules are few, and each one answers a way real people get hurt by a tool that was too eager. State them first, and the rest of the chapter makes sense.'''),
    H3('1. Nothing happens by itself', 'nothing'),
    P('''An HTTP request is sent only when you press **Send** or [[⌘Return]], press [[Return]] in the address field, press **Map**, press [[Return]] or **Run** on a Site Explorer command that fetches, choose **Fetch (GET)** on an Extract row, confirm a download, press **Start Crawl**, or **Replace and Start** when an earlier crawl’s results are still showing, confirm **AI Extraction…**, turn on **Image Previews**, press **Fetch again** on a Browser Visit, press **Look Up**, or [[Return]] in the lookup field, when IPinfo Lite is chosen, a token is stored, and the lookup found a public address that is not already cached, or choose IPinfo Lite, with a token stored, while such an address is still on screen. **Map**, `open` and `refresh` read the site’s robots.txt and the sitemaps that file names. Only when Settings → Web Studio → Add links from pages I fetch to the map is on do they also fetch the page. The default is on. `get` fetches the path you name, or the current directory when you name no path. `cat` is the same command. A bare address, when no site is open, runs `open`. `ls`, `cd`, `tree` and `find` read the map and send nothing. **Look Up**, and [[Return]] in the lookup field, ask this Mac’s resolver. With IPinfo Lite and a stored token, a public address that is not already in the session cache is then sent over HTTPS to `api.ipinfo.io`. Choosing IPinfo Lite while those addresses are still on screen sends the same way, without another press of **Look Up**. A private, local or reserved address is never sent. The default provider is Disabled, and then Look Up sends no HTTP request. **Check Certificate** is a TLS handshake and sends no HTTP request. Not as you type a URL, and not when you load something.
    Loading a request from history, a collection, a pasted `curl` command, an Extract row (**Load as Request**) or a Console `req` fills in the builder and **sends nothing**. Selecting a Browser Visit sends nothing. If the builder holds unsent edits, **Fetch (GET)** and **Fetch again** wait for **Replace and Fetch**, and send only after you confirm. Extract reads only the response already in hand. **Download…** on a row shows the files first. **Download** in the Extract footer opens a menu, and **Selected** or **All shown** then shows the files. Nothing is requested until you press **Download** on that sheet. **Crawl…** shows the limits, and nothing is requested until you press **Start Crawl**, or **Replace and Start** when an earlier crawl’s results are still showing. **Crawl…** is unavailable while a crawl is running. **AI Extraction…** shows the destination and the text, and sends that text to the assistant only after you confirm; it does not fetch the site again. **Image Previews** is off until you turn it on. Then a picture is fetched when its row comes into view, with no second confirmation, and only when the preview rules allow it.'''),
    CALLOUT('why', 'Why it matters in the real world',
            'A tool that sends as you type will, sooner or later, send a half-typed `DELETE` to a production URL, or send the first four letters of a host name to a stranger. Address bars that look up or prefetch as you type are a well-known source of both accidents and leaks. '
            'A client you use against real systems should make a request a deliberate act, the same way a shell makes a command a deliberate act by waiting for [[Return]].'),
    H3('2. Only encrypted requests leave this Mac', 'policy'),
    UL('Only `http` and `https` are sent. `ftp`, `file`, `ws` and custom schemes are refused.',
       'Plain `http://` is allowed **only to this Mac itself**, and “this Mac” is a short list of spellings: a host written exactly `localhost`, `127.0.0.1` or `::1` (in any letter case). The client compares the text of the host with those three and nothing else. Any other `http://` address is refused with a clear message, not allowed to fail as a network error. The message offers **Use https:// instead**, which edits the field and still leaves the sending to you.',
       'An address with no scheme (`example.com`, `localhost:8080`) is sent as `https://…`. That includes `localhost:8080`: a plain-http dev server needs its scheme typed, `http://localhost:8080`.',
       'A redirect is held to the same rule. If an `https://` address answers with a redirect to plain `http://` anywhere but this Mac, the redirect is not followed and you see the `3xx` itself. When a redirect crosses to another site (another scheme, host or port), the headers that carry credentials, `Authorization`, `Proxy-Authorization` and `Cookie`, are dropped before it is followed.',
       '**Certificate trust is the system’s, unchanged.** No pinning, no exceptions, no “ignore certificate errors”. An expired or self-signed certificate cannot be used to send a request. It can only be *looked at*, in [Network → Host Lookup → Check Certificate](#httpclient-explore/checkcert).'),
    P('''Try the rules below. The same address is judged two ways: as something you typed, and as a link inside a page you fetched. Start with the preset that is already there, `https://127.1/admin`, and read both answers before you change anything. Then try `http://127.0.0.1:8000/`, `http://localhost./x` and `http://127.1:8000/`: three ways to write this machine, and only the first is on the plain-http list: the client sends plain http only to a host written exactly `localhost`, `127.0.0.1` or `::1`.'''),
    WIDGET('hcpolicy'),
    CALLOUT('why', 'Why no “ignore certificate errors”',
            'Turning off certificate checking is one of the most common ways encryption is quietly thrown away in real software: `curl -k`, `requests.get(url, verify=False)` and `NODE_TLS_REJECT_UNAUTHORIZED=0` are pasted into a script to get past an error, and then stay there when the script is promoted. '
            'Without the check, anyone on the path can pose as the server (the weakness is catalogued as CWE-295, improper certificate validation). A client that has no such switch cannot become the place that habit starts. '
            'It does not leave you stuck, either: **Check Certificate** shows you *why* the certificate is refused, which is what you need in order to get it fixed.'),
    CALLOUT('deep', 'Why a fetched page may not aim the app at your network',
            'A web page is written by someone else. If a tool that fetches “the images on this page” will fetch whatever address the page names, the page can name `http://192.168.1.1/` or `http://169.254.169.254/latest/meta-data/` and make your machine talk to your router, or to the address cloud servers use to hand out credentials. '
            'That is **server-side request forgery** (SSRF), and it is why the Download, Image Previews and Crawl rules in the lab refuse addresses on this Mac or its network (loopback, private, link-local and shared ranges, `localhost`, `.local`, `.internal`, `.lan` and similar endings, and any name with no dot) unless the page itself is on this Mac or a local network. '
            'The attacker’s other trick is to hide the address in a spelling you would not recognise. `127.1`, `0x7f000001`, `2130706433`, `017700000001` and `[::ffff:7f00:1]` are all this machine. A client can meet that two ways: decode every spelling and judge the result, or refuse the spellings. iTERMiNAL does the second for numbers: only four plain decimal parts (`192.168.1.1`) are judged by their value, and any other number-like host, including `127.1` and `0x08080808` (which is 8.8.8.8), is refused outright. IPv6 is read into its sixteen bytes, so `::1`, `0:0:0:0:0:0:0:1` and `::ffff:7f00:1` are judged by what they are. '
            'The widely reported 2019 breach of a large US bank began with this class of flaw on a server, which let an attacker read cloud credentials from that metadata address. See [Web and API Attacks](#hack-web) for the attacker’s side.'),
    TABLE(['Written as', 'Means', 'Typed, over plain `http://`', 'Named by a fetched page'], [
        ['`localhost`', 'this machine, by name', 'sent', 'local: refused unless the page is local'],
        ['`localhost.`', 'the same name; the trailing dot is the root of DNS', 'refused: not one of the three strings', 'the dots are dropped first, so as for `localhost`'],
        ['`127.0.0.1`', 'this machine', 'sent', 'four plain decimal parts, judged by value: local'],
        ['`127.1`', 'this machine; `a.b` fills the last 24 bits (old `inet_aton` rules that URL parsers still accept)', 'refused', 'an unusual spelling: refused outright, not decoded'],
        ['`0x7f000001`, `2130706433`, `017700000001`', 'this machine, as one hexadecimal, decimal or octal number', 'refused', 'refused outright, the same way'],
        ['`[::1]`', 'this machine, IPv6', 'sent', 'read into 16 bytes: local'],
        ['`[::ffff:7f00:1]`', 'this machine, an IPv4 address written inside IPv6', 'refused', 'read into 16 bytes, and the IPv4 address inside counts: local'],
    ], 'Seven ways to write “this machine”, and what the client does with each'),
    P('''The two columns are two different designs, and the difference is worth taking away. What you **type** is checked against a short **allowlist** of exact strings, so a spelling nobody thought of fails closed. What a **page** names is checked against a **denylist** of local places, which is longer and harder to get right, so it adds a rule that refuses the spellings it does not want to reason about. When you build the same protection, prefer the allowlist wherever the set of good answers is small.'''),
    P('''One gap is stated openly. **Names are judged as written, not looked up.** A public-looking name that someone has pointed at a private address (the trick behind DNS rebinding) is not caught, because catching it means resolving the name and then checking the address again at the moment of the connection. The lab has a preset for it. When you build something that fetches URLs on behalf of others, that second check is the part to add.'''),
    H3('3. What is written down, and what is not', 'privacy'),
    UL('**History** is kept per pane (200 requests, pins excepted), passed through best-effort secret masking before it is written, and left out of exported snapshots.',
       '**The draft** (method, headers, body and, when it has nothing to hide, the address) is kept across a relaunch under the same masking. A header whose value looks like a credential comes back **empty and switched off**, with a note saying so.',
       '**Collection secrets** live in the macOS **Keychain**, never in a file, in history or in a snapshot.',
       '**In memory only, never written:** the Connection details, the Console map and transcript, Extract results, a crawl, Lookup answers and the geolocation cache, and values chained from earlier responses.'),
    P('''What the masking covers is worth knowing exactly, because it is **best effort, not a guarantee**. Credential headers are masked whole (`Authorization`, `Proxy-Authorization`, `Cookie`, `Set-Cookie`). These query parameters are masked by name: `code`, `key`, `sig`, `signature`, `session`, `sessionid`, `sid`, `auth`, `x-amz-signature`, `x-amz-credential` and `x-amz-security-token`.
    The `user:password@` part of an address is masked. After that, the app’s general secret-pattern redactor (tokens, passwords, API keys, private keys) runs over what is left. A secret in a form none of those recognise can still be written to disk.'''),
    CALLOUT('gotcha', 'A masking list is a list of names someone thought of',
            'A query parameter called `token`, `access_token` or `api_key` is not on the by-name list, so whether it is masked depends on the general pattern matcher recognising its value. That is the nature of any redaction by name or by pattern, in any tool: it protects against the leaks its authors imagined. '
            'The habit that works is to keep secrets out of the address in the first place (a header, or a collection secret) and to treat history as something that could be read.'),

    H2('Requests: build, send, read', 'request'),
    P('''Requests mode is a toolbar over two halves. The toolbar holds, in order: the Library toggle, an environment menu, the **method** menu, the **address** field, a **Map** button, **Send** and a ⋯ menu. Above the response is the request builder, with headers and body; below it, the response.'''),
    H3('The address and the method', 'address'),
    P('''The address field takes a full URL or a bare one (`example.com`, `localhost:8080`, sent as `https://`). Paste a `curl` command into it and the command is *loaded* instead (see below). If the address holds ``{{variables}}`` they are filled in only at send time.'''),
    P('''The method menu lists **GET, POST, PUT, PATCH, DELETE, HEAD, OPTIONS**, then **Other…**, which takes any method token that [RFC 9110](https://www.rfc-editor.org/rfc/rfc9110) allows: 1 to 32 letters, digits and symbols such as `-` or `_`, upper-cased. A space or any character that could end the request line early is refused. **GET and HEAD** hide the body editor and never send one.'''),
    CALLOUT('why', 'When you need Other…',
            'Everyday APIs live on the seven in the menu. The rest appear in specific places: `PROPFIND` and `REPORT` in WebDAV and CalDAV servers (calendars and file shares), `PURGE` in the cache servers that sit in front of busy sites (Varnish, and several CDNs, accept it to drop a cached page), and `QUERY`, the newest official method ([RFC 10008](https://www.rfc-editor.org/rfc/rfc10008), 2026): a safe request, like `GET`, that carries a body. '
            'The refused characters are a security feature: a method name with a space or a line break in it is a way to inject a second request line into the first.'),
    H3('Headers and body', 'headers'),
    P('''Headers are a table: a **checkbox** (send it or not), a **name**, a **value** and a remove button. A row that is switched off stays in the builder, dimmed, but is not sent, not copied as `curl` and not kept in history. The chevron beside a name offers common names; a chevron beside a value, for headers that have suggestions, fills the field and **sends nothing**. **Repeated names are all sent**: two `Accept` rows go out as two headers, not collapsed to the last.'''),
    TABLE(['Header', 'What the value menu offers'], [
        ['`Content-Type`', 'the four body kinds’ types, plus `multipart/form-data` and `application/octet-stream`'],
        ['`Accept`', '`application/json`, `text/html`, `text/plain`, `application/xml`, `*/*`'],
        ['`Accept-Encoding`', '`gzip, deflate, br`, `identity`'],
        ['`Accept-Language`', '`en-US,en;q=0.9`, `en`'],
        ['`Authorization`', '`Bearer ` and `Basic ` (the value waits for your token)'],
        ['`Cache-Control`', '`no-cache`, `no-store`, `max-age=0`'],
        ['`X-Requested-With`', '`XMLHttpRequest`'],
    ], 'Value suggestions'),
    CALLOUT('tip', 'Switching a header off is a test',
            'The fastest way to learn what a server requires is to remove things. Untick `Authorization` and send: is it a `401` (it checks) or a `200` (it does not, which is a finding)? Untick `Accept-Encoding` and watch the size change. Untick `Cookie` and see whether the page still knows you. '
            'Because the row stays in the table, putting it back is one click, and nothing was typed twice.'),
    P('''The body editor sits under a **Content-Type** menu: **JSON**, **Text**, **XML**, **Form (URL-encoded)**. Choosing one writes the `Content-Type` header (changing an existing row and switching it on, otherwise using an empty row), so the menu and the header **cannot disagree**. A body that is JSON sent as `text/plain` is the cause of a great many `400` and `415` answers, and this removes that whole class of mistake. A `+json` or `+xml` suffix counts (`application/vnd.api+json` is JSON).'''),
    UL('The editor is plain monospaced text, with smart quotes and autocorrect off, so JSON stays valid. The body is sent as UTF-8 text; **binary request bodies are not supported**.',
       'Once the body has been still for about 0.3 seconds and the type is JSON, a mistake is reported with its **line and column** in an orange line under the editor.',
       '**Format JSON** indents the body, **keeping the keys in the order you typed and the numbers as written**. A formatter that parses and re-writes a document can reorder keys, turn `1.0` into `1`, or round `12345678901234567890` to a float. That is harmless in a toy and a bug when the body is signed, hashed or compared.',
       '**A body from a file.** A body that is exactly `< ./path` sends that text file, but only for a request opened from a collection: the file must be **inside the collection’s folder** (no `..`, no links out) and be UTF-8 text of at most 1 MB. Otherwise the request is not sent and the banner says why. The limit is the point: a `.http` file that came from a repository must not be able to make your client read `~/.ssh`.'),
    H3('Query parameters and authorisation', 'params-auth'),
    P("Switch from **Headers** to **Params** to edit the query in rows. Repeated names, order, percent-encoding, variable tokens and the URL fragment survive a round trip. An unchanged row keeps its original bytes."),
    TABLE(['Authorisation', 'What Web Studio adds'], [
        ['No Auth', 'No managed credential'],
        ['Basic', 'An Authorization header from the user-name variable and a Keychain password variable'],
        ['Bearer Token', 'An Authorization header from a Keychain secret variable'],
        ['API Key (header)', 'A named header from a Keychain secret variable'],
    ]),
    P("The authorisation editor refers to Keychain secrets. A header that repeats the one the editor would add is refused. With Basic or Bearer, a user name and password written directly into the URL are refused as well. With No Auth or an API key, that URL check is not made. Redirects carrying managed credentials must match the permitted host, scheme and port. Loading a collection or a history item over unsent edits asks before replacing them. **Fetch again** on a Browser Visit, and **Fetch (GET)**, ask for **Replace and Fetch** when they would replace unsent edits, and send only after you confirm."),
    H3('Sending, cancelling, and the limits that protect you', 'send'),
    P('''There is **one request in flight per pane**; sending again replaces it. **Send** turns into a red **Cancel** while it runs, and cancelling stops the real transfer (and any redirect in progress), not just the spinner. Each request uses a fresh, isolated URL session, so nothing is shared between sends and no cookie carries over. These settings, in Settings → Web Studio, shape every request:'''),
    TABLE(['Setting', 'Options', 'Default', 'What it protects you from'], [
        ['**Timeout**', '5 to 120 seconds, in steps of 5', '30 s', 'a server that never answers. It covers the **whole transfer**, so a server that drips one byte every few seconds still times out'],
        ['**Follow redirects**', 'on or off', 'on', 'off shows you the `301` or `302` itself, and its `Location`, instead of where it ends. On, a redirect to plain `http://` off this Mac is still not followed, and one that leaves the site is sent without `Authorization`, `Proxy-Authorization` and `Cookie`'],
        ['**Max response size**', '1, 10 or 50 MB', '10 MB', 'a huge response. The transfer is **cancelled the moment the running total passes the limit**, so it is never fully downloaded'],
    ]),
    CALLOUT('why', 'Why the time-out counts the whole transfer',
            'Most libraries’ time-outs mean “no data for N seconds”: a *gap* time-out. A server (or an attacker) that sends a byte every N-1 seconds holds your request open for as long as it likes, which is how a slow response ties up a worker, a thread or a connection pool. '
            '`curl --max-time` is a whole-transfer limit, like this client’s; `--connect-timeout` limits only the connection step. When you write your own client, decide which one you mean. '
            'The size cap works the same way for the same reason: it is enforced as the bytes arrive, because a `Content-Length` header can be absent (a chunked response) or wrong.'),
    P('''The pane’s settings page, keyboard shortcuts and limits are collected in [Reference: settings, keys and limits](#httpclient-explore/reference).'''),
    P('''A non-2xx status is **not an error**: a `404` or a `500` is shown like any other response. An error is when there is no response to show:'''),
    TABLE(['Error', 'What it says', 'What it usually means', 'Fix button'], [
        ['Invalid URL', 'That doesn’t look like a URL', 'a typo, a space, a missing host', '—'],
        ['Unsupported scheme', 'only http and https are sent', 'you pasted an `ftp:` or `ws:` address', '—'],
        ['Plain HTTP blocked', 'plain HTTP only to this Mac', 'the service is on another machine and you typed `http://`', '**Use https:// instead** (edits the field; you press Send)'],
        ['Transport', 'Request failed: …', 'DNS failed, the connection was refused or reset, or the certificate was not trusted', '—'],
        ['Too large', 'passed the configured limit and was cancelled', 'a big download, or a response that never ends', '**Raise the size limit in Settings…**'],
        ['Timed out', 'took longer than N seconds', 'a slow or hung server, or a firewall dropping packets', '**Raise the timeout in Settings…**'],
        ['Invalid method', 'the method has disallowed characters', 'a space or symbol in **Other…**', '—'],
        ['Cancelled', '—', 'you pressed Cancel', '—'],
    ], 'Errors, and what to look at first'),
    CALLOUT('tip', 'A Transport error is a question for Host Lookup',
            'When the message mentions the name or the certificate, do not retry. Switch to **Network** ([Host Lookup](#httpclient-explore/lookup)), type the host, and look at the answer there: does the name resolve, to what kind of address, and does **Check Certificate** show the same problem? That separates “the name is wrong”, “the server is down” and “the certificate is bad” in under a minute.'),
    H3('cURL in both directions', 'curl'),
    P('''**Copy as cURL** in the ⋯ menu gives a command you can paste into a terminal, a ticket or a chat. **Paste cURL** (also in the ⋯ menu, or pasting straight into the address field) goes the other way: it loads the method, URL, headers and body into the builder, switches to Requests and **sends nothing**. This is the bridge to everything else: the “Copy as cURL” item in a browser’s DevTools Network panel, the example in an API’s documentation, and the line a colleague posts in chat. Typing the letters `curl` by hand never triggers it; only a multi-character paste that parses as a command does.'''),
    TEXT('''
        curl -X 'POST' 'https://api.example.com/users' -H 'Content-Type: application/json' -H 'Accept: application/json' --data-raw '{"name":"Sam"}'
    '''),
    UL('Every value is **single-quoted** for POSIX shells, with an embedded `\'` handled, so a value cannot break out of its quotes.',
       'It uses **`--data-raw`**, never `--data`. Plain `--data` (and `-d`) treats a value that starts with `@` as *the name of a file to read*, so a body of `@/etc/passwd` would send that file. `--data-raw` sends exactly what is written. When you build a command from untrusted text, this one flag is the difference between a safe copy and a local-file leak.',
       'The address is the normalised one actually sent, so a bare host copies as `https://…`. Header rows that are switched off are left out.',
       '**Copy as cURL, Variables Filled In** copies the request as it would be sent, **secrets and all**, and says so in the banner, because the clipboard is where secrets leak.',
       'A pasted command’s options that this client does not apply (`-k`, proxies, multipart forms, a body read from a file) are **named in the banner** (“Not applied: …”), never silently dropped. In particular `-k` is not applied: the certificate rules do not bend.'),
    P('''**Copy as Code** (beside it in the ⋯ menu) gives the same request as code in a language’s own HTTP library: **Python** (`requests`), **JavaScript** (`fetch`), **Go** (`net/http`) and **Swift** (`URLSession`). Every value is written as a string literal escaped by that language’s rules, so a quote, a backslash, a line break, `$`, `${` or `\\(` in a header or the body is sent as typed and cannot end the literal or run anything; each snippet prints the status and the body. Like cURL, it comes as written or with variables filled in, and says which.'''),
    RUN('''
        def q(s):
            return "'" + s.replace("'", "'" + chr(92) + "''") + "'"

        def copy_as_curl(method, url, headers, body=None):
            parts = ["curl", "-X", q(method), q(url)]
            for name, value in headers:
                parts += ["-H", q(name + ": " + value)]
            if body is not None:
                parts += ["--data-raw", q(body)]
            return " ".join(parts)

        print(copy_as_curl("POST", "https://api.example.com/notes", [("Content-Type", "text/plain")], "it's @home.txt"))
    ''', out='''curl -X 'POST' 'https://api.example.com/notes' -H 'Content-Type: text/plain' --data-raw 'it'\\''s @home.txt\''''),
    P('''Read the last argument: the apostrophe in *it’s* became `'\\''` (close the quote, an escaped quote, open the quote again), and the `@home.txt` that follows is sent as text, not read as a file. You will write this function yourself in the practice section.'''),
    H3('Reading the response', 'response'),
    P('''The **status line** colours the code by class: **2xx green, 3xx blue, 4xx orange, 5xx red, 1xx grey**, so a redirect is never drawn as a success. Beside it are the time in milliseconds, the body size and, for HTTPS, a padlock summary such as `TLS 1.3 · 61 days` that opens the Connection tab (a closed lock is trusted, an open one is not). A detail line shows the **media type** as a pill and, if a redirect was followed, an arrow and where the response really came from.'''),
    UL('**Headers** is a dedicated searchable tab. It keeps the header lines in their received order, including repeated names. **Compare Responses…** opens a sheet for comparing responses.',
       'The **Body** tab has **Find** (also [[⌘F]] while the body has the keyboard), a **Wrap** toggle and **Copy**. JSON is pretty-printed, formatted once, off the main thread, when it arrives.',
       'Rendering stops at **200,000 characters** with an orange “Only the start is shown” note. **Save…** keeps the whole body.',
       '**Open in Data** appears when the body is JSON, NDJSON, YAML or TOML by its declared type, and opens it as a tree in the Data panel.',
       'A response that is **not text** says what it is (media type and size) and offers **Show Image** (for `image/*` within 5 MB and 40 megapixels, not SVG; drawn only when you press it), **Open in Bytes** (a private temporary file opened in the Bytes panel) and **Save…**.'),
    H3('Request History', 'history'),
    P('''In the Requests **Library**, **Collections**, **Request History** and **Browser Visits** appear in that order. The drawer supports **Automatic**, **Shown** and **Hidden**. Request History holds up to **200** requests per pane, newest first, each with method, URL, status (or error) and an age. Failed requests are recorded too, with the error. **Double-click** a row, or select it and press [[Return]], to **load it into the builder**; a single click only selects. A request with masked values loads the affected header rows switched off with a banner. The right-click menu has **Load, Pin / Unpin, Copy Address, Delete**, and the [[Delete]] key removes the selected row.
    The filter box wants every word to match, so `post 404 api` finds the failed POSTs to the API. **Pin** keeps a request past the 200 limit and through **Clear History**.'''),
    CALLOUT('why', 'History as a lab notebook',
            'Debugging is mostly remembering what you already tried. A history that records failures, filters by every word and survives a relaunch turns “I think it worked yesterday with the other token” into a row you can load and send again. Pin the one request that finally worked: it is your reference when the next regression arrives. '
            'And because history is written to disk, the masking rules in the previous section matter here more than anywhere.'),

    H3('From the Browser: Browser Visits and the Network view', 'browser'),
    P('''Two doors lead from iTERMiNAL’s built-in Browser into Web Studio. The **Browser Visits** list shows the pages the Browser has loaded, newest first. Selecting a visit sends nothing. **Fetch again** sends a GET of that address. When the visit recorded a user agent, that agent is sent. The default Browser agent is WebKit’s own, which the visit cannot record, and then no `User-Agent` is added. Cookies are sent only when **Send cookies** is on (it is off by default, so a fetch does not carry a signed-in session unless that is the point). Web Studio asks for **Replace and Fetch** when that would replace unsent edits.'''),
    P('''The Browser’s **Network** view lists the pages it was served and the `fetch` and `XMLHttpRequest` calls its scripts made, each with **Send to Web Studio** (“Loaded into Web Studio. Nothing was sent.”), **Copy as cURL** and **Copy as Code**. It is honest about its limits: WebKit tells an app about navigations and script calls, not about images, styles or plain script loads, so the list never claims to be a full capture. Safari’s Web Inspector shows everything, and the two can be read side by side.'''),

    H2('Collections, environments and secrets', 'collections'),
    P('''One request in front of you is a probe. Twenty requests that a team shares, aimed at three environments, with credentials that must not leak, is a **collection**, and it is where API tools earn their keep. Here a collection is a **folder of `.http` files**: the plain-text format that JetBrains’ HTTP Client and VS Code’s REST Client share. That choice is the whole design. A collection lives in your repository, it shows up in a pull request as a readable diff, and it opens in other editors. There is also an app-owned collection, **Saved Requests**, for things that belong to no project.'''),
    CALLOUT('why', 'Why plain text and not a database',
            'The common alternative is an application that keeps requests in its own storage and syncs them to a cloud workspace. That works until a workspace is made public by mistake: public workspaces and shared collections with live API keys inside them have been reported by security researchers more than once. '
            'A folder of text files can be reviewed, diffed, searched, secret-scanned and kept private by the same means as the rest of your code.'),
    FILE('orders.http', '''
# Orders API: a request is a name, a line, headers, a blank line, a body.
@contentType = application/json

### login
POST {{baseUrl}}/login
Content-Type: {{contentType}}

{"user": "{{user}}", "password": "{{password}}"}

### list-orders
GET {{baseUrl}}/orders?limit=5
Authorization: Bearer {{login.response.body.$.token}}
X-Request-Id: {{$uuid}}

### create-order
POST {{baseUrl}}/orders
Authorization: Bearer {{login.response.body.$.token}}
Content-Type: {{contentType}}

< ./new-order.json
''', literal=True),
    FILE('http-client.env.json', '''
{
  "$shared": { "user": "sam" },
  "dev":     { "baseUrl": "http://localhost:8080",   "password": "" },
  "prod":    { "baseUrl": "https://api.example.com", "password": "" }
}
''', literal=True),
    P('''`###` starts a request, and the text after it is its name (`# @name x` also names it, and wins). Then comes `METHOD URL [HTTP/x]`, the headers, a blank line and the body. `#` and `//` start comments, `@name = value` lines define file variables, and `< ./file` sends a file as the body. **Show in Finder**, **Open**, **Delete…** (it asks first) and **Remove from List** (it forgets a folder and deletes nothing) are in the Collections tab’s row menu, and a `.http` file in the Files panel has **Open in Web Studio**.'''),
    UL('Clicking a request **loads it into the builder and sends nothing**. A dot on the open-request chip shows unsaved edits.',
       '**Save** ([[⌘S]], while the client has focus) writes back into the file, **changing only that request’s lines**. Comments, spacing and anything the app does not understand come back byte for byte, and a request saved unchanged leaves the file byte-for-byte identical, so your diff shows only what you meant to change.',
       '**Save to Collection…** appends the builder’s request to the end of a file, or starts a new one.',
       'A header row that is switched off is **not written** (a `.http` file has no way to say “off”), and the banner says so.',
       'A JetBrains response handler (`> {% … %}`) or pre-request script is **kept and never run**. This client does not execute scripts from files, and it tells you so.'),
    H3('Variables: where a value comes from', 'vars'),
    P('''A name in double braces is filled in at send time. The lookup order is: (1) the **last response of a named request in the same file** (held in memory, in this pane only), (2) the chosen **environment**, (3) the file’s own `@name = value` lines, (4) the **built-ins**: ``{{$uuid}}`` (also ``{{$guid}}`` and ``{{$random.uuid}}``), ``{{$timestamp}}`` (whole seconds), ``{{$isoTimestamp}}`` (UTC), and ``{{$randomInt}}`` (0 to 1000) or ``{{$randomInt min max}}``, whose maximum is never reached.
    **Environments** come from `http-client.env.json` in the collection’s folder; a picker in the toolbar chooses one and remembers the choice for each collection. A `$shared` entry in that file is under every environment, and an environment’s own value beats it. A file variable may be built from others (``@url = {{baseUrl}}/v2``); one that ends up using itself stops the request with “uses itself”. A value that is present but empty is still a value: the stop is for names that have none. **Edit Environments…** is a sheet with the environments down the side and a table of name, value (dots when secret), a **Secret** switch and **hosts**.'''),
    P('''**Request chaining** uses REST Client’s syntax: ``{{login.response.body.$.token}}`` is a JSONPath into the body of the last answer to the request named `login`, and ``{{login.response.headers.X-Token}}`` reads a header. Running a request that needs another does **not** send the other for you: if `login` has not been run, the request stops and says so. The same is true for any name that has no value: it **stops the request** and says why, and is never sent as literal braces.'''),
    P('''Try it. Each case is a mistake or a feature that you will meet. Untick, retype and switch environments, and watch which of the four sources wins and where a request is stopped.'''),
    WIDGET('hcresolve'),
    H3('Secrets: a token that can only go where it belongs', 'secrets'),
    P('''Mark a variable **Secret** and its **value goes to the Keychain**; the JSON file keeps the name with an empty value, so the file stays valid and a teammate can see what they have to fill in. That is the easy half. The half that matters is this: **a secret is sent only to the hosts listed for it**, pre-filled from the environment’s `baseUrl`.'''),
    P('''Why? Because the file may not be yours. You pull a branch, open `orders.http`, and press Send. If a stranger’s commit changed the host that ``{{baseUrl}}`` stands for (or hard-coded a different one into a request), a client that fills in your token without asking would post your credential to their server, and the request would look exactly like the one you meant. Here the request is stopped instead, with “``{{token}} is a secret sent only to api.example.com, and this request goes to collector.evil.example.``” The third preset in the lab above is that attack. A secret whose value was never saved is not an empty string: it is left out, so it reads as a name with no value and the request stops there. Everyday tools offer no such guard, and it is worth knowing which of yours do.
    A chained value that looks like a secret may only go back to the host it came from, for the same reason.'''),
    UL('`http-client.private.env.json` (JetBrains’ plain-text secrets file) is **read if present and never written**. Its values count as secrets with **no hosts** until you add some, so a value copied from a private file cannot be sent anywhere by surprise. **Move to Keychain** copies a value across.',
       '`{{$processEnv}}` and `{{$dotenv}}` are **refused on purpose**. A file that came from elsewhere must not be able to read this Mac’s environment, where cloud and database credentials often live. The last preset in the lab shows the refusal.',
       'Keep `http-client.private.env.json` in `.gitignore`. The Keychain keeps secrets *out of the files*; it does not stop you from committing a file you wrote them into.'),
    CALLOUT('gotcha', 'What a collection is not',
            'It is not a test runner: there is no “run every request in this file”, and no assertions. It imports Postman collections (below) but not Insomnia’s, does not sync between Macs and does not watch the folder for changes (the list refreshes when it appears, after each save and from a refresh button). '
            'Response scripts in a file are kept and not run. For a regression suite, keep the `.http` file as the readable source of what the requests are, and drive the same requests from your test code.'),

    H3('Importing a Postman collection', 'postman'),
    P('''**Import…** in the collections list reads a Postman export: a collection in format **v2.0 or v2.1** becomes the text of one `.http` file, and a Postman environment becomes values for `http-client.env.json`. Version 1 is refused. Nothing is written until the pane has shown you what will be written, and where. Two rules make it safe to import a file someone sent you:'''),
    UL('**Credentials are not written into the file.** A bearer token, a Basic password or an API key that the collection held as plain text becomes a ``{{variable}}``, with a note to set it as a secret in an environment. A collection variable whose value looks like a credential is left out for the same reason.',
       '**Nothing is dropped in silence.** What Postman does that this client does not (pre-request and test scripts, multipart and file bodies, sign-in schemes other than Bearer, Basic and API key, random-data variables) becomes a line in the import notes. Every request is written, read back, and kept only if it reads back as the same request.'),

    H2('The Connection tab: what the response does not say', 'connection'),
    P('''A response is the end of a story. The **Connection** tab (a padlock summary on the status line opens it) is the rest of it, held in memory with the response and never written to history. For a redirect there is one block per hop, numbered (`1. 301 https://…`), with the final hop last. It only **observes**: it records the system’s verdict on trust and never alters it.'''),
    H3('Protocol, address and timing', 'timing'),
    P('''For each hop it shows the **protocol** (`http/1.1`, `h2`, `h3`, with “reused connection” and “through a proxy” when true), the **TLS** version and cipher suite by name, and the **address** that answered, with its port and its *kind* (public, private, loopback, link-local…). It is never geolocated from here; looking up where an address is takes a deliberate step in [Host Lookup](#httpclient-explore/intel), for reasons explained there. Then a **timing bar** in milliseconds:'''),
    TABLE(['Phase', 'What is happening', 'If it is the long one, look at'], [
        ['**DNS**', 'the name is turned into an address', 'the resolver, a slow or distant DNS server, a VPN that changed it. Compare with Host Lookup'],
        ['**Connect**', 'the TCP (or QUIC) connection is opened', 'distance and packet loss, a firewall that drops instead of refusing, a server out of connection slots'],
        ['**TLS**', 'the handshake: keys agreed, certificate checked', 'a distant server, a large certificate chain, OCSP being fetched by something on the path'],
        ['**Request**', 'your request is sent', 'a big upload body, a slow uplink'],
        ['**Waiting**', 'until the first byte of the answer', '**the server**: its code, its database, a cold start, a queue. The one to blame for most “slow API” reports'],
        ['**Download**', 'the body arrives', 'the size of the response, compression (`Accept-Encoding`), bandwidth'],
    ], 'The six phases of a request'),
    P('''A phase that **did not happen** (a reused connection has no TCP or TLS step; a name already known has no DNS step) is shown as `—`, never as `0`. A zero would claim the step was instant, and an instant step is a measurement; a missing step is the absence of one. The same distinction is why you should be suspicious of any timing chart that fills every phase in.
    The [Request waterfall lab](#devtools) in DevTools and `curl -w` in [HTTP and TLS](#http/timing) draw the same picture; the difference here is that every hop of a redirect gets its own.'''),
    H3('The certificate chain', 'certs'),
    P('''For HTTPS, the tab lists the certificates the server presented, leaf first, each row collapsible (the first starts open). Each row begins with the verdict, **in the system’s own words**: “This Mac trusts it”, or the reason it does not, verbatim. Then it says whether the certificate **covers** or **does not cover** the host you asked for, by matching the Subject Alternative Names with the wildcard rule of [RFC 9525](https://www.rfc-editor.org/rfc/rfc9525) (a `*` stands for **one label** only). That check is shown *alongside* the system’s verdict and never in place of it.'''),
    TABLE(['Field', 'What it tells you', 'Why you would look'], [
        ['Subject, Issuer', 'who the certificate is for, and who signed it', 'is this the CA you expected? Is the issuer a private CA?'],
        ['Valid (from – to), days left', 'the validity window; the row header shows the days left (orange under 30, red once expired)', 'expiry is among the commonest avoidable outages'],
        ['Names (SANs)', 'every DNS name and IP address the certificate covers', 'the only names that count: modern clients ignore the Common Name'],
        ['Key, Signature', 'algorithm and size or curve; how the issuer signed it', 'a weak key or an old signature is a finding'],
        ['CA, Key usage, For', 'whether it is a CA (and its path length); what the key may do; what it is for (server, client)', 'a leaf that claims to be a CA is wrong'],
        ['CT', 'the number of embedded Certificate Transparency timestamps. **Counted, not verified**', 'proof the certificate was logged publicly. See [Digital Certificates and PKI](#crypto-pki)'],
        ['OCSP, CRL', 'the addresses where revocation could be checked. **Shown, never fetched**', 'to know where; the client does not make the revocation request'],
        ['Serial, SHA-256, SHA-1', 'identifiers', 'fingerprints are how you compare “this is the same certificate” out of band'],
        ['Other extensions', 'anything the app does not read, by name or OID, with its size and “(critical)”', 'honesty: it lists what it skipped'],
    ], 'Reading a certificate row'),
    P('''Each row has **Copy SHA-256**, **Copy PEM**, **Export PEM…**, **Export DER…** and **Open in #HEX** (the DER bytes in the #HEX panel; the Bytes panel’s **ASN.1 / DER** tool reads them as a tree). Certificates the server sent that the app could not read are counted (“N more could not be read”), not hidden.'''),
    P('''For the whole chain there is **Copy Chain PEM** and **Export Chain**: **PEM, One File…** (every certificate in order, the form `curl --cacert` and most servers read) or **PKCS #12 Trust Store…**, which asks for a password (pre-filled with `changeit`, the Java default; ASCII only) and writes a trust store a Java client can load. The certificates in it are not secret and are not encrypted; the password only satisfies the format. [P02: Why Does This HTTPS Connection Fail?](#itp-cert) uses these exports on a lab chain.'''),
    TABLE(['The failure', 'What you see here', 'The usual cause and fix'], [
        ['**Expired**', 'a red “days left”, and a refusal reason from the system', 'renewal failed silently (a changed DNS record, a changed firewall). Fix the renewal, and add expiry monitoring so a person is told at 30 days'],
        ['**Name not covered**', '“Does not cover” beside a system refusal', 'the certificate was issued for `example.com` and the site is `www.example.com`; or `*.example.com` was expected to cover `a.b.example.com` (it does not: one label) or `example.com` itself (it does not)'],
        ['**Missing intermediate**', 'the chain stops short of a root; the system refuses', 'the server sent only the leaf. Browsers often cope (they fetch the missing intermediate), while `curl`, Java and mobile apps fail. Serve the full chain'],
        ['**Private or self-signed**', 'the issuer is the subject, or an unknown CA', 'an internal service. Install the private root as trusted on the machines that need it; do not tell people to ignore the warning'],
        ['**Wrong certificate for the name**', 'a certificate for another site entirely', 'the server picks a certificate by the **SNI** name, so a request by IP, or to a misconfigured virtual host, gets the default one'],
    ], 'Five certificate failures, in the order they happen'),
    P('''How a client checks a chain, step by step, is in [Digital Certificates and PKI](#crypto-pki/validation).'''),
    CALLOUT('deep', 'Look, never accept',
            'In Requests mode a certificate the system refuses ends the request: there is no “advanced → proceed anyway”. That is deliberate, and it is why Host Lookup has **Check Certificate**, which makes a TLS handshake, shows the chain of an expired, self-signed or wrong-host certificate, and stops there. '
            'Being able to *inspect* a broken certificate without being able to *use* it is the right split: diagnosis needs the first, security forbids the second.'),
    H3('Security headers, read as notes', 'sec-headers'),
    P('''Under the certificates, the tab reads the response’s security headers and writes **notes**, each either information or a ⚠ warning. They are notes, **not a grade**: the footer says so, and adds that *no note does not mean safe*. A header being present proves little; whether it is *right* is a judgement about your site. Most notes are plain information; a ⚠ is kept for the few things that are wrong whatever the site: HSTS that is not sent over https, or sent with `max-age=0` or no `max-age`; a CSP whose script rule allows `'unsafe-inline'` or `'unsafe-eval'` or is missing; a `nosniff` header with another value; a cookie that is not `Secure` on an https response, or `SameSite=None` without `Secure`. A missing CSP, framing header or `nosniff` is a note, not a ⚠.'''),
    TABLE(['Header', 'What it asks the browser to do', 'What goes wrong without it'], [
        ['**HSTS** (`Strict-Transport-Security`)', 'use https only for this site, for `max-age` seconds (the note says days, rounded down), optionally for subdomains and for the preload list', 'a first visit over plain http can be downgraded by anyone on the path. Ignored when sent over http, and not asked of an http response at all'],
        ['**CSP** (`Content-Security-Policy`)', 'load scripts, frames and other content only from the sources listed', 'one injected script runs with all of the page’s power. `\'unsafe-inline\'` in `script-src` gives most of that back'],
        ['**X-Frame-Options**, CSP `frame-ancestors`', 'who may put this page in a frame', 'clickjacking: your page invisibly framed under someone else’s button'],
        ['**X-Content-Type-Options** `nosniff`', 'believe the declared `Content-Type`', 'a file served as text may be run as a script because it looks like one'],
        ['**Referrer-Policy**', 'how much of the page address goes to the next site in the `Referer` header', 'private paths and tokens in addresses leak to every site you link to'],
        ['**Permissions-Policy**', 'which powerful features (camera, microphone, location) the page and its frames may use', 'an embedded frame can ask for them'],
        ['**COOP, COEP, CORP**', 'isolate this page from other windows and decide who may embed its resources', 'cross-window leaks and side-channel attacks; needed for some powerful browser features'],
        ['**Set-Cookie**', 'store a cookie with the flags given', 'see below'],
    ], 'What each note is about'),
    P('''CSP, HSTS and framing are taught in [The Browser’s Defences](#sec-web), which also puts [the headers on one page](#sec-web/headers).'''),
    P('''**Cookies are named and their flags listed (`Secure`, `HttpOnly`, `SameSite`, and “for the session” when there is no `Max-Age` or `Expires`), but their values are never shown**, because the tab is a place people take screenshots. A cookie that is not `Secure` is a ⚠ only when the response came over https, since over plain http the flag could not have been honoured anyway; `SameSite=None` without `Secure` (which browsers reject) is a ⚠ either way. The attributes are explained, with labs, in [Cookies, Tracking and Privacy](#cookies). Try the notes on real header text, and flip the “fetched over” switch to see which ones depend on it:'''),
    WIDGET('hcheaders'),
    CALLOUT('tip', 'Where this pays for itself',
            'Run the Connection tab on your own site after every release that touches the web server, the CDN or the load balancer. Security headers regress silently: a new proxy layer drops a header, a framework upgrade changes a default, a CDN rule overrides an origin header. '
            'Two minutes and one screenshot of the notes, kept with the release notes, is a dull and effective control.'),

    H2('Practice', 'practice'),
    EX('hc-ex-curl', 'Write “Copy as cURL”', 'py',
       '''Write `copy_as_curl(method, url, headers, body=None)`. `headers` is a list of `(name, value, on)` tuples, where `on` says whether the header’s checkbox is ticked. Build `curl -X 'METHOD' 'URL'`, then `-H 'Name: value'` for each header that is **on**, in order, then `--data-raw 'BODY'` if there is a body (an empty string is still a body; `None` is not).
        Rules of the client: **every value is single-quoted**, with an embedded `'` closed, escaped and reopened (`'\\''`); a URL with no `://` is sent as `https://…`; and the body flag is **`--data-raw`**, never `--data` or `-d`. Print the command for a POST of `{"name":"Sam"}` with a JSON `Content-Type` header on and an `X-Debug` header off.''',
       r'''
       def q(s):
           return "'" + s.replace("'", "'" + chr(92) + "''") + "'"

       def copy_as_curl(method, url, headers, body=None):
           if "://" not in url:
               url = "https://" + url
           parts = ["curl", "-X", q(method), q(url)]
           for name, value, on in headers:
               if on:
                   parts += ["-H", q(name + ": " + value)]
           if body is not None:
               parts += ["--data-raw", q(body)]
           return " ".join(parts)

       HEADERS = [("Content-Type", "application/json", True), ("X-Debug", "1", False)]
       print(copy_as_curl("POST", "api.example.com/users", HEADERS, '{"name":"Sam"}'))
       ''',
       hints=['Replace each `\'` inside the value with four characters: a quote, a backslash, a quote, a quote (`chr(92)` is a backslash). A shell reads that as: end the string, a literal quote, start the string again.', 'Build a list of pieces and join them with a space at the end; it is easier than adding strings as you go.', 'Test `body is not None`, not `if body`, so an empty body is still sent.'],
       why='''This is the whole function behind the **Copy as cURL** item, and nearly every line is a security decision. Quoting every value stops a header or body from breaking out of its quotes into the shell. `--data-raw` stops a body that starts with `@` from becoming “read this file”. Leaving out the switched-off rows keeps a debugging header from leaking into a ticket. When you generate a shell command from data in any language, these are the choices to make on purpose. Python’s `shlex.quote` does the quoting, but only when it thinks quoting is needed; this version always quotes, which is easier to read and to compare.''',
       starter='''
       def q(s):
           return "'" + s + "'"

       def copy_as_curl(method, url, headers, body=None):
           return ""

       HEADERS = [("Content-Type", "application/json", True), ("X-Debug", "1", False)]
       print(copy_as_curl("POST", "api.example.com/users", HEADERS, '{"name":"Sam"}'))
       ''',
       check=r'''
       assert copy_as_curl("GET", "https://example.com/a", []) == "curl -X 'GET' 'https://example.com/a'", "no headers, no body"
       assert copy_as_curl("GET", "example.com/a?x=1&y=2", []) == "curl -X 'GET' 'https://example.com/a?x=1&y=2'", "a bare address is sent as https://"
       assert copy_as_curl("POST", "https://e.com", [("A", "1", True), ("B", "2", False), ("C", "3", True)], "x") == "curl -X 'POST' 'https://e.com' -H 'A: 1' -H 'C: 3' --data-raw 'x'", "rows switched off are left out and the order is kept"
       assert copy_as_curl("POST", "https://e.com", [], "it's") == "curl -X 'POST' 'https://e.com' --data-raw 'it'" + chr(92) + "''s'", "an embedded quote is closed, escaped and reopened"
       assert "--data-raw '@notes.txt'" in copy_as_curl("POST", "https://e.com", [], "@notes.txt"), "use --data-raw so that @ is not a file name"
       assert " -d " not in copy_as_curl("POST", "https://e.com", [], "x") and "--data " not in copy_as_curl("POST", "https://e.com", [], "x"), "never --data or -d"
       assert copy_as_curl("POST", "https://e.com", [], "").endswith("--data-raw ''"), "an empty body is still a body"
       assert out.strip() == "curl -X 'POST' 'https://api.example.com/users' -H 'Content-Type: application/json' --data-raw '{\"name\":\"Sam\"}'", "print the command; printed: " + repr(out.strip())
       '''),
    EX('hc-ex-fill', 'Fill in the names, or stop', 'py',
       '''Write `fill(text, env, file_vars)`, which replaces every ``{{name}}`` in `text` with a value. Look in `env` first, then in `file_vars`. Spaces inside the braces are ignored (the samples use them). A name that is in **neither** must **stop** everything by raising `Missing(name)`: the function never returns text that still has braces in it. A value that is present but is an empty string is still a value, and fills in as nothing.
       Then write `secret_ok(url, hosts)`: true only if the URL’s host (its `.hostname`, without the port) is exactly one of `hosts`.''',
       r'''
       import re
       from urllib.parse import urlsplit

       class Missing(Exception):
           pass

       def fill(text, env, file_vars):
           def value(match):
               name = match.group(1).strip()
               for source in (env, file_vars):
                   if name in source:
                       return source[name]
               raise Missing(name)
           return re.sub(r"\{\{([^}]*)\}\}", value, text)

       def secret_ok(url, hosts):
           return urlsplit(url).hostname in hosts

       ENV = {"baseUrl": "https://api.example.com", "user": "sam"}
       FILE = {"user": "from-the-file", "limit": "5"}
       print(fill("GET {{ baseUrl }}/users/{{ user }}?limit={{ limit }}", ENV, FILE))
       try:
           fill("GET {{ baseURL }}/me", ENV, FILE)
       except Missing as e:
           print("stopped:", e)
       ''',
       hints=['`re.sub` accepts a function: it is called with the match and returns the replacement. Raising an exception inside it stops the whole substitution.', 'Test `name in source`, not the value’s truth: an empty string is a value, and only a name that is in neither dictionary stops the request.', '`"api.example.com.evil.example"` must not pass: compare the whole host with `in`, not with `startswith`.'],
       why='''The refusal is the feature. A template engine that silently substitutes an empty string, or leaves ``{{token}}`` in place, sends a malformed request that *looks* fine, and you spend an hour on a `401` that is really a typo. Stopping with the name in the message turns it into a ten-second fix.
       The host check is the same idea turned on security: a credential belongs to a place, not to a request. (A secret that was never saved is left out of `env` altogether, so it reaches `fill` as a missing name, which is why “empty” and “missing” are different things.) Notice the order too. Environment beats file, so a value in a shared file cannot override the environment you chose, which is how you stay in control of where “prod” points.''',
       starter='''
       import re
       from urllib.parse import urlsplit

       class Missing(Exception):
           pass

       def fill(text, env, file_vars):
           return text

       def secret_ok(url, hosts):
           return True

       ENV = {"baseUrl": "https://api.example.com", "user": "sam"}
       FILE = {"user": "from-the-file", "limit": "5"}
       print(fill("GET {{ baseUrl }}/users/{{ user }}?limit={{ limit }}", ENV, FILE))
       try:
           fill("GET {{ baseURL }}/me", ENV, FILE)
       except Missing as e:
           print("stopped:", e)
       ''',
       check=r'''
       assert fill("{{user}}", ENV, FILE) == "sam", "the environment beats the file"
       assert fill("{{limit}}", ENV, FILE) == "5", "the file fills what the environment lacks"
       assert fill("no names here", ENV, FILE) == "no names here"
       assert fill("{{ user }}", ENV, FILE) == "sam", "spaces inside the braces are ignored"
       try:
           fill("{{nope}}", ENV, FILE)
           raise SystemExit("a missing name must raise Missing")
       except Missing as e:
           assert str(e) == "nope", "the exception carries the name"
       assert fill("a{{user}}b", {"user": ""}, {}) == "ab", "an empty value is still a value"
       assert secret_ok("https://api.example.com/me", ["api.example.com"]) is True
       assert secret_ok("https://collector.evil.example/me", ["api.example.com"]) is False
       assert secret_ok("http://localhost:8080/me", ["localhost"]) is True, "the port is not part of the host"
       assert secret_ok("https://api.example.com.evil.example/", ["api.example.com"]) is False, "the exact host, not a prefix"
       assert out.strip().split("\n") == ["GET https://api.example.com/users/sam?limit=5", "stopped: baseURL"], "print two lines; printed: " + repr(out.strip())
       '''),
    EX('hc-ex-jsonpath', 'Follow a path into a response', 'js',
       '''Chaining depends on reading a value out of an earlier answer: ``{{login.response.body.$.token}}`` is the path `$.token` applied to the body. Write `getPath(obj, path)` for the three shapes you need: `.name`, `[0]` (an array index) and `['a-b']` (a quoted name). A leading `$` is the root. If any step does not exist, return `undefined`; never throw. Print the id of the second item in `data.items` for the sample.''',
       r'''
       function getPath(obj, path) {
         const tokens = path.replace(/^\$/, "").match(/\.[A-Za-z_][\w-]*|\[\d+\]|\['[^']*'\]/g) || [];
         let cur = obj;
         for (const t of tokens) {
           if (cur === null || typeof cur !== "object") return undefined;
           const key = t[0] === "." ? t.slice(1) : t[1] === "'" ? t.slice(2, -2) : Number(t.slice(1, -1));
           cur = cur[key];
         }
         return cur;
       }

       const answer = { data: { items: [{ id: 7 }, { id: 9 }] }, token: "abc" };
       console.log(getPath(answer, "$.data.items[1].id"));
       ''',
       hints=['One regular expression with three alternatives, used with `match` and the `g` flag, gives you the steps in order.', 'Decide the key from the first characters of the step: `.` for a name, `[\'` for a quoted name, otherwise a number.', 'Check `cur === null || typeof cur !== "object"` before each step so a missing level gives `undefined` and not an error.'],
       why='''This is the smallest useful JSONPath, and it is enough to show why chaining is safe or not. The path is *data in the file*, but it only reads; it never runs. Compare a design that lets the file contain a script to compute the token: now the file is a program, and every pulled branch is a place for someone to run code on your Mac.
       Returning `undefined` for a missing step, and having the caller turn that into “the request stops and says why”, is the other half: the failure is loud, early and specific.''',
       starter='''
       function getPath(obj, path) {
         return undefined;
       }

       const answer = { data: { items: [{ id: 7 }, { id: 9 }] }, token: "abc" };
       console.log(getPath(answer, "$.data.items[1].id"));
       ''',
       check='''
       assert(typeof getPath === 'function', 'Define getPath.');
       assert(getPath({ token: 'abc' }, '$.token') === 'abc', 'A name step.');
       assert(getPath({ data: { items: [{ id: 7 }, { id: 9 }] } }, '$.data.items[1].id') === 9, 'Names and an index together.');
       assert(getPath({ 'a-b': 1 }, "$['a-b']") === 1, 'A quoted name.');
       assert(getPath({ a: 1 }, '$.nope.deeper') === undefined, 'A missing step gives undefined.');
       assert(getPath({ a: null }, '$.a.b') === undefined, 'A null in the way gives undefined, not an error.');
       assert(getPath({ list: [1, 2] }, '$.list[5]') === undefined, 'An index past the end gives undefined.');
       const o = { x: 1 };
       assert(getPath(o, '$') === o, 'The path $ is the whole object.');
       assert(out.trim() === '9', 'Print 9; printed: ' + JSON.stringify(out.trim()));
       '''),
    CHECK('hc-ch-checkpoint', 'Check yourself',
          Q('Which of these would the client refuse to send, as an address you typed?',
            [('`localhost:8080`', False), ('`http://localhost:3000/`', False), ('`http://127.1:8000/`', True), ('`https://example.com/login`', False)],
            'Plain `http://` is sent only to a host written exactly `localhost`, `127.0.0.1` or `::1`: `127.1` means the same machine but is not one of the three strings. `localhost:8080` has no scheme, so it is sent as `https://`. An address that is refused is not the same as an error: the message offers **Use https:// instead**, and you still press Send.'),
          Q('Why does Copy as cURL use `--data-raw` and not `--data`?',
            [('`--data-raw` is faster', False), ('`--data` treats a body that starts with `@` as a file to read; `--data-raw` sends the text as written', True), ('`--data` cannot send JSON', False), ('`--data-raw` encrypts the body', False)],
            'A body such as `@/etc/passwd` is just text to a client that sends it; to `--data` it is an instruction to read a local file and send its contents. When you build a command from text you did not write, the difference is a leak.'),
          Q('A pulled `.http` file hard-codes `https://collector.evil.example/me` and puts the secret ``{{token}}`` in an `Authorization` header. `token` was saved for `api.example.com`. What does the client do?',
            [('Sends it, because the file asked', False), ('Sends it to `api.example.com` instead', False), ('Stops the request: a secret is sent only to the hosts listed for it', True), ('Sends it with the token blanked out', False)],
            'A secret belongs to a place, not to a request. The check happens at send time, on the final address, so changing the address in a file you did not write cannot move your credential.'),
          Q('A certificate for `*.example.com` is presented for `a.b.example.com`. Does it cover that name?',
            [('Yes, a wildcard covers any depth', False), ('No: the `*` stands for exactly one label', True), ('Only if the SAN also lists `example.com`', False), ('Only on port 443', False)],
            'RFC 9525 (which replaced RFC 6125) lets a wildcard replace a single label, so `*.example.com` covers `www.example.com` but neither `example.com` nor `a.b.example.com`. The Connection tab’s “covers / does not cover” line applies exactly that rule.'),
          Q('On the Connection tab the **Waiting** phase is 1.9 s and DNS, Connect and TLS are each under 40 ms. Where do you look first?',
            [('At the DNS records', False), ('At the certificate', False), ('At the server: its code, database or queue', True), ('At the response size', False)],
            'Waiting is the time from the end of your request to the first byte of the answer. With the network phases short, the time is going inside the server (or a service behind it).')),
    H2("See it for real: the same questions from the command line", "real"),
    P("The workbench asks a service what it answers. These commands ask the same without it."),
    H3("Send and read"),
    SH(r'''curl -sS -o /dev/null -w '%{http_code} %{time_total}s %{remote_ip}\n' https://example.com'''),
    SH("curl -sI https://example.com"),
    CALLOUT("try", "Be a polite client", "Send a handful of requests, not a loop. Follow a site's `robots.txt` and rate limits, and use public examples (`example.com`, `iana.org`) or services you run."),
    H2('Key terms and what comes next', 'next'),
    P('''You can now ask a service one question and read what comes back, down to its certificate. Next: [Web Studio: Extract, Site Explorer and Host Lookup](#httpclient-explore) looks around that question, at the data inside an answer, the paths a site publishes and what a name or an address is. [TypeScript](#typescript) lets you write down what a response must look like, so that the editor finds the mistake before the user does. To look something up again: [HTTP and TLS](#http) and [Web APIs](#apis) for the protocol and the API craft behind Requests; [Digital Certificates and PKI](#crypto-pki) and [TLS](#tls) for everything the Connection tab shows; and [Server Basics](#servers) for the other side of every request.'''),
]

terms = [
    ('HTTP client', 'a program that builds a request, sends it and shows the response; here, the Web Studio pane with Requests, Site Explorer and Network modes'),
    ('collection', 'a folder of .http files holding related requests, kept in a repository and opened by other editors too'),
    ('.http file', 'a plain-text file of requests (###, a method and address, headers, a blank line, a body) shared by JetBrains’ HTTP Client and VS Code’s REST Client'),
    ('environment', 'a named set of values (dev, prod) from http-client.env.json that fills in a request’s variables'),
    ('variable (Web Studio)', 'a name in double braces that is filled in at send time; a name with no value stops the request'),
    ('request chaining', 'using a value from an earlier response in a later request, such as a login token'),
    ('secret variable', 'a variable whose value is kept in the Keychain and sent only to the hosts listed for it'),
    ('clickjacking', 'framing a page invisibly under another page’s button; stopped by X-Frame-Options or frame-ancestors'),
]

CHAPTER = chapter('httpclient', 'Web Studio: Requests',
                  'Send and read requests, keep them in shareable collections with safe secrets, and read the connection and the certificate: the Requests mode of iTERMiNAL’s HTTP client, and the real work it is for',
                  'itp-intro', 105,
                  ['Say what a workbench is for compared with curl, and match Requests, Site Explorer and Network to real jobs',
                   'Explain the client’s safety rules (nothing sent by itself, no plain http off this Mac, no certificate overrides) and why each exists',
                   'Build, send, cancel and read a request, copy it as cURL safely, and use the Connection tab to find which phase is slow',
                   'Keep requests in .http collections with environments, chained values and secrets that can only go to their own hosts',
                   'Read a certificate and a set of security headers as notes, not a grade, and name the five common certificate failures'],
                  blocks, terms, level='intermediate', part='proj', file='43p-2a-httpclient.gm', section='Tools and hardening',
                  needs=['http', 'crypto-pki', 'hack-osint'],
                  summary=[
                      'A workbench is for finding out: change one thing, send it, read the answer. `curl` remains the tool for a request you will repeat in a script.',
                      'Nothing is sent by itself. Plain `http://` leaves this Mac only for a host written exactly `localhost`, `127.0.0.1` or `::1`. There is no switch that ignores a certificate error.',
                      'Copy as cURL quotes every value and uses `--data-raw`, so a body that starts with `@` is text, not a file to read.',
                      'A collection is a folder of `.http` files. A secret lives in the Keychain and is sent only to the hosts listed for it.',
                      'The Connection tab shows the six phases, the certificate chain and notes on the security headers. A phase that did not happen is `—`, never `0`. Next comes Extract, Site Explorer and Host Lookup.',
                  ])
