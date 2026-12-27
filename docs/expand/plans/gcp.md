# Build plan: Google Cloud

This plan is for a new chapter. Gotti approved it on 26 December 2026, with the corrections in that approval. Do not build this chapter until the aws chapter is reported. This pull request corrects the plan only.

Brief: `docs/expand/research/gcp.md`. Checks: `docs/expand/research/gcp-checks.py`. Copied from PR #96 without merging that pull request. The brief is unverified. Every claim the chapter prints is rechecked on the day of writing. Do not invent command output. Run it, or mark it NOT RUN in this plan. The reader's text never says NOT RUN. Where a step needs an account, the chapter writes "This needs an account".

Access date for sources fetched for this plan: **26 December 2026** (America/New_York). The brief’s access date was 25 December 2026.

British spelling in prose. Code, commands, product names and interface labels stay as they are. Wave 1 rules in `docs/expand/PLAN.md` apply. The brief’s 162 minutes and 12,000 words are not a target.

Gotti approved the position and the needs.

## Identity

| Item | Value |
| --- | --- |
| ID | `gcp` |
| Title | Google Cloud |
| Part | Servers and Cloud (`srv`) |
| Place | After `#aws`, before `#cloudflare`. Approved. |
| File number | `0784`, after the `aws` file. |
| Level | intermediate |
| Planned time | 120 to 180 minutes. Recount after the text exists. |
| Project time | 90 minutes, stated on the project, outside the chapter total. |

`needs`: `#cloud`. `#aws` is a link. It is not a second needs slot. `#cloud` already teaches region, zone, project-neutral IAM and object storage.

The lead places the chapter and updates Next links in the chapter-add commit. Permanent IDs stay. Locked warning boxes stay.

## Positions

Approved: after `#aws` and before `#cloudflare`. Google Cloud is the second provider chapter. Terraform still follows the platform chapters.

## Analogy and pictures

Main analogy, from the brief. An organisation is a company. A folder is a department. A project is the room where the work and the bill sit. A service account is the badge worn by a program. Artifact Registry is the shelf of images. Cloud Run takes one image off that shelf and gives it an address. Deleting the address does not empty the shelf.

Opening picture: organisation, folder and project. The reader sees the company, the department and the room. The reader does not control this drawing.

Other pictures, all original drawings. Do not copy the Google Cloud console.

- A service account beside a person. The reader does not control this drawing. Lab 3 is the control that chooses the identity.
- A Cloud Run service, its revisions, its image and a trigger. The reader does not control this drawing. Lab 6 is the control that applies a delete list.

The reader controls the eight labs. The reader does not control the three drawings.

## What the reader can do

- Say that a project is required, and that an organisation is the usual root when one exists.
- Say that a role granted on a folder is inherited by the projects in that folder.
- Read a configuration list and say which project the next command uses.
- Say that a service account is typically used by an application or a compute workload.
- Say that a zonal Persistent Disk attaches only in its own zone.
- Say what a source deploy creates, and that a Cloud Build record cannot be deleted.
- Say which logs can be cleared, which log buckets cannot be deleted, and what shutting down the project does.
- Say that a local service reads `PORT` from the environment, and that a Cloud Run container listens on `0.0.0.0`.
- Say what a VM delete can leave: a disk with auto-delete off, and a reserved external IP.
- Say that an alerts-only budget sends mail and does not, by itself, stop spend.

## Sections

1. The project, and where a project sits. Opening picture: organisation, folder and project.
2. Organisations, folders, projects and inherited roles.
3. Service accounts and gcloud configurations.
4. Cloud Storage and Compute Engine, including zone and disk.
5. Artifact Registry tags, Cloud Run, and the `PORT` rule.
6. Logging buckets, what can be deleted, and budgets.
7. The local service, the documented inventory, and teardown.
8. Common mistakes, See it for real, terms. Sources sit at the end.

## Labs

Every lab control changes the evidence and shows its result at once. The question asks what that result means in a new case. The text just above the lab does not give that answer away. Teach the rule before the lab. A wrong answer says where to look. Typed boxes are only for numbers, checksums and short names. Every other answer is a choice, and exactly one option is right. The right answer is not always in the same position.

| Lab | The control shows at once | Question in a new case | Right answer | Position |
| --- | --- | --- | --- | --- |
| 1 Folder role | Choose the folder that receives Viewer. Show which projects inherit the role. | A new project is created in a different folder. Does that project receive this Viewer role? | No. The grant is inherited only inside the folder that received it. | 2 |
| 2 Configuration | Activate a configuration. Show which configuration is active and which project it names. | The next command names no `--project`. Which project does it use? | The project on the active configuration. | 1 |
| 3 Identity | Choose the person or the service account. Show which identity the job used. | A scheduled job must run with no person signed in. Which identity fits? | The service account. | 3 |
| 4 Disk | Choose an instance. Show whether the zonal disk attaches or is refused. | The disk is in one zone, and a new instance is in another zone of the same region. Can this disk attach? | No. A zonal disk attaches only in its own zone. | 2 |
| 5 Tag | Turn immutability off or on, then push the same tag. Show whether the tag moves or the push is refused. | Immutability is on, and a later push uses a new tag name. What happens? | The new tag is accepted. Immutability refuses a reused tag. | 1 |
| 6 Deploy inventory | Choose a delete list. Show which names remain. The fullest list still leaves `source-build`. | A later list deletes the service, the image and the repository, and has no command for the build record. Which name remains? | `source-build`. | 3 |
| 7 Logs | Choose `_Default` or `_Required`. Show the retention and whether that bucket can be deleted. | A user-defined log bucket is unlocked and has no link. Can that bucket be deleted? | Yes. | 2 |
| 8 VM delete | Delete the VM. Show the names that remain. | The disk was kept, and the reserved address is still listed. What still charges? | The preserved disk and the reserved address. | 1 |

Lab 2 uses a recorded `gcloud` list. This planning Mac has no `gcloud`, so that list was not rerun. The brief recorded CLI 596.0.2 with no login. The install page on 26 December 2026 still names 596.0.2. The chapter recaptures the list if `gcloud` is installed on the writing machine. Until then the offline record is the brief’s 25 December list, labelled with that date.

Lab 6 and the project use supplied inventory names. Those names are lab names. A project ID or bucket name the reader must create uses `YOURNAME`.

Each lab shows the result as soon as the control changes. The question is a new case, not a copy of the result on screen.

## Exercises

- Python A, `parent_of(name, parents)`. Return the parent, or `missing`.
- Python B, `leftovers(inventory, commands)`. Return the names whose delete command was not run, in the original order. `source-build` has no delete command. A list that includes every available delete still leaves `source-build`.
- Four thinking exercises. Folder inheritance. Active configuration. An alerts-only budget does not stop spend. A service delete leaves the Artifact Registry image, and no command deletes the build record.
- Eight checkpoint questions. Rewrite checkpoints 7 and 8 so they do not ask for leftover names or a local reply already shown in a lab. Use choices.

## Project

**Question.** Which port does this service use, and what does the fullest delete list leave?

**Time.** 90 minutes. No Google Cloud account.

**Files to ship**, each downloadable from the book:

- `gcp-local-service.py`. It reads `PORT` from the environment. The local run listens on `127.0.0.1`. It does not hard-code one port.
- `gcp-inventory.json`, the documented inventory for service `shop`.
- `gcp-leftovers.py`, the script that applies a delete list and prints the names left. The command list has no `delete-build`.
- `gcp-project-recorded.txt`, the offline record: the two local replies, the two ports, and the leftover names.

The local service is not Cloud Run. It shows the Cloud Run rule: the process reads `PORT` from the environment. The reader starts it twice, with two different `PORT` values, and says why a fixed port would fail. Cloud Run sends requests to the port it chooses and injects `PORT`. A process that always listens on one fixed port misses that port. The container contract, rechecked 26 December 2026, says the ingress container must listen on `0.0.0.0` on the port requests are sent to, and should not listen on `127.0.0.1`. The local run stays on `127.0.0.1`. The chapter says both rules, and does not bind the local run to `0.0.0.0`.

The inventory is labelled as documentation: bucket `source-bucket`, build `source-build`, repository `cloud-run-source-deploy`, image `shop-image`, service `shop`, revision `shop-00001`, logs `service-logs` and `build-logs`. The source-deploy page does not itself say that source is stored in Cloud Storage. That sentence is on the build-worker-pools page. The project keeps the supplied lab name `source-bucket`.

A Cloud Build record cannot be deleted. The Cloud Build REST reference, rechecked 26 December 2026, lists only `approve`, `cancel`, `create`, `get`, `list` and `retry` for builds. There is no delete method. The leftover script has no `delete-build`. After the fullest delete list, `source-build` remains.

Logs, rechecked 26 December 2026:

- `projects.logs.delete` deletes all entries in one log in the global `_Default` bucket. The log reappears if it receives new entries. Entries written shortly before the delete might remain.
- The `_Required` bucket stores Admin Activity and System Event audit logs. Those writes cannot be turned off. The `_Required` bucket cannot be deleted, and its 400-day period cannot be changed.
- The `_Default` bucket cannot be deleted. It keeps other log entries for 30 days unless custom retention is set.
- An unlocked user-defined log bucket can be deleted. A locked log bucket cannot be deleted. A bucket with a link cannot be deleted until the link is removed.
- The lab names `service-logs` and `build-logs` stand for service log entries. Clearing those entries is not the same as deleting the `_Required` or `_Default` bucket.

Shutting down the project, from the delete-and-restore page rechecked 26 December 2026: the project becomes unusable at once, billing is disconnected, and the project stays `DELETE_REQUESTED` for 30 days. After 30 days the project and its resources are permanently deleted. Cloud Storage and Pub/Sub may delete resources sooner. A project ID cannot be reused after the project is fully deleted. The quickstart names deleting the repository and the service, and also offers deleting the whole project. Deleting the project is the cleanup that can remove a build record. The named resource cleanup cannot.

**Loop.** Start the local service on one port and record the reply. Start it again on a second port and record the reply. Say why a fixed port would fail, and say that Cloud Run listens on `0.0.0.0` while this local run stays on `127.0.0.1`. Write the inventory. Write the fullest delete list the script accepts. Run the leftover script. Say that `source-build` remains, and say what shutting down the project does. Stop the service and check the port.

**Recorded answer.** The earlier leftover run that emptied the inventory used `delete-build`. That command is removed. The chapter recaptures the leftover names from the shipped script. The fullest list must still print `source-build`. The two local replies are captured from the shipped service on the two ports the reader uses. Do not ship the old single reply on port 18091 as the project record.

**Offline route.** Use `gcp-project-recorded.txt` after that recapture.

**Optional account route.** This needs an account. Do not create an account or start a paid resource.

Before the chapter is reported, do this project from the built book, start to finish, using only the downloads.

## Claims checked

Confirmed on 26 December 2026:

- The hierarchy has an organisation at the root, optional folders, and projects. A project is required to use Google Cloud. An organisation is not strictly required for every user.
- A role granted on a folder is inherited by the projects and folders in that folder.
- A project has a name, a project ID and a project number. `gcloud config set project` sets the project on the active configuration. Only one configuration is active.
- A service account is typically used by an application or a compute workload, and is identified by an email address.
- Each Compute Engine instance belongs to a project. Creating one specifies the zone, the operating system and the machine type. A VM is zonal.
- A zonal Persistent Disk is accessible only in one zone.
- Deleting an instance removes it. Auto-delete false preserves a disk. A static external IP can stay reserved. Preserved disks and addresses keep charging.
- Reusing an Artifact Registry tag moves the tag. Tag immutability refuses a reused tag.
- A first Cloud Run deploy creates the service. Deleting a service deletes its revisions and does not automatically remove Artifact Registry images or Eventarc triggers.
- Source deploy uses buildpacks and Cloud Build, and creates `cloud-run-source-deploy` if that repository is missing.
- Cloud Build builds can be approved, cancelled, created, read, listed and retried. They cannot be deleted.
- The Cloud Run ingress container must listen on `0.0.0.0`. Cloud Run injects `PORT`. The default port is 8080.
- `_Required` keeps logs for 400 days, cannot change that period, and cannot be deleted. `_Default` keeps logs for 30 days unless custom retention is set, and cannot be deleted.
- `projects.logs.delete` clears entries of one log in the global `_Default` bucket. The log reappears if it receives new entries.
- Shutting down a project starts a 30-day deletion. After that the project and its resources are permanently deleted. The project ID cannot be reused.
- An alerts-only budget does not cap spend.
- Every Cloud Storage bucket belongs to a project.

## Corrections

1. Organisation. Teach the organisation as the usual root, and say that a project is required. Do not say every reader has an organisation.
2. Source bucket. Cite the build-worker-pools page for the Cloud Storage sentence.
3. Quickstart cleanup. Teach the named resource cleanup, and say that deleting the project is the other cleanup the page offers.
4. `gcloud` 596.0.2 was the brief’s install and is still the version named on the install page. This Mac has no `gcloud`. The recorded configuration list was not rerun.
5. Checkpoint 7 and checkpoint 8 copy lab leftovers and the local reply. Rewrite them.
6. Time. Plan 120 to 180 minutes. Do not target 162 or 12,000 words.
7. Unique project IDs and bucket names use `YOURNAME` when the reader must create them.
8. Remove `delete-build`. The fullest delete list still leaves `source-build`.
9. The local service reads `PORT`. The reader starts it on two ports and says why a fixed port would fail. Cloud Run listens on `0.0.0.0`. The local run stays on `127.0.0.1`.
10. Lab 6, the project and the recorded output follow the corrected delete list.
11. Each lab shows its result at once. The question asks what that result means in a new case.
12. The analogy and the three pictures are in the chapter. The opening picture is organisation, folder and project. The reader controls the labs, not the drawings.
13. The reader’s text says "This needs an account". It does not say NOT RUN.

## What must be captured

- `gcloud config configurations list` with no login, if the CLI is installed. Otherwise keep the brief’s record labelled with its date, and mark the recapture NOT RUN in this plan.
- The local service reply on two ports, and the failed request after stop.
- Leftover script output for the quickstart delete list and for the fullest list. The fullest list leaves `source-build`.
- Lab service behaviour used by any lab that prints a local reply.

## What cannot be run

- A Google Cloud account, Cloud Run deploy, Cloud Run delete, VM create or VM delete. NOT RUN. Do not create an account or start a paid resource. The chapter says "This needs an account".
- A live Artifact Registry push. NOT RUN.
- A live log-bucket read or budget. NOT RUN.

## Sources to recheck on the day of writing

Resource hierarchy, https://docs.cloud.google.com/resource-manager/docs/cloud-platform-resource-hierarchy. Delete and restore projects, https://docs.cloud.google.com/resource-manager/docs/delete-restore-projects. Cloud Build REST, https://docs.cloud.google.com/build/docs/api/reference/rest. Logging buckets, https://docs.cloud.google.com/logging/docs/store-log-entries. Delete log entries, https://docs.cloud.google.com/logging/docs/reference/v2/rest/v2/projects.logs/delete. Manage log buckets, https://docs.cloud.google.com/logging/docs/buckets. Audit logs, https://docs.cloud.google.com/logging/docs/audit. Container contract, https://docs.cloud.google.com/run/docs/container-contract. Instances, https://docs.cloud.google.com/compute/docs/instances. Delete instance, static IP, Persistent Disk, Artifact Registry, Cloud Run services, source deploy, build worker pools and budgets: the pages named in the brief. Python quickstart, https://docs.cloud.google.com/run/docs/quickstarts/build-and-deploy/deploy-python-service. CLI install, https://docs.cloud.google.com/sdk/docs/install-sdk.
