from lib import *

blocks = [
    P('An agent runtime moves through provider requests, tool validation, results and stopping conditions. A harness configures that runtime for a task and surrounds it with prompt assembly, tool and skill loading, permissions, a sandbox and evaluations. An SDK gives those pieces stable interfaces so a test can swap in a recorded provider.'),
    CALLOUT('tip', 'Start with a deterministic trace', 'Use a fake provider and known tool outcomes to check limits, retries and permissions before sending application data to a real model.'),
    TABLE(['Layer', 'Responsibility'], [
        ['Provider adapter', 'Normalise calls, streamed deltas, usage and finish reasons'],
        ['Runtime', 'Apply budgets, retry policy, cancellation, concurrency and persistence'],
        ['Harness', 'Compose instructions, register tools, apply permission and hook policy, run evaluations'],
        ['State store', 'Record checkpoint revision and result IDs without raw credentials'],
    ]),
    H2('Build a minimal SDK', 'sdk'),
    P('Write a provider adapter that returns a typed decision. Map operation names to handlers in a tool registry. Put checked hooks between decision and dispatch. Give the run a turn limit backed by a durable state store. A streamed provider call must honour cancellation. A retry needs an idempotency strategy before repeating operations. Claude Agent SDK supplies a runtime with tools and permission controls; the Anthropic API SDK gives lower-level access to model requests. Choose the layer according to what your application must control.'),
    RUN('''
    def run(decisions, limit):
        tools = {"count": lambda items: len(items)}
        state, trace = {}, []
        for turn, call in enumerate(decisions[:limit], 1):
            name = call["name"]
            if name not in tools:
                trace.append((turn, "denied"))
                continue
            state[turn] = tools[name](call["items"])
            trace.append((turn, "allowed"))
        return state, trace

    print(run([{"name":"count", "items":["a","b"]}, {"name":"unknown","items":[]}], 2))
    '''),
    FILE('runtime.ts', '''
    type Decision = { id: string; name: string; items: string[] };
    type Adapter = (signal: AbortSignal) => Promise<Decision | null>;
    type Store = { save(id: string, count: number): Promise<void> };
    type Policy = (call: Decision) => boolean;

    async function run(next: Adapter, store: Store, policy: Policy, signal: AbortSignal) {
      const tools = new Map([["count", (items: string[]) => items.length]]);
      const trace: { id: string; decision: string }[] = [];
      for (let turn = 0; turn < 4; turn++) {
        signal.throwIfAborted();
        const call = await next(signal);
        signal.throwIfAborted();
        if (!call) break;
        const tool = tools.get(call.name);
        if (!tool || !policy(call)) {
          trace.push({ id: call.id, decision: "denied" });
          continue;
        }
        await store.save(call.id, tool(call.items));
        trace.push({ id: call.id, decision: "allowed" });
      }
      return trace;
    }
    '''),
    WIDGET('aiharness'),
    H2('Coordinate specialised workers', 'orchestration'),
    P('Sub-agents can have isolated context windows, specialised prompts and scoped tool allowlists. A parent can send a small task to a cheaper model and receive just its findings. Run sequential chains when one result is input to the next. A router selects a specialist, an evaluator-optimizer loop evaluates and revises a result, and a supervisor can fan out independent work then fan results in. Cap concurrency and cost and define what to do with a partial failure.'),
    WIDGET('aiorch'),
    H2('Communicate between agents', 'a2a'),
    P('In the Agent-to-Agent protocol (A2A), an Agent Card describes capabilities, endpoint and security requirements. Public discovery can use /.well-known/agent-card.json. Tasks can move through working, input-required or terminal states and return artifacts. MCP often connects an agent to tools or context; A2A exchanges work with another agent. Discovering a capability does not grant credentials or make its output trustworthy.'),
    H2('Make decisions observable', 'observability'),
    P('A trace records related actions in timestamped spans. Use OpenTelemetry GenAI attributes where supported for model, usage and operation, then attribute latency and estimated cost to model calls and tools. Redact prompts and credentials by default. Review actual outbound data as in [Incident Triage](#itp-triage/assistant). Deterministic evals compare decisions, emitted results, limits and refusal traces with a fixture, so regressions appear before a deployment.'),
    H2('Practice', 'practice'),
    EX('ai-systems-ex-policy', 'Stop at the turn limit and trace denied calls', 'py',
       'For each proposed operation within the turn limit, trace whether the pre-tool policy permits it. End with complete when all operations were considered or max-turns when work remained.',
       '''
       def trace(calls, allowed, limit):
           result = [(name, name in allowed) for name in calls[:limit]]
           return result, "max-turns" if len(calls) > limit else "complete"

       print(trace(["count","unknown","count"], {"count"}, 2))
       ''',
       starter='def trace(calls, allowed, limit):\n    return [], "complete"',
       check='assert trace(["count","unknown","count"], {"count"}, 2) == ([("count",True),("unknown",False)],"max-turns")\nassert trace(["count"],{"count"},1) == ([("count",True)],"complete")\nassert trace([],set(),0) == ([],"complete")'),
    CHECK('ai-systems-check', 'Check your understanding',
          Q('What mediates access to different provider event formats?', [('Provider adapter', True), ('The model’s weights file', False)], 'The adapter presents stable decisions to the runtime.'),
          Q('When can a supervisor fan out work?', [('When tasks do not depend on one another', True), ('When all workers need the same unknown result', False)], 'Dependencies determine which tasks can run together.'),
          Q('What does an Agent Card describe?', [('An agent’s capabilities and connection details', True), ('A new grant to execute tools', False)], 'Discovery describes a service, while authentication and authorisation are separate.'),
          Q('Which trace fields should typically be redacted?', [('Secrets and raw prompts', True), ('Every duration and token count', False)], 'Aggregate usage and timings can be useful without recording sensitive text.'),
          Q('Why test with a recorded provider?', [('It makes regressions reproducible', True), ('It measures real provider latency', False)], 'A stable fixture separates runtime correctness from provider variation.')),
    PROJECT('ai-systems-project', 'Evaluate a small agent harness', 'advanced', 80, ['policy', 'tracing', 'evaluation'],
            H3('Assemble the runtime'), P('Connect a recorded provider, the read-only count tool, a deterministic hook and a checkpoint store.'),
            H3('Test error paths'), P('Use fixtures for blocked calls, cancellation, a timeout and a completed run. Verify that a checkpoint records outcomes and can resume without repeating committed work.'),
            H3('Inspect the trace'), P('Compare the trace for a sequential task with one that has two independent workers. Record costs and latency without exporting prompt contents.')),
    H2('See it for real: SDK and telemetry', 'real'),
    P('Read the [Claude Agent SDK overview](https://code.claude.com/docs/en/agent-sdk/overview), [subagents](https://code.claude.com/docs/en/sub-agents), [monitoring and usage](https://code.claude.com/docs/en/monitoring-usage), the [Claude Help Center](https://support.claude.com/en) and the [A2A specification](https://a2a-protocol.org/latest/specification/).'),
    H2('Glossary and next steps', 'glossary-and-next-steps'),
    P('Review [AI APIs](#ai-apis) for the wire and [Agents](#ai-agents) for permission gates.'),
]
CHAPTER = chapter('ai-systems', 'AI Systems: Runtimes, Harnesses and Evaluation',
                  'Coordinate agents while preserving limits, authority and evidence.', 'ai-agents', 100,
                  ['Build a bounded SDK loop', 'Compare orchestration and protocols', 'Evaluate redacted traces'],
                  blocks, [('agent runtime', 'the execution loop connecting provider decisions to permitted actions'),
                           ('agent harness', 'the policy, context and evaluation around an agent runtime'),
                           ('span', 'a timed operation inside a trace')],
                  part='ai', file='40b-04-ai-systems.gm')
