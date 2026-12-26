# Research brief: AWS

This file is a research brief for a later coding agent. It is not the finished chapter. The prose uses British spelling. The Moto runs marked **TESTED** were run on the research machine. No AWS account was created. No payment details were entered. No paid resource was started. No access key was written to a file.

Access date for sources fetched for this brief: **25 December 2026** (America/New_York).

This is a **new chapter**. `data/base/` has no `aws.json`. The provider-neutral chapter is `#cloud`. This brief uses the later-AWS list in `docs/expand/research/cloud.md` on the cloud branch: presigned URL limits, service control policies, and S3 defaults.

The reader’s machine is a Mac. The chapter and the project work with Moto, a local mock of AWS APIs. An AWS account is optional and was **NOT RUN**.

---

## 1. Goals, prerequisites and position in the book

### Position

The curriculum map has no AWS chapter. `#cloud` is Cloud Computing, curriculum number 080. It stays provider-neutral. This chapter comes after `#cloud`.

Proposed `needs`: `#cloud`. The reader already knows a region, a zone, a bucket as object storage, and that identity decides who may act.

The reading-order number is a lead decision. The curriculum map is a lead-only file.

### After this chapter the reader can

- Say that a new S3 bucket is private by default, and that Block Public Access is on by default.
- Read a bucket policy and say which principal it names.
- Say that an identity policy and a resource policy are a union, and that an explicit deny overrides an allow.
- Say that a service control policy is an intersection with the identity policy.
- Compute the console limit of 12 hours and the CLI limit of 7 days as seconds.
- Use Moto to create a bucket, try a read, and delete the bucket.
- Say where Moto’s read result differed from the AWS documentation.
- Answer who can read a supplied bucket by inspecting the policy, the ACL, Block Public Access and an unsigned read.

### Before this chapter

`#cloud`. Python is useful for the Moto script. The offline route uses the recorded results.

### What this chapter does not teach

It does not teach Azure, Google Cloud, Microsoft Foundry or Cloudflare. It does not teach VPC design again. It does not ask the reader to create an account.

---

## 2. What stays, what changes and what is new

This is a new chapter. Nothing in an existing AWS chapter stays, because there is no AWS chapter.

### From the cloud brief

The cloud brief moved three AWS-only facts here:

- Presigned URL limits. Console maximum 12 hours. AWS CLI maximum 7 days. `--expires-in` is in seconds. The page’s example uses `604800`.
- Service control policies. An organisation service control policy is an intersection with the identity policy, and an explicit deny overrides an allow.
- S3 defaults. New buckets, access points and objects do not allow public access. Block Public Access is on by default.

### New

- Bucket policies, ACLs and Block Public Access, read together.
- A Moto project that answers who can read one bucket.
- The recorded Moto limits: a public policy allowed an unsigned read, and the same unsigned read still succeeded after Block Public Access was set. A policy that named one account also allowed an unsigned read, while policy status printed `IsPublic: False`.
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
| Opening: who can read the object | 1,200 | 0 | 0 | 1 | 0 | 0 | 0 | 11.000 |
| Buckets, objects and the default private state | 1,400 | 6 | 1 | 1 | 0 | 0 | 0 | 13.500 |
| Policies, principals and ACLs | 1,600 | 12 | 1 | 1 | 0 | 0 | 0 | 15.500 |
| Evaluation: union, deny and service control policies | 1,500 | 12 | 0 | 1 | 0 | 0 | 0 | 14.500 |
| Presigned URLs and the two time limits | 1,200 | 6 | 1 | 1 | 0 | 0 | 0 | 12.500 |
| Block Public Access, and what Moto returned | 1,500 | 6 | 1 | 1 | 0 | 0 | 0 | 14.000 |
| Accounts, least privilege and a budget alert | 1,100 | 0 | 0 | 1 | 0 | 0 | 0 | 10.500 |
| Common mistakes, See it for real, terms | 700 | 0 | 0 | 0 | 0 | 0 | 0 | 3.500 |
| Practice | 1,800 | 6 | 0 | 1 | 2 | 4 | 8 | 67.000 |
| **Sum** | **12,000** | **48** | **4** | **8** | **2** | **4** | **8** | **162** |

Word check: 1200+1400+1600+1500+1200+1500+1100+700+1800 = 12,000. Line check: 6+12+12+6+6+6 = 48.

### Chapter shape

The shape in `docs/restructure/STYLE.md`. See it for real uses Moto. The project uses the supplied bucket setup and the recorded run.

---

## 4. Research notes per section, with sources

### S3 defaults

The S3 user guide page on bucket settings, accessed 25 December 2026, says that by default S3 buckets and the objects in them are private. The owner has access only to the S3 resources that owner creates. It says Block Public Access settings are turned on at the bucket level by default, and recommends keeping all of them enabled unless a use case needs one turned off. It says Object Ownership defaults to Bucket owner enforced, and that ACLs are disabled by default. https://docs.aws.amazon.com/AmazonS3/latest/userguide/default-bucket-settings.html

The Block Public Access page, accessed 25 December 2026, says that by default new buckets, access points, and objects don't allow public access. Users can modify bucket policies, access point policies, or object permissions to allow public access. S3 Block Public Access settings override these policies and permissions. When a block public access setting prohibits the requested access, Amazon S3 rejects the request. The four settings are BlockPublicAcls, IgnorePublicAcls, BlockPublicPolicy and RestrictPublicBuckets. https://docs.aws.amazon.com/AmazonS3/latest/userguide/access-control-block-public-access.html

The “What is Amazon S3?” page, accessed 25 December 2026, repeats that Block Public Access settings are turned on at the bucket level by default. https://docs.aws.amazon.com/AmazonS3/latest/userguide/Welcome.html

No bucket was created in an AWS account. The default private state on AWS is taken from those pages. **NOT RUN** against AWS.

### Who can read an object

A read can be allowed by a bucket policy, by an ACL when ACLs are enabled, or by an identity policy. The Block Public Access page says public access is granted through ACLs, access point policies, bucket policies, or all of them. The chapter asks the reader to inspect all three local records: the policy, the ACL, and the Block Public Access flags. A successful read is a separate fact from those records.

The presigned URL page, accessed 25 December 2026, says that by default all Amazon S3 objects are private, and only the object owner has permission to access them. A presigned URL uses the credentials of the AWS user who generated the URL, and grants time-limited permission. https://docs.aws.amazon.com/AmazonS3/latest/userguide/ShareObjectPreSignedURL.html

### Policy evaluation

The IAM policy evaluation page, accessed 25 December 2026, says that for a request in the same account AWS evaluates identity-based policies and resource-based policies. The resulting permissions are the union. An explicit deny in either overrides the allow. A permissions boundary is an intersection with the identity policy. When the account is in an organisation and the resource has no resource-based policy, the result is the intersection of the identity policy, service control policies and any resource control policy. An action must be allowed by all of those policy types. An explicit deny in the identity policy, an SCP or an RCP overrides the allow. The page also says Amazon S3 allows some requests from anonymous users, so authentication is not required for every S3 request. https://docs.aws.amazon.com/IAM/latest/UserGuide/reference_policies_evaluation-logic.html

The IAM best practices page, accessed 25 December 2026, says to grant only the permissions required to perform a task. That is least privilege. It recommends temporary credentials and federation for human users, and IAM roles for workloads. https://docs.aws.amazon.com/IAM/latest/UserGuide/best-practices.html

### Presigned URL limits

The same presigned URL page says the console maximum expiration is 12 hours from creation. The AWS CLI maximum is 7 days. `--expires-in` is in seconds. The example command is:

```
aws s3 presign s3://amzn-s3-demo-bucket/mydoc.txt --expires-in 604800
```

**TESTED** arithmetic only: 12 × 60 × 60 is `43200` seconds. 7 × 24 × 60 × 60 is `604800` seconds. `604800 / 3600` is `168` hours, which is 7 days. The `aws s3 presign` command was **NOT RUN**. No URL was generated.

### Budgets

The AWS Budgets page, accessed 25 December 2026, says a cost budget can track costs and send a notification when actual or forecasted spend crosses a threshold. Budgets information is updated up to three times a day. There can be a delay between a charge and the notification. A budget alert does not, on that page, stop the charge by itself. An optional budget action can apply a deny policy. https://docs.aws.amazon.com/cost-management/latest/userguide/budgets-managing-costs.html

The optional account route starts by creating a budget alert. That route was **NOT RUN**.

### Moto

Moto’s getting-started page says Moto mocks AWS APIs. The recommended usage sets dummy environment values `AWS_ACCESS_KEY_ID=testing` and `AWS_SECRET_ACCESS_KEY=testing`, and warns against embedding real credentials. The page fetched for this brief was the Moto 5.2.8 development documentation. The installed package reported version `5.2.7`. https://docs.getmoto.org/en/latest/docs/getting_started.html

**TESTED** on 25 December 2026 with Moto `5.2.7`, inside `mock_aws`, with the dummy environment values above. No credentials file was written.

- Bucket `codex-lab-closed`, object `note.txt` with body `lab note`, no bucket policy. An unsigned client was refused with `403`. The recorded line is `lab closed refused 403`.
- Bucket `codex-lab-named`, object body `named note`, policy principal `arn:aws:iam::123456789012:root` and action `s3:GetObject`. An unsigned client returned `read named note`. The signed client returned `read named note`. Policy status printed `IsPublic: False`.
- Bucket `codex-notes`, object body `open note`, policy principal `*` and action `s3:GetObject` on `arn:aws:s3:::codex-notes/*`. An unsigned client returned `read open note`. Policy status printed `IsPublic: True`.
- The same `codex-notes` bucket after all four Block Public Access flags were set to true. The unsigned client again returned `read open note`. Policy status stayed `IsPublic: True`. The four flags read back as true.
- The ACL on `codex-notes` had one grant: the owner, permission `FULL_CONTROL`.
- After the objects and buckets were deleted, `list_buckets` returned an empty list.

Moto did not refuse the unsigned read after Block Public Access was set. The AWS page says those settings override a public policy and that S3 rejects the request. The chapter must say that the local tool returned a read which the AWS documentation says AWS would reject. The named-principal run also returned the object to an unsigned client. Do not teach Moto as a faithful copy of AWS authorisation.

### What is simplified

Moto runs in process. It does not create a real bucket, a real account, or a real bill. The project’s answer is about the supplied Moto bucket and the recorded run. It is also about what the AWS pages say would happen on AWS, labelled as documentation, because the AWS run was **NOT RUN**.

---

## 5. Analogy, pictures and lab specifications

### Main analogy

A bucket is a locked cupboard. The bucket policy is the list pinned to the door. The ACL is an older list that new buckets leave switched off. Block Public Access is a building rule that overrides a door list which lets the street in. Moto is a cardboard model of the cupboard: useful for practice, and able to disagree with the real building.

### Pictures

Original drawings: a private bucket beside a bucket whose policy names `*`; the four Block Public Access flags; a union of an identity policy and a bucket policy, with an explicit deny crossing both. Do not copy the AWS console.

### Accessibility rules for every lab

Offline. Keyboard. One column at about 390 px. Light and dark, state not by colour alone. Reduced motion: step buttons. Say when a result came from Moto and when a sentence came from an AWS page.

### Lab 1 — A closed lab bucket (investigation)

- **Teaches:** a bucket with no public policy refused an unsigned read in Moto.
- **Reader controls:** create `codex-lab-closed`, put `lab note`, try an unsigned read.
- **On screen:** the refusal code.
- **Rules:** the recorded result is `lab closed refused 403`.
- **Failure to discover:** treat a missing policy as permission for anyone.
- **Sketch:** one bucket card and the read result.
- **Simplified:** Moto, one object. This bucket is not the project bucket.

### Lab 2 — A policy that names one account (investigation)

- **Teaches:** the policy text, the policy-status flag and the read result are three separate records.
- **Reader controls:** attach the named-principal policy to `codex-lab-named`; try an unsigned read; read policy status.
- **On screen:** the unsigned result and `IsPublic`.
- **Rules:** the recorded unsigned result is `read named note`. Policy status printed `IsPublic: False`. The signed owner read also returned `named note`.
- **Failure to discover:** read `IsPublic: False` as proof that an unsigned client was refused.
- **Sketch:** the policy principal, the status flag and the two reads.
- **Simplified:** one named principal. This lab does not use the project bucket.

### Lab 3 — Read the ACL (investigation)

- **Teaches:** the ACL is a separate record from the policy.
- **Reader controls:** create a fresh lab bucket with no policy; read the ACL grants.
- **On screen:** each grantee and permission.
- **Rules:** the lab uses its own bucket and records the grant it receives. The AWS page says ACLs are disabled by default on new buckets.
- **Failure to discover:** look only at the ACL and skip the bucket policy.
- **Sketch:** an ACL table.
- **Simplified:** one bucket. No AWS account.

### Lab 4 — Union and explicit deny (step through)

- **Teaches:** an identity policy and a resource policy are a union, and an explicit deny wins.
- **Reader controls:** step through four requests: identity allow only; bucket allow only; both allow; identity deny with bucket allow.
- **On screen:** allow or explicit deny.
- **Rules:** identity allow only: allow. Bucket allow only: allow. Both allow: allow. Identity deny with bucket allow: explicit deny.
- **Failure to discover:** require both policies to allow before calling the request allowed.
- **Sketch:** two policy cards and a request.
- **Simplified:** same-account requests, no SCP yet.

### Lab 5 — Service control policy intersection (step through)

- **Teaches:** an SCP does not grant permission. The action must also be allowed by the SCP.
- **Reader controls:** set identity allow on or off, and SCP allow on or off.
- **On screen:** whether the organisation path allows the action.
- **Rules:** identity allow and SCP allow: allow. Identity allow and SCP missing the action: implicit deny. Identity deny and SCP allow: explicit deny.
- **Failure to discover:** treat an SCP allow as a grant by itself.
- **Sketch:** identity card and SCP card.
- **Simplified:** no resource control policy. The evaluation page is the source. No organisation was queried. **NOT RUN**.

### Lab 6 — Presigned time limits (adjust)

- **Teaches:** the console limit and the CLI limit are different lengths, and `--expires-in` counts seconds.
- **Reader controls:** choose console or CLI; enter an expiry in seconds.
- **On screen:** whether that expiry is inside the limit, and the limit in seconds.
- **Rules:** console limit `43200` seconds. CLI limit `604800` seconds. `604800` seconds is `168` hours.
- **Failure to discover:** treat `604800` as 604800 hours, or treat the console limit as 7 days.
- **Sketch:** two limit cards.
- **Simplified:** arithmetic only. The presign command was **NOT RUN**.

### Lab 7 — Set Block Public Access on a lab bucket (adjust)

- **Teaches:** the four flags can be set and read back, and the read result still has to be checked.
- **Reader controls:** create `codex-lab-block`, set all four flags, read the flags back, try an unsigned read.
- **On screen:** the four flags and the unsigned result.
- **Rules:** the lab bucket has no public policy. The reader records the unsigned result from their own run. The lab stops at that record.
- **Failure to discover:** assume that setting the flags is the same as watching the read fail.
- **Sketch:** four flags and one read.
- **Simplified:** Moto. The AWS rejection was **NOT RUN**.

### Lab 8 — Delete the lab bucket (build)

- **Teaches:** clean-up deletes the object and the bucket, then lists what remains.
- **Reader controls:** delete `lab.txt` from `codex-lab-named`, delete the bucket, list buckets.
- **On screen:** the remaining bucket names.
- **Rules:** after the research clean-up, the list was empty. A leftover bucket fails the lab.
- **Failure to discover:** delete the object and leave the bucket.
- **Sketch:** a delete list and the final listing.
- **Simplified:** Moto process state. No AWS account.

---

## 6. Exercises and checkpoint questions with answers

### Python exercise A — Allow, deny, or neither

**Task.** `decision(statements, action)` receives statements with `Effect` and `Action`. Return `"explicit-deny"` if any matching statement denies. Else return `"allow"` if any matching statement allows. Else return `"implicit-deny"`. Matching is exact for this exercise.

**Starter.** Return `"allow"` when any statement allows, and ignore denies.

**Hint.** Look for a deny before returning allow.

**Solution sketch.** Collect matches. If any deny, return `"explicit-deny"`. If any allow, return `"allow"`. Otherwise `"implicit-deny"`.

**Check values, written here and tested by the script.** Allow `s3:GetObject` only: `allow`. Allow and deny for `s3:GetObject`: `explicit-deny`. Allow for `s3:PutObject` when the action is `s3:GetObject`: `implicit-deny`.

### Python exercise B — Expiry inside the limit

**Task.** `inside_limit(where, seconds)` returns true when `seconds` is at most the limit. `where` is `"console"` or `"cli"`. The console limit is 43200. The CLI limit is 604800.

**Starter.** Use 604800 for both.

**Hint.** The console limit is 12 hours.

**Solution sketch.** Pick the limit from `where`. Return whether `seconds` is less than or equal to that limit.

**Check values, written here and tested by the script.** `inside_limit("console", 43200)` is true. `inside_limit("console", 43201)` is false. `inside_limit("cli", 604800)` is true. `inside_limit("cli", 604801)` is false. `inside_limit("console", 604800)` is false.

### Thinking 1

**Task.** A bucket policy allows `s3:GetObject` for one named account. The reader also has an identity policy that denies `s3:GetObject`. Can that reader read the object?

**Answer.** No. An explicit deny overrides the allow.

### Thinking 2

**Task.** An identity policy allows `s3:GetObject`. The account’s service control policy does not allow `s3:GetObject`. Is the action allowed?

**Answer.** No. The SCP is an intersection. The action must be allowed by the identity policy and by the SCP.

### Thinking 3

**Task.** A presigned URL from the console is set to expire in 24 hours. Is that inside the console maximum?

**Answer.** No. The console maximum is 12 hours, which is 43200 seconds. 24 hours is 86400 seconds.

### Thinking 4

**Task.** Moto returned an object after Block Public Access was set. Does that prove AWS would return the same object?

**Answer.** No. The AWS page says Block Public Access overrides a public policy and that S3 rejects the request. The Moto result is a local mock result. The AWS request was not run.

### Checkpoint

1. **What is the default access state of a new S3 bucket, according to the AWS pages?** Private. New buckets, access points and objects do not allow public access.
2. **What does Block Public Access do to a public policy?** It overrides the policy and permissions. S3 rejects a request that the setting prohibits.
3. **Are identity policies and resource policies a union or an intersection?** A union. An explicit deny overrides the allow.
4. **What is the console maximum for a presigned URL?** 12 hours.
5. **What is the CLI maximum, and what example value does the page use?** 7 days. The example uses `604800` seconds.
6. **In the closed lab bucket run, what did the unsigned client receive?** A refusal, code `403`.
7. **In the named-principal lab run, what did policy status print?** `IsPublic: False`.
8. **What must the optional account route do before it creates a bucket?** Create a budget alert, and use least privilege.

---

## 7. The project

**Question.** Who can read this storage bucket?

**Level.** Intermediate.  
**Time.** 90 minutes.  
**Needs.** This chapter. Python and Moto, or the offline route. No AWS account.

### Files to ship

- A Moto script that creates bucket `codex-notes`, puts object `note.txt` with body `open note`, and attaches a policy whose principal is `*` and whose action is `s3:GetObject`.
- An unsigned read, a policy-status read, an ACL read, and a Block Public Access read.
- The same unsigned read after all four Block Public Access flags are set.
- A clean-up step that deletes the object and the bucket and lists remaining buckets.
- The recorded results, for the offline route.

### Loop

1. **Question.** Write the question above.
2. **Collect.** Create the bucket in Moto. Record the policy, the ACL, the Block Public Access flags, the policy status and the unsigned read.
3. **Inspect.** Set all four Block Public Access flags. Read them back. Try the unsigned read again.
4. **Explain.** Say who could read the object in the Moto run. Say what the AWS pages say Block Public Access does. Say that the AWS request was not run.
5. **Report.** The question, the records, the two reads, the clean-up check, and the Moto limit.
6. **Clean up.** Delete the object and the bucket. Check that the bucket list is empty.

### Recorded answer, for the coding agent

In the Moto run, an unsigned client read `open note` before Block Public Access and again after all four flags were set. Policy status printed `IsPublic: True` both times. The ACL grant was the owner with `FULL_CONTROL`. So in that local run, a client with no credentials could read the note, and the owner could read it. The AWS documentation says Block Public Access overrides a public policy and rejects the request. That AWS behaviour was **NOT RUN**. The report must keep those two statements apart.

### Rubric

The report names the readers supported by the records and the read. It includes the clean-up check. It does not include an access key. It does not start a paid resource. It says whether Moto was run or the offline route was used. It does not claim that Moto enforced Block Public Access.

### Offline route

Use the recorded run. Before the flags, the unsigned read returned `read open note` and policy status was public. After the flags, the unsigned read again returned `read open note`. The bucket list after clean-up was empty. Moto version `5.2.7`.

### Optional account route

**NOT RUN.** If a later reader uses an account they already have, the route starts with a budget alert and a least-privilege role. It creates no root access key. It ends by deleting the bucket and checking that the bucket list no longer contains it. This brief does not create that account.

### iTERMiNAL

The terminal can run the Moto script. Do not claim that a panel creates an AWS bucket.

---

## 8. Risks, disputed points and anything you could not verify

### Checked on the research machine

| Check | Result | Use in the chapter |
| --- | --- | --- |
| Closed lab bucket | Unsigned read refused `403` | Lab 1 |
| Named principal | Unsigned read returned `named note`. `IsPublic: False` | Lab 2 |
| Project bucket | Unsigned read returned `open note` before and after Block Public Access | Project and offline route |
| Clean-up | Bucket list empty | Lab 8 and the project |
| Expiry arithmetic | `43200`, `604800`, `168` hours | Lab 6 and exercise B |

### Could not verify

| Item | Why | What the chapter may say |
| --- | --- | --- |
| A real AWS bucket | No account was used | Quote the AWS pages. Mark the AWS read **NOT RUN**. |
| `aws s3 presign` | No account, and the command was not run | Teach the limits and the example value. Mark the command **NOT RUN**. |
| An organisation SCP | No organisation was queried | Teach the evaluation rule from the IAM page. |
| Moto 5.2.8 docs versus 5.2.7 package | The fetched page was the development docs | Name the installed version `5.2.7`. |

### Risks

- A reader may treat Moto as AWS. The chapter states the disagreement on Block Public Access and on the named-principal read.
- Dummy values `testing` are for Moto. They are not credentials for an account. The chapter must not present them as real keys.
- The cloud chapter stays provider-neutral. This chapter does not rewrite `#cloud`.

### Lead decisions

Do not choose file names, lab IDs or widget structure. Chapter ID `aws` is proposed. This is a new chapter.

### Decisions already made

1. New chapter after `#cloud`.
2. Needs `#cloud`.
3. Project: 90 minutes. Question: Who can read this storage bucket? Offline route required. The hands-on route uses Moto.
4. Planned time: 162 minutes.
5. The later-AWS list from the cloud brief is taught here.
6. No account is created by this brief.

### Still open

The coding agent recounts the finished chapter. The lead may later decide that 162 is the wrong length. The lead decides the reading-order number.

### Deliverables

1. **Chapter shell** in the style guide shape.
2. **Labs 1 to 8**, offline, with the rules above.
3. **Python A and Python B**, four thinking exercises, eight checkpoint questions.
4. **Project**, 90 minutes.
5. **Time recount** to 160–180. The plan is 162.
6. **Links** to `#cloud`.

### Dependencies

- Labs after the sections they test.
- The project after the policy, ACL and Block Public Access sections.
- The time recount last.

---

*End of brief. AWS only.*
