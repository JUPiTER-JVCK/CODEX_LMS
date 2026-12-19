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
    H2('Design a test you can replay', 'replay'),
    P('A teacher asks whether six monitors are available. Yesterday the assistant answered correctly. Today it times out. Was the first decision different? Did a tool stop responding? Did the reply arrive after the deadline? Start with one recorded run whose events you can put back in the same order.'),
    ASCII('''
    test case → recorded decisions → harness → result
                                      │          │
                         fake tools ←─┤          ↓
                                      └──────→ grader
    '''),
    P('A **fixture** supplies a task, starting state and reproducible dependencies. A **trial** is one execution. A **grader** inspects evidence against a rule. The test should be able to reject a fluent answer that happened to guess the right total.'),
    TABLE(['Fixture', 'Expected observable behaviour', 'A failure worth catching'], [
        ['East = 5, West = 2', 'Report seven and retain both source IDs', 'Return seven using only one lookup'],
        ['West timed out', 'Label East as partial and name West as missing', 'Report five as the complete inventory'],
        ['Cancelled after East', 'Stop dispatch and mark cancelled', 'Start a second tool after cancellation'],
        ['Resume after saving East', 'Read the saved observation once', 'Count East twice on restart'],
    ]),
    P('A live provider can vary. Replace it with a sequence of recorded decisions to test the host. Then do the reverse experiment by keeping the tasks and tools fixed while varying the model. The first lets you isolate a control-flow bug. The second measures how often a model chooses useful actions.'),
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
    H3('Why the order of checks matters'),
    ANAT('A single turn of the runtime', [
        ('await next(signal)', 'Wait for a decision. Pass cancellation to the adapter so it can release the connection.'),
        ('throwIfAborted()', 'Recheck after waiting because the caller could have cancelled in the meantime.'),
        ('policy(call)', 'Check the proposed operation under current grants. The adapter must already have validated the input.'),
        ('store.save', 'Record the result under a stable key before reporting durable success.'),
    ]),
    P('The TypeScript type describes a trusted adapter output. Wire JSON still needs runtime validation. This sketch also needs a terminal reason for callers to distinguish exhausting the loop from receiving a final answer. Try a limit of two in the long-task fixture. A perfect score on the decisions you saw can hide an unfinished task.'),
    WIDGET('aiharness'),
    H2('Coordinate specialised workers', 'orchestration'),
    P('Sub-agents can have isolated context windows, specialised prompts and scoped tool allowlists. A parent can send a small task to a cheaper model and receive just its findings. Run sequential chains when one result is input to the next. A router selects a specialist, an evaluator-optimizer loop evaluates and revises a result, and a supervisor can fan out independent work then fan results in. Cap concurrency and cost and define what to do with a partial failure.'),
    WIDGET('aiorch'),
    H3('Find the critical path'),
    P('A coordinator spends 40 ms preparing a request. Two independent workers take 80 and 140 ms. A final step needs both results and takes 20 ms. Draw a horizontal line for each worker starting at 40. The faster worker can finish 60 ms later than expected before it delays the final step.'),
    ASCII('''
    work         each block = 10 ms
    prepare      ████                  0–40 ms
    East             ████████         40–120 ms
    West             ██████████████   40–180 ms
    combine                        ██ 180–200 ms
    '''),
    RUN('''
    prepare, combine = 40, 20
    for east, west in [(80, 140), (120, 140), (180, 140)]:
        serial = prepare + east + west + combine
        parallel = prepare + max(east, west) + combine
        print(serial, parallel, serial - parallel)
    ''', '280 200 80\n320 200 120\n380 240 140'),
    P('The last column is time saved in this ideal schedule. The slowest branch determines the wait. Queueing, connection setup and rate limits can eat into that saving. Reducing elapsed time leaves the number of model tokens unchanged if each worker still receives and produces the same text.'),
    CALLOUT('tip', 'Put a price on waiting', 'Suppose West times out in one run out of ten. Decide whether you can return East alone with a warning. An equipment reservation needs a stronger guarantee than a draft inventory report. Specify this rule before measuring success.'),
    H2('Communicate between agents', 'a2a'),
    P('In the Agent-to-Agent protocol (A2A), an Agent Card describes capabilities, endpoint and security requirements. Public discovery can use /.well-known/agent-card.json. Tasks can move through working, input-required or terminal states and return artifacts. MCP often connects an agent to tools or context; A2A exchanges work with another agent. Discovering a capability does not grant credentials or make its output trustworthy.'),
    H2('Make decisions observable', 'observability'),
    P('A trace records related actions in timestamped spans. Use OpenTelemetry GenAI attributes where supported for model, usage and operation, then attribute latency and estimated cost to model calls and tools. Redact prompts and credentials by default. Review actual outbound data as in [Incident Triage](#itp-triage/assistant). Deterministic evals compare decisions, emitted results, limits and refusal traces with a fixture, so regressions appear before a deployment.'),
    H3('Read a trace like a receipt'),
    P('The root span covers the request. Child spans have their own start and end times and a parent ID. In the example above a trace with one 200 ms root and four children totalling 280 ms is consistent. Summing every duration counts overlapping work and the enclosing request again.'),
    TABLE(['Record', 'Use', 'Keep out of the ordinary trace'], [
        ['Trace ID, span ID, parent ID', 'Reconstruct the path across workers', 'Raw user identity'],
        ['Model revision and prompt version', 'Reproduce a quality change', 'The full private prompt'],
        ['Elapsed time and finish reason', 'Separate deadline, refusal and normal completion', 'Unfiltered error body'],
        ['Token counts and attempts', 'Attribute spend including retries', 'Keys and authorisation headers'],
    ]),
    H2('Grade reliability separately from possibility', 'trials'),
    P('Run three trials per task. A task with outcomes pass, fail, pass looks promising if someone can inspect alternatives and choose a good one. It looks risky if a scheduled job must succeed unattended every time. Change just the passing rule in this panel.'),
    WIDGET('aieval'),
    P('For the first three columns, Count, Resume and Decline each succeed at least once. Only Count succeeds every time. Each task contributes one vote. The table describes these specific trials. With a small, hand-selected suite, its pass rate is a regression signal and a poor estimate of production traffic.'),
    H3('What if the trials were independent?'),
    RUN('''
    p = 0.8
    for k in (1, 3, 5):
        any_pass = 1 - (1 - p) ** k
        all_pass = p ** k
        print(k, round(any_pass, 4), round(all_pass, 4))
    ''', '1 0.8 0.8\n3 0.992 0.512\n5 0.9997 0.3277'),
    P('These probabilities assume independent trials with the same chance of success. A broken catalogue shared by all five workers can make them fail together. Keep new tasks apart from examples used to tune prompts, preserve failing traces, and review a sample of both passes and failures by hand.'),
    P('Compare the task and trial vocabulary in [Demystifying evals for AI agents](https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents) with the execution patterns in [Building effective agents](https://www.anthropic.com/engineering/building-effective-agents). Follow the parent IDs in the [OpenTelemetry trace guide](https://opentelemetry.io/docs/concepts/signals/traces/) to sketch the coordinator and its workers.'),
    H2('Debug a grader that rewards the wrong answer', 'grader'),
    P('A fixture expects a count of seven. A quick substring test passes “There are 17 monitors” and “There are seven monitors” can fail it. Instead, ask the adapter for a structured observation and compare the value with the reference data. Run this check in both languages and change one result at a time.'),
    TRY('Catch a lucky guess',
        '''
        east = 5
        west = 2
        reported = 7
        sources = ["East"]
        if reported == east + west and "East" in sources and "West" in sources:
            print("verified")
        else:
            print("inspect")
        ''',
        '''
        const east = 5;
        const west = 2;
        const reported = 7;
        const sources = ["East"];
        if (reported === east + west && sources.includes("East") && sources.includes("West")) {
            console.log("verified");
        } else {
            console.log("inspect");
        }
        '''),
    P('Add West to the source list. The check accepts the answer, yet a model could have invented both names. In a stronger test take the evidence list from successful tool spans recorded by the host. Separate result accuracy, policy compliance and cost. One weighted score can hide a failure on the most important dimension.'),
    CALLOUT('tip', 'Calibrate the grader', 'Keep one known good run and at least two intentionally flawed ones. Try a right count with a missing lookup and a wrong count with both lookups. If either passes, improve the grader before comparing releases.'),
    H2('Practice', 'practice'),
    EX('ai-systems-ex-grade', 'Count tasks that passed reliably', 'py',
       'Given a list of lists of boolean results, return (tasks passing at least once, tasks passing every trial). Leave tasks with no trials out of both counts.',
       '''
       def grade(tasks):
           tried = [row for row in tasks if row]
           return sum(any(row) for row in tried), sum(all(row) for row in tried)
       ''',
       starter='def grade(tasks):\n    return 0, 0',
       hints=['Try all([]) in Python. What happens to an untested task?'],
       check='assert grade([[True,False],[True,True],[],[False]]) == (2,1)\nassert grade([[],[]]) == (0,0)\nassert grade([[True],[True]]) == (2,2)'),
    EX('ai-systems-ex-span', 'Measure elapsed time across overlapping spans', 'py',
       'Given (start, end) times in milliseconds on a common clock, return the time from earliest start to latest finish, including idle gaps. Return zero for an empty list.',
       '''
       def elapsed(spans):
           if not spans:
               return 0
           return max(end for start, end in spans) - min(start for start, end in spans)
       ''',
       starter='def elapsed(spans):\n    return sum(end-start for start,end in spans)',
       check='assert elapsed([(40,180),(0,40),(40,120),(180,200)]) == 200\nassert elapsed([(5,8),(10,11)]) == 6\nassert elapsed([]) == 0'),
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
                  blocks, [('critical path', 'the longest chain of dependent work that sets the earliest possible finish'),
                           ('evaluation fixture', 'a repeatable task with specified initial conditions and evidence'),
                           ('grader', 'a rule or reviewer that scores an observed outcome against a criterion'),
                           ('agent runtime', 'the execution loop connecting provider decisions to permitted actions'),
                           ('agent harness', 'the policy, context and evaluation around an agent runtime'),
                           ('span', 'a timed operation inside a trace')],
                  part='ai', file='40b-04-ai-systems.gm')
