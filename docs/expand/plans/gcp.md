# Build plan: Google Cloud

This plan is for a new chapter. It is a build plan. It is not chapter text. Do not build the chapter until Gotti approves this plan.

Brief: `docs/expand/research/gcp.md`. Checks: `docs/expand/research/gcp-checks.py`. Copied from PR #96 without merging that pull request. The brief is unverified. Every claim the chapter prints is rechecked on the day of writing. Do not invent command output. Run it, or mark it NOT RUN.

Access date for sources fetched for this plan: **26 December 2026** (America/New_York). The brief’s access date was 25 December 2026.

British spelling in prose. Code, commands, product names and interface labels stay as they are. Wave 1 rules in `docs/expand/PLAN.md` apply. The brief’s 162 minutes and 12,000 words are not a target.

## Identity

| Item | Value |
| --- | --- |
| ID | `gcp` |
| Title | Google Cloud |
| Part | Servers and Cloud (`srv`) |
| Place | After `#aws`, before `#cloudflare`. See Positions. |
| Proposed file number | `0784`, after the proposed `aws` file. The lead chooses the number. |
| Level | intermediate |
| Planned time | 120 to 180 minutes. Recount after the text exists. |
| Project time | 90 minutes, stated on the project, outside the chapter total. |

Proposed `needs`: `#cloud`. `#aws` is a link if Google Cloud follows AWS. It is not a second needs slot unless Gotti wants the reader to have seen IAM users and roles first. `#cloud` already teaches region, zone, project-neutral IAM and object storage.

The lead places the chapter and updates Next links in the chapter-add commit. This Gate A pull request does not change placements. Permanent IDs stay. Locked warning boxes stay.

Curriculum numbers on this checkout: `#cloud` is 84, `#terraform` is 85. The book has 198 chapters.

## Positions

Keep the suggested place, after `#aws` and before `#cloudflare`. Google Cloud is the second provider chapter. The reader has the provider-neutral names, and the AWS chapter has shown one provider’s account, region and identity. Terraform still follows the platform chapters.

A place straight after `#cloud`, with AWS after it, would also work. The suggested order is kept because the brief and the request both put AWS first.

## What the reader can do

- Say that a project is required, and that an organisation is the usual root when one exists.
- Say that a role granted on a folder is inherited by the projects in that folder.
- Read a configuration list and say which project the next command uses.
- Say that a service account is typically used by an application or a compute workload.
- Say that a zonal Persistent Disk attaches only in its own zone.
- Say what a source deploy creates, and what the quickstart delete list leaves.
- Say what a VM delete can leave: a disk with auto-delete off, and a reserved external IP.
- Say that an alerts-only budget sends mail and does not, by itself, stop spend.

## Sections

1. The project, and where a project sits.
2. Organisations, folders, projects and inherited roles.
3. Service accounts and gcloud configurations.
4. Cloud Storage and Compute Engine, including zone and disk.
5. Artifact Registry tags, and Cloud Run.
6. Logging buckets and budgets.
7. The local service, the documented inventory, and teardown.
8. Common mistakes, See it for real, terms. Sources sit at the end.

## Labs

Every lab control changes the evidence. Neither the lab nor the text just above it shows the answer. Teach the rule before the lab. A wrong answer says where to look. Typed boxes are only for numbers, checksums and short names. Every other answer is a choice, and exactly one option is right.

| Lab | Control | Question | Answer |
| --- | --- | --- | --- |
| 1 Folder role | Choose the folder that receives the Viewer role. The inherited projects change. | Which project gains the role? | Choice of project. |
| 2 Configuration | Choose which configuration is active. The project for the next command changes. | Which project does a command with no `--project` use? | Choice of project. The list is evidence. The question is the command’s project. |
| 3 Identity | Choose the person who started the job, or the service account attached to the job. | Which identity does the job use? | Choice. |
| 4 Disk | Choose the instance zone. Attach or refuse changes. | Can this disk attach to the selected instance? | Choice. |
| 5 Tag | Turn immutability off or on, then push the same tag again. | What happens to the tag? | Choice: the tag moves, or the push is refused. |
| 6 Deploy inventory | Choose delete service, delete repository, or both. The remaining names change. | Which names remain after this delete list? | Choice. The inventory is labelled as documentation. |
| 7 Logs | Choose `_Default` or `_Required`. Retention and whether it can change are the evidence the reader must interpret. | Can this period be changed, and what does that mean for a delete? | Choice. The question asks what the reader can do, not for the day count printed on the card. The day count may be a typed number only if the card does not print it. Prefer the choice. |
| 8 VM delete | Set auto-delete and whether the IP is reserved, then delete the VM. | What remains, and what still charges? | Choice. |

Lab 2 uses a recorded `gcloud` list. This planning Mac has no `gcloud`, so that list was not rerun. The brief recorded CLI 596.0.2 with no login. The install page on 26 December 2026 still names 596.0.2. The chapter recaptures the list if `gcloud` is installed on the writing machine. Until then the offline record is the brief’s 25 December list, labelled with that date.

Lab 6 and the project use supplied inventory names. Those names are lab names. A project ID or bucket name the reader must create uses `YOURNAME`.

## Exercises

- Python A, `parent_of(name, parents)`. Return the parent, or `missing`.
- Python B, `leftovers(inventory, commands)`. Return the names whose delete command was not run, in the original order.
- Four thinking exercises. Folder inheritance. Active configuration. An alerts-only budget does not stop spend. A service delete leaves the Artifact Registry image.
- Eight checkpoint questions. Rewrite checkpoints 7 and 8 so they do not ask for the leftover names or the local reply already shown in a lab. Use choices.

This planning pass reran the leftover rule on 26 December 2026. After `delete-service` and `delete-repository`, the names left were `source-bucket`, `source-build`, `service-logs` and `build-logs`. After the full delete list, no inventory name remained. The local service on `127.0.0.1:18091` printed `shipped`. After the server stopped, the next request failed with `URLError` and connection refused.

## Project

**Question.** What did this deploy from source create, and what is left after the delete list?

**Time.** 90 minutes. No Google Cloud account.

**Files to ship**, each downloadable from the book:

- `gcp-local-service.py`, the local service on port 18091. It prints `shipped`.
- `gcp-inventory.json`, the documented inventory for service `shop`.
- `gcp-leftovers.py`, the script that applies a delete list and prints the names left.
- `gcp-project-recorded.txt`, the offline record: the local reply, the stop result, and the leftover names.

The local service is not Cloud Run. The inventory is labelled as documentation. The source-deploy page fetched on 26 December 2026 does not itself say that source is stored in Cloud Storage. That sentence is on the build-worker-pools page, which this plan rechecked: source is stored in a Cloud Storage bucket, Cloud Build builds the image, and Cloud Run imports it. The page does not name the bucket. The project keeps the supplied lab name `source-bucket`.

The Python quickstart clean-up names deleting the Artifact Registry repository and the Cloud Run service. It also tells the reader they can delete the whole project. The leftover lesson still holds for the named resource cleanup: repository and service delete leave the source bucket, the build record and the logs, according to the pages the brief cites.

**Loop.** Start the local service and record the reply. Write the inventory. Write the delete list. Run the leftover script. Say what the documentation says the deploy creates, and which items the quickstart resource cleanup deletes. Stop the service and check the port.

**Offline route.** Use `gcp-project-recorded.txt`.

**Optional account route.** NOT RUN. Do not create an account or start a paid resource.

Before the chapter is reported, do this project from the built book, start to finish, using only the downloads.

## Claims checked

Confirmed on 26 December 2026:

- The hierarchy has an organisation at the root, optional folders, and projects. A project is required to use Google Cloud. An organisation is not strictly required for every user. A free-trial or free-tier project can sit at the top of the hierarchy.
- A role granted on a folder is inherited by the projects and folders in that folder.
- A project has a name, a project ID and a project number. `gcloud config set project` sets the project on the active configuration. Only one configuration is active.
- A service account is typically used by an application or a compute workload, and is identified by an email address.
- Each Compute Engine instance belongs to a project. Creating one specifies the zone, the operating system and the machine type. A VM is zonal.
- A zonal Persistent Disk is accessible only in one zone.
- Deleting an instance removes it. Auto-delete false preserves a disk. A static external IP can stay reserved. Preserved disks and addresses keep charging. An ephemeral address is released when the resource is stopped or deleted.
- Reusing an Artifact Registry tag moves the tag. Tag immutability refuses a reused tag.
- A first Cloud Run deploy creates the service. Deleting a service deletes its revisions and does not automatically remove Artifact Registry images or Eventarc triggers.
- Source deploy uses buildpacks and Cloud Build, and creates `cloud-run-source-deploy` if that repository is missing.
- `_Required` keeps logs for 400 days, cannot change that period, and cannot be deleted. `_Default` keeps logs for 30 days unless custom retention is set, and cannot be deleted.
- An alerts-only budget does not cap spend. Spend-cap budgets exist where the service supports them.
- Every Cloud Storage bucket belongs to a project.

## Corrections

1. Organisation. Teach the organisation as the usual root, and say that a project is required. Do not say every reader has an organisation. The hierarchy page says an organisation is not strictly required for all users, and a free-trial project can be the top of the hierarchy.
2. Source bucket. Cite the build-worker-pools page for the Cloud Storage sentence. The source-deploy page fetched on 26 December 2026 does not contain that sentence.
3. Quickstart cleanup. The page also offers deleting the whole project. Teach the named resource cleanup, and say that deleting the project is the other cleanup the page offers.
4. `gcloud` 596.0.2 was the brief’s install and is still the version named on the install page. This Mac has no `gcloud`. The recorded configuration list was not rerun. Mark that recapture NOT RUN until the writing machine has the CLI.
5. Checkpoint 7 and checkpoint 8 copy lab leftovers and the local reply. Rewrite them.
6. Time. Plan 120 to 180 minutes. Do not target 162 or 12,000 words.
7. Unique project IDs and bucket names use `YOURNAME` when the reader must create them.
8. The brief said the project stop on port 18091 was not re-recorded. This pass stopped a service on 18091 and the next request failed. The chapter still recaptures the stop from the shipped script.

## What must be captured

- `gcloud config configurations list` with no login, if the CLI is installed. Otherwise keep the brief’s record labelled with its date, and mark the recapture NOT RUN.
- Local service reply on port 18091, and the failed request after stop.
- Leftover script output for the quickstart delete list and for the full list.
- Lab service behaviour used by any lab that prints a local reply.

## What cannot be run

- A Google Cloud account, Cloud Run deploy, Cloud Run delete, VM create or VM delete. NOT RUN. Do not create an account or start a paid resource.
- A live Artifact Registry push. NOT RUN.
- A live log-bucket read or budget. NOT RUN.

## Sources to recheck on the day of writing

Resource hierarchy, https://docs.cloud.google.com/resource-manager/docs/cloud-platform-resource-hierarchy. Instances, https://docs.cloud.google.com/compute/docs/instances. Delete instance, static IP, Persistent Disk, Artifact Registry, Cloud Run services, source deploy, build worker pools, logging retention and budgets: the pages named in the brief. Python quickstart, https://docs.cloud.google.com/run/docs/quickstarts/build-and-deploy/deploy-python-service. CLI install, https://docs.cloud.google.com/sdk/docs/install-sdk. CLI release notes, https://docs.cloud.google.com/sdk/docs/release-notes.
