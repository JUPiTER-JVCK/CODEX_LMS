# AI Engineering and Agents

Follow the thirteen AI chapters in the [curriculum map](Curriculum-and-Book-Map.md). Use each chapter and its glossary section to review these concepts.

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
| Attacking and Defending AI Systems | Prompt injection, lethal trifecta, exfiltration, least privilege, red team |

## Experiments to try offline

1. In `#ai-foundations`, train the word predictor on three sentences. Make it produce a fourth, then compare its one-word memory with the attention matrix in `#ai-transformer`. Back in `#ai-foundations`, keep the draw fixed while varying the sampling temperature.
2. In `#ai-transformer`, let BitGPT continue a sentence about networks. It is a small language model that was trained on this book and runs in the page. Click a token and read which earlier tokens it looked at.
3. In `#ai-apis`, advance through the bytes of “café”. Interrupt the response after its last word and check when the display can claim completion.
4. In `#ai-rag`, change the length of the pieces and watch which questions lose their answer.
5. In `#ai-agents`, deliver the West reply twice before East replies. Track the call IDs and explain why a correct total can still hide a location error.
6. In `#ai-security`, hide an instruction in a document, then switch the defences on one at a time.
7. In `#ai-evals`, grade the same recorded trials under two passing rules. Then use the grader experiment to distinguish an incomplete lookup from an incorrect count.

Use the local GGUF exercise to inspect metadata. To try a runtime, install Ollama, choose a model whose license and size suit your machine, and replace `MODEL` in `ollama run MODEL` with its name. Use `ollama list` to confirm the installed model. Use the chapter's local endpoint exercise before connecting a remote API. Keep credentials in the local environment and use sample inputs for evaluation.

The project `#pr-agent` puts these chapters to work: an assistant that runs entirely on your computer, reads your notes and asks before it changes anything.

The [Claude Help Center](https://support.claude.com/en/) complements the book. Start with its guidance on context and files, then read about tools and connectors, and finish with data and privacy settings before enabling access to real work.
