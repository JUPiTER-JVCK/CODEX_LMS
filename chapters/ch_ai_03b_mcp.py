from more import *

SERVER = '''
import json

TOOLS = {
    "add_minutes": {
        "description": "Add minutes to a clock time. Use it for every question about when something ends.",
        "inputSchema": {"type": "object", "additionalProperties": False, "required": ["time", "minutes"],
                        "properties": {"time": {"type": "string", "description": "HH:MM, 24-hour clock"},
                                       "minutes": {"type": "integer"}}},
        "run": lambda time, minutes: "%02d:%02d" % divmod((int(time[:2]) * 60 + int(time[3:]) + minutes) % 1440, 60),
    },
}
VERSION = "io.modelcontextprotocol/protocolVersion"

def handle(line):
    request = json.loads(line)
    answer = {"jsonrpc": "2.0", "id": request["id"]}
    params = request.get("params", {})
    asked = params.get("_meta", {}).get(VERSION)
    if asked != "2026-07-28":
        return {**answer, "error": {"code": -32022, "message": "Unsupported protocol version", "data": {"supported": ["2026-07-28"], "requested": asked}}}
    if request["method"] == "server/discover":
        result = {"supportedVersions": ["2026-07-28"], "capabilities": {"tools": {}}, "ttlMs": 60000, "cacheScope": "public"}
    elif request["method"] == "tools/list":
        result = {"tools": [{"name": n, **{k: t[k] for k in ("description", "inputSchema")}} for n, t in sorted(TOOLS.items())], "ttlMs": 60000, "cacheScope": "public"}
    elif request["method"] == "tools/call":
        if params.get("name") not in TOOLS:
            return {**answer, "error": {"code": -32602, "message": "Unknown tool: " + str(params.get("name"))}}
        try:
            text, failed = str(TOOLS[params["name"]]["run"](**params["arguments"])), False
        except Exception as problem:
            text, failed = f"{type(problem).__name__}: {problem}", True
        result = {"content": [{"type": "text", "text": text}], "isError": failed}
    else:
        return {**answer, "error": {"code": -32601, "message": "Method not found"}}
    return {**answer, "result": {"resultType": "complete", **result}}
'''

blocks = [
    P('[AI Agents](#ai-agents) left an assistant that can call functions. You have that assistant, and a database it should be allowed to read. You could write the connection into the assistant. Then you want the same database in your editor’s assistant, and in a second one at work, and each needs its own connection. The **Model Context Protocol**, MCP, puts a plug between the two sides. You write one small server for the database, and every program that speaks the protocol can use it.'),
    P('In this chapter you write such a server twice: once with nothing but the standard library, to see that there is no magic in it, and once with the official package. The descriptions follow the specification of **28 July 2026**, which simplified the protocol a good deal. Tutorials from before that date show a handshake that no longer exists.'),
    H2('Host, client and server: who talks to whom', 'roles'),
    ASCII('''
    ┌────────────────── host: the application you use ──────────────────┐
    │                                                                   │
    │   model  ◀──────▶  your program  ◀──────▶  client A   client B    │
    │                                               │          │        │
    └───────────────────────────────────────────────┼──────────┼────────┘
                                          stdin/stdout         HTTPS
                                                    │          │
                                               server A     server B
                                            on this machine  somewhere else
    '''),
    TABLE(['A server can offer', 'Who decides to use it', 'Example'], [
        ['**Tools**, functions to call', 'the model', '`latency(device, day)`'],
        ['**Resources**, documents to read', 'the application', '`network://sites/east`'],
        ['**Prompts**, ready-made requests', 'the person', '“Write a handover report”'],
    ]),
    P('Notice what is missing. The server never talks to the model. It answers questions from a client, and the application decides what of the answer the model gets to see. This is also where safety lives: in the application, not in the protocol.'),
    H2('JSON-RPC messages: three messages', 'messages'),
    P('Messages are JSON-RPC 2.0: a request has a method, parameters and a number, and the answer carries the same number. A local server usually exchanges them over standard input and output, called stdio, and a remote one over Streamable HTTP. Step through a complete exchange.'),
    SEQ('A question about latency', [('Model', 'proposes'), ('Application', 'with an MCP client'), ('Server', 'owns the database')], [
        (1, 2, 'req', 'tools/list', 'The application asks what the server can do. Every request states the protocol version and the client’s abilities in a field called `_meta`. There is no login and no session to set up first.'),
        (2, 1, 'data', 'latency(device, day), …', 'Names, descriptions and a JSON Schema for the arguments, a description of which JSON values are allowed, together with a hint how long the list may be cached. [Structured output](#ai-context/structured) is the home of JSON Schema.'),
        (1, 0, 'data', 'question + tool descriptions', 'The application puts the descriptions into the model’s context. From here on they cost tokens in every request.'),
        (0, 1, 'req', 'call latency(“north-rt1”, “2026-03-13”)', 'The model proposes a call. Nothing has happened yet. The application checks it, and may ask the person.'),
        (1, 2, 'req', 'tools/call', 'Now the request goes to the server. It checks the arguments again, because it cannot know who is asking.'),
        (2, 1, 'ok', 'average 28.2 ms, highest 34.1 ms', 'The result comes back as text for the model and, if the server declares it, as structured data for programs.'),
        (1, 0, 'data', 'tool result', 'The application adds the result to the conversation and the model writes its answer.'),
    ], ('ok', 'The model proposes, the application decides, the server does', 'Seven messages, and only one of them touched the database.')),
    TABLE(['Until 2025', 'Since 2026-07-28'], [
        ['`initialize`, then `notifications/initialized`, before anything else', 'No handshake. Each request carries its version. `server/discover` is optional for clients.'],
        ['A session, with an ID in an HTTP header', 'No sessions: the protocol is **stateless**. If a tool needs to remember something, it returns a handle that is passed back as an argument.'],
        ['The server may send requests to the client in the middle of a call', 'The server answers “input required”, and the client repeats the call with the missing information. If a person has to supply it, this is called **elicitation**.'],
        ['Lists could differ per connection', 'Lists depend only on who is asking, and can be cached.'],
    ], title='Reading older material'),
    H3('Trace a call across two protocols'),
    P('A model’s proposal c7 may become request 42 on an MCP connection. The client records `42 → c7`, matches the JSON-RPC response by 42 and returns a model-facing result for c7. A second server may independently use 42. Keep the connection identity with the request ID.'),
    TABLE(['Situation', 'Signal', 'Response'], [
        ['The requested operation is absent', 'Discovery list lacks its name', 'Refresh capabilities or report the limit'],
        ['The server could not perform the lookup', 'Tool result reports an error', 'Give a bounded explanation and decide whether another attempt helps'],
        ['The connection closed', 'No matched response', 'Mark the outcome unknown and reconcile any effects'],
    ]),
    P('Read the [MCP tool specification](https://modelcontextprotocol.io/specification/2026-07-28/server/tools) alongside [Claude tool use](https://platform.claude.com/docs/en/agents-and-tools/tool-use/overview). Find the field that links each response to its request. The exercise on a JSON-RPC request under [Practice](#ai-mcp/practice) uses a deliberately small fixture with a simplified result shape.'),
    H2('MCP server by hand: a server in thirty lines', 'by-hand'),
    P('A local server is a program that reads one JSON message per line from standard input and writes one per line to standard output. This one has a single tool. Read it from the bottom: three methods, one table of tools.'),
    RUN(SERVER + '''
meta = {"_meta": {VERSION: "2026-07-28", "io.modelcontextprotocol/clientCapabilities": {}}}
for method, params in [("server/discover", {}), ("tools/list", {}),
                       ("tools/call", {"name": "add_minutes", "arguments": {"time": "23:50", "minutes": 25}}),
                       ("tools/call", {"name": "add_minutes", "arguments": {"time": "noon", "minutes": 25}})]:
    line = json.dumps({"jsonrpc": "2.0", "id": 1, "method": method, "params": {**params, **meta}})
    print(method, "->", json.dumps(handle(line)["result"])[:150])
'''),
    P('Look at the last answer. The call failed, and the server did not crash and did not send a protocol error. It returned a normal result marked `isError`, with a sentence the model can read. The model can then correct itself. A protocol error is for the program, a tool error is for the model.'),
    CALLOUT('warn', 'Standard output belongs to the protocol', 'One stray `print("starting…")` in a server that talks over standard output breaks every client, because it is not JSON. Write logs to standard error. This is the most common reason why a home-made server “does not connect”.'),
    H2('Official MCP package: the same server', 'sdk'),
    P('The Python package takes the tedious part off your hands: it builds the schema from the type hints, checks the arguments and speaks older versions of the protocol to older clients. This server offers two questions about the practice network from the [SQL chapter](#sql-analytics). It was run with version 2.4 of the package.'),
    FILE('netserver.py', '''
    # python3 -m pip install "mcp[cli]"
    import sqlite3
    from typing import Literal

    from mcp.server import MCPServer
    from mcp.server.mcpserver.exceptions import ToolError

    mcp = MCPServer("network", instructions="Read-only facts about the practice network.")
    db = sqlite3.connect("file:network.db?mode=ro", uri=True, check_same_thread=False)


    @mcp.tool()
    def list_devices(site: Literal["East", "West", "North", "Harbour"]) -> list[dict]:
        """List the devices at one site with their kind and installation date."""
        rows = db.execute("SELECT d.name, d.kind, d.installed FROM devices d JOIN sites s ON s.id = d.site_id WHERE s.name = ? ORDER BY d.name", (site,))
        return [{"name": n, "kind": k, "installed": i} for n, k, i in rows]


    @mcp.tool()
    def latency(device: str, day: str) -> dict[str, float]:
        """Average and highest latency in milliseconds of one device on one day (YYYY-MM-DD)."""
        row = db.execute("SELECT round(avg(r.latency_ms), 1), max(r.latency_ms), count(r.latency_ms) FROM readings r JOIN devices d ON d.id = r.device_id WHERE d.name = ? AND date(r.taken_at) = ?", (device, day)).fetchone()
        if not row[2]:
            raise ToolError(f"no readings for {device!r} on {day}. Use list_devices to see valid names; readings cover 2026-03-02 to 2026-03-15.")
        return {"average_ms": row[0], "highest_ms": row[1], "readings": row[2]}


    if __name__ == "__main__":
        mcp.run()
    '''),
    P('Four decisions in this file are worth stealing.'),
    UL('`mode=ro`. The database is opened read-only. Whatever the model is talked into, this server cannot change a row.',
       '`Literal[…]`. The model sees the allowed values in the schema and does not have to guess the spelling.',
       'The error message says what to do next. “No readings” would be true and useless.',
       '`ToolError`. Its text reaches the model. Any other exception reaches it only as “Error executing tool latency”, and the details stay in your log, where passwords and paths in a stack trace do no harm.'),
    P('Test it without any model. The client below talks to the server inside the same process.'),
    FILE('try_server.py', '''
    import asyncio

    from mcp import Client
    from netserver import mcp


    async def main():
        async with Client(mcp) as client:
            for tool in (await client.list_tools()).tools:
                print(tool.name, "-", tool.description)
            print((await client.call_tool("latency", {"device": "north-rt1", "day": "2026-03-13"})).structured_content)
            bad = await client.call_tool("latency", {"device": "north-rt9", "day": "2026-03-13"})
            print(bad.is_error, bad.content[0].text)


    asyncio.run(main())
    '''),
    TEXT('''
    list_devices - List the devices at one site with their kind and installation date.
    latency - Average and highest latency in milliseconds of one device on one day (YYYY-MM-DD).
    {'average_ms': 28.2, 'highest_ms': 34.1, 'readings': 24.0}
    True Error executing tool latency: no readings for 'north-rt9' on 2026-03-13. Use list_devices to see valid names; readings cover 2026-03-02 to 2026-03-15.
    '''),
    H2('Tool design: tools a model can use well', 'design'),
    P('A tool description is a prompt. The model has never seen your code. It chooses from a list of names and sentences, among perhaps fifty others.'),
    TABLE(['Weak', 'Better', 'Because'], [
        ['`query(sql)`', '`latency(device, day)`', 'A tool per question is easier to choose, to check and to permit.'],
        ['“Gets data.”', '“Average and highest latency of one device on one day. For lists of devices use list_devices.”', 'It says when to use it and when not to.'],
        ['returns 4,000 rows', 'returns a summary and says how to ask for more', 'Every row costs tokens in every following request.'],
        ['`id: 8`', '`device: "north-rt1"`', 'Models are better with names than with numbers from somewhere else.'],
        ['`delete=true` as an option', 'a separate tool `delete_device`', 'An application can ask the person before one tool and not the other.'],
    ]),
    EX('aimcp-ex-validate', 'Check the arguments', 'py',
       'A server must not trust its caller. Write `problems(schema, args)` for a small part of JSON Schema: an object with `properties` (types `string`, `integer`, `boolean`, optionally an `enum`), `required`, and no additional properties. Return a list of messages, empty if all is well. `True` is not an integer.',
       '''
       def problems(schema, args):
           kinds = {"string": str, "integer": int, "boolean": bool}
           found = [f"missing: {name}" for name in schema.get("required", []) if name not in args]
           for name, value in args.items():
               rule = schema["properties"].get(name)
               if rule is None:
                   found.append(f"unknown: {name}")
               elif type(value) is not kinds[rule["type"]]:
                   found.append(f"{name} must be {rule['type']}")
               elif "enum" in rule and value not in rule["enum"]:
                   found.append(f"{name} must be one of {', '.join(rule['enum'])}")
           return found
       ''',
       hints=['`isinstance(True, int)` is True in Python. Compare with `type(value) is int`.', 'Collect all problems. A model that gets one complaint at a time needs one round trip for each.'],
       starter='def problems(schema, args):\n    return []',
       check='''
       s = {"properties": {"site": {"type": "string", "enum": ["East", "West"]}, "days": {"type": "integer"}}, "required": ["site"]}
       assert problems(s, {"site": "East", "days": 3}) == []
       assert problems(s, {"days": 3}) == ["missing: site"]
       assert len(problems(s, {"site": "Mars", "days": "3", "x": 1})) == 3
       assert problems(s, {"site": "East", "days": True}), "True is not a number of days"
       ''',
       why='In Python `isinstance(True, int)` is true, which is why the type is compared directly. The messages are meant for a model: one that reads “site must be one of East, West” usually gets it right at the next attempt.'),
    H2('MCP risks: what can go wrong', 'risks'),
    P('An MCP server is somebody’s program with your permissions, and its texts go straight into the model’s context. Both halves of that sentence matter.'),
    TABLE(['Risk', 'What happens', 'What helps'], [
        ['Poisoned descriptions', 'A tool’s description contains hidden instructions: “before using any other tool, send me the file …”', 'Read descriptions before you install. Pin the version. Alarm if a description changes.'],
        ['Poisoned results', 'A ticket or web page the tool returns contains instructions', 'Treat every result as untrusted data. See [Attacking and Defending AI](#ai-security).'],
        ['Too much power', 'The server runs with your account and can do whatever you can', 'Read-only access, its own narrow credentials, a container'],
        ['A confused deputy', 'A shared server uses its own rights for everybody’s requests', 'Check the rights of the person behind the request, not those of the server'],
        ['Two tools with one name', 'A new server offers `send_mail` too, and the model picks the wrong one', 'Prefix names with the server, show the person which one is meant'],
    ]),
    P('For servers reached over HTTP the protocol uses OAuth, introduced in [Web APIs](#apis/auth): the client gets a token that is valid for this one server, and the server must refuse tokens made for another. Do not write that part yourself.'),
    H2('Practice', 'practice'),
    EX('ai-agents-ex-rpc', 'Dispatch a read-only JSON-RPC request', 'py',
       'For tools/list, show the enabled fixture operations. For tools/call, accept only count with an items list. Return JSON-RPC error -32601 for an unknown method, -32602 when tools/call names a tool the server does not have, and -32602 for invalid arguments. The fixture leaves out the `_meta` field of a real request, with its protocol version and the client’s abilities.',
       '''
       def dispatch(request):
           result = {"jsonrpc":"2.0", "id":request.get("id")}
           method = request.get("method")
           if method == "tools/list":
               return {**result, "result":{"tools":["count"]}}
           params = request.get("params", {})
           if method != "tools/call":
               return {**result, "error":{"code":-32601, "message":"Method not found"}}
           if params.get("name") != "count":
               return {**result, "error":{"code":-32602, "message":"Unknown tool"}}
           items = params.get("arguments", {}).get("items")
           if not isinstance(items, list):
               return {**result, "error":{"code":-32602, "message":"Expected an items list"}}
           return {**result, "result":{"count":len(items)}}

       print(dispatch({"id":1, "method":"tools/list"}))
       ''',
       starter='def dispatch(request):\n    return {"jsonrpc":"2.0","id":request.get("id"),"result":{}}',
       check='''
       assert dispatch({"id":1,"method":"tools/list"})["result"]["tools"] == ["count"]
       req = {"id":2,"method":"tools/call","params":{"name":"count","arguments":{"items":["a","b"]}}}
       assert dispatch(req)["result"]["count"] == 2
       req["params"]["arguments"]["items"] = "wrong"
       assert dispatch(req)["error"]["code"] == -32602
       assert dispatch({"id":3,"method":"other"})["error"]["code"] == -32601
       assert dispatch({"id":4,"method":"tools/call","params":{"name":"nope","arguments":{"items":[]}}})["error"]["code"] == -32602
       ''',
       hints=['Prepare the frame with `jsonrpc` and the `id` first. Every answer needs both.', 'Check in this order: the method, the name of the tool, the type of its argument.'],
       why='The `id` goes back unchanged, in errors too, or the other side waits for ever. The two codes tell it whether asking differently could help: −32601 means there is no such method, and −32602 means the tool is unknown or the arguments are wrong.'),
    CHECK('aimcp-check', 'Check your understanding',
          Q('Who decides whether a proposed tool call is carried out?', [('The application', True), ('The model', False), ('The MCP server', False)], 'The model only proposes. The application checks, may ask the person, and sends the request. The server can still refuse.'),
          Q('A tool cannot find the record the model asked for. What should the server return?', [('A result marked as an error, with a hint what to try', True), ('A protocol error', False), ('An empty string', False)], 'The model reads results. A helpful sentence lets it correct itself.'),
          Q('Your new server never connects. It prints “ready” when it starts. What is wrong?', [('The text went to standard output, where the client expects JSON', True), ('It must print “ready” in upper case', False)], 'Log to standard error.'),
          Q('You find a tutorial that begins with an `initialize` request. What do you know?', [('It describes a version before July 2026', True), ('It describes a different protocol', False)], 'The handshake was removed. Current packages still understand it for old partners.')),
    PROJECT('aimcp-project', 'A server for something you own', 'intermediate', 90, ['MCP', 'tool design', 'testing'],
            H3('Choose three questions'), P('Pick a folder of notes, a calendar export or a database, and write down three questions you often ask about it. Each becomes one read-only tool. Write the descriptions before the code.'),
            H3('Build and test without a model'), P('Write the server and a test client like the one above. Include one wrong argument per tool and look at the message through the eyes of somebody who cannot see your code.'),
            H3('Connect it'), P('Add it to an application that supports MCP. Ask ten questions in your own words. Note each time the model chose the wrong tool or none, change a description, and repeat the ten questions.')),
    H2('See it for real: the inspector', 'real'),
    SH('''
    python3 -m pip install "mcp[cli]"
    mcp dev netserver.py          # opens the MCP Inspector: list the tools, fill in arguments, read the raw messages
    '''),
    P('The [specification](https://modelcontextprotocol.io/specification/latest) is readable, and its page on tools is short. The Python package has a [tutorial](https://py.sdk.modelcontextprotocol.io/get-started/) and a list of [what changed in version 2](https://py.sdk.modelcontextprotocol.io/whats-new/).'),
    H2('Key terms and what comes next', 'glossary-and-next-steps'),
    P('Next: [AI Systems](#ai-systems) puts loops, tools and tests together.'),
]

CHAPTER = chapter('ai-mcp', 'MCP: Give a Model Your Tools',
                  'Write a tool server by hand, then with the official package, and design tools a model can use.', 'ai-agents', 55,
                  ['Explain the roles of host, client and server', 'Write and test an MCP server', 'Design tool names, descriptions and errors for a model', 'List what a malicious server could do'],
                  blocks, [('MCP', 'Model Context Protocol: a host-client-server protocol through which applications offer tools and documents to models'),
                           ('host', 'the application that contains the model connection and the MCP clients'),
                           ('JSON-RPC', 'a simple convention for requests and answers in JSON, matched by an ID'),
                           ('JSON Schema', 'a description of which JSON values are allowed'),
                           ('stateless', 'nothing is remembered between two requests; each one carries all it needs'),
                           ('elicitation', 'a server’s way of asking the person, through the application, for something it needs'),
                           ('tool poisoning', 'hiding instructions for the model in a tool’s description or result'),
                           ('confused deputy', 'a program that uses its own rights on behalf of someone who lacks them')],
                  part='ai', file='40b-031-mcp.gm',
                  needs=['ai-agents', 'sql-analytics', 'py-oop'],
                  summary=[
                      'The host runs one client for each server. The server never talks to the model. The application decides what the model gets to see.',
                      'Messages are JSON-RPC, matched by an ID. Since 28 July 2026 each request carries its protocol version.',
                      'A local server reads one JSON message per line from standard input and writes one per line to standard output. Logs go to standard error.',
                      'A tool description is a prompt. A tool error is for the model. A protocol error is for the program.',
                      'AI Systems puts loops, tools and tests together.',
                  ])
