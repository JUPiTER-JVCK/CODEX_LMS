# Research brief: Google Cloud

This file is a research brief for a later coding agent. It is not the finished chapter. The prose uses British spelling. Runs marked **TESTED** were run on the research machine on 25 December 2026 (America/New_York). No Google Cloud account was created. No payment details were entered. No paid resource was started. No key was written to a file.

Access date for sources fetched for this brief: **25 December 2026** (America/New_York).

This is a **new chapter**. `data/base/` has no `gcp.json`. The provider-neutral chapter is `#cloud`. This chapter comes after `#cloud`.

The reader’s machine is a Mac. Google Cloud CLI 596.0.2 was installed. Two gcloud configurations were created, given projects, and listed with no login. Docker was not available. A Cloud Run deploy was **NOT RUN**. The hands-on route runs a local Python service and a leftover script over a documented source-deploy inventory.

The planned chapter teaches the basics of the whole platform named below. A later chapter can go deeper on networking, IAM design and operations. That split is proposed in section 8. No named topic is cut.

---

## 1. Goals, prerequisites and position in the book

### Position

The curriculum map has no Google Cloud chapter. `#cloud` stays provider-neutral. Proposed `needs`: `#cloud`.

The reading-order number is a lead decision.

### After this chapter the reader can

- Name the organisation, folder and project levels, and say that a project is required to use Google Cloud services.
- Say that a service account is an identity for a workload, and that IAM roles can be inherited down the hierarchy.
- Read a recorded gcloud configuration list and say which project the next command uses.
- Say that Cloud Storage keeps objects in buckets that belong to a project.
- Say that a Compute Engine instance belongs to a project and a zone.
- Say that Artifact Registry stores packages and container images.
- List what a Cloud Run deploy from source creates, including the build, the storage bucket, the image repository and the logs, and say what a service delete leaves.
- Say what a Compute Engine delete can leave behind, including a disk with auto-delete off and a reserved external IP address.
- Say how long `_Default` and `_Required` logs are kept.
- Say that an alerts-only budget sends email and does not, by itself, stop spend.
- Write a delete list for a documented source deploy, and run a script that reports what is left.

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
- A documented inventory of a Cloud Run deploy from source, a delete list written by the reader, and a leftover script.
- A Compute Engine delete lab that names the disk and the reserved IP address that can stay.
- A local Python service as the hands-on route.
- Eight labs, two Python exercises, thinking exercises, checkpoint questions, and a 90-minute project with an offline route.

Labs 1, 2, 4 and 5 ask for a decision. Lab 8 deletes a Compute Engine VM and checks what stays. The project uses a deploy from source, with names that the labs do not use.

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

The configurations page, accessed 25 December 2026, says a configuration is a named set of gcloud properties. The starting configuration is named `default`. Only one configuration is active at a time. `gcloud config set project` sets the project on the active configuration. https://docs.cloud.google.com/sdk/docs/configurations

**TESTED** on 25 December 2026. Google Cloud CLI 596.0.2 was installed from the macOS ARM archive. `CLOUDSDK_CONFIG` pointed at a fresh directory. No login was run. `gcloud auth list` printed `No credentialed accounts.` These commands were run:

```
gcloud config configurations create lab-a
gcloud config configurations create lab-b
gcloud config configurations activate lab-a
gcloud config set project example-project-a
gcloud config configurations activate lab-b
gcloud config set project example-project-b
gcloud config configurations list
```

The list was:

```
NAME     IS_ACTIVE  ACCOUNT  PROJECT            COMPUTE_DEFAULT_ZONE  COMPUTE_DEFAULT_REGION
default  False
lab-a    False               example-project-a
lab-b    True                example-project-b
```

`gcloud config list` then showed `project = example-project-b` and `Your active configuration is: [lab-b]`. `gcloud auth list` still printed `No credentialed accounts.` A Compute Engine or Cloud Run call was not made.

### Cloud Storage

The Cloud Storage overview, accessed 25 December 2026, says Cloud Storage stores data as objects in buckets. Every bucket belongs to a project. An object is an immutable piece of data, such as `puppy.png`. https://docs.cloud.google.com/storage/docs/introduction

No bucket was created. **NOT RUN**.

### Compute Engine

The instances page, accessed 25 December 2026, says each instance belongs to a project. When the reader creates an instance, they specify the zone, the operating system and the machine type. Deleting an instance removes it from the project. https://docs.cloud.google.com/compute/docs/instances

The overview page says a VM instance is a zonal resource. A zone name combines a letter with the region, for example `asia-east1-a`. https://docs.cloud.google.com/docs/overview

The delete-instance page, rechecked 25 December 2026, says that by default deleting a compute instance deletes the instance and its attached resources. To preserve a boot or non-boot disk, set the auto-delete setting of the disk to `false`. To reuse the static external IP address, unassign the IP address. The page also says that if disks or external IP addresses are preserved, those charges continue. https://docs.cloud.google.com/compute/docs/instances/deleting-instance

The static external IP page, rechecked 25 December 2026, says an ephemeral IP address is released if the resource is stopped or deleted. A static external IP address can stay reserved after the resource is deleted. https://docs.cloud.google.com/compute/docs/ip-addresses/reserve-static-external-ip-address

The Persistent Disk page says a zonal Persistent Disk is accessible only within one specific zone. https://docs.cloud.google.com/compute/docs/disks/persistent-disks

No instance was created. **NOT RUN**.

### Artifact Registry

The Artifact Registry overview, accessed 25 December 2026, says the service stores packages and Docker container images. Those images can be deployed to Cloud Run. A project can have several regional repositories. https://docs.cloud.google.com/artifact-registry/docs/overview

The manage-images page, rechecked 25 December 2026, says that if a tag is already in use, tagging another version moves the tag from the original version to the newly tagged version. The push page says that when tag immutability is enabled, a tag must always reference the same digest, and a push that reuses the tag on another version is refused. https://docs.cloud.google.com/artifact-registry/docs/docker/manage-images and https://docs.cloud.google.com/artifact-registry/docs/docker/pushing-and-pulling

No repository was created. **NOT RUN**.

### Cloud Run

The manage-services page, accessed 25 December 2026, says a service is created by deploying a container image to it for the first time. Each service receives a permanent `run.app` URL. Deleting a service deletes all revisions of that service. Deleting a service does not automatically remove container images from Artifact Registry. Deleting a service that has Eventarc triggers does not automatically delete those triggers. https://docs.cloud.google.com/run/docs/managing/services

The deploy-from-source page, rechecked 25 December 2026, says `gcloud run deploy SERVICE --source .` uses buildpacks and Cloud Build. Source deployments use Artifact Registry. If the repository `cloud-run-source-deploy` is missing in the deploy Region, the feature creates that repository. After the deploy, the new revision serves the traffic. https://docs.cloud.google.com/run/docs/deploying-source-code

The build-worker-pools page, rechecked 25 December 2026, says that when source is deployed to Cloud Run, the source is stored in a Cloud Storage bucket. Cloud Build builds the code into a container image and pushes that image to an image registry. Cloud Run imports the built image. https://docs.cloud.google.com/run/docs/configuring/services/build-worker-pools

The Cloud Build results page says a build has a build log, and the build history lists recent builds. https://docs.cloud.google.com/build/docs/view-build-results

The Cloud Run logging page says Cloud Run sends request logs, container logs and system logs to Cloud Logging. https://docs.cloud.google.com/run/docs/logging

The Python quickstart’s clean-up tells the reader to delete the Artifact Registry repository and the Cloud Run service. It does not name the source bucket, the build record or the logs as items that delete removes. https://docs.cloud.google.com/run/docs/quickstarts/build-and-deploy/deploy-python-service

A Cloud Run deploy was **NOT RUN**. The project inventory is taken from those pages and labelled as documentation. The build-worker-pools page says the source is stored in a Cloud Storage bucket and does not give that bucket’s name for a service deploy. The project uses a supplied bucket name for that documented bucket.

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

### Lab 1 — Who gains a folder role (investigation)

- **Teaches:** a role granted on a folder is inherited by the projects in that folder.
- **Reader controls:** organisation `lab.example` contains folder `Teaching` and folder `Other`. Project `lab-store` is in `Teaching`. Project `other-store` is in `Other`. A Viewer role is granted on folder `Teaching`.
- **On screen:** which projects inherit the role.
- **Rules:** `lab-store` inherits the role. `other-store` does not. The hierarchy page says IAM roles granted on a folder are inherited by all project and folder resources in that folder.
- **Failure to discover:** give the role to every project in the organisation, or deny it to `lab-store` because the grant was not made on the project.
- **Sketch:** two folders and two projects.
- **Simplified:** supplied names. No IAM policy was read.

### Lab 2 — Which project the next command uses (investigation)

- **Teaches:** the active configuration supplies the project, and a configuration can be created with no login.
- **Reader controls:** read the recorded `gcloud config configurations list` from section 4. `lab-a` is inactive and names `example-project-a`. `lab-b` is active and names `example-project-b`. `default` is inactive and names no project. A later command omits `--project`.
- **On screen:** the project that command uses.
- **Rules:** the command uses `example-project-b`. The list was recorded with no credentialed account. The configurations page says only one configuration is active, and `gcloud config set project` sets the project on the active configuration.
- **Failure to discover:** use `example-project-a` because `lab-a` was created first, or expect the list to fail because nobody logged in.
- **Sketch:** the recorded three-row list.
- **Simplified:** the recorded local list. No cloud resource was called.

### Lab 3 — Which identity the job uses (investigation)

- **Teaches:** a service account identifies a workload.
- **Reader controls:** person `ada@lab.example` starts a local job. The job is attached to service account `runner@lab-store.iam.gserviceaccount.com`. Choose which identity the job uses.
- **On screen:** the chosen identity.
- **Rules:** the job uses `runner@lab-store.iam.gserviceaccount.com`. The service-account page says a service account is typically used by an application or a compute workload.
- **Failure to discover:** give the job the person’s account because the person started it.
- **Sketch:** two identity cards.
- **Simplified:** supplied names. No service account was created.

### Lab 4 — Can this disk attach (investigation)

- **Teaches:** a zonal Persistent Disk is accessible only in its own zone.
- **Reader controls:** disk `lab-disk` is a zonal disk in `europe-west1-b`. Instance `lab-a` is in `europe-west1-b`. Instance `lab-c` is in `europe-west1-c`. Choose whether the disk can attach to each instance.
- **On screen:** attach or refuse for each instance.
- **Rules:** `lab-a` can use the disk. `lab-c` cannot. The Persistent Disk page says a zonal Persistent Disk is accessible only within one specific zone.
- **Failure to discover:** attach the disk to `lab-c` because both instances are in region `europe-west1`.
- **Sketch:** one disk and two zone cards.
- **Simplified:** a supplied record. No disk was created.

### Lab 5 — Which image the tag runs (investigation)

- **Teaches:** when tag immutability is off, pushing the same tag again moves the tag to the new version.
- **Reader controls:** repository `lab-repo` has tag immutability off. The first push stores image `notes` with tag `lab` and digest `sha256:aaa`. A second push stores a different image with the same tag `lab` and digest `sha256:bbb`. A runtime then pulls `notes:lab`.
- **On screen:** the digest the tag points at after the second push.
- **Rules:** the tag points at `sha256:bbb`. The manage-images page says a tag already in use moves to the newly tagged version. If immutability had been on, the push page says the reused tag would be refused. No image was pushed. **NOT RUN**.
- **Failure to discover:** keep `sha256:aaa` because it was pushed first.
- **Sketch:** two digest cards and one tag.
- **Simplified:** the documented tag rule. No registry was used.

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

### Lab 8 — What a VM delete leaves (build)

- **Teaches:** deleting a VM removes the instance. A disk with auto-delete off stays, and a reserved external IP address stays reserved until it is released.
- **Reader controls:** instance `lab-vm` has boot disk `lab-boot` with auto-delete true, extra disk `lab-data` with auto-delete false, and reserved external IP `lab-ip`. Delete `lab-vm`. Then release `lab-ip` and delete `lab-data`.
- **On screen:** the names that remain after the VM delete, and the names that remain after the later deletes.
- **Rules:** after the VM delete, `lab-vm` and `lab-boot` are gone. `lab-data` and `lab-ip` remain. After the disk delete and the IP release, nothing in that lab inventory remains. The delete page says a disk stays when auto-delete is false, and a static IP is kept for reuse by unassigning it. The static IP page says an ephemeral address is released when the resource is deleted, and a static address can remain reserved. No instance was deleted. **NOT RUN**.
- **Failure to discover:** treat the extra disk or the reserved IP as gone because the VM is gone.
- **Sketch:** a VM card, a disk card and an IP card.
- **Simplified:** the documented delete rules, applied locally.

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

**Check values, written here and tested by the script.** Inventory `[{"name": "lab-vm", "deleted_by": "delete-vm"}, {"name": "lab-boot", "deleted_by": "delete-vm"}, {"name": "lab-data", "deleted_by": "delete-disk"}, {"name": "lab-ip", "deleted_by": "release-ip"}]` with commands `["delete-vm"]` returns `["lab-data", "lab-ip"]`. The same inventory with `["delete-vm", "delete-disk", "release-ip"]` returns `[]`.

### Thinking 1

**Task.** A role is granted on folder `Teaching`. Project `lab-store` is in that folder. Does the project inherit the role?

**Answer.** Yes. The hierarchy page says a role granted on a folder is inherited by the projects in that folder.

### Thinking 2

**Task.** The recorded list shows `lab-b` active with project `example-project-b`. A command omits `--project`. Which project does that command use?

**Answer.** `example-project-b`, the project on the active configuration.

### Thinking 3

**Task.** An alerts-only budget sends an email. Does that email, by itself, stop the spend?

**Answer.** No. The budgets page says the alert email tells the recipient how spend is tracking. Stopping spend needs a separate cost-control response.

### Thinking 4

**Task.** A service delete finished. The image is still in Artifact Registry. Does that contradict the Cloud Run delete page?

**Answer.** No. The page says deleting a service does not automatically remove container images from Artifact Registry.

### Checkpoint

1. **What three levels can the resource hierarchy contain?** Organisation, optional folders, and projects.
2. **What is a service account typically used by?** An application or a compute workload, rather than a person.
3. **What does `gcloud config set project` change?** The project on the active configuration. The recorded list was made with no login.
4. **Where does a Cloud Storage bucket belong?** In a project.
5. **What does a reader specify when creating a Compute Engine instance?** The zone, the operating system and the machine type.
6. **How long are `_Required` log entries retained?** 400 days. That period cannot be changed.
7. **After the lab VM delete, which names remain?** `lab-data` and `lab-ip`.
8. **What did the local service on port 18091 print?** `shipped`.

---

## 7. The project

**Question.** What did this deploy from source create, and what is left after the delete list?

**Level.** Intermediate.  
**Time.** 90 minutes.  
**Needs.** This chapter. Python for the local service, or the offline route. No Google Cloud account.

### Files to ship

- A local Python service that prints `shipped` on port 18091, and a stop step.
- A documented inventory for a deploy from source of service `shop`: Cloud Storage bucket `source-bucket`, Cloud Build `source-build`, Artifact Registry repository `cloud-run-source-deploy`, image `shop-image`, service `shop`, revision `shop-00001`, service logs `service-logs`, and build logs `build-logs`. The inventory is labelled as documentation. It is not a live deploy.
- A delete list written by the reader.
- A script that applies that list and prints the names left.
- The recorded local reply, the stop result, the reader’s delete list, and the leftover names.

### Loop

1. **Question.** Write the question above.
2. **Collect.** Start the local service and record the reply. Write the documented source-deploy inventory.
3. **Inspect.** Write the delete list. Run the leftover script and record the names that remain.
4. **Explain.** Say what the documentation says the source deploy creates. Say which of those items the quickstart clean-up deletes. Say that the Cloud Run deploy was not run. Say what the local service did.
5. **Report.** The question, the inventory, the delete list, the leftover names, the local reply and the stop check.
6. **Clean up.** Stop the local service and check that the port no longer answers.

### Recorded answer, for the coding agent

**TESTED** local service: `curl` to port 18091 printed `shipped`.

Documented inventory, from the source-deploy pages: bucket `source-bucket`, build `source-build`, repository `cloud-run-source-deploy`, image `shop-image`, service `shop`, revision `shop-00001`, logs `service-logs` and `build-logs`.

The reader’s delete list, matching the quickstart clean-up: `delete-service` and `delete-repository`.

**TESTED** leftover script, applied locally:
- after `delete-service` and `delete-repository`: `source-bucket`, `source-build`, `service-logs`, `build-logs`
- after those two commands plus `delete-bucket`, `delete-build` and `delete-logs`: no names from that inventory

The Cloud Run deploy and the Cloud Run delete were **NOT RUN**.

The lab server on port 18092 printed `lab-ready` and, after stop, the next request failed with `URLError`. The project stop uses port 18091. Stopping 18091 was not repeated in this rewrite, so that stop is **NOT RUN** on this pass. The earlier research turn recorded that nothing was listening on 18090 after that earlier service stopped.

### Rubric

The report lists every documented source-deploy item, the delete list the reader wrote, and the leftovers the script printed. It says the inventory comes from the documentation. It includes the local reply. It does not include a key. It does not start a paid resource. It does not call the local Python service Cloud Run.

### Offline route

Use the recorded local reply and the leftover names above.

### Optional account route

**NOT RUN.** If a later reader uses an account they already have, the route starts with a budget alert and a least-privilege service account. It deploys from source only if that account already exists. It ends by deleting the service, the repository, the source bucket, the build record and the logs, and by checking each list. This brief does not create that account.

### iTERMiNAL

The terminal can run the local Python service. Do not claim that a panel deploys Cloud Run.

---

## 8. Risks, disputed points and anything you could not verify

### Checked on the research machine

| Check | Result | Use in the chapter |
| --- | --- | --- |
| Local service on 18091 | `shipped` | Project |
| Lab service on 18092 | `lab-ready`, then `URLError` after stop | Section 4 |
| gcloud configurations | `lab-b` active, project `example-project-b`, no credentialed account | Lab 2 and section 4 |
| Leftover script | `source-bucket`, `source-build`, `service-logs`, `build-logs` after the quickstart deletes; empty after the full list | Project |
| Lab VM leftovers | `lab-data`, `lab-ip` after `delete-vm` | Lab 8 and exercise B |

### Could not verify

| Item | Why | What the chapter may say |
| --- | --- | --- |
| A Cloud Run deploy | No account and no Docker | Quote the source-deploy pages. Mark the deploy **NOT RUN**. |
| A live Compute Engine delete | No account | Quote the delete and static-IP pages. Mark the delete **NOT RUN**. |
| Project port 18091 after stop | The rewrite left that server running | The reader’s project still stops it. This pass did not re-record that stop. |

### Risks

- A reader may treat the local Python service as Cloud Run. The chapter keeps those two apart.
- A reader may treat a service delete as a full clean-up. The project leftover script checks the bucket, the build and the logs. Lab 8 checks the disk and the reserved IP.

### Split

One 162-minute chapter can teach the basics named in this brief. A second chapter is the right place for VPC design, detailed IAM and production operations. This brief does not cut a named topic to make room.

### Lead decisions

Do not choose file names, lab IDs or widget structure. Chapter ID `gcp` is proposed.

### Decisions already made

1. New chapter after `#cloud`.
2. Needs `#cloud`.
3. Project: 90 minutes. Question: What did this deploy from source create, and what is left after the delete list?
4. Planned time: 162 minutes.
5. Labs 1, 2, 4 and 5 are decisions. Lab 8 deletes a VM and checks the leftovers.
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
