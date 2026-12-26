# Research brief: Google Cloud

This file is a research brief for a later coding agent. It is not the finished chapter. The prose uses British spelling. Runs marked **TESTED** were run on the research machine on 25 December 2026 (America/New_York). No Google Cloud account was created. No payment details were entered. No paid resource was started. No key was written to a file.

Access date for sources fetched for this brief: **25 December 2026** (America/New_York).

This is a **new chapter**. `data/base/` has no `gcp.json`. The provider-neutral chapter is `#cloud`. This chapter comes after `#cloud`.

The reader’s machine is a Mac. `gcloud` was not installed. Docker was not available. A Cloud Run deploy was **NOT RUN**. The hands-on route runs a local Python service and applies the documented Cloud Run delete rules to a supplied inventory.

The planned chapter teaches the basics of the whole platform named below. A later chapter can go deeper on networking, IAM design and operations. That split is proposed in section 8. No named topic is cut.

---

## 1. Goals, prerequisites and position in the book

### Position

The curriculum map has no Google Cloud chapter. `#cloud` stays provider-neutral. Proposed `needs`: `#cloud`.

The reading-order number is a lead decision.

### After this chapter the reader can

- Name the organisation, folder and project levels, and say that a project is required to use Google Cloud services.
- Say that a service account is an identity for a workload, and that IAM roles can be inherited down the hierarchy.
- Read a gcloud configuration and say which project it names.
- Say that Cloud Storage keeps objects in buckets that belong to a project.
- Say that a Compute Engine instance belongs to a project and a zone.
- Say that Artifact Registry stores packages and container images.
- List what a Cloud Run service has, and say what a service delete does not remove.
- Say how long `_Default` and `_Required` logs are kept.
- Say that an alerts-only budget sends email and does not, by itself, stop spend.
- Answer what a supplied deploy created and what a set of delete commands left behind.

### Before this chapter

`#cloud`. The offline route uses the recorded local service and the supplied inventory.

### What this chapter does not teach

It does not teach AWS, Microsoft Foundry or Cloudflare. It does not ask the reader to create an account. It does not present the local Python service as Cloud Run.

---

## 2. What stays, what changes and what is new

This is a new chapter.

### New

- Organisations, folders and projects, IAM and service accounts, and gcloud configurations.
- Cloud Storage, Compute Engine, Artifact Registry and Cloud Run.
- Logging retention and budgets.
- A documented inventory of a Cloud Run deploy, and a leftover check after delete commands.
- A local Python service as the hands-on route.
- Eight labs, two Python exercises, thinking exercises, checkpoint questions, and a 90-minute project with an offline route.

Labs 5 and 8 from the earlier draft are replaced. The earlier Lab 5 repeated Lab 1. The earlier Lab 8 only deleted a folder.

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
| Opening: the project and the service | 1,200 | 0 | 0 | 1 | 0 | 0 | 0 | 11.000 |
| Organisations, folders and projects | 1,400 | 6 | 1 | 1 | 0 | 0 | 0 | 13.500 |
| IAM, service accounts and gcloud | 1,600 | 6 | 1 | 1 | 0 | 0 | 0 | 14.500 |
| Cloud Storage and Compute Engine | 1,500 | 6 | 0 | 1 | 0 | 0 | 0 | 13.500 |
| Artifact Registry and Cloud Run | 1,600 | 12 | 1 | 1 | 0 | 0 | 0 | 15.500 |
| Logging and budgets | 1,400 | 6 | 0 | 1 | 0 | 0 | 0 | 13.000 |
| Local service and teardown | 1,000 | 6 | 1 | 0 | 0 | 0 | 0 | 6.500 |
| Common mistakes, See it for real, terms | 700 | 0 | 0 | 0 | 0 | 0 | 0 | 3.500 |
| Practice | 1,600 | 6 | 0 | 2 | 2 | 4 | 8 | 71.000 |
| **Sum** | **12,000** | **48** | **4** | **8** | **2** | **4** | **8** | **162** |

Word check: 1200+1400+1600+1500+1600+1400+1000+700+1600 = 12,000. Line check: 6+6+6+12+6+6+6 = 48.

### Chapter shape

The shape in `docs/restructure/STYLE.md`. See it for real uses the local service and the supplied inventory. A Cloud Run deploy stays optional and was **NOT RUN**.

---

## 4. Research notes per section, with sources

Section 4 records the sources. The lab results are in section 5. The project results are in section 7.

### Hierarchy

The resource-hierarchy page, accessed 25 December 2026, says the hierarchy is an organisation at the root, optional folders, and projects. Projects contain service resources such as Compute Engine instances and storage buckets. A role granted on a folder is inherited by the projects in that folder. A project is the fundamental organising entity, and a reader needs a project to use Google Cloud. https://docs.cloud.google.com/resource-manager/docs/cloud-platform-resource-hierarchy

The overview page says every resource belongs to a project. A project has a name, a project ID and a project number. `gcloud config set project example-id` sets the default project. Each project is associated with one billing account. https://docs.cloud.google.com/docs/overview

### IAM and service accounts

The service-account overview, accessed 25 December 2026, says a service account is typically used by an application or a compute workload, rather than by a person. It is identified by an email address. https://docs.cloud.google.com/iam/docs/service-account-overview

No IAM policy was read from a Google Cloud project. **NOT RUN**.

### gcloud

The configurations page, accessed 25 December 2026, says a configuration is a named set of gcloud properties. The starting configuration is named `default`. Only one configuration is active at a time. `gcloud config set project` sets the project on the active configuration. The page’s example list shows configuration `project-2` as active, with project `example-project-3`. https://docs.cloud.google.com/sdk/docs/configurations

`gcloud` was not installed on the research machine. Those commands were **NOT RUN**.

### Cloud Storage

The Cloud Storage overview, accessed 25 December 2026, says Cloud Storage stores data as objects in buckets. Every bucket belongs to a project. An object is an immutable piece of data, such as `puppy.png`. https://docs.cloud.google.com/storage/docs/introduction

No bucket was created. **NOT RUN**.

### Compute Engine

The instances page, accessed 25 December 2026, says each instance belongs to a project. When the reader creates an instance, they specify the zone, the operating system and the machine type. Deleting an instance removes it from the project. https://docs.cloud.google.com/compute/docs/instances

The overview page says a VM instance is a zonal resource. A zone name combines a letter with the region, for example `asia-east1-a`. https://docs.cloud.google.com/docs/overview

No instance was created. **NOT RUN**.

### Artifact Registry

The Artifact Registry overview, accessed 25 December 2026, says the service stores packages and Docker container images. Those images can be deployed to Cloud Run. A project can have several regional repositories. https://docs.cloud.google.com/artifact-registry/docs/overview

No repository was created. **NOT RUN**.

### Cloud Run

The manage-services page, accessed 25 December 2026, says a service is created by deploying a container image to it for the first time. Each service receives a permanent `run.app` URL. Deleting a service deletes all revisions of that service. Deleting a service does not automatically remove container images from Artifact Registry. Deleting a service that has Eventarc triggers does not automatically delete those triggers. https://docs.cloud.google.com/run/docs/managing/services

A Cloud Run deploy was **NOT RUN**. The inventory in the project is taken from that page and labelled as documentation.

### Logging

The store-log-entries page, accessed 25 December 2026, says Logging creates `_Required` and `_Default` buckets. Log entries in `_Required` are retained for 400 days, and that period cannot be changed. `_Required` cannot be deleted. `_Default` retains entries for 30 days unless custom retention is set. `_Default` cannot be deleted. https://docs.cloud.google.com/logging/docs/store-log-entries

No log was read from a project. **NOT RUN**.

### Budgets

The budgets page, accessed 25 December 2026, says alerts-only budgets track actual costs against planned costs. Threshold rules send email when actual or forecasted costs exceed a percentage of the budget. The page also says spend-cap budgets can be configured on a project where the service supports them. https://docs.cloud.google.com/billing/docs/how-to/budgets

The chapter teaches the alerts-only budget: the email is the default action described for that budget type. A budget was **NOT RUN**.

### Local service

**TESTED** a Python service on `127.0.0.1:18091`. `curl` printed `shipped`. A second service on `127.0.0.1:18092` printed `lab-ready`. After that second server was stopped, the next request failed with `URLError`. The first server was left running for later checks.

---

## 5. Analogy, pictures and lab specifications

### Main analogy

An organisation is a company. A folder is a department. A project is the room where the work and the bill sit. A service account is the badge worn by a program. Artifact Registry is the shelf of images. Cloud Run takes one image off that shelf and gives it an address. Deleting the address does not empty the shelf.

### Pictures

Original drawings: organisation, folder and project; a service account beside a person; a Cloud Run service, its revisions, its image and a trigger. Do not copy the Google Cloud console.

### Accessibility rules for every lab

Offline. Keyboard. One column at about 390 px. Light and dark, state not by colour alone. Reduced motion: step buttons. Say when a result came from the local service and when a sentence came from a Google Cloud page.

### Lab 1 — Where the lab bucket sits (investigation)

- **Teaches:** a bucket belongs to a project, and a project can sit in a folder.
- **Reader controls:** read this supplied hierarchy: organisation `lab.example`, folder `Teaching`, project `lab-store`, bucket `lab-notes`.
- **On screen:** the parent of each resource.
- **Rules:** `Teaching` is in `lab.example`. `lab-store` is in `Teaching`. `lab-notes` is in `lab-store`.
- **Failure to discover:** attach the bucket straight to the organisation.
- **Sketch:** four nested cards.
- **Simplified:** supplied names. No organisation was queried.

### Lab 2 — The active configuration (investigation)

- **Teaches:** only the active configuration supplies the project for the next command.
- **Reader controls:** read the documentation example list. `default` is inactive and names `example-project-1`. `project-2` is active and names `example-project-3`.
- **On screen:** the active name and its project.
- **Rules:** the active configuration is `project-2`. Its project is `example-project-3`.
- **Failure to discover:** use the project on the inactive `default` row.
- **Sketch:** a three-row configuration table.
- **Simplified:** the page’s example. `gcloud` was **NOT RUN**.

### Lab 3 — A service account is not a person (investigation)

- **Teaches:** a service account identifies a workload.
- **Reader controls:** read two supplied identities: person `ada@lab.example`, and service account `runner@lab-store.iam.gserviceaccount.com` attached to a local job.
- **On screen:** which identity the job uses.
- **Rules:** the job uses `runner@lab-store.iam.gserviceaccount.com`. The person is not the job’s identity.
- **Failure to discover:** give the job the person’s account because the person started it.
- **Sketch:** two identity cards.
- **Simplified:** supplied names. No service account was created.

### Lab 4 — Zone of a lab instance (investigation)

- **Teaches:** an instance is created in one zone, and the zone name includes the region.
- **Reader controls:** read a supplied instance record: project `lab-store`, zone `europe-west1-b`, machine type `e2-micro`.
- **On screen:** the project, the region and the zone.
- **Rules:** the region is `europe-west1`. The zone is `europe-west1-b`. The project is `lab-store`.
- **Failure to discover:** treat `europe-west1-b` as a region name.
- **Sketch:** one instance card.
- **Simplified:** a supplied record. No instance was created.

### Lab 5 — The image on the shelf (investigation)

- **Teaches:** Artifact Registry holds the image that a runtime can deploy.
- **Reader controls:** read a supplied repository `lab-repo` in project `lab-store`, containing image `notes:1`.
- **On screen:** the repository and the image tag.
- **Rules:** the image is `notes:1` in repository `lab-repo`. The repository belongs to project `lab-store`.
- **Failure to discover:** look for the image in the Cloud Run service name alone.
- **Sketch:** a repository card and one image tag.
- **Simplified:** supplied names. No image was pushed.

### Lab 6 — What the lab deploy created (investigation)

- **Teaches:** a first deploy creates a service and a revision, and the image stays in the registry.
- **Reader controls:** read this supplied inventory for lab service `notes`: service `notes`, revision `notes-00001`, image `notes:1`, trigger `notes-events`.
- **On screen:** each item and where the documentation says it lives.
- **Rules:** the service and the revision belong to Cloud Run. The image belongs to Artifact Registry. The trigger is an Eventarc trigger. This inventory is documentation plus supplied names. No deploy was run.
- **Failure to discover:** treat the image as part of the service record that a service delete removes.
- **Sketch:** four inventory cards.
- **Simplified:** the project inventory uses different names.

### Lab 7 — Two log buckets (investigation)

- **Teaches:** `_Default` and `_Required` keep logs for different lengths.
- **Reader controls:** choose `_Default` or `_Required`.
- **On screen:** the retention in days, and whether that period can be changed.
- **Rules:** `_Default` is 30 days, and custom retention can be set on a project bucket. `_Required` is 400 days, and that period cannot be changed. Neither system bucket can be deleted.
- **Failure to discover:** apply 30 days to `_Required`.
- **Sketch:** two bucket cards.
- **Simplified:** the documentation figures. No log bucket was read.

### Lab 8 — What the lab deletes leave (build)

- **Teaches:** a service delete removes the service and its revisions, and leaves the image and the trigger.
- **Reader controls:** apply `delete-service` to the lab inventory from Lab 6. Then apply `delete-image` and `delete-trigger`.
- **On screen:** the names that remain after each step.
- **Rules:** after `delete-service`, `notes:1` and `notes-events` remain. After the image delete and the trigger delete, nothing in that lab inventory remains.
- **Failure to discover:** stop after the service delete and treat the image as gone.
- **Sketch:** a command list and the remaining names.
- **Simplified:** the rules are applied locally. The Cloud Run delete was **NOT RUN**.

---

## 6. Exercises and checkpoint questions with answers

### Python exercise A — Parent of a resource

**Task.** `parent_of(name, parents)` receives a resource name and a dictionary from child name to parent name. Return the parent. If the name is missing, return `"missing"`.

**Starter.** Return the first value in the dictionary.

**Hint.** Look up the name. Do not guess from the spelling.

**Solution sketch.** If `name` is in `parents`, return `parents[name]`. Otherwise return `"missing"`.

**Check values, written here and tested by the script.** `parent_of("lab-notes", {"lab-notes": "lab-store", "lab-store": "Teaching"})` is `lab-store`. `parent_of("lab-store", {"lab-notes": "lab-store", "lab-store": "Teaching"})` is `Teaching`. `parent_of("other", {"lab-store": "Teaching"})` is `missing`.

### Python exercise B — Leftovers after deletes

**Task.** `leftovers(inventory, commands)` receives a list of items with `name` and `deleted_by`, and a list of commands. Return the names whose `deleted_by` is not in `commands`, in the original order.

**Starter.** Return every name, and ignore the commands.

**Hint.** An item stays when its delete command was not run.

**Solution sketch.** Keep an item when `item["deleted_by"]` is not in `commands`. Return those names.

**Check values, written here and tested by the script.** Inventory `[{"name": "notes", "deleted_by": "delete-service"}, {"name": "notes:1", "deleted_by": "delete-image"}, {"name": "notes-events", "deleted_by": "delete-trigger"}]` with commands `["delete-service"]` returns `["notes:1", "notes-events"]`. The same inventory with all three commands returns `[]`.

### Thinking 1

**Task.** A role is granted on folder `Teaching`. Project `lab-store` is in that folder. Does the project inherit the role?

**Answer.** Yes. The hierarchy page says a role granted on a folder is inherited by the projects in that folder.

### Thinking 2

**Task.** The active gcloud configuration names project `example-project-3`. A command omits `--project`. Which project does the configurations page say the command uses?

**Answer.** `example-project-3`, the project on the active configuration.

### Thinking 3

**Task.** An alerts-only budget sends an email. Does that email, by itself, stop the spend?

**Answer.** No. The budgets page says the alert email tells the recipient how spend is tracking. Stopping spend needs a separate cost-control response.

### Thinking 4

**Task.** A service delete finished. The image is still in Artifact Registry. Does that contradict the Cloud Run delete page?

**Answer.** No. The page says deleting a service does not automatically remove container images from Artifact Registry.

### Checkpoint

1. **What three levels can the resource hierarchy contain?** Organisation, optional folders, and projects.
2. **What is a service account typically used by?** An application or a compute workload, rather than a person.
3. **What does `gcloud config set project` change?** The project on the active configuration.
4. **Where does a Cloud Storage bucket belong?** In a project.
5. **What does a reader specify when creating a Compute Engine instance?** The zone, the operating system and the machine type.
6. **How long are `_Required` log entries retained?** 400 days. That period cannot be changed.
7. **After the lab `delete-service`, which names remain?** `notes:1` and `notes-events`.
8. **What did the local service on port 18091 print?** `shipped`.

---

## 7. The project

**Question.** What did this deploy create, and what do these delete commands leave behind?

**Level.** Intermediate.  
**Time.** 90 minutes.  
**Needs.** This chapter. Python for the local service, or the offline route. No Google Cloud account.

### Files to ship

- A local Python service that prints `shipped` on port 18091, and a stop step.
- A documented inventory for project service `shop`: service `shop`, revisions `shop-00001` and `shop-00002`, image `shop:1`, trigger `shop-events`. The inventory is labelled as documentation. It is not a live deploy.
- Delete commands: first `delete-service` alone; then `delete-service`, `delete-image` and `delete-trigger`.
- The recorded local reply, the stop result, and the leftover names.

### Loop

1. **Question.** Write the question above.
2. **Collect.** Start the local service and record the reply. Write the documented inventory.
3. **Inspect.** Apply the delete commands to the inventory and record the names that remain.
4. **Explain.** Say what the documentation says a service delete removes and what it leaves. Say that the Cloud Run deploy was not run. Say what the local service did.
5. **Report.** The question, the inventory, the leftover names, the local reply and the stop check.
6. **Clean up.** Stop the local service and check that the port no longer answers.

### Recorded answer, for the coding agent

**TESTED** local service: `curl` to port 18091 printed `shipped`.

Documented inventory, from the manage-services page: a deploy creates service `shop` and its revisions. The supplied inventory also lists image `shop:1` and trigger `shop-events`, because the same page says those are not removed by a service delete.

**TESTED** leftover rules, applied locally:
- after `delete-service`: `shop:1`, `shop-events`
- after `delete-service`, `delete-image` and `delete-trigger`: no names from that inventory

The Cloud Run deploy and the Cloud Run delete were **NOT RUN**.

The lab server on port 18092 printed `lab-ready` and, after stop, the next request failed with `URLError`. The project stop uses port 18091. Stopping 18091 was not repeated in this rewrite, so that stop is **NOT RUN** on this pass. The earlier research turn recorded that nothing was listening on 18090 after that earlier service stopped.

### Rubric

The report lists the inventory and the leftovers after each command set. It says the inventory comes from the documentation. It includes the local reply. It does not include a key. It does not start a paid resource. It does not call the local Python service Cloud Run.

### Offline route

Use the recorded local reply and the leftover names above.

### Optional account route

**NOT RUN.** If a later reader uses an account they already have, the route starts with a budget alert and a least-privilege service account. It ends by deleting the service, the image and the trigger, and by checking each list. This brief does not create that account.

### iTERMiNAL

The terminal can run the local Python service. Do not claim that a panel deploys Cloud Run.

---

## 8. Risks, disputed points and anything you could not verify

### Checked on the research machine

| Check | Result | Use in the chapter |
| --- | --- | --- |
| Local service on 18091 | `shipped` | Project |
| Lab service on 18092 | `lab-ready`, then `URLError` after stop | Section 4 |
| Leftover rules | `shop:1`, `shop-events` after service delete; empty after all three deletes | Project and exercise B |

### Could not verify

| Item | Why | What the chapter may say |
| --- | --- | --- |
| A Cloud Run deploy | No account, no `gcloud`, no Docker | Quote the manage-services page. Mark the deploy **NOT RUN**. |
| `gcloud` commands | `gcloud` was not installed | Teach the documentation examples. Mark the commands **NOT RUN**. |
| Project port 18091 after stop | The rewrite left that server running | The reader’s project still stops it. This pass did not re-record that stop. |

### Risks

- A reader may treat the local Python service as Cloud Run. The chapter keeps those two apart.
- A reader may treat a service delete as a full clean-up. The leftover lab and the project check the image and the trigger.

### Split

One 162-minute chapter can teach the basics named in this brief. A second chapter is the right place for VPC design, detailed IAM and production operations. This brief does not cut a named topic to make room.

### Lead decisions

Do not choose file names, lab IDs or widget structure. Chapter ID `gcp` is proposed.

### Decisions already made

1. New chapter after `#cloud`.
2. Needs `#cloud`.
3. Project: 90 minutes. Question: What did this deploy create, and what do these delete commands leave behind?
4. Planned time: 162 minutes.
5. Labs 5 and 8 are new. The old Lab 5 and Lab 8 are gone.
6. No account is created by this brief.

### Still open

The coding agent recounts the finished chapter. The lead decides the reading-order number.

### Deliverables

1. **Chapter shell** in the style guide shape.
2. **Labs 1 to 8**, offline, with the rules above.
3. **Python A and Python B**, four thinking exercises, eight checkpoint questions.
4. **Project**, 90 minutes.
5. **Time recount** to 160–180. The plan is 162.
6. **Links** to `#cloud`.

### Dependencies

- Labs after the sections they test.
- The project after the Cloud Run and teardown sections.
- The time recount last.

---

*End of brief. Google Cloud only.*
