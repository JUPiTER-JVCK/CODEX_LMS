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
    H2('What would count as a complete answer?', 'evidence-plan'),
    P('The caretaker wants to know whether six spare monitors are available for a class at East tomorrow. Read that sentence twice. The first time, underline the nouns. The second time, underline the conditions that could make a perfectly good monitor useless. A screen at West might be free all week and still be of no use if the van has already left.'),
    P('An agent needs a way to recognise when it has enough information to finish. Write the proposed answer on paper with gaps. “For the class at ___ on ___, we can provide ___ working screens already there and ___ more that can arrive in time.” Each gap now suggests a source of evidence. The request supplies the site. A calendar turns “tomorrow” into a date in the school’s time zone. The stock service supplies quantities. The transport schedule decides whether a remote quantity belongs in the answer.'),
    TABLE(['Observation', 'What follows', 'What remains open'], [
        ['East has four working spares', 'At most four from East', 'Are any reserved tomorrow?'],
        ['Two are reserved', 'Two available locally', 'Can another site supply four?'],
        ['West has five free', 'Seven across the sites', 'Can they arrive before class?'],
        ['Van arrives at noon', 'Delivery time known', 'When does the class begin?'],
    ]),
    H3('Which question should come next?'),
    P('A model might propose checking a third warehouse. First consider what would change the decision. If class starts at one, West alone may cover the shortfall. If class starts at nine, the van is too late. A single clarification could save several lookups. If the user has already provided the time, the better next step is to recover it from the request.'),
    P('Change the original question to “How many working spares do we own?” The reservations and travel schedule become irrelevant. The same tools are available in both tasks, yet the evidence required for completion has changed. This is why a checklist written for one goal can waste work or give an incomplete answer when reused for another.'),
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
    P('A sandbox limits what a child process can read, write and reach. Containers package the runtime but need explicit mounts, working directories, identities and network settings. Give each tool only the necessary capabilities. To reduce the blast radius, use read-only inputs, a task-scoped output directory and separate approval for writes. See [Cloud](#cloud), [Containers](#containers) and, for the rights that are dangerous together, [AI Security](#ai-security/trifecta).'),
    H2('How six screens become eight on paper', 'consistent-reads'),
    P('At 09:00 East has four screens and West has two. A van takes two screens from East to West. In this simplified inventory the whole transfer is recorded at one instant, so the combined stock is always six. An agent reads East just before the update and West just afterwards. It reports eight. Every tool returned a truthful answer.'),
    TABLE(['Time', 'East in inventory', 'West in inventory', 'Observation'], [
        ['09:00', '4', '2', 'Read East as 4'],
        ['09:01', '2', '4', 'Transfer committed'],
        ['09:02', '2', '4', 'Read West as 4'],
    ]),
    P('Draw a horizontal line through any row and add the two stock columns. Now draw a diagonal from the first East reading to the final West reading. The diagonal is the assistant’s calculation. Matching each response to the correct call solves an ordering problem, yet the observations can still describe different worlds.'),
    H3('What can the inventory service promise?'),
    P('One solution is to offer a combined read performed against a single database snapshot. A snapshot gives both lookups the view that existed at one logical point. Another design lets the first lookup return a revision and lets later lookups explicitly request that same revision. This works only while the service retains that version and both sites share its meaning.'),
    P('A time printed on each receipt helps a human investigate. Two equal timestamps rounded to a minute are weak evidence of consistency. Two revision numbers from independently maintained stores may also be incomparable. Ask what the number identifies before writing a rule that compares it.'),
    P('If the service offers only independent reads, give the two observations with their times and explain the limitation on the combined count. Try the reverse order, reading West first and East last. The answer falls to four. Repeating the arithmetic with a more capable model would still leave two screens missing because the error entered when the evidence was collected.'),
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
    H2('Remembering a task after an interruption', 'resume-task'),
    P('A laptop closes halfway through the caretaker’s enquiry. Tomorrow morning the window opens on a transcript that says “I’ll check West next”. What has actually happened? That sentence could have been written immediately before a lookup, immediately before a crash, or long before a reply arrived. Treating the future tense as a receipt creates convincing fictional progress.'),
    P('Keep a short task record alongside the transcript. Write the original request, the resolved date and site, the question still open, and the observations already accepted with their source revisions. Store any pending operation under its own ID. A later run can inspect these entries without inferring events from conversational language.'),
    CODE('json', '''
    {
      "class_date": "2026-11-12",
      "site": "East",
      "needed": 6,
      "east_observation": {"free": 2, "revision": 41},
      "west_request": {"id": "w7", "state": "pending"}
    }
    '''),
    P('Notice the date. Reinterpreting “tomorrow” each time the task resumes would silently move the lesson. Freezing the date preserves the request. Freezing the stock count has a different effect. A count describes a changing resource and may need refreshing before the caretaker can rely on it.'),
    H3('A rehearsal with three envelopes'),
    P('Put the original request in one envelope, the task record in another and a late reply to w7 in a third. Open the first two and list the next actions you can justify. Then reveal the reply. Suppose West’s value is for revision 43. We can mark the old lookup as answered and still need a fresh combined reading.'),
    P('Finally imagine the caretaker has cancelled the class in the meantime. The late reply still belongs to the original task, but receiving it should never reopen a cancelled request. A useful test of a recovery procedure is to deliver every recorded event a second time and check that completed or cancelled work stays settled.'),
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
    P('Read the [MCP tool specification](https://modelcontextprotocol.io/specification/2026-07-28/server/tools) alongside [Claude tool use](https://platform.claude.com/docs/en/agents-and-tools/tool-use/overview). Find the field that links each response to its request. The Python exercise below uses a deliberately small JSON-RPC fixture with a simplified result shape.'),
    H2('How does an agent know when to stop?', 'progress-test'),
    P('The inventory service reports “count unavailable” for West. The assistant calls it again, gets the same reply and tries a third time with the building name in lower case. Every call produces another entry in the transcript. Has the investigation advanced?'),
    P('Represent the open questions as a set. At the start the agent needs working counts for East and West. Accepting a current East observation removes one question. A failed West lookup leaves the remaining question open. If the service also explains that West publishes a count only after its morning audit, we have learned something useful even without a number. Another immediate request is unlikely to change the result.'),
    P('Compare three replies. A temporary overload with a suggested wait may justify a bounded retry if the task can wait. A statement that no audit exists for the day points towards another source or a qualified answer. A request for a building code that the user has never supplied may require a clarification. A single rule such as “try three times on failure” cannot distinguish these situations.'),
    H3('A stopping rule you can test'),
    P('Before each proposed operation, write one sentence stating what uncertainty it could reduce. Compare the proposed inputs and source with the last observation. If the important facts are unchanged, require a reason to expect new information. Also set an absolute budget for calls and elapsed time. A useful line of enquiry can still cost more than the task permits.'),
    P('For the caretaker, a good partial answer might read “East has two working spares available. West has yet to finish its count, so I can’t confirm six for the class. The next count is due at ten.” Include that last sentence only if the service supplied the time. This response preserves a verified fact, identifies the unresolved decision and explains when another attempt could help.'),
    P('Test the same sequence with an explicit zero for West. Now both counts are known. A shortfall is a complete finding, even though it is disappointing. An agent that keeps searching until it can say yes has misunderstood the goal.'),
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
       hints=['A dictionary can remember an observed zero. Test membership instead of truthiness.', '`setdefault` stores only the first value for a key.'],
       check='''
       assert collect(["c7","c8"], [("c8",2),("c7",5)]) == [5,2]
       assert collect(["x","y"], [("z",9),("x",0),("x",7)]) == [0,None]
       assert collect([],[]) == []
       ''',
       why='The answers may come in any order and more than once. The ID is the only thing that says where they belong. And `None` for “not yet” must stay different from a counted zero.'),
    EX('ai-agents-ex-fresh', 'Choose which observations need refreshing', 'py',
       'Return site names in request order when their saved timestamp is missing, in the future or older than the maximum age. A reading exactly at the age limit is usable.',
       '''
       def stale(sites, seen, now, age):
           return [s for s in sites if s not in seen or not 0 <= now - seen[s] <= age]
       ''',
       starter='def stale(sites, seen, now, age):\n    return []',
       check='assert stale(["E","W","N","S"],{"W":4,"E":5,"S":11},10,5) == ["W","N","S"]\nassert stale(["E"],{"E":0},0,0) == []',
       hints=['The age is `now - seen[s]`. It is negative if the timestamp lies in the future.', '`0 <= age_of_it <= age` covers both ends in one line.'],
       why='A timestamp in the future means that some clock is wrong. Such a reading would stay “fresh” for ever if you checked only the upper limit.'),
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
       ''',
       hints=['Prepare the frame with `jsonrpc` and the `id` first. Every answer needs both.', 'Check in this order: the method, the name of the tool, the type of its argument.'],
       why='The `id` goes back unchanged, in errors too, or the other side waits for ever. The two codes tell it whether asking differently could help: −32601 means there is no such thing, −32602 means your arguments are wrong.'),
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
    P('Next: [MCP](#ai-mcp), one plug for every tool. Then [AI Systems](#ai-systems) builds bounded runtimes around all of it.'),
]
CHAPTER = chapter('ai-agents', 'AI Agents: Loops, Tools, Memory and Policy',
                  'Run an agent loop with explicit capabilities and stopping rules.', 'ai-apis', 105,
                  ['Dispatch validated tool requests', 'Compare skills and MCP', 'Checkpoint without carrying permissions forward'],
                  blocks, [('tool schema', 'a machine-readable description of the input a tool accepts'),
                           ('dispatch', 'routing a validated and permitted request to its implementation'),
                           ('correlation ID', 'an identifier used to associate a response with its request'),
                           ('MCP', 'Model Context Protocol, a host-client-server protocol for context and tools'),
                           ('hook', 'code triggered at an execution lifecycle event'),
                           ('compaction', 'replacing old context with a smaller representation')],
                  part='ai', file='40b-03-ai-agents.gm')
