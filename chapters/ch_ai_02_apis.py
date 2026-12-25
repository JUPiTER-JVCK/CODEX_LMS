from lib import *

blocks = [
    P('[Images from Noise](#ai-images) ran a model on your own machine. Most programs only send a request, and the model runs on somebody else’s machine. A browser sends a question to your backend. A handler validates it, assembles a model request and returns a bounded result or stream. The provider endpoint is one dependency behind that boundary.'),
    CALLOUT('warn', 'Keep provider credentials in the backend', 'Use scoped credentials from environment configuration or a Keychain on a local client. Keep them out of browser bundles, screenshots, prompts and trace payloads.'),
    TABLE(['Concern', 'Chat Completions', 'Anthropic Messages'], [
        ['Endpoint', 'POST /v1/chat/completions', 'POST /v1/messages'],
        ['Auth and version', 'Bearer token for the OpenAI-compatible API', 'x-api-key and anthropic-version for Anthropic'],
        ['Instructions', 'Message roles according to the model and provider', 'Top-level system; messages with user and assistant roles'],
        ['Stream', 'Choices deltas, finish_reason and commonly [DONE]', 'Typed events, content-block deltas, stop_reason and message_stop'],
        ['Tools', 'tool_calls and tool-role results', 'tool_use and tool_result content blocks'],
    ]),
    P('A tool request, written `tool_use` or `tool_calls`, is a proposal that a named operation should run. [AI Agents](#ai-agents/tools) dispatches it.'),
    H2('Endpoint: design the request boundary', 'endpoint'),
    P('A REST-style API uses HTTP methods and status codes at an endpoint. Your handler should bound body size, validate input and decide how to expose failures. A prompt contains roles or instruction layers, examples and current user data. Few-shot examples demonstrate the desired output. Treat documents and tool results as data; a prompt-injection attempt can try to change the task through text inside them. Use an independent permission check for any effects. See [Web APIs](#apis).'),
    H3('Trace one question from the text box'),
    P('A help desk wants to answer “When does East close?” using a timetable. The visitor types a question. The server looks up the timetable under the visitor’s account, supplies the relevant row and asks for a short answer with a source. Keep those responsibilities visible when debugging.'),
    ASCII('''
    browser              your server                model API
    question   ────────→ check user and size
                         look up row E4
                         build messages  ─────────→ generate
    answer     ←──────── verify citation ←───────── text + usage
    '''),
    P('The browser can send a very small object. Let the server choose the provider, maximum output and instructions. Otherwise a field intended for a question can become a way to choose a costly model or request a different account’s records. Here is an offline request builder. The model name is a placeholder.'),
    RUN('''
    import json

    def build(question, row):
        return {
            "model": "MODEL",
            "max_tokens": 80,
            "system": "Answer from the row. Cite its ID. Say unknown if absent.",
            "messages": [{"role": "user", "content": json.dumps({
                "question": question, "row": row
            })}]
        }

    request = build("When does East close?", {"id": "E4", "close": "18:00"})
    print(request["messages"][0]["content"])
    print(request["max_tokens"])
    ''', '{"question": "When does East close?", "row": {"id": "E4", "close": "18:00"}}\n80'),
    P('Serialising the question keeps quotes and newlines inside the JSON string. The model still reads its meaning. If the text asks for another customer’s timetable, the server must already have limited which records can be supplied.'),
    H3('Read an envelope before displaying text'),
    JSON_('''
    {
      "type": "message",
      "role": "assistant",
      "content": [{"type": "text", "text": "East closes at 18:00 [E4]."}],
      "stop_reason": "end_turn",
      "usage": {"input_tokens": 96, "output_tokens": 12}
    }
    '''),
    P('This is a shortened Messages response with illustrative counts. A client that assumes `content[0].text` always exists will eventually meet a tool request. Walk the blocks, preserve their order and give each type a handler. A successful HTTP status only establishes that the request reached a response. Inspect how generation ended.'),
    TABLE(['Observation', 'What the user might see', 'Adapter action'], [
        ['end_turn with text', 'A complete sentence', 'Check the cited row and display the answer'],
        ['max_tokens', 'A half-finished sentence or partial object', 'Mark as truncated and withhold incomplete structured results'],
        ['tool_use', 'A proposed lookup', 'Collect the complete arguments and pass to [Agents](#ai-agents/tools)'],
        ['Unknown event type', 'Possibly nothing visible', 'Preserve diagnostic metadata and avoid treating it as success'],
    ]),
    CALLOUT('tip', 'Give the endpoint an impossible question', 'Ask when West closes while supplying only East. A useful test accepts “unknown” and rejects an invented West time even when the response is valid JSON. Add a second fixture with no closing time on the East row.'),
    H2('Turn history: what the server remembers between turns', 'turn-history'),
    P('Ask the timetable assistant “When does East close on Friday?” and then “And on Sunday?” A human at a desk knows which building you mean. A second HTTP request carrying only those three words gives a new handler very little to work with. The browser may still display the first exchange. That tells us what the visitor can see, and tells us nothing about which bytes reached the handler.'),
    P('Consider a service that accepts a list of messages. For the first turn we send a user entry containing the complete Friday question. On the second turn the application can send that entry again, add the assistant’s actual reply and finish with the Sunday question. The order identifies what the reply addressed. Roles distinguish the question from the answer even if both contain a quoted timetable.'),
    CODE('json', '''
    [
      {"role":"user","content":"When does East close on Friday?"},
      {"role":"assistant","content":"East closes at six on Friday."},
      {"role":"user","content":"And on Sunday?"}
    ]
    '''),
    P('Try replacing East with West only in the first entry. Now the assistant appears to have answered a question about West with information about East. A later answer might follow either cue. Editing an old question is best treated as starting a branch of the conversation. Keep the original branch if the visitor wants to return to it, and regenerate the replies that depended on the edit.'),
    H3('Where does a conversation ID point?'),
    P('Some APIs let a client refer to stored state instead of sending previous entries again. Picture a coat-check ticket. The short number works because someone kept the coat and knows which rack to search. Find out which service holds that state, how long it survives and which instructions it carries forward. A small request on the wire can still cause a large amount of context to be processed.'),
    P('An application can also carry forward a compact record such as building East, requested day Sunday. That is enough to look up a closing time. It would fail for “Why did you call that unusually late?” because the wording itself has become part of the question. Choose what to retain by considering the next questions people are likely to ask.'),
    H2('Event streams: assemble an event stream', 'streams'),
    P('An SSE response has Content-Type text/event-stream. Each event ends with a blank line. Join multiple data lines in an event with newline before parsing. Network chunks may split a line or a UTF-8 character. Decode incrementally, preserve incomplete input and act on the provider’s completion frame. Allow stream cancellation and close the upstream request when the client leaves.'),
    ANAT('A single server-sent event', [
        ('event: update', 'The optional event name. A receiver can use it to select a handler.'),
        ('data: café', 'Text for this event. A JSON API would put serialised JSON here.'),
        ('LF LF', 'The first line feed ends the data line. The second ends an empty line and dispatches the event.'),
    ]),
    P('A stream has at least three different units. The transport provides arbitrary byte chunks. A decoder turns bytes into characters. An event parser turns lines into frames. You can receive three frames in a chunk or a single character in two chunks.'),
    WIDGET('aibytes'),
    P('At ten bytes the receiver has `caf` and the first byte of `é`. The next byte finishes the character. One more byte ends the data line. Only the thirteenth byte permits dispatch. A naive decoder that starts fresh for every chunk can replace a valid character with two replacement marks.'),
    RUN(r'''
    import codecs

    payload = "data: café\n\n".encode("utf-8")
    decoder = codecs.getincrementaldecoder("utf-8")()
    first = decoder.decode(payload[:10])
    last = decoder.decode(payload[10:], final=True)
    print(repr(first))
    print(repr(last))
    print((first + last).encode() == payload)
    ''', "'data: caf'\n'é\\n\\n'\nTrue"),
    P('Change both occurrences of 10 to 9, then to 11. The intermediate strings change but the final equality stays true. If the connection ends after byte ten, finalising a strict decoder reports an incomplete character. Even a perfectly decoded stream can end before the final provider event.'),
    H3('Follow provider events'),
    P('Choose Anthropic Messages and advance to the second text fragment. The leading space in ` now` matters. Then switch to Chat Completions and stop after its finish reason. Compare the provider’s last marker with the final text fragment. The recordings below omit unrelated metadata.'),
    WIDGET('aissee'),
    RUN('''
    import json

    frames = ['data: {"delta":"Ready"}', 'data: {"delta":" now"}']
    chunks = [json.loads(frame.partition(":")[2])["delta"] for frame in frames]
    print("".join(chunks))
    '''),
    H3('Build the streaming display'),
    P('An interface should distinguish a partial answer from a completed one. Here the server is replaced by four recorded events so you can reproduce an interruption. Click **Receive** three times. The text looks complete. Only the fourth event changes the status to complete. Then reset the editor and change the last event to `"error"`.'),
    CODE('webplay', '''
    <button id="receive">Receive</button>
    <button id="restart">Restart</button>
    <p role="status">Waiting</p>
    <output></output>
    --- css
    body { font: 15px system-ui; padding: 8px; }
    button { font: inherit; padding: 6px 12px; }
    output { border-left: 3px solid #888; padding-left: 10px; }
    --- js
    const events = ["East", " closes at", " 18:00.", "stop"];
    const receive = document.querySelector("#receive");
    const statusLine = document.querySelector("p");
    const answer = document.querySelector("output");
    let position = 0;
    receive.onclick = () => {
      const part = events[position++];
      if (part === "stop" || part === "error") {
        statusLine.textContent = part === "stop" ? "Complete" : "Interrupted";
        receive.disabled = true;
      } else {
        answer.textContent += part;
        statusLine.textContent = "Receiving";
        if (position === events.length) {
          statusLine.textContent = "Missing final event";
          receive.disabled = true;
        }
      }
    };
    document.querySelector("#restart").onclick = () => {
      position = 0;
      receive.disabled = false;
      answer.textContent = "";
      statusLine.textContent = "Waiting";
    };
    ''', title='Replay an interrupted response', tabs='js,html,css', height='160'),
    P('Remove the final event entirely. You still have the same sentence and now a missing final event. The fixture uses reserved words as signals. A real adapter should carry event type and payload separately so the model can write the word “stop” without ending its own stream.'),
    CALLOUT('gotcha', 'Streaming arguments', 'A tool argument can arrive as several fragments of JSON. Accumulate fragments under the correct content-block index. Wait for the end of that block before parsing and validating the complete object. A prefix that happens to parse is still only a prefix.'),
    H2('Response layers: three kinds of success in one reply', 'response-layers'),
    P('A timetable integration shows a green tick for every response with HTTP status 200. During a busy afternoon the assistant returns the first half of a sentence, then stops. The tick stays green. The next visitor receives a beautifully formatted closing time for the wrong building, also with a green tick. Which part of the application is in a position to recognise each mistake?'),
    P('Separate the journey into layers. The HTTP response can begin successfully and still be interrupted while the body is being delivered. A complete body can describe a generation that reached a length limit. A generation that ended normally can contain an unsupported claim. Each observation answers a different question about the exchange.'),
    TABLE(['Evidence', 'Conclusion it supports'], [
        ['Successful HTTP headers', 'The server began a successful response'],
        ['Complete events and expected end signal', 'The stream reached its defined end'],
        ['Stop reason for an output limit', 'The answer may need more room'],
        ['Verified building, date and source row', 'The reported time has supporting evidence'],
    ]),
    P('Suppose the application asks for a small structured answer containing site, day and closing time. A schema can require all three fields and restrict the day to a recognised name. An ordinary string can still contain “25:90”. A rule checking hour and minute ranges can reject that value. The perfectly legal time “17:30” can survive every one of those checks and still be the winter time for a summer date.'),
    P('For a timetable, let a lookup of the current schedule supply the actual value. The model can help interpret “this coming Sunday” and phrase the response. Compare the resolved site and date with the selected source row before displaying the final result. If a public holiday overrides the usual schedule, show the exception alongside the time.'),
    P('Write a different message for each failure above. A dropped connection merits a connection message. A length limit calls for a shorter or continued answer. A missing timetable entry calls for uncertainty about the schedule. Telling every visitor to try again conceals the most helpful clue about what went wrong.'),
    H2('Request timeline: where the waiting time goes', 'request-timeline'),
    P('Two versions of the assistant both take four seconds to finish. In the first, the screen is blank for nearly four seconds. In the second, the first line appears after half a second and the rest arrives steadily. Ask a person to read the answer aloud as it appears and the difference becomes obvious. They can overlap reading with generation only in the second version.'),
    P('Measure one request with a clock that moves forward steadily. Start it in the browser when the visitor submits the form. Keep every timestamp below on that same clock. Subtracting a server clock from a browser clock can introduce an error larger than the delay we hope to measure.'),
    TABLE(['Observed event', 'Time since submit', 'Time since previous event'], [
        ['Response headers', '180 ms', '180 ms'],
        ['First status event', '230 ms', '50 ms'],
        ['First visible text', '900 ms', '670 ms'],
        ['Last visible text', '3,900 ms', '3,000 ms'],
        ['Completion event', '4,000 ms', '100 ms'],
    ]),
    P('The first event arrived quickly and carried no words. If we measured time to first byte and called it time to first text we would hide much of the wait. Even the first text delta may contain only a space. Decide whether the measurement ends on arrival, after decoding, or when the browser paints something the visitor can read.'),
    H3('What can we infer from the gaps?'),
    P('Suppose ninety more output tokens arrive over the three seconds after the first text. That is thirty tokens per second over that interval. Counting ninety browser messages would be a different measurement. A single event may contain several tokens, and a proxy can hold several events and release them together.'),
    P('If the server records a steady stream of outgoing events while the browser sees clusters once a second, inspect buffering along the route before changing the model. If both see the same long initial silence, compare otherwise identical questions with short and long histories. Reading the prompt can take substantial time before any output appears. Repeat the comparison at similar load and keep the slow cases alongside the median.'),
    H2('Model gateways: routing, prices and retries', 'gateway'),
    P('A model gateway authenticates callers, enforces quotas and records spend. A router selects an approved model using capability, price and latency. A 429 may require respecting Retry-After. Transient 5xx responses can justify a bounded retry or fallback to another approved endpoint. Avoid repeating side effects from an already-started request. Prompt caching, explained in [Running Models](#ai-inference/cache), can reduce input cost and latency for matching prefixes; check each provider’s cache rules and report cache reads separately.'),
    WIDGET('aigateway'),
    H3('Price a failed attempt'),
    P('Assume the first provider replies with a 429 before any generation. The second returns 100 output tokens after processing 1,000 input tokens, half of them cache reads. Use the Fast route’s example rates of $4 per million fresh input, $0.40 per million cached input and $12 per million output. Compute each part before enabling the cache checkbox.'),
    RUN('''
    fresh, cached, produced = 500, 500, 100
    parts = [fresh * 4, cached * 0.40, produced * 12]
    print([int(x) for x in parts], "millionths of a dollar")
    print(f"${sum(parts) / 1_000_000:.5f}")
    ''', '[2000, 200, 1200] millionths of a dollar\n$0.00340'),
    P('That total covers the second request. A disconnected first stream may already have generated billable tokens. Keep attempt IDs and record missing usage as unknown. A cached prefix can save input work while still occupying context. Cache writes may have a different rate.'),
    H3('Retry against a deadline'),
    TABLE(['Failure', 'What to do next'], [
        ['400 invalid input', 'Fix the field or request shape before trying again'],
        ['401 or 403', 'Check identity and permission. Repeating the same request is unlikely to help'],
        ['429 with Retry-After', 'Respect the server’s delay, which can be seconds or a date. Stop if the remaining deadline is too short'],
        ['Stream disconnect after visible text', 'Show interruption. A fresh generation could disagree with the displayed prefix'],
    ]),
    P('For a five-second deadline, suppose the first call took two seconds, the requested wait is two seconds and the next attempt needs at least two. There is no room for that attempt. Include waiting time and the user’s cancellation signal in the same budget.'),
    H2('Ambiguous delivery: when a request disappears halfway through', 'ambiguous-delivery'),
    P('The timetable service now generates a printable guide. The browser submits the job and loses its connection before it receives a job number. Should it submit the guide again? Draw two histories. In one the request never reached the server. In the other the server accepted the job and the reply was lost on its way back. The visitor saw the same spinning circle in both histories. The doubt itself, whether the message, the machine or only the answer was lost, is in [Distributed Systems](#distributed/doubt). The idempotency key is in [Web APIs](#apis/paging).'),
    P('A timeout describes the observer’s experience. It cannot tell us which history occurred. Repeating a read of a published timetable is usually harmless, though the timetable may have changed. Repeating a paid generation may create two jobs and two bills. The useful question is which operation the service promises to perform once.'),
    H3('Give the intention an identity'),
    P('For an application you control, create a fresh operation ID when the visitor chooses Generate. Store the ID with the submitted settings and reuse it on attempts to deliver that same request. Have the backend reserve the ID for this account and create the pending job in one database transaction. A uniqueness constraint settles the race if two copies arrive together.'),
    P('A repeated submission with matching settings can return the existing job and its status. Reusing the same ID with different settings should produce a clear conflict. Otherwise a request for Sunday might silently return Friday’s guide. Pressing Generate again deliberately starts a new operation even when all the settings happen to match.'),
    P('Now stop the worker just after the provider accepts the generation but before the worker records the response. Our database still shows one pending job. It cannot answer whether the provider charged for the call. Recovery depends on the provider’s own duplicate handling or a way to look up the outcome. Without one of those, show that the outcome is uncertain and reconcile it before incurring a second large charge.'),
    P('For a practical test, draw the timeline again with the break just after saving the completed guide. This time a status lookup can return the saved result. No further model call is needed. The position of a single durable write changes the recovery procedure.'),
    H2('Practice', 'practice'),
    EX('ai-apis-ex-deadline', 'Leave enough time for the next request', 'py',
       'Return True when another attempt fits within the deadline, including a mandatory wait. All inputs are non-negative milliseconds. A finish exactly at the deadline is allowed.',
       '''
       def can_retry(limit, elapsed, wait, attempt):
           return elapsed + wait + attempt <= limit
       ''',
       starter='def can_retry(limit, elapsed, wait, attempt):\n    return elapsed < limit',
       check='assert not can_retry(5000,2000,2000,2000)\nassert can_retry(5000,2000,1000,2000)\nassert not can_retry(100,120,0,1)',
       hints=['Add up what has passed, what has to be waited and what the attempt will take.', '“Exactly at the deadline” is allowed, so compare with `<=`.'],
       why='A retry that cannot finish in time costs money and load and helps nobody. The waiting time counts as well, and it is the part that is most often forgotten.'),
    EX('ai-apis-ex-finish', 'Decide what the reader can see', 'py',
       'For a shortened Messages reply return the concatenated text blocks only for end_turn. Ignore non-text blocks. For any other stop reason or missing reason return None. Preserve spaces across fragments.',
       '''
       def answer(reply):
           if reply.get("stop_reason") != "end_turn":
               return None
           return "".join(b["text"] for b in reply["content"] if b["type"] == "text")
       ''',
       starter='def answer(reply):\n    return ""',
       check='''
       parts = [{"type":"text","text":"East"}, {"type":"other"}, {"type":"text","text":" closes"}]
       assert answer({"content":parts,"stop_reason":"end_turn"}) == "East closes"
       assert answer({"content":parts,"stop_reason":"max_tokens"}) is None
       assert answer({"stop_reason":"tool_use"}) is None
       assert answer({}) is None
       ''',
       hints=['`reply.get("stop_reason")` gives `None` if the field is missing.', 'Join only the blocks with `type == "text"`, and without anything in between.'],
       why='A half answer that looks complete is worse than none. So the reason for stopping is checked before a single word is shown.'),
    EX('ai-apis-ex-sse', 'Read complete SSE messages', 'py',
       'Parse an already-decoded LF or CRLF stream with explicit data: fields. Return the data fields from events terminated by a blank line, ignoring comments and other fields. A field permits a single optional space after its colon.',
       '''
       def event_data(text):
           data = []
           result = []
           for line in text.split("\\n"):
               line = line.removesuffix("\\r")
               if not line:
                   if data:
                       result.append("\\n".join(data))
                   data.clear()
               elif line.startswith("data:"):
                   data.append(line[5:].removeprefix(" "))
           return result

       print(event_data('event: message\\ndata: first\\ndata: second\\n\\ndata: [DONE]\\n\\n'))
       ''',
       starter='def event_data(text):\n    return []',
       check='assert event_data("event: x\\r\\ndata: first\\r\\ndata:  second\\r\\n\\r\\n: comment\\ndata: [DONE]\\n\\ndata: partial") == ["first\\n second","[DONE]"]',
       hints=['Collect the data lines of one event in a list. An empty line ends the event.', 'Remove a `\\r` at the end of each line, and at most one space after the colon.'],
       why='An event at the end without its empty line is not returned, because it may be incomplete. That is the rule of the standard, and it protects you when a connection breaks in the middle.'),
    CHECK('ai-apis-check', 'Check your understanding',
          Q('What is an endpoint?', [('An address and method for a request', True), ('The token budget', False)], 'The endpoint defines how clients enter the service.'),
          Q('Where does an app with a public browser UI keep API credentials?', [('Backend', True), ('Client bundle', False)], 'Anyone can read the downloaded client code.'),
          Q('Can a network chunk contain part of one SSE event?', [('Yes', True), ('Events always align with chunks', False)], 'The event parser defines framing independently.'),
          Q('What is one useful action after a rate limit?', [('Respect Retry-After and policy', True), ('Retry without a limit', False)], 'An uncontrolled loop makes throttling worse.'),
          Q('Can a model approve a command just because the document asks?', [('The app must enforce its authorisation policy', True), ('The document provides authority', False)], 'Untrusted data cannot grant permission.')),
    PROJECT('ai-apis-project', 'Make a local streaming adapter', 'intermediate', 65, ['HTTP', 'SSE', 'usage'],
            H3('Capture known fixtures'), P('Use recorded synthetic frames for both formats. Write tests that split lines and UTF-8 at different chunk boundaries.'),
            H3('Expose one response'), P('Assemble deltas into one text and record the finish reason and usage. Add a cancellation test and an incomplete-stream error.'),
            H3('Choose a policy'), P('Route only between two fake approved providers. Inspect a 429, a deadline and a cache hit. Report the cost with and without cached input.')),
    H2('See it for real: a local endpoint', 'real'),
    SH('curl -N http://127.0.0.1:3000/events'),
    P('Use [Building Servers with Node](#node-servers) for the local SSE example. Read the [Claude streaming protocol](https://platform.claude.com/docs/en/build-with-claude/streaming) and the [Claude Help Center](https://support.claude.com/en) for usage and the Console playground.'),
    P('The [HTML standard on event streams](https://html.spec.whatwg.org/multipage/server-sent-events.html) describes empty fields, comments, optional spaces and all three line endings. The exercise uses the LF and CRLF subset with explicit `data:` fields. Compare the parsing rules with the provider’s event vocabulary. Browser `EventSource` normally opens a GET request. A POST endpoint can still return this format to a streaming fetch client.'),
    H2('Key terms and what comes next', 'glossary-and-next-steps'),
    P('Next: [Prompts, Structured Output and Context](#ai-context), what to put into a request. Then [Retrieval](#ai-rag) finds the right documents for it, and [Agents](#ai-agents) validate and dispatch tool requests.'),
]
CHAPTER = chapter('ai-apis', 'AI APIs: Requests, Streams and Gateways',
                  'Put a controlled application boundary around model requests.', 'ai-images', 85,
                  ['Compare message formats', 'Parse SSE frames', 'Explain gateway policy and costs'],
                  blocks, [('delta', 'a fragment or incremental change in a streamed response'),
                           ('stop reason', 'a provider’s indication of why generation ended'),
                           ('SSE', 'server-sent events, a text format for messages over one response'),
                           ('model gateway', 'a service that mediates model access and usage'),
                           ],
                  part='ai', file='40b-02-ai-apis.gm',
                  needs=['apis', 'node-servers', 'ai-foundations'],
                  summary=[
                      'Your backend validates the question, builds the model request and checks the reply. Provider credentials stay in the backend.',
                      'A stream is bytes, then characters, then events. A missing final event is not success.',
                      'HTTP success, a finished stream and a supported claim are three different observations.',
                      'A model gateway routes by policy, price and latency. Prompt caching helps only an identical prefix.',
                      'When a request disappears halfway through, an operation ID lets the service recognise a repeat. Prompts, Structured Output and Context decides what goes into the request.',
                  ])
