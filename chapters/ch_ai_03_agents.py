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
    H2('Dispatch one operation', 'tools'),
    P('Tool integration starts with names, descriptions and JSON Schema arguments. A model emits tool_use or tool_calls with an ID. Dispatch only a registered operation after validation. Correlate its result by that ID using tool_result or the provider’s equivalent. Branch on stop_reason or finish_reason and enforce a maximum number of turns, a token budget and a deadline outside the model.'),
    WIDGET('ailoop'),
    H2('Control the execution environment', 'environment'),
    P('A sandbox limits what a child process can read, write and reach. Containers package the runtime but need explicit mounts, working directories, identities and network settings. Give each tool only the necessary capabilities. To reduce the blast radius, use read-only inputs, a task-scoped output directory and separate approval for writes. See [Cloud](#cloud) and [Modern Attack Surface](#hack-modern).'),
    H2('Manage memory and state', 'memory'),
    P('Working context is the text and results supplied for the next decision. Compaction summarises old turns when they no longer fit; keep the objective, permitted actions and unresolved work explicit. Project memory holds conventions for a repository. Persistent preferences apply across tasks, while episodic memory records past decisions or outcomes. A checkpoint is an application record with a revision, completed steps and the next action. Keep secrets and ephemeral authorisations out of it.'),
    H2('Hooks, MCP and skills', 'mcp'),
    P('Claude Code hooks can act at SessionStart, PreToolUse, PostToolUse, PermissionRequest and Stop. Use a pre-hook to validate or deny a tool request, a post-hook to sanitise results, and Stop to check completion. A deterministic policy is repeatable for the same inputs. A model-generated recommendation must pass through it.'),
    P('In the Model Context Protocol, a host manages clients and each client connects to a server. The server exposes tools, resources and prompts using JSON-RPC 2.0 over stdio or Streamable HTTP. Discover what is available with tools/list, then use tools/call only after local authorisation. A skill is procedural knowledge described by SKILL.md, with material loaded progressively. MCP supplies connections and operations; skills explain which steps to take.'),
    WIDGET('aihookmcp'),
    H2('Practice', 'practice'),
    RUN('''
    import json

    frame = {"jsonrpc":"2.0", "id":2, "method":"tools/list"}
    print(json.dumps(frame, sort_keys=True))
    '''),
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
                  blocks, [('MCP', 'Model Context Protocol, a host-client-server protocol for context and tools'),
                           ('hook', 'code triggered at an execution lifecycle event'),
                           ('compaction', 'replacing old context with a smaller representation')],
                  part='ai', file='40b-03-ai-agents.gm')
