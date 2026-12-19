from lib import *

blocks = [
    P('A workflow follows steps chosen in advance. An agent can choose its next step based on what a model observes. A loop alternates between model decisions and application actions. The application still owns the tool interfaces, authorisation and stopping rules.'),
    CALLOUT('note', 'Tool calls are proposals', 'A JSON Schema describes acceptable argument shapes. The host must also check authority, resource limits and whether the requested effect fits the current task.'),
    TABLE(['Loop step', 'What the host handles'], [
        ['Perceive', 'Load task state, relevant history and tool results'],
        ['Reason', 'Ask the model for a bounded decision'],
        ['Act', 'Validate and authorise the proposed tool call'],
        ['Observe', 'Record the result and decide whether to continue'],
    ]),
    H2('Which step needs a model?', 'workflow'),
    P('A caretaker asks “How many spare monitors are there across East and West?” Both sites expose a count. If the item and sites are already known, two lookups and addition solve the task. Introduce a model when the request sounds like “Do we have enough spare screens for a class of six?” It can interpret *screens*, identify the comparison and ask whether the class can use both sites.'),
    TABLE(['Decision', 'Owner', 'Evidence'], [
        ['Does “screens” mean monitors?', 'Interpreter or clarification', 'Catalogue terms and the user’s reply'],
        ['Which sites may be queried?', 'Host application', 'Signed-in account and current grants'],
        ['How many spares are present?', 'Inventory service', 'Counts with a timestamp and site ID'],
        ['Can we promise six tomorrow?', 'Reservation system or a person', 'A confirmed booking, separate from a count'],
    ]),
    P('A reliable loop distinguishes a question about stock from an instruction to reserve it. A count is a snapshot. Another teacher may book equipment while the model is writing. The answer should carry its time and scope.'),
    ASCII('''
    task + observations → model → final answer → verify
                           ↓
                     proposed call
                           ↓
             shape → permission → budget
                           ↓
                   execute or decline
                           ↓
                observation → next turn
    '''),
    H2('Dispatch one operation', 'tools'),
    P('Tool integration starts with names, descriptions and JSON Schema arguments. A model emits tool_use or tool_calls with an ID. Dispatch only a registered operation after validation. Correlate its result by that ID using tool_result or the provider’s equivalent. Branch on stop_reason or finish_reason and enforce a maximum number of turns, a token budget and a deadline outside the model.'),
    H3('Give the model a small vocabulary'),
    JSON_('''
    {
      "name": "count_spares",
      "description": "Return available monitors at one site. Read only.",
      "input_schema": {
        "type": "object",
        "properties": {"site": {"type": "string", "enum": ["East", "West"]}},
        "required": ["site"],
        "additionalProperties": false
      }
    }
    '''),
    P('This schema can express either site. A particular visitor might have access to East alone. The next example models the validation and permission checks separately so you can tell which one stopped a call.'),
    RUN('''
    def gate(args, grants):
        if not isinstance(args, dict) or set(args) != {"site"}:
            return "wrong fields"
        if args["site"] not in ("East", "West"):
            return "unknown site"
        if args["site"] not in grants:
            return "outside scope"
        return "dispatch"

    for args in [{"site":"East"}, {"site":"West"}, {"site":"East","reserve":6}]:
        print(gate(args, {"East"}))
    ''', 'dispatch\noutside scope\nwrong fields'),
    P('Add `"West"` to the grant set. Exactly one outcome changes. In a real host load the grants from the authenticated session. A model cannot supply the grant set inside its own arguments.'),
    H3('Keep two identifiers straight'),
    ANAT('A client tool result in a Messages conversation', [
        ('tool_use', 'An assistant block proposes a named operation with input.'),
        ('id: c7', 'Identifies this particular proposal within the run.'),
        ('tool_result', 'The host returns a result in the following user message.'),
        ('tool_use_id: c7', 'Ties the observation back to the proposal, even if another operation finished first.'),
    ]),
    WIDGET('aipair'),
    P('Deliver c8 twice, then c9. The display should still be waiting for East. Finally deliver c7. West has two, East has five. Joining by arrival order would have given the right total and the wrong location. Test the per-site facts as well as the sum. For parallel client calls collect the result blocks according to the provider’s turn format.'),
    CALLOUT('note', 'A retry can be a second action', 'A correlation ID matches a reply. A durable idempotency key lets a service recognise a repeated operation across retries. If a reservation request times out after the server commits it, look up its recorded outcome before issuing another booking.'),
    H3('Follow a bounded loop'),
    P('Advance this separate inventory example and watch the context allowance. Find the first turn where a checkpoint replaces old frames. Which facts would you need to reconstruct the answer if the original text were gone?'),
    WIDGET('ailoop'),
    H3('Stop a loop that is making no progress'),
    P('A tool accepts an East lookup but returns “still indexing”. The model immediately proposes the identical lookup. A turn limit will eventually catch this. A progress rule can catch it earlier. Watch the host compare the next request with its previous observation.'),
    STEP('Detect a repeated lookup with unchanged evidence',
         '''
         previous = ""
         sent = 0
         for request in ["East@4", "West@7", "West@7"]:
             if request == previous:
                 print("pause")
                 break
             previous = request
             sent += 1
         print(sent)
         ''',
         '''
         let previous = "";
         let sent = 0;
         for (const request of ["East@4", "West@7", "West@7"]) {
             if (request === previous) {
                 console.log("pause");
                 break;
             }
             previous = request;
             sent += 1;
         }
         console.log(sent);
         ''',
         {4: 'The key joins site and evidence revision. Did either change?',
          5: 'Two identical proposals in a row. Pause before spending another call.',
          8: 'Count the operation only after the progress check.',
          'end': 'Three proposals produced two dispatches.'}),
    P('Replace the last key on paper with `West@8`. The new revision is evidence of change. A real rule might also allow a retry after a transient network error and a wait. Cap those retries separately. Alternating East and West could evade a repeat check forever, so the turn limit still matters.'),
    TABLE(['Stop condition', 'What the host can return'], [
        ['Both site results are fresh', 'A complete count with site IDs'],
        ['One required site is outside scope', 'A limited answer and the missing permission'],
        ['Same request and unchanged observation', 'A progress warning and the outstanding question'],
        ['Budget exhausted', 'Completed work and a checkpoint for a later attempt'],
    ]),
    H2('Control the execution environment', 'environment'),
    P('A sandbox limits what a child process can read, write and reach. Containers package the runtime but need explicit mounts, working directories, identities and network settings. Give each tool only the necessary capabilities. To reduce the blast radius, use read-only inputs, a task-scoped output directory and separate approval for writes. See [Cloud](#cloud) and [Modern Attack Surface](#hack-modern).'),
    H2('Manage memory and state', 'memory'),
    P('Working context is the text and results supplied for the next decision. Compaction summarises old turns when they no longer fit; keep the objective, permitted actions and unresolved work explicit. Project memory holds conventions for a repository. Persistent preferences apply across tasks, while episodic memory records past decisions or outcomes. A checkpoint is an application record with a revision, completed steps and the next action. Keep secrets and ephemeral authorisations out of it.'),
    H3('Resume from evidence'),
    P('Suppose a laptop sleeps after East replies. Store the task revision, the site already counted and the source timestamp. On resume, check that the task still refers to the same class, the account can still read East and the result is fresh enough. A summary like “everything is fine” is too vague to support any of those checks.'),
    RUN('''
    now = 120
    observations = {"East": (5, 112), "West": (2, 80)}
    fresh = {site: n for site, (n, minute) in observations.items()
             if 0 <= now - minute <= 15}
    missing = sorted({"East", "West"} - fresh.keys())
    print("Known", sum(fresh.values()))
    print("Recheck", missing)
    ''', "Known 5\nRecheck ['West']"),
    P('Move the current minute to 128. Even East is now stale. Five known monitors and five total monitors answer different questions. Keep an explicit list of incomplete work and stop with a partial result when the deadline runs out.'),
    H2('Hooks, MCP and skills', 'mcp'),
    P('Claude Code hooks can act at SessionStart, PreToolUse, PostToolUse, PermissionRequest and Stop. Use a pre-hook to validate or deny a tool request, a post-hook to sanitise results, and Stop to check completion. A deterministic policy is repeatable for the same inputs. A model-generated recommendation must pass through it.'),
    P('In the Model Context Protocol, a host manages clients and each client connects to a server. The server exposes tools, resources and prompts using JSON-RPC 2.0 over stdio or Streamable HTTP. Discover what is available with tools/list, then use tools/call only after local authorisation. A skill is procedural knowledge described by SKILL.md, with material loaded progressively. MCP supplies connections and operations; skills explain which steps to take.'),
    WIDGET('aihookmcp'),
    H3('Trace a call across two protocols'),
    P('A model’s proposal c7 may become request 42 on an MCP connection. The client records `42 → c7`, matches the JSON-RPC response by 42 and returns a model-facing result for c7. A second server may independently use 42. Keep the connection identity with the request ID.'),
    TABLE(['Situation', 'Signal', 'Response'], [
        ['The requested operation is absent', 'Discovery list lacks its name', 'Refresh capabilities or report the limit'],
        ['The server could not perform the lookup', 'Tool result reports an error', 'Give a bounded explanation and decide whether another attempt helps'],
        ['The connection closed', 'No matched response', 'Mark the outcome unknown and reconcile any effects'],
    ]),
    P('Read the [MCP tool specification](https://modelcontextprotocol.io/specification/2025-06-18/server/tools) alongside [Claude tool use](https://platform.claude.com/docs/en/agents-and-tools/tool-use/overview). Find the field that links each response to its request. The Python exercise below uses a deliberately small JSON-RPC fixture with a simplified result shape.'),
    H2('Practice', 'practice'),
    RUN('''
    import json

    frame = {"jsonrpc":"2.0", "id":2, "method":"tools/list"}
    print(json.dumps(frame, sort_keys=True))
    '''),
    EX('ai-agents-ex-pair', 'Collect the first matching result', 'py',
       'Given expected call IDs and a list of (ID, count) replies, return the counts in request order. Ignore unknown IDs and repeats. Use None for a pending reply and keep real zeros.',
       '''
       def collect(ids, replies):
           first = {}
           for key, count in replies:
               if key in ids:
                   first.setdefault(key, count)
           return [first.get(key) for key in ids]
       ''',
       starter='def collect(ids, replies):\n    return [count for key, count in replies]',
       hints=['A dictionary can remember an observed zero. Test membership instead of truthiness.'],
       check='''
       assert collect(["c7","c8"], [("c8",2),("c7",5)]) == [5,2]
       assert collect(["x","y"], [("z",9),("x",0),("x",7)]) == [0,None]
       assert collect([],[]) == []
       '''),
    EX('ai-agents-ex-fresh', 'Choose which observations need refreshing', 'py',
       'Return site names in request order when their saved timestamp is missing, in the future or older than the maximum age. A reading exactly at the age limit is usable.',
       '''
       def stale(sites, seen, now, age):
           return [s for s in sites if s not in seen or not 0 <= now - seen[s] <= age]
       ''',
       starter='def stale(sites, seen, now, age):\n    return []',
       check='assert stale(["E","W","N","S"],{"W":4,"E":5,"S":11},10,5) == ["W","N","S"]\nassert stale(["E"],{"E":0},0,0) == []'),
    EX('ai-agents-ex-rpc', 'Dispatch a read-only JSON-RPC request', 'py',
       'For tools/list, show the enabled fixture operations. For tools/call, accept only count with an items list. Return JSON-RPC errors -32601 for an unknown method or operation and -32602 for invalid arguments.',
       '''
       def dispatch(request):
           result = {"jsonrpc":"2.0", "id":request.get("id")}
           method = request.get("method")
           if method == "tools/list":
               return {**result, "result":{"tools":["count"]}}
           params = request.get("params", {})
           if method != "tools/call" or params.get("name") != "count":
               return {**result, "error":{"code":-32601, "message":"Unknown operation"}}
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
       '''),
    CHECK('ai-agents-check', 'Check your understanding',
          Q('Who authorises a proposed tool call?', [('The host policy', True), ('The generated tool name', False)], 'The model can propose calls but cannot grant authority.'),
          Q('Where should a maximum turn limit be enforced?', [('In the host loop', True), ('Only in the prompt', False)], 'The runtime can stop regardless of model behaviour.'),
          Q('Which resource describes project conventions?', [('Project memory', True), ('An API transport', False)], 'Project memory records durable context for that workspace.'),
          Q('Where does MCP fit?', [('Host-client-server tool connectivity', True), ('Provider pricing', False)], 'MCP defines how capabilities are discovered and invoked.'),
          Q('What does a skill supply?', [('Procedural knowledge', True), ('A broad permission grant', False)], 'Loading a procedure does not change access rules.')),
    PROJECT('ai-agents-project', 'Inspect a bounded inventory assistant', 'intermediate', 60, ['tools', 'memory', 'policy'],
            H3('Choose a read-only task'), P('Use a fixture catalogue and allow only count and summarise. Write the tool schemas and verify an unknown operation is rejected.'),
            H3('Record a loop'), P('Step through a fixed model transcript, including a failed validation and a token limit. Retain state after each decision.'),
            H3('Resume safely'), P('Reload the checkpoint. Recheck permissions before a pending operation and verify the completed step is not repeated.')),
    H2('See it for real: inspect an agent setup', 'real'),
    P('Read [Claude Code memory](https://code.claude.com/docs/en/memory), [hooks](https://code.claude.com/docs/en/hooks), [MCP](https://code.claude.com/docs/en/mcp) and [What are skills?](https://support.claude.com/en/articles/12512176-what-are-skills). The [Claude Help Center](https://support.claude.com/en) links usage guidance, examples and troubleshooting.'),
    H2('Glossary and next steps', 'glossary-and-next-steps'),
    P('Continue to [Agent Systems](#ai-systems) for bounded runtimes and evaluation.'),
]
CHAPTER = chapter('ai-agents', 'AI Agents: Loops, Tools, Memory and Policy',
                  'Run an agent loop with explicit capabilities and stopping rules.', 'ai-apis', 85,
                  ['Dispatch validated tool requests', 'Compare skills and MCP', 'Checkpoint without carrying permissions forward'],
                  blocks, [('tool schema', 'a machine-readable description of the input a tool accepts'),
                           ('dispatch', 'routing a validated and permitted request to its implementation'),
                           ('correlation ID', 'an identifier used to associate a response with its request'),
                           ('MCP', 'Model Context Protocol, a host-client-server protocol for context and tools'),
                           ('hook', 'code triggered at an execution lifecycle event'),
                           ('compaction', 'replacing old context with a smaller representation')],
                  part='ai', file='40b-03-ai-agents.gm')
