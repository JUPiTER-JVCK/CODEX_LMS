# Research brief: Cloud Computing, expanded

This file is a research brief for a later coding agent. It is not the finished chapter. The prose uses British spelling. No AWS, Azure or Google Cloud account was used. The address arithmetic in section 4 was run on the research machine. Any other command output is a sketch, not a captured cloud run.

Access date for sources fetched for this brief: **25 December 2026** (America/New_York).

This is an **expansion** of the existing chapter `#cloud`, not a second cloud chapter. Chapter ID stays `cloud`. The source read for this brief is `chapters/ch_4_cloud.py`. `data/base/` has no `cloud.json`.

The reader’s machine is a Mac. The expanded chapter and the project work without a cloud account. A cloud account is optional.

---

## 1. Goals, prerequisites and position in the book

### Position

The current chapter is **Cloud Computing**, `#cloud`, curriculum number 080. It sits after `#containers` and before `#terraform`. The expansion stays in that place. It does not become a new chapter in front of Terraform.

`#terraform` already continues from the short infrastructure-as-code section. The expansion links that chapter. It does not teach state, the graph, or a long plan.

`#docker` is a planned chapter. The current cloud project tells the reader to install Trivy and scan `labapi:1.0`. The Docker research brief says that step becomes a link to `#docker` when that chapter is added. The expansion does the same if `#docker` exists. It does not reteach image scanning.

### After the expanded chapter the reader can

Keep the four current goals, and add these:

- Say which five addresses AWS reserves in every subnet, and compute the usable count.
- Say that a security group has allow rules only and is stateful, and that a network ACL is stateless and can deny.
- Read an IAM decision that also has a resource policy, a permissions boundary, or an organisation policy, and say that an explicit deny still wins.
- Say what a presigned URL grants, and the two expiry limits the S3 page states.
- Read a cost line for a public IPv4 address, and say why a stopped instance can still cost money.
- Follow one request from the internet to a private database, and name the route, the public address and the security-group rule that each hop needs.

### Before this chapter

Current `needs`: `#servers`, `#containers`, `#addressing`. Keep them. `#files` is useful and is already a prerequisite of nearby chapters. Do not add a new need unless the lead asks.

### Time and level

Current chapter time in the source: **65 minutes**. Current project: **60 minutes**. Expanded plan: **170 minutes**, inside the 160–180 band. Expanded project: **90 minutes**, outside that total. Level stays intermediate.

### What this chapter is not

Not a second Terraform chapter. Not a Docker scanning lesson. Not an attack lab. No account keys in the repository. No instruction to open SSH to `0.0.0.0/0`.

---

## 2. What stays, what changes, and what is new

### Stays

These are already in `chapters/ch_4_cloud.py`. The expansion links them or keeps them short. It does not teach them again as if they were new.

- The opening sentence: the cloud is other people’s computers, rented through an API.
- NIST’s five characteristics, named and then put in plain words. The NIST page fetched for this brief confirms five essential characteristics, three service models and four deployment models. https://csrc.nist.gov/pubs/sp/800/145/final, accessed 25 December 2026.
- The service-model table: on-premises, IaaS, CaaS, PaaS, FaaS, SaaS, and the shared-responsibility picture.
- Regions, availability zones, and the latency floor. The runnable example’s London to Dublin figure, 460 km, gives a floor of 4.6 ms. London to Sydney, 17,000 km, gives 170.0 ms. Those two results were recomputed for this brief.
- VMs, containers and functions, including the local Lambda handler the reader can call without an account.
- Block, file and object storage, and the sentence that a slash in an object key is not a folder.
- The VPC pieces: route table, internet gateway, public subnet, NAT gateway, private subnet, security group, network ACL. The rule that a subnet is public because its route table sends `0.0.0.0/0` to an internet gateway.
- The `vpclab` widget and the four questions under it.
- IAM as principal, action, resource and policy. The simplified rule: default deny, a matching allow, and a matching deny that overrides allows. The `iamsim` widget.
- The existing Python exercise `decide`, including case-insensitive actions and case-sensitive resources.
- The short Terraform file, `plan` before `apply`, and the link to `#terraform`.
- The cost habits: budget alarm, MFA, tags, destroy, and the quiet costs. The illustrative rate table stays labelled as illustration.
- The homelab comparison.
- The design exercise, the five checkpoint questions, and the See it for real commands, updated only where section 2 says they change.

### Changes

- Chapter time moves from 65 minutes to the recounted total. The plan is 176.
- Project time moves from 60 minutes to 90. The question stays about shipping the lab API, with the scan step changed as below.
- The project’s Trivy install and scan become a link to `#docker` if that chapter exists. If it does not, the project says to scan with the tool the containers chapter already names, and does not add a second scanning lesson.
- The sentence “since April 2023, new S3 buckets block public access” was not on the S3 page fetched for this brief. That page says: by default, new buckets, access points and objects do not allow public access. The expansion uses that sentence and drops the date unless the coding agent finds the date on an AWS page.
- The cost example uses `$0.005` an hour for a public IPv4 address. The VPC pricing page, accessed 25 December 2026, lists `$0.005` an hour for an in-use public IPv4 address and `$0.005` for an idle one, billed per second with a 60-second minimum. https://aws.amazon.com/vpc/pricing/. The rate is **LIKELY TO CHANGE**. The free-tier hours are not copied into the chapter until the coding agent re-reads the current free-tier page.
- The subnet example already subtracts 5. The expansion says which five addresses those are, from the AWS page below.
- The IAM section’s “simplified to one account” stays true for the first pass. The expansion adds the other policy types the evaluation page names, without turning the first widget into a full IAM engine.
- The existing exercise `decide` stays. Its check values stay too: `s3:GetObject` on `arn:aws:s3:::lab/a.txt` is `allow`; `S3:GETOBJECT` is `allow`; `arn:aws:s3:::LAB/a.txt` is `implicit-deny`; `s3:DeleteObject` on `arn:aws:s3:::lab/keep/x` is `explicit-deny`; `s3:ListBucket` on `arn:aws:s3:::lab` is `implicit-deny`.
- The five current checkpoint questions stay. Three new questions are added, so the expansion has eight.
- The cost runnable stays labelled as illustration. The printed total of that example, run for this brief, is `$81.55`, and the NAT gateway line is `43%` of it. Those figures follow from the illustrative rates, not from a bill. Only the public IPv4 rate was checked against a current price page.

### New

- The five reserved subnet addresses, and the `/28` to `/16` subnet size limit.
- Security groups: allow rules only; stateful replies. Network ACLs: numbered rules, first match wins, stateless, allow and deny.
- Security-group references: the database rule names the API’s security group, not the whole VPC.
- IAM evaluation beyond one identity policy: same-account resource policy is a union with the identity policy; a permissions boundary and an organisation policy are intersections; an explicit deny in any of them overrides an allow.
- Presigned URLs: private by default; the URL grants time-limited download with the signer’s credentials; console maximum 12 hours; AWS CLI maximum 7 days, and `--expires-in` is in seconds.
- A request path the reader can step: internet, load balancer in a public subnet, API in a private subnet, database with no public path.
- An audit fixture: one API call, who made it, and what the record does not prove. CloudTrail is named only after the coding agent reads its page. Until then the lab uses a labelled fixture, not a claimed field list.
- Eight labs, two new Python exercises beside the kept `decide` exercise, and a 90-minute project with an offline route.
- A public NAT gateway sits in a public subnet, needs an Elastic IP address, and lets private instances start outbound connections. External services cannot start a connection to those instances. https://docs.aws.amazon.com/vpc/latest/userguide/vpc-nat-gateway.html, accessed 25 December 2026.
- New buckets have Block Public Access turned on by default. Buckets and objects are private unless access is granted. ACLs are disabled by default; Object Ownership defaults to Bucket owner enforced. https://docs.aws.amazon.com/AmazonS3/latest/userguide/default-bucket-settings.html, accessed 25 December 2026.

---

## 3. Section outline with the time budget

### Formula

Minutes = words / 200 + lines of code / 6 + 0.5 for each runnable example + 12 for a Python or JavaScript exercise + 5 for a terminal or thinking exercise + 1 for a checkpoint question + 5 for a lab. Command cards, pictures and the project count as 0.

### Mix

| Item | Count | Minutes |
| --- | ---: | ---: |
| Prose | 12,000 words | 12,000 / 200 = **60** |
| Code | 60 lines | 60 / 6 = **10** |
| Runnable examples | 4 | 4 × 0.5 = **2** |
| Labs | 8 | 8 × 5 = **40** |
| Python exercises | 3 | 3 × 12 = **36** |
| Terminal or thinking | 4 | 4 × 5 = **20** |
| Checkpoint questions | 8 | 8 × 1 = **8** |
| **Total** | | **176** |

**60 + 10 + 2 + 40 + 36 + 20 + 8 = 176 minutes.** The three Python exercises are the kept `decide` exercise and the two new ones.

### Section budgets (must sum to 176)

| Section | Words | Code lines | Runnables | Labs | Py | Term | Q | Minutes |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Opening, models and shared responsibility, kept | 900 | 0 | 0 | 1 | 0 | 0 | 0 | 9.500 |
| Regions, latency, compute and storage, kept short | 1,100 | 12 | 2 | 0 | 0 | 0 | 0 | 8.500 |
| VPC addresses, routes and the five reserved addresses | 1,400 | 18 | 1 | 1 | 0 | 0 | 0 | 15.500 |
| Security groups and network ACLs | 1,300 | 0 | 0 | 1 | 0 | 0 | 0 | 11.500 |
| The request path | 1,100 | 0 | 0 | 1 | 0 | 0 | 0 | 10.500 |
| IAM evaluation, boundaries and organisation policies | 1,500 | 12 | 0 | 1 | 0 | 0 | 0 | 14.500 |
| Object access and presigned URLs | 1,000 | 6 | 0 | 1 | 0 | 0 | 0 | 11.000 |
| Cost, public addresses and the audit fixture | 1,200 | 12 | 1 | 1 | 0 | 0 | 0 | 13.500 |
| Infrastructure as code, kept short, and the link to Terraform | 700 | 0 | 0 | 1 | 0 | 0 | 0 | 8.500 |
| Common mistakes, In short, See it for real, terms | 500 | 0 | 0 | 0 | 0 | 0 | 0 | 2.500 |
| Practice | 1,300 | 0 | 0 | 0 | 3 | 4 | 8 | 70.500 |
| **Sum** | **12,000** | **60** | **4** | **8** | **3** | **4** | **8** | **176** |

Word check: 900+1100+1400+1300+1100+1500+1000+1200+700+500+1300 = 12,000. Line check: 12+18+12+6+12 = 60.

The default-deny IAM rule is already a checkpoint in the current chapter. The expansion tests the boundary and the deny in Lab 6 and Python exercise A. It is not a second checkpoint of the same sentence.

### Chapter shape

The shape in `docs/restructure/STYLE.md`. See it for real uses `aws sts get-caller-identity` only when the reader has an account. The project works offline.

---

## 4. Research notes per section, with sources

### Addresses

AWS, Subnet CIDR blocks, accessed 25 December 2026: an IPv4 subnet is between `/28` and `/16`. The first four addresses and the last address in each subnet are reserved. For `10.0.0.0/24` they are `10.0.0.0` network, `10.0.0.1` VPC router, `10.0.0.2` DNS, `10.0.0.3` reserved for future use, and `10.0.0.255` broadcast. AWS does not support broadcast in a VPC. For the brief’s subnet `10.20.0.0/20`, those five addresses are `10.20.0.0`, `10.20.0.1`, `10.20.0.2`, `10.20.0.3` and `10.20.15.255`. https://docs.aws.amazon.com/vpc/latest/userguide/subnet-sizing.html

**TESTED** on the research machine, using the chapter’s own range. `10.20.0.0/16` split into `/20` gives 16 subnets. The first is `10.20.0.0/20`, with 4,096 addresses and 4,091 usable after the five reserved addresses. The second is `10.20.16.0/20`. The fifth, used by the chapter as `private-a`, is `10.20.64.0/20`.

### Security groups and network ACLs

Security groups are stateful. If a security group allows inbound traffic, the response is allowed out regardless of the outbound rules. A new security group has no inbound rules, so no inbound traffic is allowed until a rule is added. A new security group has an outbound rule that allows all outbound traffic. You can specify allow rules, not deny rules. https://docs.aws.amazon.com/vpc/latest/userguide/vpc-security-groups.html and https://docs.aws.amazon.com/vpc/latest/userguide/security-group-rules.html, both accessed 25 December 2026.

A network ACL is stateless. A rule can allow or deny. Rules are evaluated in number order, and the first match wins. If an inbound rule allows traffic, the response is not automatically allowed. https://docs.aws.amazon.com/vpc/latest/userguide/vpc-network-acls.html, accessed 25 December 2026.

The security-group rules page’s example puts the load balancer open to the internet on 80 and 443, the web servers open only from the load balancer’s security group, and the database open only from the web servers’ security group. The expansion uses that shape. It does not open SSH to the world. The same page says that for SSH the reader should authorise only a specific address range.

### IAM evaluation

Within the same account, identity-based and resource-based policies are a union: an allow in either allows the action. An explicit deny in either overrides the allow. A permissions boundary is an intersection with the identity policy. An organisation service control policy is also an intersection. An explicit deny in the identity policy, the boundary, the SCP or the RCP overrides the allow. https://docs.aws.amazon.com/IAM/latest/UserGuide/reference_policies_evaluation-logic.html, accessed 25 December 2026.

The current chapter’s simplified rule remains the first model. The expansion adds one boundary case and one explicit deny. It does not claim to implement every AWS policy type.

### Presigned URLs

Objects are private by default. A presigned URL grants time-limited permission, using the credentials of the user who generated it. Anyone with the URL can use that permission until it expires. In the console the maximum is 12 hours. With the AWS CLI the maximum is 7 days, and `--expires-in` is in seconds. The page’s example is `aws s3 presign s3://amzn-s3-demo-bucket/mydoc.txt --expires-in 604800`. https://docs.aws.amazon.com/AmazonS3/latest/userguide/ShareObjectPreSignedURL.html, accessed 25 December 2026. The command was not run. The expansion teaches the limits and the risk of a shared URL. It does not ask the reader to publish a URL.

### Cost

Public IPv4: `$0.005` an hour, in use or idle, from the pricing page cited above. A stopped instance can still have a disk and, if one is attached, a public address. The current chapter already says stopped VMs still pay for disks and public IPv4 addresses. The expansion keeps that sentence and uses the checked hourly rate.

The kept cost runnable, run for this brief with its illustrative rates, printed `$81.55` for the month and `43%` for the NAT gateway line. Those two figures are the output of the illustration. They are not a measured bill. The NAT gateway rate `$0.045` an hour was not rechecked on a price page.

The illustration’s rates and quantities, copied from the current chapter, are: small VM `$0.04` an hour for 730 hours; public IPv4 address `$0.005` an hour for 730 hours; NAT gateway `$0.045` an hour for 730 hours; NAT data processed `$0.045` a GB for 50 GB; object storage `$0.023` a GB-month for 200 GB-month; data out to the internet `$0.09` a GB for 100 GB.

### What is simplified

The labs are models. They do not call AWS. A real account has quotas, default routes and organisation policies the model leaves out. The chapter says so.

---

## 5. Analogy, pictures and lab specifications

### Main analogy

The VPC is a building. The route table is the corridor sign. The security group is the lock on one door, and it remembers a visitor it just let in. The network ACL is the guard at the subnet gate, who does not remember. Say once that the building is not the account.

### Pictures

Original drawings: the five reserved addresses; a public route and a private route; a stateful reply beside a stateless ACL; the request path from the load balancer to the database; an allow crossed by a deny. Do not copy AWS console screenshots.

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

### Lab 2 — Count the usable addresses (build)

- **Teaches:** AWS reserves five addresses in every subnet.
- **Reader controls:** choose the chapter VPC `10.20.0.0/16` and the `/20` split; enter the usable count.
- **On screen:** the subnet `10.20.0.0/20`, the five reserved addresses, and the usable count.
- **Rules:** 4,096 addresses, five reserved, 4,091 usable. An answer of 4,096 fails. An answer of 4,094, which subtracts only network and broadcast, fails.
- **Failure to discover:** subtract only the network and broadcast addresses.
- **Sketch:** subnet card and a count field.
- **Simplified:** one subnet. The arithmetic was run for this brief.

### Lab 3 — Why the public address is not enough (step-through)

- **Teaches:** reachability needs the route, the address and the security group.
- **Reader controls:** give the database a public address; remove the public route; step a connection from the internet.
- **On screen:** the hop that fails.
- **Rules:** a public address on the database does not make it reachable if its subnet has no route to an internet gateway, or if its security group does not allow the port. Removing the public route also stops the private subnet’s outbound updates, because those updates leave through the NAT gateway in the public subnet.
- **Failure to discover:** add a public address and expect the database to answer from the internet.
- **Sketch:** three subnet cards and Step.
- **Simplified:** the current `vpclab` questions, made into a required lab if the widget stays.

### Lab 4 — Security group or network ACL (adjust)

- **Teaches:** a security group remembers a connection; a network ACL does not.
- **Reader controls:** allow inbound 443 on the security group; allow inbound 443 on the ACL and leave the ACL outbound closed; send a request.
- **On screen:** whether the reply returns.
- **Rules:** the security group allows the reply even with no outbound rule for that reply. The network ACL drops the reply if no outbound rule allows it. A security-group deny rule cannot be added; the lab offers only allow.
- **Failure to discover:** add an ACL inbound allow and expect the reply to return with the outbound side closed.
- **Sketch:** two rule cards and a request button.
- **Simplified:** one port, one reply.

### Lab 5 — Follow the request (investigation)

- **Teaches:** each hop accepts traffic only from the hop in front of it.
- **Reader controls:** open or close the load balancer rule, the API rule and the database rule; send the request.
- **On screen:** the hop that refused, or the database reply.
- **Rules:** the load balancer may allow 443 from the internet. The API allows 8080 only from the load balancer’s security group. The database allows 5432 only from the API’s security group. Opening the database to the whole VPC is marked as wider than the job needs.
- **Failure to discover:** allow 5432 from `0.0.0.0/0` and call the database private because it has no public address.
- **Sketch:** three hops and a Send button.
- **Simplified:** one request, no retries.

### Lab 6 — Which policy wins (adjust)

- **Teaches:** an explicit deny wins, and a permissions boundary can remove an allow.
- **Reader controls:** attach an allow for `s3:GetObject`; attach a deny for the same action; add a boundary that does not include `s3:GetObject`; evaluate.
- **On screen:** allow, explicit deny, or implicit deny.
- **Rules:** with only the allow, the result is allow. With the allow and the deny, the result is explicit deny. With the allow and a boundary that does not include the action, the result is implicit deny. The lab example is action `s3:GetObject` on `arn:aws:s3:::lab-reports/2026/q3.csv`.
- **Failure to discover:** read the allow and ignore the deny, or treat a boundary as another allow.
- **Sketch:** policy cards and Evaluate.
- **Simplified:** one action, no wildcards in this lab. Wildcards stay in the Python exercise.

### Lab 7 — When the presigned URL stops working (adjust)

- **Teaches:** a presigned URL is a time limit, not a public object.
- **Reader controls:** set the expiry; move the clock; request the object with the URL and without it.
- **On screen:** allowed or refused, and whether the object itself is public.
- **Rules:** the object stays private. A request with no URL is refused. A request with the URL is allowed before the expiry and refused at the expiry. The lab’s teaching expiry is 3,600 seconds, the value in the current chapter’s `aws s3 presign` example. The chapter also states the console maximum of 12 hours and the CLI maximum of 7 days.
- **Failure to discover:** treat a working URL as proof that the bucket is public.
- **Sketch:** clock, URL card, request button.
- **Simplified:** the signature is not computed. The lab models the expiry only, and says so.

### Lab 8 — What the bill and the log show (investigation)

- **Teaches:** an idle public address can still cost money, and one log line is not the whole story.
- **Reader controls:** stop the instance; leave the public address allocated; open the audit fixture.
- **On screen:** the hourly address charge, and the fixture line.
- **Rules:** the teaching rate is `$0.005` an hour, the rate on the pricing page on 25 December 2026. One hour with the address still allocated costs `$0.005` even if the instance is stopped. The audit fixture names the caller, the action and the time. It does not, by itself, prove the action succeeded unless the fixture says so.
- **Failure to discover:** stop the instance and report that the address charge has stopped, or read one log line as proof of a breach.
- **Sketch:** instance card, address card, fixture line.
- **Simplified:** one address, one fixture line. The rate is labelled LIKELY TO CHANGE.

Eight labs. Kinds: investigation, build, step-through, adjust.

---

## 6. Exercises and checkpoint questions with answers

### Python exercise A — A deny and a boundary

**Task.** `effective(identity_allow, identity_deny, boundary_allow)` receives three booleans for one action. Return `"explicit-deny"` if `identity_deny` is true. Else return `"allow"` only if `identity_allow` is true and `boundary_allow` is true. Else return `"implicit-deny"`. The boundary cannot grant an action the identity policy does not allow.

**Starter.** Return `"allow"` if `identity_allow` is true. That ignores the deny and the boundary, so the check fails.

**Hint.** Look for the deny first. An allow must also pass the boundary.

**Solution sketch.** If `identity_deny`, return `"explicit-deny"`. If `identity_allow` and `boundary_allow`, return `"allow"`. Otherwise return `"implicit-deny"`.

**Why.** The evaluation page says a boundary is an intersection, and an explicit deny overrides an allow.

**Check values, written here and tested by the script.** Allow true, deny false, boundary true: `allow`. Allow true, deny true, boundary true: `explicit-deny`. Allow true, deny false, boundary false: `implicit-deny`. Allow false, deny false, boundary true: `implicit-deny`.

### Python exercise B — Can this packet arrive?

**Task.** `reachable(route_to_igw, public_ip, sg_allows)` returns true only if all three are true. A database with a public address and no route is not reachable. A route and a public address with the security group closed are not reachable.

**Starter.** Return true if `public_ip` is true. The check fails on the case with a public address and no route.

**Hint.** A public address is one requirement, not the decision.

**Solution sketch.** Return `route_to_igw and public_ip and sg_allows`.

**Why.** The current chapter already asks why a public address on the database is not enough. The exercise makes the reader write the three-part rule.

**Check values.** Route true, public address true, security group true: reachable. Route false, public address true, security group true: not reachable. Route true, public address true, security group false: not reachable.

### Thinking 1

**Task.** `10.20.0.0/20` has 4,096 addresses. Why are only 4,091 usable?

**Answer.** AWS reserves the first four addresses and the last address in the subnet.

### Thinking 2

**Task.** A security group allows inbound 443 and has no outbound rule for the reply. Does the reply leave?

**Answer.** Yes. Security groups are stateful. The reply to allowed inbound traffic is allowed out.

### Thinking 3

**Task.** A network ACL allows inbound 443 and has no outbound rule for the reply. Does the reply leave?

**Answer.** No. Network ACLs are stateless. The reply needs its own outbound rule.

### Thinking 4

**Task.** An identity policy allows `s3:GetObject`. A permissions boundary does not include that action. Is the request allowed?

**Answer.** No. The result is the intersection. The boundary does not include the action, so the request is implicitly denied.

### Kept exercise `decide`

The current chapter already checks this exercise. The expansion keeps it. Its written check values are: `s3:GetObject` on `arn:aws:s3:::lab/a.txt` is `allow`; `S3:GETOBJECT` on that resource is `allow`; `s3:GetObject` on `arn:aws:s3:::LAB/a.txt` is `implicit-deny`; `s3:DeleteObject` on `arn:aws:s3:::lab/a.txt` is `allow`; `s3:DeleteObject` on `arn:aws:s3:::lab/keep/x` is `explicit-deny`; `s3:ListBucket` on `arn:aws:s3:::lab` is `implicit-deny`.

### Checkpoint

1. **In IaaS, who patches the operating system?** You.
2. **What makes a subnet public?** Its route table sends `0.0.0.0/0` to an internet gateway.
3. **How many addresses does AWS reserve in each subnet?** Five.
4. **Can a security group rule deny traffic?** No. Security groups have allow rules only.
5. **Is a network ACL stateful?** No.
6. **An allow and a deny both match. Which wins?** The deny.
7. **What is the console maximum for a presigned URL, on the page read for this brief?** 12 hours.
8. **Which command shows the plan before a change?** `terraform plan`.

---

## 7. The project

**Question.** Can someone else rebuild and run this API without your laptop, and without a public path to the database?

**Level.** Intermediate.  
**Time.** 90 minutes.  
**Needs.** This chapter. A cloud account is optional. The offline route uses the supplied fixtures and the local handler.

### Files to ship

- The API source and a Dockerfile, or a link to the files the containers chapter already ships.
- A Terraform or OpenTofu sketch with the three security-group hops, marked as a sketch if it was not applied.
- A labelled audit fixture and a labelled cost fixture.
- Recorded hashes of those files.

### Loop

1. **Question.** Write the question above.
2. **Collect.** Hash the files. Run the API locally. If an account exists, set a budget alarm first.
3. **Inspect.** Show the request path. Show that the database rule names the API security group. Show that a presigned URL, if used, has an expiry.
4. **Explain.** Say what is public, what is private, and what the fixtures do not prove.
5. **Report.** The question, the hashes, the path, the IAM decision, and the limits.

### Rubric

The report does not include an access key. It does not open the database to `0.0.0.0/0`. It says whether the cloud deploy was done or the offline route was used.

### Offline route

Local run, the fixtures, and the policy model. No account. The commands are still taught.

### iTERMiNAL

Do not claim a panel deploys to a cloud unless the fact sheet says so.

---

## 8. Risks, disputed points and anything you could not verify

### Checked on the research machine

| Item | What happened | Consequence |
| --- | --- | --- |
| Subnet arithmetic | `10.20.0.0/16` split into `/20` gave 16 subnets. `10.20.0.0/20` has 4,096 addresses and 4,091 usable. | Lab 2 uses those values. The check script reads them from this brief. |
| Cost illustration | The kept rates and usage printed `$81.55` and `43%`. | Keep the illustration label. Only `$0.005` was checked on the pricing page. |
| Latency floors | London to Dublin 460 km gave 4.6 ms. London to Sydney 17,000 km gave 170.0 ms. | The kept example can keep those floors. |
| Chapter source | Read `chapters/ch_4_cloud.py`. `data/base/cloud.json` is absent. | Cite the chapter file. |

### Could not verify

| Item | What happened | Consequence |
| --- | --- | --- |
| Any AWS, Azure or Google command | No account was used. | Cloud commands stay untested. |
| S3 “April 2023” date | The fetched Block Public Access page states the default and does not give that date. | Do not repeat the date until a page gives it. |
| CloudTrail field list | Not fetched. | The audit lab uses a labelled fixture. |
| Current free-tier offer | Not re-read beyond the pricing page’s public IPv4 rate. | Do not copy a free-tier promise from the old chapter without a fresh page. |
| Prices other than public IPv4 | The chapter’s other rates are marked as illustration. | Keep that label. Recheck on the day of writing. |

### Risks

- The expansion can reteach Terraform. The handoff keeps that section short.
- A presigned URL is a secret while it lives. The chapter says not to paste one into a report.
- Opening SSH or a database to the world is the failure the labs are built to catch.
- The Docker scanning step must not be taught twice.

### Easy to oversimplify

- “A public IP makes a host reachable.” False without the route and the security group.
- “A security group deny is how you block one address.” False. Security groups have allow rules only.
- “An allow in the identity policy is enough.” False when a deny or a boundary also applies.
- “A working presigned URL means the bucket is public.” False.
- “Stopping the instance stops every charge.” False for the disk and for an address that is still allocated.

---

## 9. Handoff to the coding agent

Do not choose file names, lab IDs or widget structure. Chapter ID `cloud` stays. This is an expansion of the existing chapter.

### Decisions already made

1. Expand `#cloud` in place. Do not add a second cloud chapter.
2. Position stays after `#containers` and before `#terraform`.
3. Needs stay `#servers`, `#containers`, `#addressing`.
4. Project: 90 minutes. Offline route required.
5. Planned time: 176 minutes.

### Still open

The coding agent recounts the finished chapter. The lead may later decide that 176 is the wrong length. The brief does not change the chapter ID.

### Deliverables

1. **Expanded chapter shell.** Keep the stays list. Apply the changes list. Add the new sections.
2. **Labs 1 to 8**, offline, with the rules above.
3. **The kept `decide` exercise, Python A and Python B**, four thinking exercises, eight checkpoint questions.
4. **Project**, 90 minutes. Trivy becomes a link if `#docker` exists.
5. **Time recount** to 160–180. The plan is 176.
6. **Links** to `#servers`, `#containers`, `#addressing`, `#terraform`, and `#docker` when it exists.

### Dependencies

- 2 after the sections they test.
- 4 after the request path and the IAM section.
- 5 last.

---

*End of brief. Cloud Computing expansion only.*
