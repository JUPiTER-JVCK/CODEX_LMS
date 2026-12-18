from lib import *

blocks = [
    P('A browser sends a question to your backend. A handler validates it, assembles a model request and returns a bounded result or stream. The provider endpoint is one dependency behind that boundary.'),
    CALLOUT('warn', 'Keep provider credentials in the backend', 'Use scoped credentials from environment configuration or a Keychain on a local client. Keep them out of browser bundles, screenshots, prompts and trace payloads.'),
    TABLE(['Concern', 'Chat Completions', 'Anthropic Messages'], [
        ['Endpoint', 'POST /v1/chat/completions', 'POST /v1/messages'],
        ['Auth and version', 'Bearer token for the OpenAI-compatible API', 'x-api-key and anthropic-version for Anthropic'],
        ['Instructions', 'Message roles according to the model and provider', 'Top-level system; messages with user and assistant roles'],
        ['Stream', 'Choices deltas, finish_reason and commonly [DONE]', 'Typed events, content-block deltas, stop_reason and message_stop'],
        ['Tools', 'tool_calls and tool-role results', 'tool_use and tool_result content blocks'],
    ]),
    H2('Design the endpoint', 'endpoint'),
    P('A REST-style API uses HTTP methods and status codes at an endpoint. Your handler should bound body size, validate input and decide how to expose failures. A prompt contains roles or instruction layers, examples and current user data. Few-shot examples demonstrate the desired output. Treat documents and tool results as data; a prompt-injection attempt can try to change the task through text inside them. Use an independent permission check for any effects. See [Web APIs](#apis).'),
    H2('Assemble an event stream', 'streams'),
    P('An SSE response has Content-Type text/event-stream. Each event ends with a blank line. Join multiple data lines in an event with newline before parsing. Network chunks may split a line or a UTF-8 character. Decode incrementally, preserve incomplete input and act on the provider’s completion frame. Allow stream cancellation and close the upstream request when the client leaves.'),
    WIDGET('aissee'),
    RUN('''
    import json

    frames = ['data: {"delta":"Ready"}', 'data: {"delta":" now"}']
    chunks = [json.loads(frame.partition(":")[2])["delta"] for frame in frames]
    print("".join(chunks))
    '''),
    H2('Route by policy', 'gateway'),
    P('A model gateway authenticates callers, enforces quotas and records spend. A router selects an approved model using capability, price and latency. A 429 may require respecting Retry-After. Transient 5xx responses can justify a bounded retry or fallback to another approved endpoint. Avoid repeating side effects from an already-started request. Prompt caching can reduce input cost and latency for matching prefixes; check each provider’s cache rules and report cache reads separately.'),
    WIDGET('aigateway'),
    H2('Practice', 'practice'),
    EX('ai-apis-ex-sse', 'Read complete SSE messages', 'py',
       'Parse an already-decoded stream. Return the data fields from events terminated by a blank line, ignoring comments and other fields. A field permits a single optional space after its colon.',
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
       check='assert event_data("event: x\\r\\ndata: first\\r\\ndata:  second\\r\\n\\r\\n: comment\\ndata: [DONE]\\n\\ndata: partial") == ["first\\n second","[DONE]"]'),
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
    P('Use [Node.js](#node) for the local SSE example. Read the [Claude streaming protocol](https://platform.claude.com/docs/en/build-with-claude/streaming) and the [Claude Help Center](https://support.claude.com/en) for usage and the Console playground.'),
    H2('Glossary and next steps', 'glossary-and-next-steps'),
    P('Continue to [Agents](#ai-agents) to validate and dispatch tool requests.'),
]
CHAPTER = chapter('ai-apis', 'AI APIs: Requests, Streams and Gateways',
                  'Put a controlled application boundary around model requests.', 'ai-foundations', 75,
                  ['Compare message formats', 'Parse SSE frames', 'Explain gateway policy and costs'],
                  blocks, [('SSE', 'server-sent events, a text format for messages over one response'),
                           ('model gateway', 'a service that mediates model access and usage'),
                           ('prompt caching', 'reusing provider-side work for a matching prompt prefix')],
                  part='ai', file='40b-02-ai-apis.gm')
