from lib import *
from itp import *
import os, re
from decimal import Decimal

# Field Projects P09. Chapter file 43p-4-itp-09-extract.gm. Files: labs/itp/p09-shop (a static lab bookshop with robots.txt and a sitemap).
# Labs: itpkit (a), itpselect, itpcrawl (src/ws-9-itp-c.js). Facts: docs/itp-facts.md (Explore, Extract, CSS and XPath subsets, Crawl…, Data panel).

PJ = 'p09-shop'

# Numbers quoted below are read from the lab files at build time.
_pods = []
for _pg in ('catalogue/page-1.html', 'catalogue/page-2.html'):
    for m in re.finditer(r'<article class="product_pod">(.*?)</article>', text(PJ, _pg), re.S):
        a = m.group(1)
        _pods.append({'title': re.search(r'title="([^"]+)"', a).group(1),
                      'shown': re.search(r'<a [^>]*>([^<]+)</a>', a).group(1),
                      'price': Decimal(re.search(r'£([\d.]+)', a).group(1)),
                      'out': 'Out of stock' in a})
N = len(_pods)
N_OUT = sum(p['out'] for p in _pods)
N_TRUNC = sum(p['shown'] != p['title'] for p in _pods)
TOTAL = sum(p['price'] for p in _pods)
MAXP = max(_pods, key=lambda p: p['price'])
ROBOTS = text(PJ, 'robots.txt')
DISALLOW = re.findall(r'^Disallow: (\S+)', ROBOTS, re.M)
CDELAY = re.search(r'Crawl-delay: (\d+)', ROBOTS).group(1)
_root = os.path.join(LABS, PJ)
PAGES = sum(1 for d, _, fs in os.walk(_root) for f in fs if f.endswith('.html') and 'admin' not in d)

blocks = [
    P(f'''[P08](#itp-api) drove the terminal from a script. This project uses the browser and Extract to collect data politely.
    Somebody wants “all the prices from that site in a spreadsheet by Friday”. The data is on the pages, in plain sight, and copying it by hand would take a day and contain mistakes. A scraper takes an hour. A *polite* scraper takes an hour and a bit: it asks the site what it allows, goes slowly, stays on one site, and collects only what the question needs.
    This project extracts a catalogue from a small lab bookshop that you serve on your own Mac: {N} books on two pages, with prices, stock and a detail page each. You point at the data with CSS and XPath, plan a bounded crawl, and turn the result into a clean table, with every number checked against the page it came from.'''),
    about('the Web Studio’s Extract view (Text, Links, Tables, Structured data, Records and more; CSS, XPath, JSONPath and Regex queries with a 3-second limit)', 'Explore (ls, tree, find, get over the sitemap)', 'Crawl… (page, depth and delay limits; robots.txt obeyed)', 'the Data panel (JSON, YAML, TOML; JSONPath)'),
    danger('**Collect only what you may.** Read a site’s terms and its `robots.txt` before you fetch anything from it. Many sites forbid automated collection, and some data (names, emails, anything about people) is personal data under privacy law whatever the site allows.',
           f'**Go slowly and stay on one site.** One request at a time, with a delay (this shop asks for {CDELAY} second); never follow links to other sites; stop at a page limit you chose in advance.',
           'The public practice site for this project is **books.toscrape.com**, which exists so people can learn scraping on it. Everything else here runs on `127.0.0.1`.'),

    kit(PJ, f'A static bookshop: a home page, two catalogue pages, {N} book pages with JSON-LD, three category pages, an admin page that <code>robots.txt</code> excludes, a sitemap and a stylesheet. Serve it with <code>python3 -m http.server --bind 127.0.0.1 8000</code>.'),
    toolbox([
        ['See what a site offers', 'Web Studio → Site Explorer → Console: `ls`, `tree -L 2`, `find`, over the sitemap (up to 40 sitemaps, depth 3)', '`curl -s http://127.0.0.1:8000/sitemap.xml`'],
        ['Read the rules', 'Site Explorer → Console → `get /robots.txt`; Site Explorer → Crawl obeys it', '`curl -s http://127.0.0.1:8000/robots.txt`'],
        ['Point at data on a page', 'Extract → Query: CSS (with `::text`, `::attr()`, `:contains()`) or XPath', 'Python `html.parser`, BeautifulSoup, `xmllint --html --xpath`'],
        ['Read structured data', 'Extract → Structured data (JSON-LD), Tables, Records', '`grep -o \'<script type="application/ld+json">.*</script>\'`'],
        ['Crawl within bounds', 'Crawl…: pages 10 to 200 (25), depth 1 to 4 (2), delay 0.5 to 5 s (1); Crawl-delay honoured up to 30 s; one origin', '`wget --wait=1 -r -l 2 --no-parent -e robots=on`'],
        ['Clean and keep the result', 'Data panel: JSON ↔ YAML ↔ TOML, JSONPath', '`jq`, Python `csv`'],
    ]),

    H2('robots.txt and sitemaps: ask the site first', 'ask'),
    P(f'''Two small files tell a polite client most of what it needs. `sitemap.xml` lists the pages the owner wants found. `robots.txt` lists what automated clients should leave alone, and how fast they may go. This shop disallows {", ".join("`" + d + "`" for d in DISALLOW)} and asks for a `Crawl-delay` of {CDELAY} second.'''),
    FILE('robots.txt', ROBOTS),
    P('''`robots.txt` is a request, not a lock: nothing stops a client from fetching `/admin/`. That is exactly why obeying it matters. It is how a site owner tells you where your visit would cost them or embarrass them, and ignoring it is the quickest way to get your address blocked, or worse.'''),

    H2('CSS selectors, XPath and JSON-LD: point at the data', 'select'),
    P(f'''Every book on a catalogue page sits in an `article.product_pod`. The obvious selector for its title is the link text, and it is wrong: the shop cuts long titles to fit (“A Field Guide t...”), which happens to {N_TRUNC} of the {N} books. The full title is in the link’s `title` attribute. Reading the page’s HTML, not just its look, is the first habit of extraction.'''),
    WIDGET('itpselect', project=PJ),
    CALLOUT('mac', 'The same in iTERMiNAL',
            'Open the page in the Web Studio and switch to **Extract**. Its pages stand in four groups: Overview, Content, Resources and Analysis. Most of them need no query at all: Text, Links, Images, Video & audio, Files, Headings, Tables, Meta, Structured data, Scripts & styles, Forms, Records and Addresses. **Query** takes CSS, XPath, JSONPath or a regular expression, and stops any query after 3 seconds. The CSS subset has no `:hover`, `:is` or `:where`, and adds `:contains()`, `::text`, `::html` and `::attr(name)`; the XPath subset has child and descendant steps, no unions, and `contains`, `starts-with`, `ends-with`, `normalize-space`, `string-length` and `count`.'),
    P('''Detail pages carry the same facts twice: once for people and once as **JSON-LD**, a `<script type="application/ld+json">` block with a schema.org `Book` and its `Offer`. When a site provides structured data, use it. It is meant for machines, it changes less often than the layout, and the price is a number rather than a string with a currency symbol.'''),

    H2('A bounded crawl', 'crawl'),
    WIDGET('itpcrawl', project=PJ),
    P(f'''The shop has {PAGES} pages that a crawler may visit. With {CDELAY} second between requests, they take at least {PAGES - 1} seconds. That feels slow, and it is the point: a site with a thousand pages would take seventeen minutes at that rate, and the owner would barely notice you. Parallel requests would be faster for you and worse for them. For a real job, ask the owner for an export or an API first.'''),
    CALLOUT('gotcha', 'Bounds are part of the design',
            'Decide the page limit, the depth and the delay before the first request, and write them in the report. iTERMiNAL’s Crawl… makes you choose them (pages 10/25/50/100/200, depth 1 to 4, delay 0.5/1/2/5 s), keeps to one origin, follows same-origin redirects only, cuts each page at 2 MB and stops queueing at 5,000 links. A crawler without bounds is a denial-of-service tool with good intentions.'),
    H2('Practice', 'practice'),

    PROJECT('itp-extract-pr', 'Get the data out of the page', 'intermediate', 90, ['HTML', 'CSS selectors', 'XPath', 'JSON-LD', 'robots.txt', 'data cleaning', 'reporting'],
            H3('1. Question and scope'),
            P(f'''“What does every book in the lab shop cost, and which are out of stock?” Scope: `http://127.0.0.1:8000/`, nothing else. Bounds: at most 25 pages, depth 2, {CDELAY} second between requests.'''),
            H3('2. Serve and survey'),
            P('''In the kit folder: `python3 -m http.server --bind 127.0.0.1 8000`. Read `robots.txt` and `sitemap.xml`. In the Web Studio, use Site Explorer → Console (`tree -L 2`) to see the shape of the site.'''),
            H3('3. Choose the selectors'),
            P('''On `catalogue/page-1.html`, write and test a selector for each field: title (from the attribute), price, availability, detail link. Write each one in XPath too. Check them on page 2 before you trust them.'''),
            H3('4. Crawl'),
            P('''Run Crawl… with your bounds, or `wget --wait=1 -r -l 2 --no-parent -e robots=on http://127.0.0.1:8000/catalogue/page-1.html`. Check the log for the pages the shop links to, and use the lab, which adds `/admin/` and `/basket/`, to see that robots.txt was obeyed. Check that the requests are a second apart.'''),
            H3('5. Extract and clean'),
            P('''Produce one row per book: title, price as a number, in stock (true or false), count available, category, UPC (the Universal Product Code printed on the book). Take the price from JSON-LD where you can and compare it with the visible price; any difference is a finding. Save as JSON, open it in the Data panel, and convert it to CSV or YAML for whoever asked.'''),
            H3('6. Check'),
            P(f'''Spot-check three rows against their pages by hand. Your totals should match: {N} books, {N_OUT} out of stock, £{TOTAL} for one of each, the dearest “{MAXP['title']}” at £{MAXP['price']}.'''),
            H3('7. Report'),
            P('''The table; the selectors you used; the bounds and the evidence that you kept them; anything the site did not let you collect and why; and, if you repeat it on books.toscrape.com, the same report for that site.''')),

    EX('itp-extract-ex1', 'Titles and prices from HTML', 'py',
       'Using only the standard library’s `html.parser`, collect `(title, price)` for each book in `page`. Take the title from the link’s `title` attribute and the price as a `Decimal`. Then print the total for the books that are in stock.',
       '''
       from html.parser import HTMLParser
       from decimal import Decimal

       page = """<article class="product_pod"><h3><a href="/a" title="The Quiet Packet">The Quiet Packet</a></h3>
       <p class="price_color">£12.99</p><p class="instock availability">In stock (7 available)</p></article>
       <article class="product_pod"><h3><a href="/b" title="A Field Guide to Ports">A Field Guide t...</a></h3>
       <p class="price_color">£23.00</p><p class="instock availability">Out of stock</p></article>
       <article class="product_pod"><h3><a href="/c" title="Hex and the City">Hex and the City</a></h3>
       <p class="price_color">£8.50</p><p class="instock availability">In stock (2 available)</p></article>"""

       class Books(HTMLParser):
           def __init__(self):
               super().__init__()
               self.rows, self.field = [], None
           def handle_starttag(self, tag, attrs):
               a = dict(attrs)
               if tag == "a" and "title" in a:
                   self.rows.append({"title": a["title"]})
               elif tag == "p" and "price_color" in a.get("class", ""):
                   self.field = "price"
               elif tag == "p" and "availability" in a.get("class", ""):
                   self.field = "stock"
           def handle_data(self, data):
               if self.field == "price":
                   self.rows[-1]["price"] = Decimal(data.strip().lstrip("£"))
               elif self.field == "stock":
                   self.rows[-1]["in_stock"] = data.strip().startswith("In stock")
               self.field = None

       b = Books()
       b.feed(page)
       books = [(r["title"], r["price"]) for r in b.rows]
       total = sum(r["price"] for r in b.rows if r["in_stock"])
       print(books)
       print(total)
       ''',
       starter='''
       from html.parser import HTMLParser
       from decimal import Decimal

       page = """<article class="product_pod"><h3><a href="/a" title="The Quiet Packet">The Quiet Packet</a></h3>
       <p class="price_color">£12.99</p><p class="instock availability">In stock (7 available)</p></article>
       <article class="product_pod"><h3><a href="/b" title="A Field Guide to Ports">A Field Guide t...</a></h3>
       <p class="price_color">£23.00</p><p class="instock availability">Out of stock</p></article>
       <article class="product_pod"><h3><a href="/c" title="Hex and the City">Hex and the City</a></h3>
       <p class="price_color">£8.50</p><p class="instock availability">In stock (2 available)</p></article>"""

       class Books(HTMLParser):
           def __init__(self):
               super().__init__()
               self.rows = []
           def handle_starttag(self, tag, attrs):
               pass   # a link with a title starts a new row; a price_color or availability paragraph says what the next text is
           def handle_data(self, data):
               pass

       b = Books()
       b.feed(page)
       books = [(r["title"], r["price"]) for r in b.rows]
       total = sum(r["price"] for r in b.rows if r["in_stock"])
       print(books)
       print(total)
       ''',
       check='''
       assert books[1][0] == "A Field Guide to Ports", "Take the title from the attribute, not the cut-off link text"
       assert books == [("The Quiet Packet", Decimal("12.99")), ("A Field Guide to Ports", Decimal("23.00")), ("Hex and the City", Decimal("8.50"))], repr(books)
       assert total == Decimal("21.49"), "In stock only: " + str(total)
       ''',
       hints=['Remember which kind of paragraph you are in, then read its text in `handle_data`.', 'Strip the pound sign before `Decimal(...)`; never use `float` for money.'],
       why='Real pages are messier than this one, but the moves are the same: find the container, read attributes in preference to display text, and convert types at once.'),
    EX('itp-extract-ex2', 'A polite mirror', 'terminal',
       'Mirror the lab shop’s catalogue to depth 2, one request a second, obeying robots.txt and staying below the starting folder.',
       'wget --wait=1 --recursive --level=2 --no-parent -e robots=on http://127.0.0.1:8000/catalogue/page-1.html',
       hints=['`--wait` sets the delay, `-e robots=on` makes wget read robots.txt (it does by default when recursing, but say it).'],
       why='Every flag is a promise to the site owner: how fast, how deep, and where you will not go.'),

    CHECK('itp-extract-check', 'Check your understanding',
          Q('The link text says “A Field Guide t...”. Where is the full title?',
            [('In the next page', False), ('In the link’s title attribute', True), ('Nowhere: it is lost', False), ('In robots.txt', False)],
            'Display text is for people and gets cut to fit; attributes and structured data are for machines.'),
          Q('What stops a client from fetching a path that robots.txt disallows?',
            [('The server refuses it', False), ('Nothing technical: obeying it is the client’s choice', True), ('The browser', False), ('TLS', False)],
            'It is a published request. Honouring it is part of being allowed to visit at all.'),
          Q('Why parse a price with `Decimal` rather than `float`?',
            [('It is faster', False), ('Floats cannot hold most decimal fractions exactly, so sums of money drift', True), ('Decimal understands currency symbols', False), ('JSON requires it', False)],
            '`0.1 + 0.2 != 0.3` in binary floating point. Money wants exact decimal arithmetic.'),
          Q('The page has both a visible price and JSON-LD. Which should a scraper prefer?',
            [('The visible price, always', False), ('JSON-LD: it is meant for machines and changes less with the layout. Compare the two and report any difference', True), ('Whichever is first', False), ('Neither', False)],
            'Structured data is the owner’s machine-readable answer. A mismatch is worth reporting.')),


    H2('See it for real', 'real'),
    SH('cd ~/lab/itp/p09-shop && python3 -m http.server --bind 127.0.0.1 8000'),
    SH('curl -s http://127.0.0.1:8000/robots.txt'),
    SH("curl -s http://127.0.0.1:8000/catalogue/page-1.html | grep -o 'title=\"[^\"]*\"'"),
    P('''When the lab works, repeat the project on **books.toscrape.com**, a public site built for scraping practice, with the same bounds and the same report. Its pages use the same class names as the lab shop (`product_pod`, `price_color`), so your selectors carry over, and its answer is yours to check.'''),

    H2('Key terms and what comes next', 'next'),
    P('''To look HTTP up again, see [HTTP and TLS](#http); for the Web Studio’s other views, [Web Studio: Extract, Site Explorer and Host Lookup](#httpclient-explore). Next: [P10: Something is wrong on this machine](#itp-triage) is an incident to work through from start to finish.'''),]

terms = [
    ('web scraping', 'collecting data from web pages with a program'),
    ('CSS selector', 'a pattern that matches elements by tag, class, id, attribute and position'),
    ('JSON-LD', 'structured data in a script tag, usually schema.org types, meant for machines'),
    ('crawl bounds', 'the page, depth, delay and origin limits a crawler keeps to'),
]

CHAPTER = chapter('itp-extract', 'P09: Get the Data Out of the Page',
                  'Extract a catalogue from a lab bookshop on your own Mac: read robots.txt and the sitemap, select fields with CSS and XPath, prefer structured data, crawl within stated bounds, and deliver a checked table',
                  'itp-api', 90,
                  ['Read robots.txt and a sitemap, and say what they ask of a client',
                   'Write CSS and XPath selectors that read attributes rather than display text',
                   'Prefer JSON-LD where a site provides it, and compare it with the page',
                   'Plan and run a crawl with page, depth, delay and origin bounds',
                   'Deliver a clean table whose totals are checked against the source'],
                  blocks, terms, level='intermediate', part='proj', file='43p-4-itp-09-extract.gm', section=SECTION,
                  needs=['xml', 'dom', 'httpclient-explore'],
                  summary=[
                      'A polite scraper asks the site first: robots.txt and the sitemap say what is offered and what should be left alone.',
                      'Display text is for people and gets cut to fit. Attributes and JSON-LD are for machines.',
                      'Bounds are part of the design: page limit, depth, delay and origin, chosen before the first request.',
                      'The table is finished only when its totals match the pages they came from.',
                  ])
