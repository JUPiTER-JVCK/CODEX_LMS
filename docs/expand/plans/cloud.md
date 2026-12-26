# Build plan: Cloud Computing

This plan is for expanding chapter `cloud`. It is a build plan. It is not chapter prose. Gotti approved it on 26 December 2026, with the changes in that approval. The chapter may now be built from this plan.

Brief: `docs/expand/research/cloud.md`. Checks: `docs/expand/research/cloud-checks.py`. The brief is unverified in places. Every claim the chapter prints is rechecked against the cited source or a real run on the day of writing. Do not invent command output. Run it, or mark it NOT RUN.

Access date for sources fetched for this plan: **26 December 2026** (America/New_York). The brief’s own access date was 25 December 2026.

## Identity

| Item | Value |
| --- | --- |
| ID | `cloud` |
| Title | Cloud Computing. The brief keeps this title. This plan keeps it. |
| Part | Servers and Cloud (`srv`) |
| Place | After the new `#docker` chapter, before `#terraform`. |
| File number now | `0780` in `data/placements.json`. The lead places `#docker` and may renumber. |
| Level | intermediate |
| Current stated time | 65 minutes. Formula recount of the current compiled chapter: 65.253 minutes, which rounds to 65. |
| Planned time | 176 minutes. Recount after the text exists. Stay inside 160–180. |
| Kept project time | 60 minutes, on `cloud-pr-ship-the-lab-api`. Outside the chapter total. |
| New project time | 90 minutes, on `cloud-pr-lose-a-zone`. Outside the chapter total. |
| Current project time | 60 minutes |

`needs` stay `#servers`, `#containers`, `#addressing`. At most three. `#docker` is a link, and the project’s scan step, once that chapter exists. It is not a fourth `needs` slot.

The current source still records `after: apis`. Placement order already puts `#cloud` after `#containers` and before `#terraform`. `PLAN.md` puts `#docker` after `#containers` and before `#cloud`. The expansion therefore sits after `#docker`. The brief’s sentence that the chapter stays after `#containers` is out of date.

Curriculum map number now: 082. The brief’s “curriculum number 080” is wrong. On the current map, 080 is `#servers`. The lead owns the map.

The chapter source is `chapters/ch_4_cloud.py`. `data/base/` has no `cloud.json`. Confirmed.

## What the reader can do

Keep the four current goals, rewritten so they name the idea first and the three providers second. Add the brief’s extra goals:

- Say that a region holds zones, and that a zone is a failure domain inside the region. Name the AWS and Azure term availability zone, and the Google Cloud term zone.
- Compute usable addresses for one subnet on AWS, Azure and Google Cloud. Say that Google Cloud reserves four addresses in a primary range, and that AWS and Azure reserve five.
- Say which of those providers’ instance firewalls can write a deny rule, and which can write only allow rules.
- Say that a load balancer sends requests to healthy copies, and that autoscaling changes how many copies run.
- Define a recovery point and a recovery time from the NIST glossary, and read both from a backup schedule.
- Match one service across AWS, Azure and Google Cloud from the matching table.
- Say which of two designs still serves requests after one zone is lost, and what the illustrative monthly cost of each design is.

The taught path needs no cloud account. AWS, Azure and Google Cloud accounts are not used.

## Current IDs, and what happens to each

Every existing ID stays. None is renamed. None is reused. Readers’ progress is stored under these IDs.

### Chapter and headings

| ID | Kind | Now | Fate |
| --- | --- | --- | --- |
| `cloud` | chapter | Cloud Computing | Stays. Title stays. |
| `models` | H2 | What you are actually renting | Stays. Heading may change. Teach the idea first. |
| `regions` | H2 | Regions, zones and latency | Stays. Add the three zone names. Keep the latency floor. |
| `compute` | H2 | Compute: VMs, containers and functions | Stays. Name the three providers in the table already started. |
| `functions` | H3 | Functions | Stays. Keep the local handler. |
| `storage` | H2 | Storage: block, file and object | Changes. Keep block, file, object, and the slash-in-a-key sentence. AWS-only default-public and presigned-limit sentences leave this chapter. |
| `vpc` | H2 | Networking: VPCs, subnets and security groups | Changes. Keep the private-network pieces. Add Azure five and Google Cloud four. Heading may drop the AWS-only name as the only name. |
| `iam` | H2 | IAM: who may do what | Changes. Teach principal, action, resource and policy first, then the three names. Keep default deny, matching allow, and matching deny. |
| `iac` | H2 | Infrastructure as code | Stays short. Keep `plan` before `apply` and the link to `#terraform`. |
| `cost` | H2 | Cost and safety | Changes. Keep the habits and the labelled illustration. Add the two-design arithmetic, still labelled as illustration. |
| `homelab` | H2 | Cloud, homelab or both? | Stays. |
| `practice` | H2 | Practice | Stays. Holds the new exercises, the rewritten checkpoint, and the rewritten project. |
| `real` | H2 | See it for real: your cloud account | Changes. A reader who already has one provider CLI may run it. The taught path uses captured or skipped output. No account is required. |
| `your-cloud-account` | H3 | Your cloud account | Changes with `real`. Same rule: optional, and NOT RUN unless that CLI is present. |
| `glossary-and-next-steps` | H2 | Key terms and what comes next | Changes. Next link stays `#terraform`. Add the new terms. |
| `1-containerise` | project H3 | 1. Containerise | Stays. ID stays. |
| `2-make-it-twelve-factor-friendly` | project H3 | 2. Make it twelve-factor friendly | Stays. ID stays. |
| `3-check-what-you-ship` | project H3 | 3. Check what you ship | Changes. When `#docker` is added, this Trivy step becomes a link to `#docker`. That change happens in the same commit as the Docker chapter. ID stays. |
| `4-deploy-optional-with-a-budget-alarm-in-place` | project H3 | 4. Deploy (optional, with a budget alarm in place) | Stays as the optional deploy step. A real cloud deploy is NOT RUN unless the reader already has an account. |
| `5-stretch-goals` | project H3 | 5. Stretch goals | Stays. ID stays. |

The opening paragraphs have no heading ID. They stay as the opening. The first sentence stays: the cloud is other people’s computers, rented through an API.

### Exercises, checkpoint, project

| ID | Kind | Fate |
| --- | --- | --- |
| `cloud-ex-a-tiny-policy-evaluator` | Python `decide` | Stays. Check values stay. Case-insensitive actions, case-sensitive resources. |
| `cloud-ex-design-a-small-deployment` | Thinking | Stays the same task. The ID stays. Extend the task: keep the lab API, the database, the subnets, the inbound rules, the password, the deploy and the day-one bill and breach checks. Add zones, the three firewall names, and a backup. Do not replace it with a different task. A different task would need a new ID. |
| `cloud-ch-cloud-checkpoint` | Checkpoint | Changes. Five questions become eight. Questions that named only AWS are rewritten. ID stays. |
| `cloud-pr-ship-the-lab-api` | Project | Stays. Title, time, question and step IDs stay. Only step `3-check-what-you-ship` changes, to a link to `#docker`. Readers who finished this project keep that tick. |

### Widgets and the command card

| ID | Kind | Fate |
| --- | --- | --- |
| `art` | picture widget, added at build from `data/placements.json` | Stays. Caption may change with the lead. Counts 0 minutes. |
| `vpclab` | lab widget in `src/ws-4-cloud.js` | Changes. Retell with general names first. Still a counted lab: 5 minutes. |
| `iamsim` | lab widget in `src/ws-4-cloud.js` | Changes. Retell with general names first. Still a counted lab: 5 minutes. |
| `cmd-aws` | command card. Current heading: `aws`. Category `srv-cloud`. | Stays. Card ID stays. Using `aws` needs an account: those example commands are NOT RUN here. The card already names `az` and `gcloud`. |

`data/redirects.json` still maps old `cloud/cmd-docker` to `containers/cmd-docker`. Leave that redirect.

The user’s note listed sections `models`, `regions`, `compute`, `storage`, `vpc`, `iam`, `iac`, `cost`, `homelab`, `practice`, `real`, `glossary-and-next-steps`; exercises `cloud-ex-a-tiny-policy-evaluator` and `cloud-ex-design-a-small-deployment`; checkpoint `cloud-ch-cloud-checkpoint`; project `cloud-pr-ship-the-lab-api`; widget `vpclab`. The chapter also has `functions`, `your-cloud-account`, the five project H3 IDs, `iamsim`, `art`, and `cmd-aws`. Those are in the tables above.

## New IDs

Proposed. They stay as written only after Gotti approves this plan. None of these strings is in use.

| ID | Kind |
| --- | --- |
| `firewalls` | H2. Which rules can deny |
| `failure` | H2. Zones, load balancing, autoscaling, backups, recovery |
| `names` | H2. Matching services across AWS, Azure and Google Cloud |
| `mistakes` | H2. Common mistakes |
| `in-short` | H2. In short, if the builder adds the STYLE.md block. Skip the ID if the summary stays only in `CHAPTER()`. |
| `lab-cloud-patch` | Lab 1. Who patches the machine |
| `lab-cloud-addresses` | Lab 2. Usable addresses on three providers |
| `lab-cloud-deny` | Lab 3. Which firewall can deny |
| `lab-cloud-zone` | Lab 4. Lose one zone |
| `lab-cloud-recovery` | Lab 5. Recovery point and recovery time |
| `lab-cloud-scale` | Lab 6. Autoscaling changes the copy count |
| `lab-cloud-match` | Lab 7. Match the name |
| `lab-cloud-designs` | Lab 8. A different pair of designs |
| `cloud-ex-deny-and-boundary` | Python A. `effective` |
| `cloud-ex-usable-addresses` | Python B. `usable_addresses` |
| `cloud-ex-zone-and-database` | Thinking. Brief thinking 1 |
| `cloud-ex-public-copies` | Thinking. Brief thinking 2 |
| `cloud-ex-scale-back` | Thinking. Brief thinking 3 |
| `cloud-ex-same-zone-copy` | Thinking. Brief thinking 4 |
| `cloud-pr-lose-a-zone` | Project. Which design survives losing a zone |

New pictures, if drawn, are original drawings. They count 0. They are not extra widgets unless the builder uses `art`.

## Sections and minutes

Formula in `tools/restructure.py`: words / 200 + non-empty code lines / 6 + 0.5 per runnable (`run` or `jsrun`) + 12 per Python or JavaScript exercise + 5 per terminal or thinking exercise + 1 per checkpoint question + 5 per lab widget. Command cards, pictures (`art`) and the project count 0. ASCII, JSON, shell, file and other non-runnable listings still count as code lines.

The brief’s mix of 12,000 words, 48 code lines and 8 labs would not survive a recount. The current chapter already has 116 non-empty code lines, 2,298 words, 4 runnables, 2 lab widgets, 1 Python exercise, 1 thinking exercise and 5 questions, for 64.823 raw minutes. `vpclab` and `iamsim` stay, so they still count 5 each. Kept listings such as `main.tf` still count. This plan therefore budgets 10 counted labs and about 120 code lines, and cuts the brief’s word target so the total stays inside 160–180.

### Mix

| Item | Count | Minutes |
| --- | ---: | ---: |
| Prose | 7,000 words | 7,000 / 200 = **35** |
| Code | 120 lines | 120 / 6 = **20** |
| Runnable examples | 4 | 4 × 0.5 = **2** |
| Labs | 10 | 10 × 5 = **50** |
| Python exercises | 3 | 3 × 12 = **36** |
| Thinking exercises | 5 | 5 × 5 = **25** |
| Checkpoint questions | 8 | 8 × 1 = **8** |
| **Total** | | **176** |

**35 + 20 + 2 + 50 + 36 + 25 + 8 = 176 minutes.** The three Python exercises are the kept `decide` exercise, Python A and Python B. The five thinking exercises are the kept design exercise and the brief’s four thinking tasks. The ten labs are `vpclab`, `iamsim` and Labs 1 to 8.

### Section budgets (must sum to 176)

| Section ID | Words | Code lines | Runnables | Labs | Py | Think | Q | Minutes |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| opening + `models` | 700 | 4 | 0 | 1 | 0 | 0 | 0 | 9.167 |
| `regions` | 400 | 6 | 1 | 0 | 0 | 0 | 0 | 3.500 |
| `compute` + `functions` | 550 | 17 | 1 | 0 | 0 | 0 | 0 | 6.083 |
| `storage` | 400 | 5 | 0 | 0 | 0 | 0 | 0 | 2.833 |
| `vpc` | 700 | 13 | 1 | 2 | 0 | 0 | 0 | 16.167 |
| `firewalls` | 450 | 0 | 0 | 1 | 0 | 0 | 0 | 7.250 |
| `iam` | 600 | 18 | 0 | 1 | 1 | 0 | 0 | 23.000 |
| `failure` | 850 | 4 | 0 | 3 | 0 | 0 | 0 | 19.917 |
| `names` | 550 | 0 | 0 | 1 | 0 | 0 | 0 | 7.750 |
| `cost` | 450 | 19 | 1 | 1 | 0 | 0 | 0 | 10.917 |
| `iac` | 300 | 32 | 0 | 0 | 0 | 0 | 0 | 6.833 |
| `homelab` | 200 | 0 | 0 | 0 | 0 | 0 | 0 | 1.000 |
| `mistakes` | 200 | 0 | 0 | 0 | 0 | 0 | 0 | 1.000 |
| `real` | 100 | 2 | 0 | 0 | 0 | 0 | 0 | 0.833 |
| `glossary-and-next-steps` | 150 | 0 | 0 | 0 | 0 | 0 | 0 | 0.750 |
| `practice` | 400 | 0 | 0 | 0 | 2 | 5 | 8 | 59.000 |
| **Sum** | **7,000** | **120** | **4** | **10** | **3** | **5** | **8** | **176.000** |

Word check: 700+400+550+400+700+450+600+850+550+450+300+200+200+100+150+400 = 7,000.

Line check: 4+6+17+5+13+18+4+19+32+2 = 120.

Row minutes: 9.167+3.500+6.083+2.833+16.167+7.250+23.000+19.917+7.750+10.917+6.833+1.000+1.000+0.833+0.750+59.000 = 176.000.

Code lines by section, planned: `models` keeps the shared-responsibility ASCII (4). `regions` keeps the latency runnable (6). `compute` keeps the handler runnable (17). `storage` keeps a short object-store listing with a **fixed** bucket name (5). `vpc` keeps the subnet runnable, rewritten for three providers (13). `iam` keeps the policy JSON (18). `failure` may add a short labelled fixture listing (4). `cost` keeps the illustration runnable (19). `iac` keeps `main.tf` (26) and the Terraform shell listing (6). `real` keeps two identity commands (2). If a listing is dropped, recount. Stay inside 160–180.

Runnable examples: latency, handler, subnet plan, cost illustration. Four.

Labs in sections: `lab-cloud-patch` in `models`; `vpclab` and `lab-cloud-addresses` in `vpc`; `lab-cloud-deny` in `firewalls`; `iamsim` in `iam`; `lab-cloud-zone`, `lab-cloud-recovery` and `lab-cloud-scale` in `failure`; `lab-cloud-match` in `names`; `lab-cloud-designs` in `cost`.

The `$RANDOM` token in the current `aws s3 mb s3://lab-reports-$RANDOM` listing does **not** stay. The expanded listing uses the fixed name `lab-reports-12345`, which the next current line already uses. Tests must not depend on a random value. If any later example still prints a random token, the test ignores that token and checks the rest.

## What stays, what changes, what is new

Stays: chapter ID and title; the opening sentence; NIST’s five characteristics; the service-model table; regions, zones and the latency floor; VMs, containers, functions and the local handler; block, file and object storage; the private-network pieces; `vpclab` and `iamsim`; IAM evaluation in one account; the `decide` exercise and its check values; the short Terraform file; the cost habits and the labelled rate table; the homelab comparison; `needs`; every existing ID.

Changes: the chapter teaches the idea first, then the AWS, Azure and Google Cloud names. Time moves from 65 to 176. `cloud-pr-ship-the-lab-api` stays, and only its Trivy step becomes a link to `#docker`. The new project `cloud-pr-lose-a-zone` asks which design survives losing a zone. AWS-only depth leaves: the April 2023 sentence, the 12-hour console limit, the 7-day CLI limit, service control policies. Reserved addresses add Azure and Google Cloud. The firewall section names the three instance controls and the AWS network ACL. Checkpoint questions are rewritten and three are added. `cloud-ex-design-a-small-deployment` keeps the same task and is extended. See it for real no longer assumes an account. `$RANDOM` is removed.

New: sections `firewalls`, `failure`, `names`, `mistakes`; eight new labs; Python A and Python B; four new thinking exercises; the two-zone local project route and its offline route; the matching-service table; the later-AWS list, which this chapter does not teach.

## Labs

Ten working labs. Each works offline in the page. Keyboard. One column near 390 px. Light and dark. State not by colour alone. Step buttons when motion is reduced. Each lab says once that it is a simplified model. Labs show the evidence and hide only the answer. No lab box can be answered by copying a line from the evidence. Ask what the evidence means, what caused it, or what to do next. For a why or what-next question, use choices with believable wrong options, and give each option its own message. Use a typed box only for a number, a name, or another short value. The Check result sits directly under the button and is on screen after Check. Long listings scroll in their own box and have their own names. Accept reasonable answers: letter case, common names and paths. A wrong answer says which box is wrong and where to look.

`vpclab` and `iamsim` stay interactive widgets. They keep their current teaching rules, retold with general names first. A page test still toggles a route, a public IP and a security-group rule in `vpclab`, and still shows allow, explicit deny and implicit deny in `iamsim`. They are not given new Check boxes unless the builder needs them for the three-name retelling.

### Lab 1 — `lab-cloud-patch`

- **Evidence on screen:** three model cards, IaaS, PaaS and SaaS, and a control that marks who patches the operating system.
- **Answer:** IaaS: the reader, written as you. PaaS: the provider. SaaS: the provider.
- **Accept:** `you`, `You`, `the customer`, `the reader`, `I`; `provider`, `Provider`, `the provider`, `the cloud provider`. Letter case is ignored. Leading and trailing space is ignored.
- **Wrong:** marking the provider as the patch owner for IaaS. Message: `The IaaS box is wrong. In IaaS the operating system is on your side of the line. Look at the service-model table in this section.` Marking the reader as the patch owner for SaaS. Message: `The SaaS box is wrong. For SaaS the provider runs the application and the machine under it. Look at the SaaS row of the same table.` An empty box. Message: `The IaaS box is empty. Mark who patches the operating system, then check again.`

### Lab 2 — `lab-cloud-addresses`

- **Evidence on screen:** subnet `10.20.0.0/20`, which has 4,096 addresses; a provider choice; the reserved-address list for that provider; a count field.
- **Answer:** AWS 4,091. Azure 4,091. Google Cloud 4,092. For Google Cloud the unusable addresses are `10.20.0.0`, `10.20.0.1`, `10.20.15.254` and `10.20.15.255`.
- **Accept:** `4091`, `4,091`, `4 091`, `4091 addresses`. Same pattern for `4092`. Provider names: `aws`, `AWS`, `Amazon`; `azure`, `Azure`; `google`, `Google`, `Google Cloud`, `GCP`, `gcp`. Letter case is ignored.
- **Wrong:** `4096` for any provider. Message: `The count box is wrong. 4,096 is the size of the subnet. Some addresses are reserved. Read the reserved list for the provider you chose.` `4091` for Google Cloud. Message: `The count box is wrong. Google Cloud reserves four addresses in a primary range, not five. Look at the four addresses listed for this `/20`.` `4092` for AWS or Azure. Message: `The count box is wrong. AWS and Azure each reserve five addresses. Look at the reserved list for the provider you chose.`

### Lab 3 — `lab-cloud-deny`

- **Evidence on screen:** three control cards: AWS security group, Azure network security group, Google Cloud VPC firewall rule. An Add deny control. After the attempt: accepted or refused, and that the control is stateful.
- **Answer:** AWS security group: refused. Azure network security group: accepted. Google Cloud VPC firewall rule: accepted. All three are stateful, so a reply to an allowed request is allowed.
- **Accept:** `refused`, `no`, `No`, `cannot deny`, `allow only`; `accepted`, `yes`, `Yes`, `can deny`. Stateful: `yes`, `stateful`. Letter case is ignored.
- **Wrong:** expecting an AWS security group to store a deny. Message: `The AWS security group box is wrong. That control stores allow rules only. Look at the AWS security-group card, then try Add deny again.` Saying an Azure network security group cannot deny. Message: `The Azure box is wrong. A network security group rule’s action is Allow or deny. Look at the Azure card.` Saying any of the three is stateless. Message: `The stateful box is wrong. These three controls remember an allowed request and allow the reply. Look at the note under the cards.`

The lab may name the AWS network ACL as a different control that can deny. It does not ask the reader to write ACL rules.

### Lab 4 — `lab-cloud-zone`

- **Evidence on screen:** two zone cards; a placement of two copies; a Fail zone control; whether a healthy copy still answers.
- **Answer:** two copies in one zone both disappear when that zone is lost. One copy in each of two zones leaves one copy. A load balancer with no healthy copy cannot answer.
- **Accept:** `no`, `No`, `does not survive`, `0 copies`; `yes`, `Yes`, `survives`, `1 copy`. Zone names: `zone A`, `Zone A`, `A`, `zone-a`. Letter case is ignored.
- **Wrong:** calling two copies in one zone zone-redundant. Message: `The placement box is wrong. Both copies sit in the zone that failed. Put one copy in the other zone, then fail a zone again.` Expecting the load balancer to answer with no healthy copy. Message: `The answer box is wrong. The load balancer has no healthy copy left. Look at the two zone cards after Fail zone.`

### Lab 5 — `lab-cloud-recovery`

- **Evidence on screen:** a labelled fixture timeline. Backups at minute 0 and minute 60. Failure at minute 95. Restore takes 40 minutes.
- **Answer:** last backup at minute 60. Recovery-point gap 35 minutes. Recovery time 40 minutes.
- **Accept:** `35`, `35 minutes`, `35 min`; `40`, `40 minutes`, `40 min`; `60`, `minute 60`. Letter case is ignored.
- **Wrong:** `95` as the data lost. Message: `The recovery-point box is wrong. The failure minute is not the amount of data lost. Mark the last backup on the timeline, then subtract.` Using `40` as the recovery-point gap, or `35` as the recovery time. Message: `Those two boxes are swapped, or one of them is. Recovery point is the gap back to the last backup. Recovery time is how long the restore takes. Read both marks on the timeline.`

### Lab 6 — `lab-cloud-scale`

- **Evidence on screen:** a teaching group with minimum 2, desired 2 and maximum 4; a load control below or above the scale-out line; the copy count.
- **Answer:** load below the line keeps 2 copies. Load above the line raises the group to 4, and not above 4. The lab does not claim a provider’s real metric.
- **Accept:** `2`, `two`; `4`, `four`. Letter case is ignored.
- **Wrong:** a count above 4. Message: `The copy-count box is wrong. This group’s maximum is 4. Read the maximum on the group card.` A count of 1 after a zone story. Message: `The copy-count box is wrong. Autoscaling changes how many copies run. A zone loss is Lab 4. Set the load, then read the count.`

### Lab 7 — `lab-cloud-match`

- **Evidence on screen:** one idea from the matching table, and three name fields.
- **Answer:** object storage is S3, Blob Storage and Cloud Storage. A zone inside a region is Availability Zone on AWS, availability zone on Azure, and zone on Google Cloud. The other rows are the matching table in the brief, rechecked on the day of writing.
- **Accept:** object storage: `S3`, `s3`, `Amazon S3`; `Blob Storage`, `blob storage`, `Azure Blob Storage`, `Blobs`; `Cloud Storage`, `cloud storage`, `Google Cloud Storage`, `GCS`. Zone: `Availability Zone`, `availability zone`, `AZ`; `availability zone`, `Availability Zone`; `zone`, `Zone`. Letter case is ignored. Common product names are accepted.
- **Wrong:** Cloud Storage as the AWS object store. Message: `The AWS box is wrong. Cloud Storage is the Google Cloud name. Look at the object-storage row of the matching table.` One provider’s name in all three fields. Message: `The three name boxes do not match. Each provider has its own name. Fill AWS, Azure and Google Cloud from the same row.`

### Lab 8 — `lab-cloud-designs`

- **Evidence on screen:** design C and design D, each with its own illustration rates; a Fail one zone control. The monthly totals stay hidden until Check. These rates are not the rates in the cost example. They are not a checked provider price.
- **Question.** Ask which design still serves after one zone is lost, and what the reader gives up by choosing the cheaper design. These are choices. A monthly figure is not the answer.
- **Choices, which design still serves.** Correct: design D. Wrong: design C, because it is cheaper. Message: “Fail the zone, then read whether a copy remains.” Wrong: neither, because a load balancer cannot use two zones. Message: “Design D still has a copy in the zone that did not fail.”
- **Choices, what the cheaper design gives up.** Correct: it gives up the copy that would still serve. Design D costs more. Wrong: nothing, because both designs keep a copy. Message: “Design C puts both copies in the zone that failed.” Wrong: the monthly figure copied from the cost example. Message: “The choice is not a price copied from the cost example. Say which design still serves.”

## Practice

| ID | Kind |
| --- | --- |
| `cloud-ex-a-tiny-policy-evaluator` | Python, kept |
| `cloud-ex-deny-and-boundary` | Python A |
| `cloud-ex-usable-addresses` | Python B |
| `cloud-ex-design-a-small-deployment` | Thinking, kept ID, rewritten task |
| `cloud-ex-zone-and-database` | Thinking |
| `cloud-ex-public-copies` | Thinking |
| `cloud-ex-scale-back` | Thinking |
| `cloud-ex-same-zone-copy` | Thinking |
| `cloud-ch-cloud-checkpoint` | Checkpoint, eight questions |
| `cloud-pr-ship-the-lab-api` | Project |

Each new exercise has a starter that fails, a solution that passes, and a hint that does not write the answer. The task does not write the answer either.

Python A check values, from the brief, confirmed by `cloud-checks.py`: allow true, deny false, boundary true → `allow`; allow true, deny true, boundary true → `explicit-deny`; allow true, deny false, boundary false → `implicit-deny`; allow false, deny false, boundary true → `implicit-deny`.

Python B check values, confirmed: `usable_addresses("aws", 20)` is 4091; `"azure", 20` is 4091; `"google", 20` is 4092; `"google", 24` is 252; `"azure", 24` is 251. The starter that always subtracts 5 fails the Google Cloud cases.

Kept `decide` check values stay as in the current chapter and the brief.

Checkpoint, from the brief, with the three names where a question needs them:

1. In IaaS, who patches the operating system? You.
2. What is a zone? A failure domain inside a region. AWS and Azure call it an availability zone. Google Cloud calls it a zone.
3. How many addresses does Google Cloud reserve in a primary subnet range? Four.
4. Can an AWS security group rule deny traffic? No.
5. Can a Google Cloud VPC firewall rule deny traffic? Yes.
6. An allow and a deny both match. Which wins? The deny.
7. What does the recovery point objective name? The point in time to which data must be recovered after an outage.
8. Which command shows the plan before a change? `terraform plan`.

## Projects

### Kept project: `cloud-pr-ship-the-lab-api`

**ID stays:** `cloud-pr-ship-the-lab-api`. Title stays `Ship the lab API: container, scan, deploy`. Time stays 60 minutes. The five step IDs stay.

**What changes:** only `3-check-what-you-ship`. That step becomes a link to `#docker` for the image scan. It keeps `docker history` if that line is still needed, and it stops teaching `brew install trivy`. The same commit that adds `#docker` makes this change. Do not replace this project. A reader who finished it keeps the tick.

### New project: `cloud-pr-lose-a-zone`

**ID.** `cloud-pr-lose-a-zone`.

**Title.** Which design survives losing a zone?

**Time.** 90 minutes, stated on the project. Outside the chapter total.

**Question.** Which design survives losing a zone? The required route uses two local copies behind a load balancer, or the offline route.

**Needs.** This chapter. A local container runtime, or the offline route. No cloud account.

### Hands-on route: local containers only

The two-zone run uses real local containers on the approved Linux capture runner. AWS, Azure and Google Cloud accounts are not used. Nothing is created in a provider account. No access key is written. No paid resource is started. The process version is used only if that container run fails, and it is labelled as processes.

Exact local containers, once a runtime exists:

| Name | Role | Publishes | Body |
| --- | --- | --- | --- |
| `cloud-zone-a` | copy in zone A | `127.0.0.1:18081` | `zone-a` |
| `cloud-zone-b` | copy in zone B | `127.0.0.1:18082` | `zone-b` |
| `cloud-lb` | load balancer, HAProxy or nginx | `127.0.0.1:18080` | forwards to the two copies, health-checked |

The reader, or the capture:

1. Starts `cloud-zone-a` and `cloud-zone-b`.
2. Starts `cloud-lb` in front of both.
3. Runs `curl` 20 times against `http://127.0.0.1:18080` and counts successes and failures.
4. Stops `cloud-zone-b`. Runs the same 20 requests. Records whether answers continue, and which body returns.
5. Stops both copies, which is the case where both copies sit in the zone that failed. Runs 20 requests. Records successes, failures, and the load balancer status.
6. Stops `cloud-lb` and both zone containers. Checks that nothing from the project is still listening on 18080, 18081 or 18082, and that `docker ps` shows none of those three names.

A comparison run puts both copies in one zone, stops that zone, and counts again.

The iTERMiNAL Containers panel can show those containers when the course runtime is running. Do not claim that a panel deploys to a cloud.

This planning machine has no `docker`, no Colima, no HAProxy and no nginx. The container run is **NOT RUN**. Do not invent `docker ps` output, HAProxy logs, or `curl` counts from containers.

### Offline route

The new project ships the captured container run. The process stand-in is used only if the container capture fails, and it is labelled as processes. The brief recorded HAProxy 3.5.2 in front of two local HTTP servers on `127.0.0.1:18081` and `127.0.0.1:18082`, with the load balancer on `127.0.0.1:18080`:

- Both zones up: 20 successes, 0 failures.
- Zone B stopped: 20 successes, 0 failures, every body `zone-a`.
- Both copies stopped: 0 successes, 20 failures, load balancer status `503`.
- After clean-up, nothing listening on 18080, 18081 or 18082.

Those numbers are the research stand-in. They are process results. They are not container results. This planning machine did not re-run HAProxy: HAProxy is not installed. The HAProxy stand-in is **NOT RUN** here. The builder captures the stand-in again on a machine that has HAProxy or nginx, stores that real output, and labels it as processes if containers still cannot start.

This planning machine did start two local Python HTTP servers and fetched `zone-a` 20 times: 20 successes. That check only shows that a local process can answer. It is not the project capture.

On the offline route the reader reads the shipped counts, answers which design survives, says what the local run does not prove about a real region, and writes the clean-up note from the shipped check.

### Loop and rubric

1. Write the question.
2. Collect the counts with both copies up.
3. Inspect the counts after one zone stops, and after both copies in one zone stop.
4. Explain why the two-zone design still answered, and why both copies in one zone did not. Say what the local run does not prove.
5. Report the question, the counts, the comparison, the clean-up check, and whether containers or the offline route were used.
6. Clean up.

The report includes the request counts and the clean-up check. It includes no access key. It starts no paid resource.

### Docker chapter, same commit

The current project step `3-check-what-you-ship` asks for `docker history` and `trivy image`. When the Docker chapter is added, that Trivy step becomes a link to `#docker`. **That change happens in the same commit as the Docker chapter.** The project ID and the other step IDs stay. Cloud keeps the deploy step `4-deploy-optional-with-a-budget-alarm-in-place`. `#cloud` currently prints `brew install trivy`. The Docker brief records a March 2026 Trivy incident and a pin. The cloud chapter stops teaching the install in that same Docker commit.

Until that Docker commit, the cloud expansion may leave the current scan wording in place, or point forward only after `#docker` exists. The lead decides the order of the two wave-1 builds. The rule is the same-commit update.

## No cloud account

The expanded chapter and the required project work without a cloud account. A cloud account is optional. Anything that needs a real AWS, Azure or Google Cloud account is **NOT RUN** in the taught path and in this plan’s checks. That includes `aws`, `az`, `gcloud`, `terraform plan` or `apply` against a provider, creating a bucket, a VM, a load balancer or a backup vault in a real account, and reading a live bill. See it for real may show those identity commands only as optional, and only with captured output or a clear skip. Do not print invented CLI output.

Illustrative rates stay labelled as illustration. They are not a bill and not a checked price page.

## Claims checked, and corrections

`python3.12 docs/expand/research/cloud-checks.py` was run from `/tmp/codex-v4`. Result: `all checks passed`. Exit code 0. That script checks the brief’s own sentences and the arithmetic those sentences name. It does not test a finished chapter.

### Recalculated here

Subnet `10.20.0.0/20`:

- Size: `2 ** (32 - 20) = 4096`.
- Network address `10.20.0.0`, broadcast `10.20.15.255`, second-to-last `10.20.15.254`.
- First four: `10.20.0.0`, `10.20.0.1`, `10.20.0.2`, `10.20.0.3`. Last: `10.20.15.255`.
- AWS usable: 4096 − 5 = **4091**.
- Azure usable: 4096 − 5 = **4091**.
- Google Cloud usable: 4096 − 4 = **4092**.
- `/24`: size 256. Google 252. Azure 251.

Current chapter subnet runnable, re-run: each listed `/20` prints `4091 usable` under the AWS five-address rule. Spare `/20` blocks: 10. Overlap with `192.168.1.0/24`: False.

Cost example, illustration only:

- Design A: 2 × 0.04 × 730 + 0.05 × 100 = 58.40 + 5.00 = **63.40**.
- Design B: 63.40 + 0.02 × 730 = 63.40 + 14.60 = **78.00**.
- Difference: **14.60**.
- Design C: 0.03 × 730 + 5 = 21.90 + 5 = **26.90**.
- Design D: 0.06 × 2 × 730 + 0.015 × 730 + 5 = 87.60 + 10.95 + 5 = **103.55**.
- Difference: **76.65**.

Current chapter cost runnable, re-run, still labelled illustration: monthly total **$81.55**. NAT gateway share printed **43%**. Those current figures stay only if the kept listing stays. They are not live prices.

Latency runnable, re-run: London to Dublin 460 km, at least **4.6** ms. London to Sydney 17,000 km, at least **170.0** ms. Ten sequential Sydney requests: **1700** ms. London to Frankfurt **6.4** ms. London to N. Virginia **59.0** ms.

Handler runnable, re-run: status 200 and `hello, lab`; default body `hello, world`; long name status **400**.

Recovery fixture: 95 − 60 = **35**. Restore **40**. Confirmed as arithmetic on a labelled fixture, not as a provider measurement.

### Brief claims checked against sources on 26 December 2026

| Claim | Source | Result |
| --- | --- | --- |
| NIST five characteristics, three service models | SP 800-145 PDF and CSRC page | Confirmed. Characteristics: on-demand self-service, broad network access, resource pooling, rapid elasticity, measured service. |
| AWS regions are separate geographic areas; Availability Zones are isolated locations in a Region; launch in multiple AZs to survive one location | EC2 Regions and Zones page | Confirmed. |
| Azure: many regions have availability zones; independent power, cooling and networking; some regions have none | Azure availability zones overview, last updated 8 December 2026 | Confirmed. |
| Google Cloud: regions contain zones; a zone is a single failure domain; a VM is zonal; a regional MIG spreads across zones | Geography and regions, last updated 10 December 2026 | Confirmed. |
| AWS reserves first four and last; `/28` to `/16`; broadcast reserved and unused | VPC subnet sizing | Confirmed. |
| Azure reserves first four and last, five in total; smallest IPv4 subnet `/29` | Virtual Network FAQ | Confirmed. |
| Google Cloud uses first two and last two in a primary range; secondary ranges may use all; longest mask `/29` | VPC subnets, unusable addresses | Confirmed. |
| AWS security groups: allow rules, not deny rules; stateful; new group has no inbound rules | Security group rules; security groups overview | Confirmed. The overview fetch did not repeat the “no inbound rules” sentence; the rules page did. |
| AWS network ACL can allow or deny; stateless | Network ACL page | Confirmed. |
| Azure NSG action Allow or deny; lower priority number first; first match stops; stateful; DenyAllInbound at 65500 | NSG overview, last updated 15 July 2025 | Confirmed. Custom priority is 100 to 4096. The brief did not claim otherwise. |
| Google Cloud VPC firewall action `allow` or `deny`; stateful; priority 0 to 65535, default 1000; deny overrides allow only at the same priority | VPC firewall rules | Confirmed. |
| ELB sends traffic to healthy targets in one or more AZs | What is Elastic Load Balancing | Confirmed. |
| EC2 Auto Scaling keeps min and max; can balance across AZs; no extra fee for Auto Scaling itself | What is Amazon EC2 Auto Scaling | Confirmed. |
| Azure VM Scale Sets; scale set alone cannot protect against a datacenter failure; zones can | Scale sets overview, last updated 19 May 2026 | Confirmed. The page names Azure Load Balancer. |
| Azure Load Balancer product page exists and distributes traffic with health probes | Azure Load Balancer overview, last updated 21 August 2026 | Confirmed. The brief asked for this recheck. |
| Google Cloud MIGs: autoscaling, autohealing, regional across zones; zonal group is one zone | Instance groups, last updated 17 December 2026 | Confirmed. |
| Cloud Load Balancing distributes traffic across instances | Cloud Load Balancing overview | Confirmed. |
| NIST RTO and RPO glossary sentences | CSRC glossary | Confirmed, word for word with the brief. |
| AWS Backup centralises plans and schedules | What is AWS Backup | Confirmed. |
| Azure Backup: define RPO and RTO | Azure Backup overview, last updated 16 September 2026 | Confirmed. |
| Google Cloud Backup and DR names RPO and RTO | Backup and DR overview, last updated 22 December 2026 | Confirmed. |
| Presigned URL: console 12 hours, CLI 7 days, `--expires-in` in seconds, example `604800` | S3 presigned URL page | Confirmed. Command not run. Belongs on the later AWS list. |
| SCP is an intersection with the identity policy; explicit deny overrides allow | IAM evaluation logic | Confirmed. Later AWS list. |
| New buckets: Block Public Access on by default; page does not give an April 2023 date | S3 default bucket settings | Confirmed. The current chapter’s “since April 2023” sentence is not supported by that page. |
| Chapter ID `cloud`; no `data/base/cloud.json`; source `chapters/ch_4_cloud.py` | Repository | Confirmed. |
| Brief time plan 174 | `cloud-checks.py` | The brief’s own table is internally consistent. It is the wrong budget for a recount that keeps `vpclab`, `iamsim` and the current listings. |

### Corrections

1. Place is after `#docker`, before `#terraform`. The brief still says after `#containers`.
2. Curriculum number is 082, not 080.
3. Title stays Cloud Computing. The brief does not change it.
4. Current formula time is 65.253 minutes, stated 65. Confirmed.
5. “Python exercise B” in the current chapter is the thinking exercise `cloud-ex-design-a-small-deployment`. There is no current Python function `route_to_igw and public_ip and sg_allows`. Keep that thinking ID. Add a new ID for usable addresses.
6. The brief’s 174-minute mix under-counts labs and code. This plan’s recount budget is 176, with 10 labs and 120 code lines.
7. `$RANDOM` must leave the expanded listing. Tests must not depend on a random value.
8. The April 2023 public-access date is not on the S3 default-settings page fetched for this plan. Drop that sentence from this chapter. The later AWS brief may hunt a dated announcement.
9. Azure Load Balancer: product page rechecked and confirmed.
10. Current `CHAPTER(..., 'apis', 65, ...)` still names `apis` as `after`. Placement order is the reader’s order.
11. See it for real currently assumes an account. The expansion treats an account as optional. Missing CLI output is NOT RUN.
12. Research HAProxy counts are process results. Container results do not exist yet.
13. Google Cloud instance-groups page used for this plan was last updated 17 December 2026. Backup and DR page: 22 December 2026. Azure Backup: 16 September 2026. Azure Load Balancer: 21 August 2026. Recheck again on the day of writing.

## Real output to capture, and how

Capture on the day of writing. Store the real text. If a command cannot run, mark it NOT RUN. Do not paste a sketch.

| Output | How |
| --- | --- |
| Four chapter runnables, after any rewrite | `python3.12` on the snippets. Store stdout. |
| Subnet plan for three providers | Same. Print AWS, Azure and Google Cloud usable counts for `10.20.0.0/20`. |
| Design A/B and C/D arithmetic | Same. Label illustration. |
| `cloud-checks.py` | Run again after the chapter exists, if the brief sentences it reads are unchanged. A finished chapter needs its own tests. |
| Two zone containers and the load balancer | On the approved GitHub Linux runner: start real containers `cloud-zone-a`, `cloud-zone-b` and `cloud-lb`; capture `docker ps`; capture 20 `curl` results in each of the three failure states; capture the clean-up check. This is the required capture. |
| Process stand-in, only if the container run fails | HAProxy or nginx plus two local HTTP servers on the ports above. Capture the same counts. Label the capture as processes. |
| Offline project files | Ship the capture, a short note of names and ports, and SHA-256 hashes. Downloads work from `file://`. |
| `aws sts get-caller-identity`, `gcloud config list`, `az account show` | Only if that CLI and an identity already exist. Otherwise NOT RUN. |
| `terraform plan` / `apply` / `destroy` | Only against a real account, which this path does not use. NOT RUN. |
| `aws s3` listing in the current chapter | Needs an account. NOT RUN. Replace `$RANDOM` before any capture. |
| Trivy scan | Docker chapter’s job after the same-commit move. Until then, a scan is NOT RUN unless Trivy and a local image both exist. |
| Live prices | Do not capture as if they were the illustration. |

### NOT RUN on this planning machine

- `python3.12 docs/expand/research/cloud-checks.py`: **run**, passed. Not in this list.
- Any AWS, Azure or Google Cloud command: **NOT RUN**. No account was used. The CLIs are not installed here.
- Two containers as two zones: **NOT RUN**. `docker` and Colima are not installed.
- HAProxy or nginx in front of the two copies: **NOT RUN**. Neither program is installed.
- The research machine’s HAProxy 3.5.2 stand-in: **NOT RUN** again here. The brief’s counts stay labelled as that earlier process run until a new capture exists.
- `terraform`, `tofu`: **NOT RUN**. Not installed.
- Trivy: **NOT RUN**.
- Live price pages as a source for the illustration rates: **NOT RUN**. The rates stay illustration.
- Presigned URL command: **NOT RUN**.
- Optional cloud deploy in the project: **NOT RUN**.
- iTERMiNAL Containers panel: **NOT RUN**. No runtime.

## Step 3 rules

These apply to the expanded chapter.

1. Labs show the evidence and hide only the answer. Text outside a lab is always visible.
2. The Check result sits directly under the button and is on screen after Check. Long listings scroll in their own box and have their own names.
3. Accept reasonable answers: letter case, common names and paths. A wrong answer says which box is wrong and where to look.
4. Every download works from `file://` and keeps its exact name and hash. Store large files compressed only.
5. Never invent output. Run it, or mark it NOT RUN.
6. No filler. Put sources and “read on” dates in one place at the end.
7. When a chapter is added, update in the same commit: the target order in `BLUEPRINT.md`, the ledger, the chapter count in the Apple test, the item count in `test/navviz.py`, closing links and glossary homes. Expanding `cloud` in place does not add a chapter. The Docker chapter’s commit does, and that same commit moves the Trivy step.
8. Tests must not depend on random values.
9. Run every step of the classic-site job locally before pushing.
10. No lab box can be answered by copying a line from the evidence. Ask what the evidence means, what caused it, or what to do next. For a why or what-next question, use choices with believable wrong options, and give each option its own message. Use a typed box only for a number, a name, or another short value.

Also: British spelling in prose. IDs stay. Warning boxes stay locked. Practice sites stay `badssl.com` and `toscrape.com` with local fallbacks. Whoever writes the chapter does not approve it.

## What this chapter does not do

- No AWS, Google Cloud, Microsoft Foundry or Cloudflare chapter.
- No second Terraform chapter. Link `#terraform`. Do not teach state, the graph, or a long plan.
- No attack lab. No account keys in the repository. No instruction to open SSH to `0.0.0.0/0`.
- No live price presented as a quote.
- Microsoft Foundry and Cloudflare are later chapters. Name them only as later reading if needed. Do not teach them here.

## Links

`#servers`, `#containers`, `#addressing`, `#terraform`. After `#docker` exists, `#docker` for the scan, and for building an image if the project still builds one. Closing link stays Terraform and OpenTofu. Opening link becomes `#docker` once that chapter is placed; until then it stays `#containers`.

## Files the build would touch

The chapter builder writes `chapters/ch_4_cloud.py`, updates `src/ws-4-cloud.js` or adds a new `src/ws-*.js` for the new labs, and adds project files and the offline capture. The lead places `#docker`, updates Next links, rebuilds `dist/`, and updates generated tables. `data/placements.json`, `BLUEPRINT.md` and `dist/` stay lead-only.

## Who builds each piece, and the test

The chapter builder writes the chapter, the labs and the project files. The lead rebuilds and updates generated tables. An independent reviewer compares the finished chapter with this plan and the brief. The builder does not approve the chapter.

| Piece | Built by | Proved by |
| --- | --- | --- |
| Labs 1 to 8 | Chapter builder | Page test: each answer, each wrong-answer message, letter case and common names |
| `vpclab`, `iamsim` | Chapter builder | Existing widget behaviour still holds after the three-name retelling |
| Python exercises | Chapter builder | `python3.12 test/blocks.py cloud`: starter fails, solution passes |
| Thinking exercises, checkpoint, project | Chapter builder | Independent reviewer |
| Container or process capture | Capture on a machine that can run it | Stored real output. Missing runtime stays NOT RUN |
| Time | Chapter builder, then lead | `tools/restructure.py` formula, 160–180 |

## Sources and read-on dates

Fetched for this plan on 26 December 2026 unless a line says otherwise. Recheck on the day of writing.

- NIST SP 800-145, September 2011. https://csrc.nist.gov/pubs/sp/800/145/final and https://nvlpubs.nist.gov/nistpubs/Legacy/SP/nistspecialpublication800-145.pdf
- NIST glossary, recovery time objective. https://csrc.nist.gov/glossary/term/recovery_time_objective
- NIST glossary, recovery point objective. https://csrc.nist.gov/glossary/term/Recovery_Point_Objective
- AWS Regions and Zones. https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/using-regions-availability-zones.html
- AWS subnet CIDR blocks. https://docs.aws.amazon.com/vpc/latest/userguide/subnet-sizing.html
- AWS security groups. https://docs.aws.amazon.com/vpc/latest/userguide/vpc-security-groups.html
- AWS security group rules. https://docs.aws.amazon.com/vpc/latest/userguide/security-group-rules.html
- AWS network ACLs. https://docs.aws.amazon.com/vpc/latest/userguide/vpc-network-acls.html
- AWS Elastic Load Balancing. https://docs.aws.amazon.com/elasticloadbalancing/latest/userguide/what-is-load-balancing.html
- AWS EC2 Auto Scaling. https://docs.aws.amazon.com/autoscaling/ec2/userguide/what-is-amazon-ec2-auto-scaling.html
- AWS Backup. https://docs.aws.amazon.com/aws-backup/latest/devguide/whatisbackup.html
- AWS IAM evaluation logic. https://docs.aws.amazon.com/IAM/latest/UserGuide/reference_policies_evaluation-logic.html
- AWS S3 presigned URLs. https://docs.aws.amazon.com/AmazonS3/latest/userguide/ShareObjectPreSignedURL.html
- AWS S3 default bucket settings. https://docs.aws.amazon.com/AmazonS3/latest/userguide/default-bucket-settings.html
- Azure availability zones overview, page date 8 December 2026. https://learn.microsoft.com/en-us/azure/reliability/availability-zones-overview
- Azure Virtual Network FAQ. https://learn.microsoft.com/en-us/azure/virtual-network/virtual-networks-faq
- Azure network security groups overview, page date 15 July 2025. https://learn.microsoft.com/en-us/azure/virtual-network/network-security-groups-overview
- Azure Virtual Machine Scale Sets overview, page date 19 May 2026. https://learn.microsoft.com/en-us/azure/virtual-machine-scale-sets/overview
- Azure Load Balancer overview, page date 21 August 2026. https://learn.microsoft.com/en-us/azure/load-balancer/load-balancer-overview
- Azure Backup overview, page date 16 September 2026. https://learn.microsoft.com/en-us/azure/backup/backup-overview
- Google Cloud geography and regions, last updated 10 December 2026. https://cloud.google.com/docs/geography-and-regions
- Google Cloud VPC subnets. https://cloud.google.com/vpc/docs/subnets
- Google Cloud VPC firewall rules. https://cloud.google.com/firewall/docs/firewalls
- Google Cloud instance groups, last updated 17 December 2026. https://cloud.google.com/compute/docs/instance-groups
- Google Cloud Load Balancing overview. https://cloud.google.com/load-balancing/docs/load-balancing-overview
- Google Cloud Backup and DR overview, last updated 22 December 2026. https://cloud.google.com/backup-disaster-recovery/docs/concepts/backup-dr

Read on, after this chapter: `#terraform`. Optional later chapters, not taught here: AWS, Google Cloud, Microsoft Foundry, Cloudflare. `#docker` for image scan and local containers once that chapter exists.

*End of plan. Cloud Computing expansion only. Not approved.*
