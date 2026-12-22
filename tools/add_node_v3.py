"""Keep the section on TypeScript, SQLite and event streams in the Node.js chapter (data/book.json)."""
TITLE_ID = 'node-modern-runtime'
NEXT_ID = 'mistakes'
BLOCKS = [
    {'t': 'h', 'level': 2, 'id': 'node-modern-runtime', 'text': 'TypeScript, databases and event streams', 'line': 1},
    {'t': 'p', 'text': 'Three things that used to need a package are part of Node today. The first is TypeScript. Since version 22.18, `node counts.mts` simply runs: Node deletes the type annotations and starts what is left. It does not check them, which remains the job of `tsc --noEmit`. For the few parts of TypeScript that cannot just be deleted, such as `enum`, use the package `tsx`. [TypeScript](#typescript) explains the difference.', 'line': 2},
    {'t': 'p', 'text': 'The second is a database. Node brings its own SQLite in the module `node:sqlite` (since Node 22; declared a release candidate in 2026, so small changes are still possible). For a server database such as PostgreSQL you still install a driver. [SQL](#sql) compares SQLite and PostgreSQL and starts with prepared statements.', 'line': 3},
    {'t': 'p', 'text': 'The third is an answer that arrives in pieces. For **server-sent events** the response has the type `text/event-stream` and stays open. Each event is a line that starts with `data:`, followed by a blank line. The server has to notice when the reader goes away, and stop. [AI APIs](#ai-apis) takes such a stream apart on the other side.', 'line': 4},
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
    {'t': 'p', 'text': 'Save the file as `events.mjs` and run `node events.mjs` in one terminal. In another, run the command below. `-N` makes curl print each piece at once instead of collecting them. Look for three numbers about half a second apart, followed by a return to the prompt.', 'line': 7},
    {'t': 'code', 'lang': 'sh', 'code': 'curl -i -N http://127.0.0.1:3000/events', 'attrs': {}, 'line': 8},
    {'t': 'code', 'lang': 'ascii', 'code': '''one GET          → headers
                   0.5 s    data: {"sequence":1}
                   1.0 s    data: {"sequence":2}
                   1.5 s    data: {"sequence":3}
response ends    ← timer cleared''', 'attrs': {}, 'line': 9},
    {'t': 'p', 'text': 'Repeat the request and interrupt curl after the first event. The close listener clears that response’s timer. Each request gets its own sequence counter, so a second visitor starts at one. Stop the server with [[Ctrl+C]]. The [byte inspector](#ai-apis/streams) shows why a client must wait for a blank line before dispatching an event.', 'line': 10},
    {'t': 'h', 'level': 3, 'id': 'node-sqlite-fixture', 'text': 'Read a typed row from a local database', 'line': 11},
    {'t': 'p', 'text': 'This example needs Node 24 or later. Save it as `counts.mts`. The extension `.mts` means TypeScript with ES module syntax. The database exists only in memory and disappears with the process. What will change when you look up `West` instead?', 'line': 12},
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
    {'t': 'p', 'text': 'Run `node counts.mts`. `East` prints 0 and `West` prints “no reading”. The placeholder `?` keeps the value apart from the statement, and `??` keeps the measured zero, which `||` would have thrown away. `DatabaseSync` does its work on the calling thread, so a long query inside a request handler can delay the timer in the previous example. Compare the [SQLite API](https://nodejs.org/api/sqlite.html) with the [type stripping guide](https://nodejs.org/api/typescript.html).', 'line': 14},
    {'t': 'h', 'level': 3, 'id': 'node-timer-delay', 'text': 'Why the half-second timer can arrive late', 'line': 15},
    {'t': 'p', 'text': 'In the event server above, the timer asks for another update every half second. Imagine the first update appears on time, the second arrives two seconds late and every visitor sees the same pause. Where would you start looking? A network delay might affect one visitor. A delay shared by every connection suggests looking for something the connections share.', 'line': 16},
    {'t': 'p', 'text': 'The server has one thread executing ordinary JavaScript callbacks in this example. While a callback is running, another timer callback on that thread has to wait. Work such as waiting for a network response can proceed while JavaScript handles something else. A large calculation performed directly inside the handler occupies the thread until it gives control back.', 'line': 17},
    {'t': 'code', 'lang': 'js', 'code': '''console.log("start");
setTimeout(() => console.log("timer"), 0);
Promise.resolve().then(() => console.log("promise"));
console.log("end");''', 'attrs': {}, 'line': 18},
    {'t': 'p', 'text': 'Save these four lines as `order.mjs` and run `node order.mjs`. Start and end print first because the current piece of JavaScript runs to completion. The reaction to the resolved promise runs as a microtask before the timer callback gets its turn. A delay of zero requests an early opportunity to run. It cannot interrupt the line of code already executing.', 'line': 19},
    {'t': 'p', 'text': 'Now imagine placing the synchronous SQLite query from the previous example inside that handler. A lookup of one indexed value may finish quickly. A report scanning a large database could keep the thread busy while many timers become due. Declaring the enclosing function `async` changes how its result is delivered. The synchronous work still occupies the same thread.', 'line': 20},
    {'t': 'p', 'text': 'Measure the time spent inside the callback separately from the elapsed time a visitor sees. If long CPU calculations dominate, consider moving that work to a worker thread. If a slow query dominates, examine its plan and the choice of database interface. Both problems appear as a late clock tick, but they call for different remedies.', 'line': 21},
    {'t': 'h', 'level': 3, 'id': 'node-slow-reader', 'text': 'What happens when the reader falls behind?', 'line': 22},
    {'t': 'p', 'text': 'Replace the three short events with a long export of station readings. The server can produce ten thousand rows a second. A visitor’s connection carries one thousand. After five seconds, how many rows have been produced but have yet to reach the visitor? Under these simplified constant rates the difference grows by nine thousand rows each second, reaching forty-five thousand.', 'line': 23},
    {'t': 'p', 'text': 'A buffer smooths out short bursts. It cannot fix a permanent mismatch in rates. If every connection has its own growing queue, memory consumption can rise with the length of the session as well as the number of visitors. What helps is a signal from the writable side that asks the producer to slow down: the back-pressure from [the section on streams](#node/streams), this time across a network.', 'line': 24},
    {'t': 'p', 'text': 'A Node writable stream’s `write` method returns a boolean. For an open, healthy stream, false tells the producer that the chunk was accepted into the stream’s buffering machinery and that further writes should wait for `drain`. Sending the same chunk again would duplicate part of the export. A true result also has a limited meaning. It says the producer may continue, without proving the far end has processed the data.', 'line': 25},
    {'t': 'code', 'lang': 'js', 'code': '''import { pipeline } from "node:stream/promises";
import { createReadStream } from "node:fs";

await pipeline(createReadStream("readings.csv"), process.stdout);''', 'attrs': {}, 'line': 26},
    {'t': 'p', 'text': 'Save this as `copy.mjs` beside a small CSV file. Run `node copy.mjs` to see the contents. The pipeline coordinates reading and writing and propagates errors through the returned promise. A file reader can pause until the destination catches up. A temperature sensor that samples the physical world every second cannot pause the passage of time.', 'line': 27},
    {'t': 'p', 'text': 'For that live sensor choose a policy. A current temperature display may replace an older pending value with a newer one. A historical archive might need durable storage for every sample. The right response to a slow reader depends on which observations the application promises to preserve.', 'line': 28},
    {'t': 'h', 'level': 3, 'id': 'node-request-lifetime', 'text': 'Following one connection all the way to cleanup', 'line': 29},
    {'t': 'p', 'text': 'Run the event server and open two clients a second apart. The second starts counting from one while the first is already partway through its sequence. Both requests ran the same function body. Each invocation created a fresh counter and a fresh timer. The scheduled callback retains access to the variables belonging to its own invocation.', 'line': 30},
    {'t': 'p', 'text': 'Move the counter declaration outside the request handler in a paper copy of the program. Now both callbacks increment the same variable. One visitor might see one and three while the other sees two. A test with a single visitor would pass in both versions. Running two overlapping requests reveals which data belongs to the process and which belongs to the request.', 'line': 31},
    {'t': 'p', 'text': 'There is a second ownership question. Who ends the timer when somebody closes the tab early? The timer is registered with the runtime. It can keep running even though nobody wants its output. As long as its callback still refers to the response, the old object can remain reachable. Over a busy afternoon a small amount of abandoned work per visitor can become significant.', 'line': 32},
    {'t': 'p', 'text': 'The example clears the interval when the response closes and also stops after its final number. Cleanup may be reached by more than one route. Clearing an already cleared interval is harmless. For more elaborate cleanup, such as returning a borrowed connection to a pool, make sure repeated notifications cannot return the same resource twice.', 'line': 33},
    {'t': 'p', 'text': 'Sketch three timelines for a normal finish, a visitor disconnect and a failure while producing the next event. At the end of each one, circle any timer, open file or pending operation that still has an owner. Decide where its release belongs. This habit is useful whenever a short piece of request code launches work that can outlive the request itself.', 'line': 34},
]


def apply_node_refresh(book):
    """Place the section before the chapter's common mistakes and practice; return whether the book changed."""
    node = next(chapter for chapter in book['chapters'] if chapter['id'] == 'node')
    blocks = node['blocks']
    starts = [index for index, block in enumerate(blocks) if block.get('id') == TITLE_ID]
    assert len(starts) <= 1, 'duplicate Node runtime section'
    if starts:
        start = starts[0]
        end = next((index for index, block in enumerate(blocks) if index > start and block['t'] == 'h' and block['level'] == 2), len(blocks))
        if blocks[start:end] == BLOCKS and end < len(blocks) and blocks[end].get('id') == NEXT_ID:
            return False
        del blocks[start:end]
    places = [index for index, block in enumerate(blocks) if block['t'] == 'h' and block.get('id') == NEXT_ID]
    assert len(places) == 1, 'expected one section of common mistakes in the Node chapter'
    blocks[places[0]:places[0]] = BLOCKS
    return True
