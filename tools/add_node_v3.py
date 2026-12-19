"""Place the Node.js refresh in data/book.json as part of the v3 integration."""
TITLE_ID = 'node-modern-runtime'
BLOCKS = [
    {'t': 'h', 'level': 2, 'id': TITLE_ID, 'text': 'TypeScript, databases and event streams', 'line': 1},
    {'t': 'p', 'text': 'Node 22.18 and later enable type stripping by default for erasable TypeScript. Use tsx for a transpiling runner and tsc --noEmit to check types. See [TypeScript](#typescript) and [React](#react) for shared data contracts.', 'line': 2},
    {'t': 'p', 'text': 'The built-in node:sqlite module was introduced in Node 22 and remains version-dependent. For a deployed service, choose a driver that fits the database and verify transactions and parameter binding. [SQL](#sql) compares SQLite and PostgreSQL and starts with prepared statements.', 'line': 3},
    {'t': 'p', 'text': 'With node:http, set Content-Type to text/event-stream for server-sent events. Send each event as fields followed by a blank line. End the response and clean up the producer when the client disconnects. [AI APIs](#ai-apis) uses the same SSE framing to assemble a stream.', 'line': 4},
    {'t': 'code', 'lang': 'file', 'code': '''import { createServer } from "node:http";

createServer((request, response) => {
  if (request.url !== "/events") {
    response.writeHead(404).end();
    return;
  }
  response.writeHead(200, { "Content-Type": "text/event-stream", "Cache-Control": "no-cache" });
  let sequence = 0;
  const timer = setInterval(() => {
    response.write("data: " + JSON.stringify({ sequence: ++sequence }) + "\\n\\n");
    if (sequence === 3) response.end();
  }, 500);
  response.on("close", () => clearInterval(timer));
}).listen(3000, "127.0.0.1");
''', 'attrs': {'name': 'events.mjs', 'literal': True}, 'line': 5},
    {'t': 'h', 'level': 3, 'id': 'node-event-wire', 'text': 'Watch the response arrive in pieces', 'line': 6},
    {'t': 'p', 'text': 'Save events.mjs and run `node events.mjs` in one terminal. In another, run the command below. The -N option asks curl to print each piece without buffering the output. Look for three numbers about half a second apart, followed by a return to the prompt.', 'line': 7},
    {'t': 'code', 'lang': 'sh', 'code': 'curl -i -N http://127.0.0.1:3000/events', 'attrs': {}, 'line': 8},
    {'t': 'code', 'lang': 'ascii', 'code': '''one GET          → headers
                   0.5 s    data: {"sequence":1}
                   1.0 s    data: {"sequence":2}
                   1.5 s    data: {"sequence":3}
response ends    ← timer cleared''', 'attrs': {}, 'line': 9},
    {'t': 'p', 'text': 'Repeat the request and interrupt curl after the first event. The close listener clears that response’s timer. Each request gets its own sequence counter, so a second visitor starts at one. Stop the server with [[Ctrl+C]]. The [byte inspector](#ai-apis/streams) shows why a client must wait for a blank line before dispatching an event.', 'line': 10},
    {'t': 'h', 'level': 3, 'id': 'node-sqlite-fixture', 'text': 'Read a typed row from a local database', 'line': 11},
    {'t': 'p', 'text': 'Use Node 24 for this example. Save it as counts.mts. The .mts extension selects TypeScript with ES module syntax. The in-memory database lasts for this process. Predict what changes when you edit the lookup key to West.', 'line': 12},
    {'t': 'code', 'lang': 'file', 'code': '''import { DatabaseSync } from "node:sqlite";

const site: string = "East";
const db = new DatabaseSync(":memory:");
try {
  db.exec("CREATE TABLE counts (site TEXT PRIMARY KEY, n INTEGER)");
  db.prepare("INSERT INTO counts VALUES (?, ?)").run("East", 0);
  const row = db.prepare("SELECT n FROM counts WHERE site = ?").get(site);
  console.log(row?.n ?? "no reading");
} finally {
  db.close();
}''', 'attrs': {'name': 'counts.mts', 'literal': True}, 'line': 13},
    {'t': 'p', 'text': 'Run `node counts.mts`. East prints 0 and West prints “no reading”. The placeholder binds a value separately from the statement. The nullish fallback preserves the measured zero. DatabaseSync performs its work on the calling thread, so a long query inside a request handler can delay the timer in the previous example. Compare the [SQLite API](https://nodejs.org/api/sqlite.html) with the [type stripping guide](https://nodejs.org/api/typescript.html).', 'line': 14},
]


def apply_node_refresh(book):
    """Insert at the Node glossary; return whether the book changed."""
    node = next(chapter for chapter in book['chapters'] if chapter['id'] == 'node')
    blocks = node['blocks']
    existing = [index for index, block in enumerate(blocks) if block.get('id') == TITLE_ID]
    glossaries = [index for index, block in enumerate(blocks)
                  if block['t'] == 'h' and block.get('id') == 'glossary-and-next-steps']
    assert len(glossaries) == 1, 'expected one Node glossary'
    end = glossaries[0]
    if existing:
        assert len(existing) == 1, 'duplicate Node runtime section'
        index = existing[0]
        assert index < end and not any(block['t'] == 'h' and block['level'] == 2
                                      for block in blocks[index + 1:end]), 'unexpected Node section bounds'
        if blocks[index:end] == BLOCKS:
            return False
    else:
        index = end
    blocks[index:end] = BLOCKS
    return True
