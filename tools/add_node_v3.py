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
