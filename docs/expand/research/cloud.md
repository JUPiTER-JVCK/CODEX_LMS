# Research brief: Cloud Computing, expanded

This file is a research brief for a later coding agent. It is not the finished chapter. The prose uses British spelling. No AWS, Azure or Google Cloud account was used. The address arithmetic and the illustrative cost figures in section 4 were run on the research machine. Any other command output is a sketch, not a captured cloud run.

Access date for sources fetched for this brief: **25 December 2026** (America/New_York).

This is an **expansion** of the existing chapter `#cloud`, not a second cloud chapter. Chapter ID stays `cloud`. The source read for this brief is `chapters/ch_4_cloud.py`. `data/base/` has no `cloud.json`.

The reader’s machine is a Mac. The expanded chapter and the project work without a cloud account. A cloud account is optional.

This chapter is **provider-neutral**. AWS, Google Cloud, Microsoft Foundry and Cloudflare get their own chapters later. This brief does not start those chapters. Teach each idea generally, then show how AWS, Azure and Google Cloud name it and where they behave differently. Microsoft Foundry and Cloudflare are named only as later chapters. Do not teach them here.

---

## 1. Goals, prerequisites and position in the book

### Position

The current chapter is **Cloud Computing**, `#cloud`, curriculum number 080. It sits after `#containers` and before `#terraform`. The expansion stays in that place.

`#terraform` already continues from the short infrastructure-as-code section. The expansion links that chapter. It does not teach state, the graph, or a long plan.

`#docker` is a planned chapter. If the current project still names a scan, that step becomes a link to `#docker` when that chapter exists. The new project question does not depend on a scan.

### After the expanded chapter the reader can

Keep the four current goals, and add these:

- Say that a region holds zones, and that a zone is a failure domain inside the region. Name the AWS and Azure term availability zone, and the Google Cloud term zone.
- Compute usable addresses for one subnet on AWS, Azure and Google Cloud, and say that Google Cloud reserves four addresses in a primary range while AWS and Azure reserve five.
- Say which of those providers’ instance firewalls can write a deny rule, and which can write only allow rules.
- Say that a load balancer sends requests to healthy copies, and that autoscaling changes how many copies run.
- Define a recovery point and a recovery time from the NIST glossary, and read both from a backup schedule.
- Match one service across AWS, Azure and Google Cloud from the table in section 4.
- Say which of two designs still serves requests after one zone is lost, and what the illustrative monthly cost of each design is.

### Before this chapter

Current `needs`: `#servers`, `#containers`, `#addressing`. Keep them.

### Time and level

Current chapter time in the source: **65 minutes**. Current project: **60 minutes**. Expanded plan: **174 minutes**, inside the 160–180 band. Expanded project: **90 minutes**, outside that total. Level stays intermediate.

### What this chapter is not

Not an AWS chapter, a Google Cloud chapter, a Microsoft Foundry chapter or a Cloudflare chapter. Not a second Terraform chapter. Not an attack lab. No account keys in the repository. No instruction to open SSH to `0.0.0.0/0`.

---

## 2. What stays, what changes, and what is new

### Stays

These are already in `chapters/ch_4_cloud.py`. The expansion links them or keeps them short.

- The opening sentence: the cloud is other people’s computers, rented through an API.
- NIST’s five characteristics, named and then put in plain words. https://csrc.nist.gov/pubs/sp/800/145/final, accessed 25 December 2026.
- The service-model table and the shared-responsibility picture.
- Regions, zones, and the latency floor. London to Dublin, 460 km, gives a floor of 4.6 ms. London to Sydney, 17,000 km, gives 170.0 ms.
- VMs, containers and functions, including the local handler the reader can call without an account.
- Block, file and object storage, and the sentence that a slash in an object key is not a folder. The storage table already names AWS, Azure and Google Cloud.
- The private-network pieces: route table, internet gateway, public subnet, NAT, private subnet, firewall.
- The `vpclab` widget and the `iamsim` widget, retold with general names first.
- IAM as principal, action, resource and policy. Default deny, a matching allow, and a matching deny that overrides allows.
- The existing Python exercise `decide`, including case-insensitive actions and case-sensitive resources. Its check values stay.
- The short Terraform file, `plan` before `apply`, and the link to `#terraform`.
- The cost habits: budget alarm, MFA, tags, destroy. The illustrative rate table stays labelled as illustration.
- The homelab comparison.

### Changes

- The opening currently says the chapter uses AWS names and gives the Azure and Google Cloud equivalents. The expansion teaches the idea first, then the three names.
- Chapter time moves from 65 minutes to the recounted total. The plan is 174.
- Project time moves from 60 minutes to 90. The question becomes **Which design survives losing a zone?** The project runs two local copies behind a load balancer.
- AWS-only detail leaves this chapter. Presigned URL limits, service control policies and S3 default settings move to the list in section 8 for the later AWS brief. The current sentences about the April 2023 date, the 12-hour console limit and the 7-day CLI limit do not stay in this chapter.
- The five reserved addresses stay as an AWS fact, and the expansion adds the Azure five and the Google Cloud four.
- The firewall section no longer treats “security group” as the only name. It says which rules can deny.
- The five current checkpoint questions are rewritten where they named only AWS. Three questions are added, so the expansion has eight.
- Python exercise B is replaced. The old exercise returned `route_to_igw and public_ip and sg_allows`. That is only a conjunction. The new exercise computes usable addresses from the provider’s reservation rule.

### New

- A provider-neutral path: region, zone, private network, subnet, firewall, load balancer, copies of the service, backup.
- Reserved-address rules for AWS, Azure and Google Cloud, checked on the pages cited below.
- Firewall deny behaviour for an AWS security group, an AWS network ACL, an Azure network security group and a Google Cloud VPC firewall rule.
- Failure and scaling: zones, load balancing, autoscaling, backups, recovery time and recovery point.
- A table of matching services across the three providers.
- Eight labs, the kept `decide` exercise, Python exercise A, the new Python exercise B, and a 90-minute project with an offline route.
- A list of AWS-only detail for the later AWS brief. This brief does not write that chapter.

### For the later AWS brief

Do not teach these in the cloud chapter. Record them here so the AWS brief can pick them up.

- Presigned URL limits. The S3 page, accessed 25 December 2026, says the console maximum is 12 hours, the AWS CLI maximum is 7 days, and `--expires-in` is in seconds. The page’s example uses `604800`. https://docs.aws.amazon.com/AmazonS3/latest/userguide/ShareObjectPreSignedURL.html. The command was not run.
- Service control policies. The IAM evaluation page says an organisation service control policy is an intersection with the identity policy, and an explicit deny overrides an allow. https://docs.aws.amazon.com/IAM/latest/UserGuide/reference_policies_evaluation-logic.html, accessed 25 December 2026.
- S3 defaults. The default-settings page says new buckets, access points and objects do not allow public access, and that Block Public Access is on by default. The page fetched for the earlier brief did not give an April 2023 date. https://docs.aws.amazon.com/AmazonS3/latest/userguide/default-bucket-settings.html.

---

## 3. Section outline with the time budget

### Formula

Minutes = words / 200 + lines of code / 6 + 0.5 for each runnable example + 12 for a Python or JavaScript exercise + 5 for a terminal or thinking exercise + 1 for a checkpoint question + 5 for a lab. Command cards, pictures and the project count as 0.

### Mix

| Item | Count | Minutes |
| --- | ---: | ---: |
| Prose | 12,000 words | 12,000 / 200 = **60** |
| Code | 48 lines | 48 / 6 = **8** |
| Runnable examples | 4 | 4 × 0.5 = **2** |
| Labs | 8 | 8 × 5 = **40** |
| Python exercises | 3 | 3 × 12 = **36** |
| Terminal or thinking | 4 | 4 × 5 = **20** |
| Checkpoint questions | 8 | 8 × 1 = **8** |
| **Total** | | **174** |

**60 + 8 + 2 + 40 + 36 + 20 + 8 = 174 minutes.** The three Python exercises are the kept `decide` exercise, exercise A and the new exercise B.

### Section budgets (must sum to 174)

| Section | Words | Code lines | Runnables | Labs | Py | Term | Q | Minutes |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Opening, models and shared responsibility, kept | 900 | 0 | 0 | 1 | 0 | 0 | 0 | 9.500 |
| Regions, zones, compute and storage | 1,100 | 12 | 2 | 0 | 0 | 0 | 0 | 8.500 |
| Private networks and reserved addresses on three providers | 1,400 | 12 | 1 | 1 | 0 | 0 | 0 | 14.500 |
| Firewalls, and which rules can deny | 1,200 | 0 | 0 | 1 | 0 | 0 | 0 | 11.000 |
| Identity, with the three names | 1,000 | 12 | 0 | 1 | 0 | 0 | 0 | 12.000 |
| Failure and scaling: zones, load balancing, autoscaling, backups, recovery | 1,800 | 6 | 1 | 2 | 0 | 0 | 0 | 20.500 |
| Matching services across AWS, Azure and Google Cloud | 1,400 | 0 | 0 | 1 | 0 | 0 | 0 | 12.000 |
| Cost, labelled as illustration | 900 | 6 | 0 | 1 | 0 | 0 | 0 | 10.500 |
| Infrastructure as code, kept short | 600 | 0 | 0 | 0 | 0 | 0 | 0 | 3.000 |
| Common mistakes, See it for real, terms | 500 | 0 | 0 | 0 | 0 | 0 | 0 | 2.500 |
| Practice | 1,200 | 0 | 0 | 0 | 3 | 4 | 8 | 70.000 |
| **Sum** | **12,000** | **48** | **4** | **8** | **3** | **4** | **8** | **174** |

Word check: 900+1100+1400+1200+1000+1800+1400+900+600+500+1200 = 12,000. Line check: 12+12+12+6+6 = 48.

### Chapter shape

The shape in `docs/restructure/STYLE.md`. See it for real may use one provider CLI the reader already has. The project works offline from the supplied designs.

---

## 4. Research notes per section, with sources

### Regions and zones

AWS: Regions are separate geographic areas. Availability Zones are multiple, isolated locations within each Region. Launching instances in multiple Availability Zones protects an application from the failure of a single location. https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/using-regions-availability-zones.html, accessed 25 December 2026.

Azure: Many regions provide availability zones, which are separated groups of datacenters within a region. Each availability zone has independent power, cooling and networking. Some regions do not have availability zones. https://learn.microsoft.com/en-us/azure/reliability/availability-zones-overview, accessed 25 December 2026. The page was updated on 8 December 2026.

Google Cloud: Regions are independent geographic areas that contain zones. A zone is a deployment area within a region, and zones should be considered a single failure domain within a region. A Compute Engine VM is a zonal resource. A regional managed instance group spreads load across multiple zones. https://cloud.google.com/docs/geography-and-regions, accessed 25 December 2026. The page says it was last updated 10 December 2026.

The chapter uses “zone” as the general word, then gives the three names.

### Reserved addresses

**TESTED** arithmetic on the research machine for the chapter subnet `10.20.0.0/20`, which has 4,096 addresses.

AWS reserves the first four addresses and the last address. For `10.0.0.0/24` those are `10.0.0.0` network, `10.0.0.1` VPC router, `10.0.0.2` DNS, `10.0.0.3` reserved for future use, and `10.0.0.255` broadcast. AWS does not support broadcast in a VPC. A subnet is between `/28` and `/16`. https://docs.aws.amazon.com/vpc/latest/userguide/subnet-sizing.html, accessed 25 December 2026. For `10.20.0.0/20`, AWS usable addresses are 4,091.

Azure reserves the first four addresses and the last address, for a total of five. For `192.168.1.0/24` those are the network address, the default gateway, two addresses that map Azure DNS, and the broadcast address. The smallest supported IPv4 subnet is `/29`. https://learn.microsoft.com/en-us/azure/virtual-network/virtual-networks-faq, accessed 25 December 2026. For `10.20.0.0/20`, Azure usable addresses are 4,091.

Google Cloud uses the first two and last two IPv4 addresses in each subnet primary range: the network address, the default gateway, the second-to-last address reserved for future use, and the broadcast address. Secondary ranges can use all addresses. The longest subnet mask is `/29`. https://cloud.google.com/vpc/docs/subnets, accessed 25 December 2026. For `10.20.0.0/20`, the four unusable addresses are `10.20.0.0`, `10.20.0.1`, `10.20.15.254` and `10.20.15.255`, and Google Cloud usable addresses are 4,092.

The difference the chapter must not flatten: on this `/20`, AWS and Azure leave 4,091 usable addresses, and Google Cloud leaves 4,092.

### Firewalls and deny

AWS security groups are stateful. You can specify allow rules, but not deny rules. Responses to allowed inbound traffic are allowed to leave, regardless of the outbound rules. A new security group has no inbound rules. https://docs.aws.amazon.com/vpc/latest/userguide/vpc-security-groups.html and https://docs.aws.amazon.com/vpc/latest/userguide/security-group-rules.html, both accessed 25 December 2026.

An AWS network ACL is stateless and can allow or deny. That fact was read for the earlier brief from https://docs.aws.amazon.com/vpc/latest/userguide/vpc-network-acls.html. The expansion mentions the network ACL as the AWS control that can deny. It does not turn the chapter into an AWS networking lesson.

Azure: a network security group rule’s action is Allow or deny. Rules are processed in priority order, lower numbers first, and the first match stops processing. A network security group is stateful. The default inbound rules end with DenyAllInbound at priority 65500. https://learn.microsoft.com/en-us/azure/virtual-network/network-security-groups-overview, accessed 25 December 2026. The page was updated on 15 July 2025.

Google Cloud: each VPC firewall rule’s action is either `allow` or `deny`. VPC firewall rules are stateful. Priority is an integer from 0 to 65535, and the default is 1000. The highest priority matching rule is applied. A deny overrides an allow only when the two rules have the same priority. https://cloud.google.com/firewall/docs/firewalls, accessed 25 December 2026.

The chapter’s sentence: an AWS security group cannot deny. An Azure network security group can deny. A Google Cloud VPC firewall rule can deny. An AWS network ACL can deny, and it is a different control from the security group.

### Load balancing and autoscaling

Elastic Load Balancing distributes incoming traffic across multiple targets in one or more Availability Zones, and routes traffic only to healthy targets. https://docs.aws.amazon.com/elasticloadbalancing/latest/userguide/what-is-load-balancing.html, accessed 25 December 2026.

Amazon EC2 Auto Scaling keeps a group between a minimum and a maximum size, and can balance instances across Availability Zones. There is no additional fee for Auto Scaling itself; the instances are charged. https://docs.aws.amazon.com/autoscaling/ec2/userguide/what-is-amazon-ec2-auto-scaling.html, accessed 25 December 2026.

Azure Virtual Machine Scale Sets create and manage a group of load-balanced virtual machines. The number of instances can increase or decrease with demand. A scale set alone cannot protect against a datacenter failure; spreading instances across availability zones can. https://learn.microsoft.com/en-us/azure/virtual-machine-scale-sets/overview, accessed 25 December 2026.

Google Cloud managed instance groups support autoscaling, autohealing and regional deployment across multiple zones. A zonal group deploys to one zone. A regional group deploys to multiple zones in the same region. https://cloud.google.com/compute/docs/instance-groups, accessed 25 December 2026.

Cloud Load Balancing distributes traffic across instances. https://cloud.google.com/load-balancing/docs/load-balancing-overview, accessed 25 December 2026.

### Backups, recovery time and recovery point

NIST’s glossary says the recovery time objective is “The overall length of time an information system’s components can be in the recovery phase before negatively impacting the organization’s mission or mission/business processes.” https://csrc.nist.gov/glossary/term/recovery_time_objective, accessed 25 December 2026.

The same glossary says the recovery point objective is “The point in time to which data must be recovered after an outage.” https://csrc.nist.gov/glossary/term/Recovery_Point_Objective, accessed 25 December 2026.

AWS Backup centralises backup plans and schedules. https://docs.aws.amazon.com/aws-backup/latest/devguide/whatisbackup.html, accessed 25 December 2026.

Azure Backup stores recovery points and restores them. Its design notes say to define RPO and RTO so as to decide how often backups run and how quickly data must be restored. https://learn.microsoft.com/en-us/azure/backup/backup-overview, accessed 25 December 2026.

Google Cloud Backup and DR provides policy-based backup and recovery, and names recovery point objectives and recovery time objectives. https://cloud.google.com/backup-disaster-recovery/docs/concepts/backup-dr, accessed 25 December 2026.

**TESTED** fixture for the labs, not a provider measurement. Backups run at minute 0 and minute 60. The failure is at minute 95. The last backup is at minute 60, so the data since that backup covers 35 minutes. Restore takes 40 minutes. The fixture’s recovery-point gap is 35 minutes, and its recovery time is 40 minutes. A design whose backups are 60 minutes apart can lose up to 60 minutes of data if the failure falls just before the next backup.

### Matching services

The current chapter already names several of these. The pages above confirm the failure, scaling and backup names. The coding agent rechecks any name this brief did not fetch.

| Idea | AWS | Azure | Google Cloud |
| --- | --- | --- | --- |
| Virtual machine | EC2 | Azure Virtual Machines | Compute Engine |
| Object storage | S3 | Blob Storage | Cloud Storage |
| Block storage | EBS | Managed Disks | Persistent Disk |
| Zone inside a region | Availability Zone | availability zone | zone |
| Load balancer | Elastic Load Balancing | Azure Load Balancer | Cloud Load Balancing |
| Autoscaling group | EC2 Auto Scaling | Virtual Machine Scale Sets | managed instance group |
| Backup service | AWS Backup | Azure Backup | Backup and DR |
| Private network | VPC | virtual network | VPC network |
| Instance firewall that this chapter compares | security group | network security group | VPC firewall rule |

Container and function names already in the current chapter stay in that table’s shorter form: ECS or Fargate, Azure Container Apps, Cloud Run; Lambda, Azure Functions, Cloud Run functions.

### Illustrative cost of two designs

These rates are **illustration**, not a bill and not a checked price page. They exist so the chapter can show the arithmetic. The project does not use these figures.

Design A keeps both copies in one zone. Design B puts one copy in each of two zones and adds a load balancer. Both keep backups. The example leaves out traffic between zones.

- One VM copy costs `$0.04` an hour for 730 hours.
- The load balancer costs `$0.02` an hour for 730 hours, and only design B has one.
- Backup storage costs `$0.05` a GB-month for 100 GB-month, on both designs.

**TESTED** on the research machine. Design A costs `$63.40` a month. Design B costs `$78.00` a month. Design B costs `$14.60` more. Design A does not survive losing its only zone. Design B still has one copy in the other zone. These figures leave out traffic between zones. They are not the project’s answer, and `$78.00` is not a real quote.

### The local zone run

**NOT RUN** for containers. Colima could not start. The log said `Virtualization is not available on this hardware.` Docker was not available. No container was started.

**TESTED** as a process stand-in, because the same failure can be counted without a container runtime. Two local HTTP servers stood for two zones, on `127.0.0.1:18081` and `127.0.0.1:18082`. HAProxy 3.5.2 listened on `127.0.0.1:18080` and health-checked both. Twenty `curl` requests with both zones up returned 20 successes and 0 failures. Zone B was then stopped. Twenty further requests returned 20 successes and 0 failures, and every body was `zone-a`. Both copies were then stopped, which is the case where both copies sit in the zone that failed. Twenty requests returned 0 successes and 20 failures, and HAProxy returned `503`. After clean-up, nothing was listening on ports 18080, 18081 or 18082, and the three processes had stopped.

The project’s hands-on route uses two containers as the two zones, HAProxy or nginx in front, and `curl` in a loop. The iTERMiNAL Containers panel can show those containers when the course runtime is running. The offline route uses the recorded stand-in above, labelled as processes because containers were not run on this machine.

### What is simplified

The labs are models. They do not call a cloud API. A real region can lack zones, and a real backup can fail. The chapter says so.

---

## 5. Analogy, pictures and lab specifications

### Main analogy

A region is a city. A zone is one building with its own power. A load balancer is the desk that sends each visitor to a building that is open. A backup is a copy taken earlier, so the recovery point is how far back that copy goes, and the recovery time is how long the restore takes.

### Pictures

Original drawings: one zone lost while the other still serves; four reserved addresses beside five; an allow-only firewall beside a firewall that can deny; the matching-service table. Do not copy provider console screenshots.

### Accessibility rules for every lab

Offline. Keyboard. One column at about 390 px. Light and dark, state not by colour alone. Reduced motion: step buttons. Say when the lab is a simplified model.

### Lab 1 — Who patches the machine (investigation)

- **Teaches:** the shared-responsibility line moves with the service model.
- **Reader controls:** choose IaaS, PaaS or SaaS; mark who patches the operating system.
- **On screen:** the chosen model and the owner of the patch.
- **Rules:** for IaaS the reader patches the operating system. For SaaS the provider does. Marking the provider as the patch owner for IaaS fails.
- **Failure to discover:** treat every cloud machine as patched by the provider.
- **Sketch:** three model cards and a Mark button.
- **Simplified:** one responsibility, patching.

### Lab 2 — Usable addresses on three providers (build)

- **Teaches:** the same subnet size does not leave the same usable count.
- **Reader controls:** choose `10.20.0.0/20` and a provider; enter the usable count.
- **On screen:** the reserved addresses and the usable count.
- **Rules:** the subnet has 4,096 addresses. AWS usable addresses are 4,091. Azure usable addresses are 4,091. Google Cloud usable addresses are 4,092. An answer of 4,096 fails for every provider. An answer of 4,091 fails for Google Cloud.
- **Failure to discover:** subtract five on Google Cloud, or subtract only network and broadcast.
- **Sketch:** provider choice, reserved-address list, count field.
- **Simplified:** one primary range. Google Cloud secondary ranges are named and not counted here.

### Lab 3 — Which firewall can deny (step-through)

- **Teaches:** deny is a property of the control, not of “the cloud firewall”.
- **Reader controls:** choose an AWS security group, an Azure network security group, or a Google Cloud VPC firewall rule; try to add a deny.
- **On screen:** accepted or refused, and whether the control is stateful.
- **Rules:** an AWS security group refuses a deny rule. An Azure network security group accepts a deny rule. A Google Cloud VPC firewall rule accepts a deny rule. All three are stateful, so an allowed request’s reply is allowed.
- **Failure to discover:** write a security-group deny and expect AWS to store it.
- **Sketch:** three control cards and an Add deny button.
- **Simplified:** one rule. Priority order is stated for Azure and Google Cloud and is not fully simulated.

### Lab 4 — Lose one zone (adjust)

- **Teaches:** a second copy helps only if it is not in the zone that failed.
- **Reader controls:** place two copies in one zone, or one copy in each of two zones; fail one zone; send a request.
- **On screen:** whether a healthy copy still answers.
- **Rules:** two copies in one zone both disappear when that zone is lost. One copy in each of two zones leaves one copy. A load balancer with no healthy copy cannot answer.
- **Failure to discover:** add a second copy in the same zone and call the design zone-redundant.
- **Sketch:** two zone cards and a Fail zone button.
- **Simplified:** one region, two zones, no data replication.

### Lab 5 — Recovery point and recovery time (investigation)

- **Teaches:** the backup schedule sets how much data can be lost, and the restore sets how long the service is down.
- **Reader controls:** read the fixture; mark the last backup and the restore finish.
- **On screen:** the recovery-point gap and the recovery time.
- **Rules:** backups at minute 0 and minute 60, failure at minute 95, last backup at minute 60. The fixture’s recovery-point gap is 35 minutes. Restore takes 40 minutes, so the fixture’s recovery time is 40 minutes. An answer that treats the gap as 95 minutes fails.
- **Failure to discover:** use the failure minute as the amount of data lost, or treat recovery time and recovery point as the same number.
- **Sketch:** a timeline with backup marks.
- **Simplified:** one volume, successful backups, labelled fixture.

### Lab 6 — Autoscaling changes the copy count (adjust)

- **Teaches:** autoscaling adds copies when load rises, and those copies cost money.
- **Reader controls:** set load below or above the scale-out line; read the copy count.
- **On screen:** copies, and whether the group stayed inside its minimum and maximum.
- **Rules:** the teaching group has minimum 2, desired 2 and maximum 4. Load below the line keeps 2 copies. Load above the line raises the group to 4, and not above 4. The lab does not claim a provider’s real metric.
- **Failure to discover:** expect the group to grow without limit, or expect one copy to survive a zone loss.
- **Sketch:** load slider and copy count.
- **Simplified:** one metric, no cooldown timer.

### Lab 7 — Match the name (investigation)

- **Teaches:** the same idea has a different service name on each provider.
- **Reader controls:** pick an idea from the matching table; name the three services.
- **On screen:** the three names, or the mismatch.
- **Rules:** object storage is S3, Blob Storage and Cloud Storage. A zone inside a region is an Availability Zone on AWS, an availability zone on Azure, and a zone on Google Cloud. Naming Cloud Storage as the AWS object store fails.
- **Failure to discover:** reuse one provider’s name for all three.
- **Sketch:** idea card and three name fields.
- **Simplified:** the rows in section 4 only.

### Lab 8 — A different pair of designs (investigation)

- **Teaches:** a monthly figure is the sum of the rates, and a cheaper design can still fail.
- **Reader controls:** open design C and design D; fail one zone; add the monthly figures from the lab’s own rates.
- **On screen:** survives or does not, and the two monthly figures.
- **Rules:** design C keeps one copy at `$0.03` an hour for 730 hours, plus `$5` of storage. Design C costs `$26.90` and does not survive. Design D keeps two copies at `$0.06` an hour each, a load balancer at `$0.015` an hour, and the same `$5` of storage. Design D costs `$103.55` and still has a copy. Design D costs `$76.65` more. These rates are not the rates in the cost example. Reporting either figure as a checked provider price fails.
- **Failure to discover:** reuse the cost example’s figures, or choose design C because it is cheaper.
- **Sketch:** two design cards.
- **Simplified:** illustration rates for this lab only. Traffic between zones is left out here too.

Eight labs. Kinds: investigation, build, step-through, adjust.

---

## 6. Exercises and checkpoint questions with answers

### Python exercise A — A deny and a boundary

**Task.** `effective(identity_allow, identity_deny, boundary_allow)` receives three booleans for one action. Return `"explicit-deny"` if `identity_deny` is true. Else return `"allow"` only if `identity_allow` is true and `boundary_allow` is true. Else return `"implicit-deny"`.

**Starter.** Return `"allow"` if `identity_allow` is true.

**Hint.** Look for the deny first.

**Solution sketch.** If `identity_deny`, return `"explicit-deny"`. If `identity_allow` and `boundary_allow`, return `"allow"`. Otherwise return `"implicit-deny"`.

**Check values, written here and tested by the script.** Allow true, deny false, boundary true: `allow`. Allow true, deny true, boundary true: `explicit-deny`. Allow true, deny false, boundary false: `implicit-deny`. Allow false, deny false, boundary true: `implicit-deny`.

### Python exercise B — Usable addresses

**Task.** `usable_addresses(provider, prefix)` returns how many addresses in that subnet a resource may use. `provider` is `"aws"`, `"azure"` or `"google"`. AWS and Azure reserve five addresses. Google Cloud reserves four in a primary range. The subnet size is `2 ** (32 - prefix)`.

**Starter.** Always subtract 5. The check fails on the Google Cloud cases.

**Hint.** The reservation is not the same on every provider.

**Solution sketch.** Compute the size. Subtract 4 when the provider is `"google"`, otherwise subtract 5.

**Why.** The AWS and Azure pages reserve five addresses. The Google Cloud page reserves four in a primary range.

**Check values, written here and tested by the script.** `usable_addresses("aws", 20)` is `4091`. `usable_addresses("azure", 20)` is `4091`. `usable_addresses("google", 20)` is `4092`. `usable_addresses("google", 24)` is `252`. `usable_addresses("azure", 24)` is `251`.

### Thinking 1

**Task.** A load balancer sends requests to two copies. Both copies are in zone A, and the only database is in zone B. Zone A fails. Can the load balancer still answer from a healthy copy?

**Answer.** No. Both copies were in the zone that failed. The database in zone B does not give the load balancer a healthy copy.

### Thinking 2

**Task.** The load balancer must accept requests from the internet. The copies must not have public addresses. The copies are placed in the same public subnet as the load balancer. What is wrong with that placement?

**Answer.** A public subnet is the wrong place for copies that must not have public addresses. The copies need a subnet that is not the public one, and the load balancer is the part that faces the internet.

### Thinking 3

**Task.** Autoscaling raised a group from 2 copies to 4 during a spike. The spike has ended, and the group is still at 4. What should happen, and what happens to the cost if the count stays at 4?

**Answer.** The group should scale back toward its usual count, and not below its minimum. If it stays at 4, the extra copies keep costing money after the spike has ended.

### Thinking 4

**Task.** Design A keeps both copies in one zone. Does a second copy in that same zone survive the loss of the zone?

**Answer.** No. Both copies are in the zone that failed.

### Kept exercise `decide`

The current chapter already checks this exercise. The expansion keeps it. Its written check values are: `s3:GetObject` on `arn:aws:s3:::lab/a.txt` is `allow`; `S3:GETOBJECT` on that resource is `allow`; `s3:GetObject` on `arn:aws:s3:::LAB/a.txt` is `implicit-deny`; `s3:DeleteObject` on `arn:aws:s3:::lab/a.txt` is `allow`; `s3:DeleteObject` on `arn:aws:s3:::lab/keep/x` is `explicit-deny`; `s3:ListBucket` on `arn:aws:s3:::lab` is `implicit-deny`.

### Checkpoint

1. **In IaaS, who patches the operating system?** You.
2. **What is a zone?** A failure domain inside a region. AWS and Azure call it an availability zone. Google Cloud calls it a zone.
3. **How many addresses does Google Cloud reserve in a primary subnet range?** Four.
4. **Can an AWS security group rule deny traffic?** No.
5. **Can a Google Cloud VPC firewall rule deny traffic?** Yes.
6. **An allow and a deny both match. Which wins?** The deny.
7. **What does the recovery point objective name?** The point in time to which data must be recovered after an outage.
8. **Which command shows the plan before a change?** `terraform plan`.

---

## 7. The project

**Question.** Which design survives losing a zone?

**Level.** Intermediate.  
**Time.** 90 minutes.  
**Needs.** This chapter. A container runtime, or the offline route. No cloud account.

### Files to ship

- Two local containers, one for each zone, each answering with its zone name.
- An HAProxy or nginx configuration that sends requests to both.
- A `curl` loop of 20 requests, and the success and failure counts.
- The same loop after one zone is stopped.
- The comparison run with both copies in one zone.
- A clean-up note, and a check that nothing is left running.
- The recorded stand-in results, for the offline route.

### Loop

1. **Question.** Write the question above.
2. **Collect.** Start the two zone containers and the load balancer. Run `curl` 20 times and count successes and failures.
3. **Inspect.** Stop one zone. Run the loop again. Then put both copies in one zone, stop that zone, and count again.
4. **Explain.** Say why the two-zone design still answered, and why both copies in one zone did not. Say what the local run does not prove about a real region.
5. **Report.** The question, the counts, the comparison, the clean-up check, and the limits.
6. **Clean up.** Stop the load balancer and both containers. Check that nothing is left listening and that no container from the project is still running.

### Rubric

The report includes the request counts. It includes the clean-up check. It does not include an access key. It does not start a paid resource. It says whether containers were run or the offline route was used.

### Offline route

Use the recorded stand-in. With both zones up, 20 requests had 20 successes and 0 failures. After one zone stopped, 20 requests had 20 successes and 0 failures. With both copies in the stopped zone, 20 requests had 0 successes and 20 failures, and the load balancer returned `503`. Those numbers came from two local processes and HAProxy, not from containers. Containers were not run on the research machine.

### iTERMiNAL

The Containers panel can show the two zone containers when they are running. Do not claim a panel deploys to a cloud.

---

## 8. Risks, disputed points and anything you could not verify

### Checked on the research machine

| Item | What happened | Consequence |
| --- | --- | --- |
| Subnet arithmetic | `10.20.0.0/20` has 4,096 addresses. Subtracting five leaves 4,091. Subtracting four leaves 4,092. | Lab 2 and exercise B use those values. |
| Design costs | Design A printed `$63.40`. Design B printed `$78.00`. The difference is `$14.60`. The example leaves out traffic between zones. | The cost section keeps those figures, labelled as illustration. Lab 8 uses different designs and rates. |
| Zone stand-in | Both zones up: 20 successes, 0 failures. One zone stopped: 20 successes, 0 failures, bodies `zone-a`. Both copies stopped: 0 successes, 20 failures, status `503`. Clean-up left nothing listening on 18080, 18081 or 18082. | The offline route uses these counts. They are process results, not container results. |
| Latency floors | London to Dublin 460 km gave 4.6 ms. London to Sydney 17,000 km gave 170.0 ms. | The kept example can keep those floors. |
| Chapter source | Read `chapters/ch_4_cloud.py`. `data/base/cloud.json` is absent. | Cite the chapter file. |

### Could not verify

| Item | What happened | Consequence |
| --- | --- | --- |
| Any AWS, Azure or Google command | No account was used. | Cloud commands stay untested. |
| Two containers as two zones | Colima failed because virtualization is not available on this hardware. Docker was not available. | Mark the container run NOT RUN. The hands-on route still asks for containers when a runtime exists. |
| Live prices | The design rates are illustration. | Do not print them as current prices. |
| Azure Load Balancer product page | The name is taken from the Virtual Machine Scale Sets page, which says scale sets support the Azure load balancer. | Recheck the product page before the chapter is written. |
| Microsoft Foundry and Cloudflare | Out of scope for this chapter. | Do not add sections for them here. |

### Risks

- The chapter can slip back into AWS-only names. The matching table is the check.
- A zone-redundant compute tier does not by itself make the data survive. The recovery-point lab stays beside the zone lab.
- Opening SSH or a database to the world is still a failure the chapter should catch.

### Easy to oversimplify

- “Every provider reserves five subnet addresses.” False. Google Cloud reserves four in a primary range.
- “A cloud firewall can always deny.” False for an AWS security group.
- “Two copies survive a zone loss.” False if both copies are in that zone.
- “A cheaper design is the better design.” Not if it does not survive the failure the question asks about.

---

## 9. Handoff to the coding agent

Do not choose file names, lab IDs or widget structure. Chapter ID `cloud` stays. This is an expansion of the existing chapter. Do not start the AWS, Google Cloud, Microsoft Foundry or Cloudflare chapters.

### Decisions already made

1. Expand `#cloud` in place. Keep it provider-neutral.
2. Position stays after `#containers` and before `#terraform`.
3. Needs stay `#servers`, `#containers`, `#addressing`.
4. Project: 90 minutes. Question: Which design survives losing a zone? Offline route required. The hands-on route uses two local containers, a load balancer and `curl`.
5. Planned time: 174 minutes.
6. Presigned URL limits, service control policies and S3 defaults belong on the later AWS brief list, not in this chapter.

### Still open

The coding agent recounts the finished chapter. The lead may later decide that 174 is the wrong length.

### Deliverables

1. **Expanded chapter shell.** Keep the stays list. Apply the changes list. Add the new sections.
2. **Labs 1 to 8**, offline, with the rules above.
3. **The kept `decide` exercise, Python A and Python B**, four thinking exercises, eight checkpoint questions.
4. **Project**, 90 minutes.
5. **Time recount** to 160–180. The plan is 174.
6. **Links** to `#servers`, `#containers`, `#addressing` and `#terraform`.

### Dependencies

- 2 after the sections they test.
- 4 after the zone and cost sections.
- 5 last.

---

*End of brief. Cloud Computing expansion only.*
