# Research brief: Google Cloud

This file is a research brief for a later coding agent. It is not the finished chapter. The prose uses British spelling. The local service run marked **TESTED** was run on the research machine. No Google Cloud account was created. No payment details were entered. No paid resource was started. No key was written to a file.

Access date for sources fetched for this brief: **25 December 2026** (America/New_York).

This is a **new chapter**. `data/base/` has no `gcp.json`. The provider-neutral chapter is `#cloud`.

The reader’s machine is a Mac. The chapter and the project work with a local HTTP service that follows the Cloud Run port contract. A Google Cloud account is optional and was **NOT RUN**. Docker was **NOT RUN**: this machine reported that virtualization is not available. `gcloud` was not installed.

---

## 1. Goals, prerequisites and position in the book

### Position

The curriculum map has no Google Cloud chapter. `#cloud` is Cloud Computing, curriculum number 080. This chapter comes after `#cloud`.

Proposed `needs`: `#cloud`.

The reading-order number is a lead decision.

### After this chapter the reader can

- Say that a Cloud Run service listens on the port in `PORT`, and that the default is 8080.
- Say that the container must listen on `0.0.0.0`, and that `127.0.0.1` is the wrong bind address for Cloud Run.
- Say that a Cloud Run service scales to zero when no request is in flight, unless a minimum instance count is set.
- Say that an alerts-only budget sends email and does not cap spending.
- Give a service account only the roles it needs.
- Start a local service, request it, stop it, and check that the port, the process and the files are gone.
- Say which traces a local stop removes, and which Cloud Run traces were not checked.

### Before this chapter

`#cloud`. The offline route uses the recorded local run.

### What this chapter does not teach

It does not teach AWS, Microsoft Foundry or Cloudflare. It does not ask the reader to create an account. It does not deploy to Cloud Run.

---

## 2. What stays, what changes and what is new

This is a new chapter. There is no existing Google Cloud chapter to keep.

### New

- Cloud Run services, jobs, and the container port contract.
- Scale to zero and minimum instances.
- Service accounts and least privilege.
- Budgets: alerts-only budgets and spend-cap budgets.
- A local ship-and-remove project, with the Cloud Run deploy marked **NOT RUN**.
- Eight labs, two Python exercises, thinking exercises, checkpoint questions, and a 90-minute project with an offline route.

---

## 3. Section outline with the time budget

### Formula

Minutes = words / 200 + lines of code / 6 + 0.5 for each runnable example + 12 for a Python exercise + 5 for a terminal or thinking exercise + 1 for a checkpoint question + 5 for a lab. Command cards, pictures and the project count as 0.

### Mix

| Item | Count | Minutes |
| --- | ---: | ---: |
| Prose | 12,000 words | 12,000 / 200 = **60** |
| Code | 48 lines | 48 / 6 = **8** |
| Runnable examples | 4 | 4 × 0.5 = **2** |
| Labs | 8 | 8 × 5 = **40** |
| Python exercises | 2 | 2 × 12 = **24** |
| Terminal or thinking | 4 | 4 × 5 = **20** |
| Checkpoint questions | 8 | 8 × 1 = **8** |
| **Total** | | **162** |

**60 + 8 + 2 + 40 + 24 + 20 + 8 = 162 minutes.** The 12,000 words are the planned chapter. This brief is the research note the chapter is written from. Every lab named in the table is in section 5.

### Section budgets (must sum to 162)

| Section | Words | Code lines | Runnables | Labs | Py | Term | Q | Minutes |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Opening: a service that can be removed | 1,200 | 0 | 0 | 1 | 0 | 0 | 0 | 11.000 |
| Cloud Run services, jobs and instances | 1,500 | 0 | 0 | 1 | 0 | 0 | 0 | 12.500 |
| The port contract | 1,400 | 12 | 1 | 1 | 0 | 0 | 0 | 14.500 |
| Scale to zero and minimum instances | 1,200 | 0 | 0 | 1 | 0 | 0 | 0 | 11.000 |
| A local run of the same contract | 1,500 | 18 | 2 | 1 | 0 | 0 | 0 | 16.500 |
| Service accounts and least privilege | 1,300 | 6 | 0 | 1 | 0 | 0 | 0 | 12.500 |
| Budgets, and what an alert does not stop | 1,200 | 0 | 0 | 1 | 0 | 0 | 0 | 11.000 |
| Common mistakes, See it for real, terms | 700 | 0 | 0 | 0 | 0 | 0 | 0 | 3.500 |
| Practice | 2,000 | 12 | 1 | 1 | 2 | 4 | 8 | 69.500 |
| **Sum** | **12,000** | **48** | **4** | **8** | **2** | **4** | **8** | **162** |

Word check: 1200+1500+1400+1200+1500+1300+1200+700+2000 = 12,000. Line check: 12+18+6+12 = 48.

### Chapter shape

The shape in `docs/restructure/STYLE.md`. See it for real uses the local service. The project ships one local service and removes it.

---

## 4. Research notes per section, with sources

### Cloud Run

The Cloud Run overview, accessed 25 December 2026, says Cloud Run is a managed platform for running code, a function, or a container. A service responds to HTTP requests at a stable endpoint. A job runs to completion. A service can scale to zero: if there are no incoming requests, even the last instance is removed. Minimum instances keep instances active so the service does not scale to zero. Cloud Logging automatically ingests container logs. Every Cloud Run revision is linked to a service account. The container file system does not persist after the container shuts down. https://cloud.google.com/run/docs/overview/what-is-cloud-run

No Cloud Run service was deployed. **NOT RUN**.

### Port contract

The container contract page, accessed 25 December 2026, says the ingress container must listen for requests on `0.0.0.0` on the port to which requests are sent. It should not listen on `127.0.0.1`. By default, requests are sent to `8080`. Cloud Run injects the `PORT` environment variable. The table gives `PORT` the default `8080`. A job should not listen on a port or start a web server. https://docs.cloud.google.com/run/docs/container-contract

### Local test

The local-test page, accessed 25 December 2026, says a service can be tested locally with Docker, Cloud Code, or the Google Cloud CLI before it is deployed. The Docker example sets `PORT=8080` and runs the image. https://docs.cloud.google.com/run/docs/testing/local

**NOT RUN.** Docker could not start on the research machine. The earlier container attempt for the cloud chapter recorded `Virtualization is not available on this hardware.` `gcloud` was not installed, so `gcloud beta code dev` was **NOT RUN**.

### Local process run

**TESTED** on 25 December 2026. A Python HTTP service read `PORT` from the environment and listened on `127.0.0.1`. The project service used port `18090` and answered `shipped`. `curl` printed `shipped`. After the process was stopped, a request to port `18090` failed, the process was no longer running, and the service directory was removed. The recorded lines are:

- `response shipped`
- `nothing listening on 18090`
- `process stopped`
- `service directory removed`

This process listened on `127.0.0.1`. The Cloud Run contract asks for `0.0.0.0`. The local run proves the start, the answer and the removal on this machine. It does not prove a Cloud Run deploy.

A separate lab service can use another port and another body. The project port and the project body stay in the project.

### Service accounts

The service-account overview, accessed 25 December 2026, says to give a service account only the minimum permissions required. https://docs.cloud.google.com/iam/docs/service-account-overview

The service-account best practices page, accessed 25 December 2026, says some default service accounts might be granted the Editor role automatically, and that this grant is not essential for the services to work. It recommends the fewest permissions possible. https://docs.cloud.google.com/iam/docs/best-practices-service-accounts

No service account was created. **NOT RUN**.

### Budgets

The budgets page, accessed 25 December 2026, says an alerts-only budget tracks costs and sends email when a threshold is crossed. Setting an alerts-only budget doesn't automatically cap usage or spending. The alert does not prevent the use or billing of services when the amount is exceeded. Where the service supports it, a spend-cap budget can pause eligible usage. https://cloud.google.com/billing/docs/how-to/budgets

The spend-cap page says that when gross estimated usage exceeds the budget amount, usage of the specified services is paused for the rest of the budget period. https://cloud.google.com/billing/docs/how-to/budgets-spend-caps

The optional account route starts with a budget alert. That route was **NOT RUN**.

### What removal can leave behind

Stopping the local process removed the listener, the process and the directory used for that run. A Cloud Run deploy can also leave a service, a revision, a container image, log entries and a service account binding. Cloud Logging ingests container logs. Those records were not created, so their deletion was **NOT RUN**. The project answer for the local route is limited to the traces the local run created. The chapter must not say that a Cloud Run deploy was removed.

### What is simplified

The local service is one process. Cloud Run runs container instances, injects `PORT`, and can scale to zero. The chapter teaches the contract from the Google pages, and uses the local run for the start, the request and the clean-up check.

---

## 5. Analogy, pictures and lab specifications

### Main analogy

Shipping a service is opening a hatch on a stated port and answering callers. Removing it is closing the hatch, stopping the process, and checking that the doorway no longer answers. A budget alert is a letter that arrives after spending has moved. It is not the lock on the till.

### Pictures

Original drawings: a container listening on `0.0.0.0` and `PORT`; a service at zero instances beside a service held at one minimum instance; a checklist of process, port and directory. Do not copy the Google Cloud console.

### Accessibility rules for every lab

Offline. Keyboard. One column at about 390 px. Light and dark, state not by colour alone. Reduced motion: step buttons. Say when a result is the local process and when a sentence is from a Cloud Run page.

### Lab 1 — Read the port contract (investigation)

- **Teaches:** Cloud Run sends requests to `PORT`, and the default is 8080.
- **Reader controls:** open the contract sentences; set a pretend `PORT`; say which port the container must use.
- **On screen:** the chosen port and the bind address.
- **Rules:** default `PORT` is `8080`. The listen address is `0.0.0.0`. `127.0.0.1` fails the contract.
- **Failure to discover:** bind to `127.0.0.1` because the local test did that.
- **Sketch:** the contract card.
- **Simplified:** the quoted sentences. No container was started.

### Lab 2 — A lab service on another port (build)

- **Teaches:** a local service can follow `PORT`, answer, and then stop.
- **Reader controls:** start a lab service on port `18091` with body `lab-up`; request it; stop it.
- **On screen:** the body, then whether the port still answers.
- **Rules:** the lab body is `lab-up`. The lab port is `18091`. The project port and the project body are outside this lab.
- **Failure to discover:** leave the process running after the request.
- **Sketch:** start, request, stop.
- **Simplified:** one local process. This run was not the recorded project run.

### Lab 3 — Job or service (investigation)

- **Teaches:** a service listens for requests. A job runs to completion and should not start a web server.
- **Reader controls:** choose service or job; say whether a listener belongs.
- **On screen:** listen, or run and exit.
- **Rules:** the contract page says a job should not listen on a port. A service must listen.
- **Failure to discover:** give the job a port because the service has one.
- **Sketch:** two resource cards.
- **Simplified:** the two sentences from the contract page.

### Lab 4 — Scale to zero (adjust)

- **Teaches:** with no requests, Cloud Run removes the last instance unless a minimum is set.
- **Reader controls:** set minimum instances to 0 or 1; set request traffic to none or some.
- **On screen:** whether an instance remains.
- **Rules:** minimum 0 and no requests: the last instance is removed. Minimum 1: an instance stays. The overview page is the source. No service was deployed. **NOT RUN**.
- **Failure to discover:** assume a deployed service always keeps one instance.
- **Sketch:** instance count against traffic.
- **Simplified:** the overview sentences.

### Lab 5 — Bind address (adjust)

- **Teaches:** the contract listen address is `0.0.0.0`.
- **Reader controls:** choose `0.0.0.0` or `127.0.0.1`.
- **On screen:** whether the choice matches the contract.
- **Rules:** `0.0.0.0` matches. `127.0.0.1` is the address the contract says not to use. A local process may still have used `127.0.0.1`. The lab records that difference.
- **Failure to discover:** copy the local process bind address into a Cloud Run container.
- **Sketch:** two address cards.
- **Simplified:** the contract sentence.

### Lab 6 — Least privilege (investigation)

- **Teaches:** a service account should have only the roles the service needs.
- **Reader controls:** compare Editor on the project with one narrow role for the task.
- **On screen:** which grant is wider than the task.
- **Rules:** the best-practices page says a default service account might receive Editor, and that the grant is not essential. The overview says give the minimum permissions required.
- **Failure to discover:** keep Editor because the default might already have it.
- **Sketch:** two role cards.
- **Simplified:** no account was opened. **NOT RUN**.

### Lab 7 — What a budget alert does (investigation)

- **Teaches:** an alerts-only budget sends email. It does not cap spending.
- **Reader controls:** cross a pretend threshold; say whether usage stops.
- **On screen:** alert sent, usage still allowed.
- **Rules:** the budgets page says an alerts-only budget doesn't automatically cap usage or spending. A spend-cap budget, where supported, can pause eligible usage.
- **Failure to discover:** treat the alert email as a hard stop.
- **Sketch:** alert card and spend-cap card.
- **Simplified:** no billing account was opened. **NOT RUN**.

### Lab 8 — Remove a lab directory (build)

- **Teaches:** clean-up checks the directory as well as the process.
- **Reader controls:** create a lab directory `gcp-lab-scratch`, write one file, delete the directory, test that the path is gone.
- **On screen:** present or removed.
- **Rules:** after deletion, the path test fails. The project directory and the project port stay outside this lab.
- **Failure to discover:** stop the process and leave the files.
- **Sketch:** create, delete, test.
- **Simplified:** local files only.

---

## 6. Exercises and checkpoint questions with answers

### Python exercise A — Port from the environment

**Task.** `listen_port(environ)` returns the integer in `environ["PORT"]` when that key exists. Otherwise it returns `8080`.

**Starter.** Always return `8080`.

**Hint.** Cloud Run injects `PORT`. The default is 8080.

**Solution sketch.** If `PORT` is present, return `int` of that value. Otherwise return `8080`.

**Check values, written here and tested by the script.** `listen_port({})` is `8080`. `listen_port({"PORT": "8080"})` is `8080`. `listen_port({"PORT": "18091"})` is `18091`.

### Python exercise B — What is still left

**Task.** `leftovers(port_open, process_running, directory_present)` returns the names that are still true, in the order `port`, `process`, `directory`.

**Starter.** Return an empty list.

**Hint.** Check each trace.

**Solution sketch.** Append each name whose flag is true.

**Check values, written here and tested by the script.** All false: `[]`. Port true only: `["port"]`. All true: `["port", "process", "directory"]`.

### Thinking 1

**Task.** A container listens on `127.0.0.1` and the right port. Does that meet the Cloud Run contract?

**Answer.** No. The contract says the container must listen on `0.0.0.0` and should not listen on `127.0.0.1`.

### Thinking 2

**Task.** A service has minimum instances set to 0, and no request arrives. Does the overview say an instance stays up?

**Answer.** No. The last instance is removed. That is scale to zero.

### Thinking 3

**Task.** An alerts-only budget sends an email at the threshold. Does spending stop?

**Answer.** No. The budgets page says an alerts-only budget doesn't automatically cap usage or spending.

### Thinking 4

**Task.** The local process was stopped and the directory was removed. Does that prove a Cloud Run service, its image and its logs were removed?

**Answer.** No. Those Cloud Run records were not created. Their deletion was not run.

### Checkpoint

1. **What is the default `PORT`?** `8080`.
2. **Which address must the ingress container listen on?** `0.0.0.0`.
3. **What does a Cloud Run service do when no request is in flight and the minimum is zero?** It removes the last instance.
4. **Should a Cloud Run job start a web server?** No. The contract says a job should not listen on a port.
5. **Does an alerts-only budget cap spending?** No.
6. **What did the local project request return?** `shipped`.
7. **After the local clean-up, what was true of port 18090?** Nothing was listening.
8. **What must the optional account route do first?** Create a budget alert, and use least privilege.

---

## 7. The project

**Question.** Can I ship a small service and remove every trace?

**Level.** Intermediate.  
**Time.** 90 minutes.  
**Needs.** This chapter. Python, or the offline route. No Google Cloud account.

### Files to ship

- A small HTTP service that reads `PORT` and answers with one body.
- A request that records the body.
- A stop step.
- A check that the port no longer answers, the process has stopped, and the service directory is gone.
- The recorded results, for the offline route.
- A note of the Cloud Run traces this local run did not create: the service, the revision, the image and the logs.

### Loop

1. **Question.** Write the question above.
2. **Collect.** Start the service with `PORT=18090`. Request it and record the body.
3. **Inspect.** Stop the service. Check the port, the process and the directory.
4. **Explain.** Say which local traces were removed. Say which Cloud Run traces were not part of this run. Say that the local process listened on `127.0.0.1`, while the contract asks for `0.0.0.0`.
5. **Report.** The question, the body, the three clean-up checks, and the limits.
6. **Clean up.** Stop anything still running. Check the port again.

### Recorded answer, for the coding agent

The local service answered `shipped`. After clean-up, nothing was listening on `18090`, the process had stopped, and the service directory was removed. So the local traces of that run were removed. A Cloud Run deploy was **NOT RUN**, so the project cannot say that a Cloud Run service and its logs were removed. Docker was **NOT RUN**.

### Rubric

The report includes the body and the three clean-up checks. It says the Cloud Run deploy was not run. It does not include a key. It does not start a paid resource. It says whether the local service was run or the offline route was used.

### Offline route

Use the recorded lines: `response shipped`, `nothing listening on 18090`, `process stopped`, `service directory removed`.

### Optional account route

**NOT RUN.** If a later reader uses an account they already have, the route starts with a budget alert and a least-privilege service account. It ends by deleting the service, the image and the logs it created, and by checking that the service list no longer contains it. This brief does not create that account.

### iTERMiNAL

The terminal can start and stop the local service. Do not claim that a panel deploys to Cloud Run.

---

## 8. Risks, disputed points and anything you could not verify

### Checked on the research machine

| Check | Result | Use in the chapter |
| --- | --- | --- |
| Local service | `curl` printed `shipped` | Project and offline route |
| Clean-up | Nothing listening on `18090`. Process stopped. Directory removed. | Project |
| Docker | Virtualization was not available on the earlier container attempt | Mark container run **NOT RUN** |

### Could not verify

| Item | Why | What the chapter may say |
| --- | --- | --- |
| Cloud Run deploy | No account | Quote the contract. Mark deploy **NOT RUN**. |
| Docker local test | Virtualization unavailable | Mark **NOT RUN**. |
| `gcloud beta code dev` | `gcloud` was not installed | Mark **NOT RUN**. |
| Cloud Logging after deploy | No service was deployed | Say logs are ingested. Mark deletion **NOT RUN**. |
| Budget alert | No billing account | Quote the budgets page. |

### Risks

- A reader may treat the local process as Cloud Run. The chapter separates the local clean-up from the Cloud Run traces.
- The local process listened on `127.0.0.1`. The contract asks for `0.0.0.0`.
- “Every trace” on Google Cloud includes logs. The local run cannot answer that part.

### Lead decisions

Chapter ID `gcp` is proposed. This is a new chapter.

### Decisions already made

1. New chapter after `#cloud`.
2. Needs `#cloud`.
3. Project: 90 minutes. Question: Can I ship a small service and remove every trace? Offline route required.
4. Planned time: 162 minutes.
5. No account is created by this brief.

### Still open

The coding agent recounts the finished chapter. The lead decides the reading-order number.

### Deliverables

1. **Chapter shell**.
2. **Labs 1 to 8**.
3. **Python A and Python B**, four thinking exercises, eight checkpoint questions.
4. **Project**, 90 minutes.
5. **Time recount** to 160–180. The plan is 162.
6. **Links** to `#cloud`.

### Dependencies

- Labs after the sections they test.
- The project after the port contract and the local run.
- The time recount last.

---

*End of brief. Google Cloud only.*
