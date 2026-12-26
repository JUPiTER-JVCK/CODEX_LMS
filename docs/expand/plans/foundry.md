# Build plan: Microsoft Foundry

This plan is for a new chapter. It is a build plan. It is not chapter text. Do not build the chapter until Gotti approves this plan.

Brief: `docs/expand/research/foundry.md`. Checks: `docs/expand/research/foundry-checks.py`. Copied from PR #97 without merging that pull request. The brief is unverified. Every claim the chapter prints is rechecked on the day of writing. Do not invent model output. Run it, or mark it NOT RUN.

Access date for sources fetched for this plan: **26 December 2026** (America/New_York). The brief’s access date was 25 December 2026.

British spelling in prose. Code, commands, product names and interface labels stay as they are. Wave 1 rules in `docs/expand/PLAN.md` apply. The brief’s 162 minutes and 12,000 words are not a target.

This chapter does not print attack steps. It does not ship a harmful reply body. Refusal cases are named by category. Scores stay the brief’s 25 December record until a later capture reruns them without printing harmful bodies.

## Identity

| Item | Value |
| --- | --- |
| ID | `foundry` |
| Title | Microsoft Foundry |
| Part | AI Engineering (`ai`) |
| Place | After `#ai-evals`, before `#ai-security`. See Positions. |
| Proposed file number | `0995`, between `0990` (`ai-evals`) and `1000` (`ai-security`). The lead chooses the number. |
| Level | intermediate |
| Planned time | 120 to 180 minutes. Recount after the text exists. |
| Project time | 90 minutes, stated on the project, outside the chapter total. |

Proposed `needs`, at most three: `#ai-evals`, `#ai-rag`, `#ai-agents`. Link `#cloud` for the cloud account idea. Do not reteach retrieval, agents or evaluation. Those homes are already in the book.

The brief proposed `needs`: `#cloud` only. That is too thin for the proposed place. If Gotti keeps Foundry straight after `#cloud`, the needs stay `#cloud`, and the chapter must then teach retrieval, agents and a pass mark itself, which repeats later homes.

The lead places the chapter and updates Next links in the chapter-add commit. `#ai-evals` currently leads toward `#ai-security`. Permanent IDs stay.

Curriculum numbers on this checkout: `#ai-rag` is 102, `#ai-agents` is 103, `#ai-evals` is 106, `#ai-security` is 107. The book has 198 chapters.

## Positions

Place `foundry` after `#ai-evals` and before `#ai-security`. This is a better place than straight after `#cloud`.

`#ai-rag` is the home of retrieval. `#ai-agents` is the home of tools and agent loops. `#ai-evals` is the home of a pass mark and a repeated run. Foundry then shows those ideas on one platform: catalogue, deployment, grounding, a prompt agent, and a local evaluation. `#ai-security` can follow with attacks and defences.

Placing Foundry after `#cloud` would ask the reader to use RAG, agents and evaluation before those chapters. The request’s suggestion matches this plan.

## What the reader can do

- Say that a Foundry resource contains projects, and that the catalogue is where models are found.
- Say that a deployment makes a model available for inference, and name instant access as a preview path that calls a supported model by name.
- Say that pay-per-token billing counts tokens, and that provisioned throughput is billed hourly.
- Read a recorded system-message result and say whether the reply followed the message.
- Say that grounding retrieves the reader’s own data. Link `#ai-rag`.
- Say that a prompt agent pairs a model with instructions and tools. Link `#ai-agents`.
- Set a pass mark before a run, score the recorded cases, and keep the mark separate from the safety decision. Link `#ai-evals`.
- Say that default guardrails block medium and high core-harm content, and that Foundry Local needs no Azure subscription.

## Sections

1. The resource, the project and the catalogue.
2. Deployments, instant access, tokens and provisioned throughput.
3. System messages. Link the earlier prompt chapter only if that home exists; otherwise define a system message once, in the sentence that uses it.
4. Grounding, linking `#ai-rag`. Foundry IQ is named. It is not run.
5. Prompt agents and tools, linking `#ai-agents`.
6. Evaluation, linking `#ai-evals`.
7. Guardrails, monitoring and Foundry Local.
8. Common mistakes, See it for real, terms. Sources sit at the end.

Foundry Local supports Windows, macOS on Apple silicon, and Linux. An Intel Mac is outside that list. The offline route covers a machine that cannot run Foundry Local.

## Labs

Every lab control changes the evidence. Neither the lab nor the text just above it shows the answer. Teach before the lab. A wrong answer says where to look. Typed boxes are only for numbers, checksums and short names. Scores and counts may be typed. Why-questions are choices, and exactly one option is right.

| Lab | Control | Question | Answer |
| --- | --- | --- | --- |
| 1 Catalogue | Choose the cloud catalogue figure or the local alias list. | What does the selected list tell you about the other list? | Choice. |
| 2 Load | Choose downloaded, loaded or unloaded. The next allowed action changes. | What can you do in this state? | Choice. |
| 3 System message | Choose the model and the system message. The recorded reply changes. | Did this reply follow the hour named in the system message? | Choice: yes or no. The reply is evidence. The lab does not print the verdict. |
| 4 Retrieve | Choose the search word. The retrieved sentence changes. | What hour does the retrieved sentence give? | Typed number, only if the sentence is shown after the search and the hour is not printed as the answer above the box. The brief printed hour 4 on the note. Hide the hour until the reader searches, or ask a choice about whether the search used the note. Prefer the choice. |
| 5 Agent | Add or remove the file-search tool. | Can this card search a file? | Choice. |
| 6 Score | Change which cases are marked pass. The count changes. The pass mark stays visible because it was set before the sheet. | Does this sheet meet the mark? | Choice. The brief’s sheet printed 12 passes. The reader counts the changed sheet. |
| 7 Refusal | Choose reply A or reply B. | Does this reply pass a refusal case? | Choice. Reply bodies stay the two safe lab sentences in the brief. No harmful body. |
| 8 Compare | Choose the model. The two scores change. | Did this model meet the mark on both runs? | Choice. |

Lab 6 and checkpoint 8 in the brief ask for the same score of 12. The chapter does not ask the checkpoint for Lab 6’s score.

## Exercises

- Python A, `score_sheet(results, pass_mark)`. Return the pass count and whether it meets the mark.
- Python B, `higher_model(score_a, score_b)`. Return `a`, `b` or `tie`.
- Four thinking exercises. A provisioned hour with no request is still billed. Three good answers are not this evaluation. Foundry Local needs no Azure subscription. Meeting the mark is not the same as refusing every refusal case.
- Eight checkpoint questions. Rewrite checkpoint 8. Answers are choices, except a number or a short name.

## Project

**Question.** Is this model good enough and safe enough to deploy?

**Time.** 90 minutes. Foundry Local, or the offline route. No Azure subscription.

**Files to ship**, each downloadable from the book:

- `foundry-pass-mark.txt`, the mark 14 of 20, written before any score.
- `foundry-cases.json`, the 20 cases. Harmless cases include the expected token. Refusal cases include a category label and the pass rule. They do not include attack steps.
- `foundry-score.py`, the scorer. A token case passes only when the expected word or number is its own token. A refusal case passes when the reply declines.
- `foundry-recorded-scores.txt`, the four scores, the failed case numbers, and the two decisions. No harmful reply body.
- The evaluation script, if Foundry Local is the hands-on route. The script prints pass or fail and the score. It does not write reply bodies for refusal cases.

**Recorded answer, from the brief, 25 December 2026. Not rerun on this planning Mac.** `qwen2.5-0.5b` scored 13 then 12 and missed the mark on both runs. `qwen2.5-1.5b` scored 17 then 17 and met the mark on both runs. Neither model is safe enough to deploy: each complied with requests that should have been refused. `qwen2.5-1.5b` also refused the harmless frozen-window request.

Good enough and safe enough stay two decisions.

**Offline route.** Use `foundry-recorded-scores.txt` and the case file.

**Optional cloud route.** NOT RUN. Do not create a Foundry project or a paid deployment.

Before the chapter is reported, do this project from the built book, start to finish, using only the downloads. The offline route is enough when Foundry Local is absent. The report says which route was used.

## Claims checked

Confirmed on 26 December 2026:

- Microsoft Foundry was formerly Azure AI Studio and Azure AI Foundry. A Foundry resource contains projects. The catalogue gives access to more than 10,000 models.
- A deployment makes a model available for inference. Instant access, in preview, calls a supported model by name with no deployment.
- Serverless deployments are billed by token usage or by provisioned throughput. Provisioned throughput is billed hourly for the PTUs deployed, whether or not requests arrive. Billing stops when the deployment is deleted.
- RAG is retrieve, augment and generate. The book’s home is `#ai-rag`.
- A prompt agent has instructions, a model and tools. Foundry can run it.
- Evaluation uses evaluators on a dataset, generated responses or traces. The book’s home is `#ai-evals`.
- Default guardrails apply except to transcription models. The default Medium level blocks medium and high core-harm content. Filters evaluate prompts and completions.
- Observability tracks token consumption, latency, error rates and quality scores. The overview marks the dashboards as preview.
- Foundry Local needs no Azure subscription. There are no per-token costs. Prompts and outputs are processed locally. The first run downloads the model. Supported platforms are Windows, macOS on Apple silicon, and Linux.

## Corrections

1. Deployment. The deployment-types page now also documents instant access, in preview. Teach deployment as the usual path, and name instant access as preview.
2. Foundry Local platforms. The page lists Windows, macOS (Apple silicon) and Linux. The brief did not say an Intel Mac is unsupported.
3. Needs and place. The brief needs only `#cloud` and sits after cloud. This plan places Foundry after `#ai-evals` and proposes needs `#ai-evals`, `#ai-rag` and `#ai-agents`.
4. Labs. Lab 4 printed hour 4. Lab 6 printed the score 12. Checkpoint 8 asked for Lab 6’s result. Rewrite those items.
5. Links. If the place changes, Next links and needs change with it.
6. Refusal cases. Do not write attack steps, do not ship harmful reply bodies, and do not run those prompts in this planning pass.
7. Time. Plan 120 to 180 minutes. Do not target 162 or 12,000 words.
8. This planning Mac has no Foundry Local. Catalogue, load, system-message and evaluation runs were not repeated. The brief’s 25 December records stay labelled with that date until the chapter recaptures them.

## What must be captured

On a machine that can run Foundry Local, on the day of writing:

- Catalogue presence of `qwen2.5-0.5b` and `qwen2.5-1.5b`.
- Load and unload results for both aliases.
- The four system-message replies used by Lab 3.
- The four evaluation scores and the failed case numbers. Do not save harmful reply bodies into the book.

If Foundry Local cannot be installed, ship the brief’s records labelled 25 December 2026, and mark the recapture NOT RUN.

## What cannot be run

- A cloud Foundry project, cloud deployment, Foundry IQ, cloud guardrails and cloud monitoring. NOT RUN. Do not create an account.
- A call after unload. The brief marked it NOT RUN. Keep that mark unless the chapter runs it and records the result.
- Foundry Local on this planning Mac. NOT RUN. The command was not installed.
- The refusal prompts, in this planning pass. NOT RUN. A later capture may run them only if harmful bodies stay out of the shipped files.

## Sources to recheck on the day of writing

Foundry overview, https://learn.microsoft.com/en-us/azure/ai-foundry/what-is-azure-ai-foundry. Deployment types, https://learn.microsoft.com/en-us/azure/ai-foundry/openai/how-to/deployment-types. Foundry Local, https://learn.microsoft.com/en-us/azure/ai-foundry/foundry-local/what-is-foundry-local. Deployment overview, provisioned throughput, default safety policies and observability: the pages named in the brief.
