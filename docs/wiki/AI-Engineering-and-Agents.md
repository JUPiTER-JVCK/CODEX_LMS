# AI Engineering and Agents

Follow the four AI chapters in the [curriculum map](Curriculum-and-Book-Map.md). Use each chapter and its glossary section to review these concepts.

| Chapter | Concepts |
| --- | --- |
| AI Foundations | Tokens, context window, weights, inference, open weights, GGUF, quantisation, prompt templates |
| AI APIs | Requests, responses, streaming, event stream, gateways, router, rate limit, Retry-After |
| AI Agents | Tool calls, tool schemas, dispatch, permissions, sandbox, memory, hooks, MCP, skills |
| AI Systems | SDK, agent harness, orchestration, workers, A2A, observability, telemetry, evaluation |

Use the local GGUF exercise to inspect metadata. To try a runtime, install Ollama, choose a model whose license and size suit your machine, and replace `MODEL` in `ollama run MODEL` with its name. Use `ollama list` to confirm the installed model. Use the chapter's local endpoint exercise before connecting a remote API. Keep credentials in the local environment and use sample inputs for evaluation.

The [Claude Help Center](https://support.claude.com/en/) complements the book. Start with its guidance on context and files, then read about tools and connectors, and finish with data and privacy settings before enabling access to real work.
