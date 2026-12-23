# Sceptic, group O

Report of the agent that tried to refute these proposals (Tasks 1.2 and 1.3). What the blueprint says wins.

**Chapters:** ai-foundations, ai-transformer, ai-inference, ai-rag, ai-systems, ai-evals, ai-agents, ai-mcp

**Tested:**

- O1 C12. O2 C13 with `replay` staying. O3 `ai-agents/mcp` shrinks, home `ai-mcp`. O4 The two merges inside `ai-systems`. O5 `ai-foundations/real` with `ai-inference/real`. O6 Six chapters of this part take 30 to 40 minutes by the formula: `ai-train`, `ai-images`, `ai-context`, `ai-mcp`, `ai-evals`, `ai-security`. After O1 to O3, would merging any two of them help the student, or are they right as they are?

**Result:**

**O1** CHANGE. C12's four moves stand; three details change.
- `attention` merges into the existing `ai-transformer/attention`: plain redirect, no new ID.
- Lab `aigguf` goes to the ledger as merged with `ai-inference/fit`. `llmfit`'s 8-billion model uses the same cache formula (32 layers, 8 heads, width 128, 2 bytes). The `per_token` program stays.
- `retrieval`'s failure table becomes a column "Controlled experiment" in `ai-rag/answer`, whose rows match.

Minutes: about 69, 84, 75, 77.
Not listed:
- `contextual-meaning`'s last paragraph repeats the locked box "Attention is not an explanation".
- `sampling`'s "The last position" loses its diagram.
- `aiinf-check` gains two questions (`changed`).

**O2** CHANGE. C13 with `replay` staying, as U17 has it. Two corrections:
- The term `grader` stays in `ai-systems`: `replay` defines it ("A **grader** inspects evidence against a rule").
- `trials` ends with links to "Building effective agents" and the OpenTelemetry trace guide. Both go to `ai-systems/real`.

Minutes: `ai-systems` about 59, `ai-evals` about 64.
Not listed, a contradiction: `ai-evals/define` says "judge the **result** and not the path", but `grader` wants "a right count with a missing lookup" to fail. Both are right. One sentence must say that a missing lookup is missing evidence, not a wrong path.

**O3** CHANGE. Home `ai-mcp`. "Trace a call across two protocols" goes to `messages`, `ai-agents-ex-rpc` to `practice`. The one-line `tools/list` program goes to the ledger as merged with `by-hand`.
`ai-agents/mcp` keeps "MCP supplies connections and operations; skills explain which steps to take", one sentence on host, client and server, and the link. Then title, goal, term and the question "Where does MCP fit?" stay true and unchanged, against U17.
Minutes: about 70 and 54.
Not listed: the exercise's requests carry no version, but `messages` says "Each request carries its version". Its prompt must say the fixture omits it.

**O4** CHANGE. Only the first merge.
- **Critical path, KEEP:** the drawing, the 60 ms of slack and "leaves the number of model tokens unchanged" go to `critical-path`; the tip stays. U17 places the drawing in both sections; `critical-path` is right. The serial/parallel program is merged: lab `aiorch` and `elapsed` cover it.
- **Spans, REJECT:** `read-a-trace-like-a-receipt` repeats one sentence ("Summing every duration counts overlapping work…"), which rule 3 allows. Its table on what to record is unique. A link to `trace-accounting` is enough.

Not listed: "In the example above" there means the moved drawing. It still stands above.

**O5** CHANGE. Do it with O1, not alone: the project needing "a model already installed" leaves with C12. `ollama list`, the runtime names and "Model families use different prompt templates and terms" go to `ai-inference/real`, after the installation. The two Claude links have nothing to do with local runtimes and go to `ai-foundations/reading`.
Not listed:
- A redirect `ai-foundations/real` to `ai-inference/real`, because the ID exists in both chapters.
- `llama-cli --help` works for nobody: no chapter installs llama.cpp. Mark the command as optional.
- `ai-foundations` then has no "See it for real"; `reading` closes it.

**O6** REJECT any merge. O2 and O3 lift `ai-evals` (about 64) and `ai-mcp` (about 54) over 45. Record `ai-context` (42), `ai-train` (38), `ai-security` (38) and `ai-images` (32) as exceptions to rule 6.
- The formula leaves out projects: 60, 120 and 90 minutes for the first three. Only `ai-images` has none.
- `ai-context` with `ai-rag`: `ai-rag/need` says many readers need no search, but all need prompts.
- `ai-evals` with `ai-security`: "So far your users meant well" marks a change of subject.
- `ai-train` and `ai-images` share no explanation with a neighbour.

Each merge would cost a chapter ID, redirects and renumbering.
