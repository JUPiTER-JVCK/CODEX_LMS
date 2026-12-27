# AI Engineering and Agents

Follow the fourteen AI chapters in the [curriculum map](Curriculum-and-Book-Map.md). Use each chapter and its glossary section to review these concepts.

| Chapter | Concepts |
| --- | --- |
| AI Foundations | Tokens, context window, weights, inference, open weights, chat template, embedding, softmax, temperature, beam search, retrieval-augmented generation |
| Inside a Transformer | Query, key, value, attention, heads, position, residual, logits, perplexity |
| Training and Fine-Tuning | Pretraining, LoRA, preference, distillation, overfitting |
| Running Models | Prefill, decode, KV cache, quantisation, GGUF, speculative decoding, batching |
| Images from Noise | Diffusion, noise, guidance, latent |
| AI APIs | Requests, responses, streaming, event stream, gateways, router, rate limit, Retry-After |
| Prompts, Structured Output and Context | Examples, schema, context budget, compaction, regression |
| Retrieval | Chunks, embeddings, BM25, hybrid search, reranker, recall, citation |
| AI Agents | Tool calls, tool schemas, dispatch, permissions, sandbox, memory, hooks, MCP, skills |
| MCP | Tools, resources, prompts, JSON-RPC, stateless, elicitation |
| AI Systems | SDK, agent harness, orchestration, workers, A2A, observability, telemetry, evaluation |
| Evaluating AI | Held-out set, interval, paired comparison, repeated trials, judge, grader, contamination, cost |
| Microsoft Foundry | Catalogue, deployment, token, system message, pass mark |
| Attacking and Defending AI Systems | Prompt injection, lethal trifecta, exfiltration, least privilege, red team |

## Experiments to try offline

1. In `#ai-foundations`, train the word predictor on the sentences in the lab. Follow `kite → flies → over` and pick `sea`, then compare that one-word memory with the attention matrix in `#ai-transformer`. Back in `#ai-foundations`, keep the draw fixed while varying the sampling temperature.
2. In `#ai-transformer`, let BitGPT continue a sentence about networks. It is a small language model that was trained on this book and runs in the page. Click a token and read which earlier tokens it looked at.
3. In `#ai-apis`, advance through the bytes of “café” until the event can be dispatched. Then stop a streamed reply after its finish reason and compare that marker with the last text fragment.
4. In `#ai-rag`, change how the document is cut into pieces and watch when a cut splits an answer.
5. In `#ai-agents`, deliver call c8 twice, then c9, and watch that the display still waits for East. A correct total can still hide a location error.
6. In `#ai-security`, start with no defence and watch the assistant read a stranger’s mail. Then switch the defences on and see which attacks still work.
7. In `#ai-evals`, grade the same recorded trials under two passing rules. Then use the grader experiment to distinguish a right count with a missing lookup from a wrong count.

Use the GGUF exercise in Running Models to read a file header. To try a runtime, follow that chapter’s Ollama commands: `ollama list` shows the models already on the disk, and `ollama run` starts one. Use the chapter’s local endpoint before connecting a remote API. Keep credentials in the local environment and use sample inputs for evaluation.

The project `#pr-agent` puts these chapters to work: an assistant that runs entirely on your computer, reads your notes and asks before it changes anything.

The [Claude Help Center](https://support.claude.com/en/) complements the book. Start with its guidance on context and files, then read about tools and connectors, and finish with data and privacy settings before enabling access to real work.
