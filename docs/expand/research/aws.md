# Research brief: AWS

This file is a research brief for a later coding agent. It is not the finished chapter. The prose uses British spelling. Runs marked **TESTED** were run on the research machine on 25 December 2026 (America/New_York). No AWS account was created. No payment details were entered. No paid resource was started. No access key was written to a file.

Access date for sources fetched for this brief: **25 December 2026** (America/New_York).

This is a **new chapter**. `data/base/` has no `aws.json`. The provider-neutral chapter is `#cloud`. This chapter comes after `#cloud`.

The reader’s machine is a Mac. The hands-on route uses Moto 5.2.7, a local mock of AWS APIs. An AWS account is optional and was **NOT RUN**.

The planned chapter teaches the basics of the whole platform named below. A later chapter can go deeper on design, cost and operations. That split is proposed in section 8. No named topic is cut.

---

## 1. Goals, prerequisites and position in the book

### Position

The curriculum map has no AWS chapter. `#cloud` stays provider-neutral. Proposed `needs`: `#cloud`.

The reading-order number is a lead decision.

### After this chapter the reader can

- Say what an AWS account and its root user are for, and that IAM users and roles need a Billing policy before they can use Billing.
- Say that a Region is isolated, that an EC2 client sees the instances of the Region it names, and that S3 `ListBuckets` is the exception that lists the account’s buckets.
- Tell an IAM user, which can have long-term keys, from an IAM role, which issues temporary credentials when assumed.
- Read a CLI `config` profile and say which Region it names.
- Create an S3 bucket in Moto, read an object as a signed user, and say when that user is refused.
- Say that a new bucket is private on AWS, and decide a public-policy case with the documented Block Public Access rules.
- Launch an EC2 instance into a VPC subnet, read its security-group rule, and terminate it.
- Create a Lambda function, write a CloudWatch log and a metric, create a CloudTrail trail, and delete each of those lab resources.
- Answer who can read a supplied object, using signed Moto reads and the policy checker.

### Before this chapter

`#cloud`. Python is useful for the Moto scripts. The offline route uses the recorded results.

### What this chapter does not teach

It does not teach Azure, Google Cloud, Microsoft Foundry or Cloudflare. It does not ask the reader to create an account. It does not treat Moto as a copy of AWS authorisation.

---

## 2. What stays, what changes and what is new

This is a new chapter.

### New

- Accounts, billing access, Regions, IAM users, roles and temporary credentials, and CLI profiles.
- S3, EC2, VPC and security groups, Lambda, CloudTrail and CloudWatch, and teardown.
- Moto permission checks for signed users, turned on with `set_initial_no_auth_action_count(0)` after the setup calls.
- A policy checker for public access and Block Public Access, because an anonymous Moto read fails in that mode.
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
| Opening: the account and the request | 1,200 | 0 | 0 | 1 | 0 | 0 | 0 | 11.000 |
| Accounts, billing and Regions | 1,500 | 6 | 1 | 1 | 0 | 0 | 0 | 14.000 |
| IAM users, roles, temporary credentials and CLI profiles | 1,600 | 6 | 1 | 1 | 0 | 0 | 0 | 14.500 |
| S3, signed reads and Block Public Access | 1,500 | 12 | 1 | 1 | 0 | 0 | 0 | 15.000 |
| EC2, VPC and security groups | 1,400 | 6 | 0 | 1 | 0 | 0 | 0 | 13.000 |
| Lambda | 1,100 | 6 | 1 | 0 | 0 | 0 | 0 | 7.000 |
| CloudTrail, CloudWatch and teardown | 1,200 | 6 | 0 | 1 | 0 | 0 | 0 | 12.000 |
| Common mistakes, See it for real, terms | 700 | 0 | 0 | 0 | 0 | 0 | 0 | 3.500 |
| Practice | 1,800 | 6 | 0 | 2 | 2 | 4 | 8 | 72.000 |
| **Sum** | **12,000** | **48** | **4** | **8** | **2** | **4** | **8** | **162** |

Word check: 1200+1500+1600+1500+1400+1100+1200+700+1800 = 12,000. Line check: 6+6+12+6+6+6+6 = 48.

### Chapter shape

The shape in `docs/restructure/STYLE.md`. See it for real uses Moto. The project uses the supplied users and the recorded run.

---

## 4. Research notes per section, with sources

Section 4 records the sources. The lab results are in section 5. The project results are in section 7.

### Accounts and billing

The Billing identity-policy page, accessed 25 December 2026, says that by default users and roles do not have permission to create or modify Billing resources. An IAM administrator can create a policy that grants the needed Billing actions. https://docs.aws.amazon.com/awsaccountbilling/latest/aboutv2/billing-permissions-ref.html

The IAM roles page, accessed 25 December 2026, says that when an AWS account is first created, no roles are created by default. https://docs.aws.amazon.com/IAM/latest/UserGuide/id_roles.html

No billing console was opened. Billing access on a real account is **NOT RUN**.

### Regions

The EC2 Regions and Zones page, accessed 25 December 2026, says Regions are separate geographic areas. Each Region is isolated from the other Regions. Resources are not automatically replicated across Regions. When the reader views resources, they see the resources tied to the Region they specified. An Availability Zone code is the Region code followed by a letter, for example `us-east-1a`. A subnet stays in one Availability Zone. https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/using-regions-availability-zones.html

The S3 `ListBuckets` page, rechecked 25 December 2026, says the operation returns a list of all buckets owned by the authenticated sender. An optional `bucket-region` parameter limits the response to buckets in the named Region. The page does not say that the client’s own Region hides buckets stored in another Region. https://docs.aws.amazon.com/AmazonS3/latest/API/API_ListBuckets.html

**TESTED** with Moto 5.2.7. A bucket `codex-region-east` was created with a `us-east-1` client. A `us-east-1` S3 client and a `eu-west-1` S3 client both listed `codex-region-east`. An instance was launched with a `us-east-1` EC2 client. The `us-east-1` client listed that instance. The `eu-west-1` EC2 client returned 0 reservations. A real AWS listing was **NOT RUN**.

### IAM users, roles and temporary credentials

The same roles page says an IAM role is an identity with permission policies. A role does not have long-term credentials such as a password or access keys. When a principal assumes a role, the role provides temporary security credentials for that session. A trust policy names who may assume the role. A permissions policy names what the role may do.

IAM users are the identities that can hold long-term access keys. The chapter teaches users because Moto’s signed calls use user keys. The AWS roles page recommends roles for many workloads. The chapter states both facts.

### CLI profiles

The CLI configuration-file page, accessed 25 December 2026, says the AWS CLI keeps settings and credentials in files divided into profiles. The default profile is named `default`. A named profile in the config file is written `[profile user1]`. The credentials file does not use the word `profile` in the section name. Each profile can name a Region and an output format. https://docs.aws.amazon.com/cli/latest/userguide/cli-configure-files.html

The chapter’s profile example names a Region and an output format. It contains no access key.

### S3

The S3 default-settings page says new buckets and their objects are private, and Block Public Access is on by default. The Block Public Access page, rechecked 25 December 2026, says those settings override a public policy, and S3 rejects a request the setting prohibits. The four settings are BlockPublicAcls, IgnorePublicAcls, BlockPublicPolicy and RestrictPublicBuckets. `BlockPublicPolicy` set to true rejects `PutBucketPolicy` when the policy allows public access. The same page says enabling `BlockPublicPolicy` does not affect existing access point or bucket policies. `RestrictPublicBuckets` set to true restricts access to a bucket with a public policy to AWS service principals and authorised users in the owner’s account, and blocks public and cross-account access derived from any public policy. The settings do not alter an existing policy. Order matters. A public policy attached first stays attached when `BlockPublicPolicy` is turned on later. A public policy sent after `BlockPublicPolicy` is on is rejected. https://docs.aws.amazon.com/AmazonS3/latest/userguide/default-bucket-settings.html and https://docs.aws.amazon.com/AmazonS3/latest/userguide/access-control-block-public-access.html

The IAM evaluation page says identity-based policies and resource-based policies are a union, and an explicit deny overrides an allow. https://docs.aws.amazon.com/IAM/latest/UserGuide/reference_policies_evaluation-logic.html

No bucket was created in an AWS account. The AWS default is taken from those pages. **NOT RUN** against AWS.

### Moto permission checks

Moto’s IAM page says that if `INITIAL_NO_AUTH_ACTION_COUNT` is not set, Moto never authenticates. `set_initial_no_auth_action_count` applies that count inside one function. https://docs.getmoto.org/en/latest/docs/iam.html

**TESTED** setup: create the users, keys, bucket and object inside `mock_aws` before the count is set to 0. Then run each signed read inside `@set_initial_no_auth_action_count(0)`. A setup call made after the count is 0 fails, because the default dummy key `testing` is not an IAM user. Import the decorator from `moto.core`. The installed package is Moto 5.2.7. The fetched docs page is the 5.2.8 development documentation.

An unsigned client in that mode did not return an authorisation decision the chapter can teach. The policy checker uses the AWS rules above. The anonymous Moto call is recorded in section 8.

### EC2, VPC and security groups

The Regions page says an instance is launched into a Region and a VPC, and then into a subnet. Security groups control traffic for instances. The chapter uses one VPC, one subnet and one security group. A real EC2 launch was **NOT RUN**.

### Lambda

Lambda runs a function when an event arrives. The chapter creates a function in Moto and lists it. Invoking the function needs the Docker package, which was not installed. The invoke is **NOT RUN**.

### CloudTrail and CloudWatch

The CloudTrail page, accessed 25 December 2026, says Event history is a record of the past 90 days of management events in a Region. Viewing Event history has no CloudTrail charge. A trail delivers events to an S3 bucket. https://docs.aws.amazon.com/awscloudtrail/latest/userguide/how-cloudtrail-works.html

The CloudWatch page, accessed 25 December 2026, says CloudWatch collects metrics, and alarms watch those metrics. Logs are stored in log groups and streams. A custom metric can be published with `PutMetricData`. https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/WhatIsCloudWatch.html

A log event whose timestamp is too old is rejected. The lab uses the current time in milliseconds.

### Teardown

Teardown deletes the lab object, bucket, function, log group, trail and instance, then lists what remains. Users created in the mock remain until the mock ends. A real account teardown was **NOT RUN**.

### What is simplified

Moto runs in process. It does not create a real account or a real bill. Signed reads in permission mode are local results. Public access is decided by the policy checker, labelled as the documented AWS rules.

---

## 5. Analogy, pictures and lab specifications

### Main analogy

An account is a building. A Region is one site of that building, and a visit to one site does not show the rooms at another site. An IAM user is a named badge. A role is a visitor badge that expires. A profile is the note that says which site and which badge a command uses. A security group is the door rule on one room. CloudTrail is the visitor book. CloudWatch is the meter on the wall.

### Pictures

Original drawings: an account with two Regions; a user key beside a role session; a VPC with one subnet and one security-group rule; a public policy beside the Block Public Access flags. Do not copy the AWS console.

### Accessibility rules for every lab

Offline. Keyboard. One column at about 390 px. Light and dark, state not by colour alone. Reduced motion: step buttons. Say when a result came from Moto and when a sentence came from an AWS page.

### Lab 1 — Which Region’s resources (investigation)

- **Teaches:** an EC2 client sees the Region it names. S3 `ListBuckets` lists the account’s buckets from either client Region.
- **Reader controls:** choose the EC2 notes or the S3 notes. EC2 note A is a `us-east-1` client and lists one instance. EC2 note B is a `eu-west-1` client and lists 0 reservations. S3 note A is a `us-east-1` client and lists bucket `codex-region-east`, created in `us-east-1`. S3 note B is a `eu-west-1` client and lists the same bucket.
- **On screen:** the list for the note the reader selects.
- **Rules:** the `us-east-1` EC2 note shows the instance. The `eu-west-1` EC2 note shows 0 reservations. Both S3 notes show `codex-region-east`. The EC2 page says a client sees the resources tied to the Region it specified. The `ListBuckets` page says the call returns all buckets owned by the authenticated sender. These notes are the Moto run in section 4. A real AWS listing was **NOT RUN**.
- **Failure to discover:** expect the `eu-west-1` EC2 note to show the `us-east-1` instance, or expect the `eu-west-1` S3 note to hide `codex-region-east`.
- **Sketch:** an EC2 pair and an S3 pair.
- **Simplified:** recorded Moto notes. No AWS account.

### Lab 2 — A profile with no key (investigation)

- **Teaches:** a config profile can name a Region and an output format.
- **Reader controls:** read this supplied config file:

```
[default]
region = us-east-1
output = json

[profile lab]
region = eu-west-1
output = text
```

- **On screen:** the Region and output for `default` and for `lab`.
- **Rules:** `default` is `us-east-1` and `json`. `lab` is `eu-west-1` and `text`. The file contains no access key.
- **Failure to discover:** look for a key in the config file, or treat `[profile lab]` as the default.
- **Sketch:** two profile cards.
- **Simplified:** a supplied file. `aws configure` was **NOT RUN**.

### Lab 3 — Assume the lab role (investigation)

- **Teaches:** assuming a role returns temporary credentials, including a session token.
- **Reader controls:** assume role `lab-reader` in Moto, with session name `lab-session`.
- **On screen:** the assumed-role ARN, the key prefix and whether a session token is present.
- **Rules:** the recorded ARN is `arn:aws:sts::123456789012:assumed-role/lab-reader/lab-session`. The temporary key prefix was `ASIA`. A session token was present. The full key and the token are not shown.
- **Failure to discover:** treat the temporary key as a long-term user key.
- **Sketch:** a role card and a session card.
- **Simplified:** Moto. No AWS account.

### Lab 4 — Signed read of the lab note (investigation)

- **Teaches:** with permission checks on, a user who has `s3:GetObject` can read, and a user with no policy is refused.
- **Reader controls:** read `note.txt` in bucket `codex-lab-auth` as user `reader`, then as user `bare`.
- **On screen:** each read result.
- **Rules:** setup runs before the permission count is set to 0. `reader` returned `lab note`. `bare` was refused with `AccessDenied` and status `403`.
- **Failure to discover:** use the default dummy key, or turn permission checks on before the bucket exists.
- **Sketch:** two user cards and one object.
- **Simplified:** Moto 5.2.7. This is not the project bucket.

### Lab 5 — Public policy and the two block flags (adjust)

- **Teaches:** `BlockPublicPolicy` rejects a new public policy and leaves an existing public policy in place. `RestrictPublicBuckets` cuts anonymous access under an existing public policy. Order matters.
- **Reader controls:** choose `policy-then-flag` or `flag-then-policy`. Set `BlockPublicPolicy` and `RestrictPublicBuckets`. The policy in each case allows public access.
- **On screen:** `allowed`, `refused` or `private`.
- **Rules:** `policy-then-flag` with both flags off: `allowed`. `policy-then-flag` with only `BlockPublicPolicy` on: `allowed`, because that setting does not affect an existing policy. `policy-then-flag` with `RestrictPublicBuckets` on: `refused`. `flag-then-policy` with `BlockPublicPolicy` on: `refused`, because the new public policy is rejected. `flag-then-policy` with `BlockPublicPolicy` off and `RestrictPublicBuckets` on: `refused`. A private policy with both flags on: `private`.
- **Failure to discover:** treat `BlockPublicPolicy` as a cut-off for a policy that was already attached, or ignore the order.
- **Sketch:** two order cards and two flags.
- **Simplified:** the checker applies the documented AWS rules. It is not a Moto read. A real `PutBucketPolicy` was **NOT RUN**.

### Lab 6 — Launch, read the rule, terminate (build)

- **Teaches:** an instance belongs to a subnet, a security group allows a named port, and terminate changes the instance state.
- **Reader controls:** create VPC `10.0.0.0/16`, subnet `10.0.1.0/24`, and a security group that allows TCP 443 from `10.0.0.0/16`. Launch one instance. Read the rule. Terminate the instance.
- **On screen:** the instance state, the rule and the state after terminate.
- **Rules:** the recorded launch state was `pending`. The rule was TCP 443 from `10.0.0.0/16`. After `terminate_instances`, the state was `terminated`. Instance IDs change between runs, so the lab checks the state and the rule.
- **Failure to discover:** stop after the launch and leave the instance running.
- **Sketch:** a VPC box, a subnet and one instance.
- **Simplified:** Moto. No packet was sent to the instance.

### Lab 7 — Log, metric and trail (build)

- **Teaches:** a log event, a metric and a trail are separate records, and each can be removed.
- **Reader controls:** write `lab started` to log group `/lab/app`, publish metric `Lab` / `Reads`, create trail `lab-trail`, then delete the log group and the trail.
- **On screen:** the log message, the metric name, the trail list, and the lists after delete.
- **Rules:** the log read returned `lab started` when the timestamp was the current time in milliseconds. The metric list contained `Lab` and `Reads`. The trail list contained `lab-trail`, and after delete it was empty. The log-group list after delete was empty.
- **Failure to discover:** write a log timestamp from 2023 and treat the empty read as proof that CloudWatch stores nothing.
- **Sketch:** three record cards.
- **Simplified:** Moto. A real trail delivery to S3 was **NOT RUN**.

### Lab 8 — What teardown leaves (investigation)

- **Teaches:** deleting the bucket does not, by itself, delete the IAM users created in the same mock.
- **Reader controls:** delete object `note.txt` and bucket `codex-lab-auth`, then list buckets and list users `reader`, `bare` and `denied`.
- **On screen:** the bucket list and the user list.
- **Rules:** after the bucket delete, the bucket list was empty. The three users were still listed until the mock ended.
- **Failure to discover:** treat an empty bucket list as proof that every lab identity is gone.
- **Sketch:** a bucket list and a user list.
- **Simplified:** Moto process state. The project teardown is a separate run.

---

## 6. Exercises and checkpoint questions with answers

### Python exercise A — Signed decision

**Task.** `signed_decision(identity, resource)` receives two lists of effects for one action. Each effect is `"allow"` or `"deny"`. Return `"explicit-deny"` if either list contains `"deny"`. Otherwise return `"allow"` if either list contains `"allow"`. Otherwise return `"implicit-deny"`.

**Starter.** Return `"allow"` when the identity list contains `"allow"`, and ignore the resource list and every deny.

**Hint.** A deny in either list wins. An allow in either list is enough when there is no deny.

**Solution sketch.** Join the two lists. If `"deny"` is present, return `"explicit-deny"`. If `"allow"` is present, return `"allow"`. Otherwise return `"implicit-deny"`.

**Check values, written here and tested by the script.** Identity `["allow"]` and resource `[]`: `allow`. Identity `[]` and resource `["allow"]`: `allow`. Identity `["deny"]` and resource `["allow"]`: `explicit-deny`. Identity `[]` and resource `[]`: `implicit-deny`.

### Python exercise B — Public access decision

**Task.** `public_decision(order, policy_public, block_public_policy, restrict_public_buckets)` receives `"policy-then-flag"` or `"flag-then-policy"`. Return `"private"` when `policy_public` is false and the order is not a rejected new policy. When the order is `"flag-then-policy"` and `block_public_policy` is true, return `"refused"` for a public policy that has not yet been attached. When a public policy is already attached, return `"refused"` only if `restrict_public_buckets` is true. Otherwise return `"allowed"`.

**Starter.** Return `"refused"` whenever either flag is true, and ignore the order.

**Hint.** `BlockPublicPolicy` rejects a new public policy. It does not cut access under a policy that is already attached. `RestrictPublicBuckets` does that.

**Solution sketch.** If the order is `"flag-then-policy"` and `block_public_policy` is true and the caller is trying to attach a public policy, return `"refused"`. If the policy is not public, return `"private"`. If `restrict_public_buckets` is true, return `"refused"`. Otherwise return `"allowed"`.

**Check values, written here and tested by the script.** `("policy-then-flag", True, False, False)` is `allowed`. `("policy-then-flag", True, True, False)` is `allowed`. `("policy-then-flag", True, False, True)` is `refused`. `("flag-then-policy", True, True, False)` is `refused`. `("flag-then-policy", True, False, True)` is `refused`. `("policy-then-flag", False, True, True)` is `private`.

### Thinking 1

**Task.** A CLI profile names Region `eu-west-1`. The reader describes EC2 instances and expects to see an instance that was launched in `us-east-1`. What should that list show, according to the EC2 Regions page? What does the S3 `ListBuckets` page say a bucket list returns?

**Answer.** The EC2 list shows the `eu-west-1` instances. The EC2 page says a client sees the resources tied to the Region it specified. The `ListBuckets` page says the call returns all buckets owned by the authenticated sender. S3 listing is the exception to the EC2 Region lesson.

### Thinking 2

**Task.** An IAM user has no Billing policy. Can that user open Billing, according to the Billing page?

**Answer.** No. The page says users and roles do not have Billing permission by default.

### Thinking 3

**Task.** A role is assumed. Does the role keep a long-term access key of its own?

**Answer.** No. The roles page says a role has no long-term credentials. The session receives temporary credentials.

### Thinking 4

**Task.** Moto permission checks are off. A user with no policy reads an object. Does that result describe AWS?

**Answer.** No. Moto’s page says that without the count, Moto never authenticates. The signed lab turns the count to 0 after setup.

### Checkpoint

1. **What does a `eu-west-1` EC2 client show for an instance launched in `us-east-1`?** It does not show that instance. The EC2 page says a client sees the resources tied to the Region it specified. S3 `ListBuckets` still lists the account’s buckets.
2. **What does assuming a role return?** Temporary security credentials for that session.
3. **How is a named profile written in the config file?** `[profile user1]`.
4. **In the signed lab, what did user `reader` receive?** `lab note`.
5. **In the signed lab, what did user `bare` receive?** `AccessDenied` and status `403`.
6. **A public policy is attached, and then Block Public Policy is turned on. Restrict Public Buckets stays off. What does the checker return for anonymous access?** `allowed`. Block Public Policy does not affect an existing policy. Restrict Public Buckets is the setting that cuts anonymous access.
7. **What was the recorded instance state after terminate?** `terminated`.
8. **How long is CloudTrail Event history?** 90 days of management events in a Region.

---

## 7. The project

**Question.** Who can read this storage object?

**Level.** Intermediate.  
**Time.** 90 minutes.  
**Needs.** This chapter. Python and Moto, or the offline route. No AWS account.

### Files to ship

- A Moto script that creates users `owner`, `clerk` and `blocked`, a bucket `codex-project`, and object `report.txt` with body `project report`.
- `owner` has Allow `s3:GetObject` on that bucket. `clerk` has no policy. `blocked` has Allow and Deny for `s3:GetObject`.
- Setup runs before `@set_initial_no_auth_action_count(0)`. Each signed read runs inside that decorator.
- A policy-checker run for a public policy on a second bucket name. One case attaches the policy first and then turns Block Public Policy on, with Restrict Public Buckets off. The other case turns Block Public Policy on first and then tries to attach the public policy. The checker does not call Moto.
- Clean-up that deletes the object and the bucket and lists remaining buckets and the three users.
- The recorded results, for the offline route.

### Loop

1. **Question.** Write the question above.
2. **Collect.** Create the users, keys, bucket and object. Turn permission checks on. Read as each user.
3. **Inspect.** Run the policy checker for policy first and then the flag, and for the flag first and then the policy.
4. **Explain.** Say who could read the object in the signed run. Say what the checker decided for the public policy. Say that the anonymous Moto read failed and was not used as an AWS result.
5. **Report.** The question, the three signed results, the two checker results, and the clean-up lists.
6. **Clean up.** Delete the object and the bucket. List buckets and users.

### Recorded answer, for the coding agent

**TESTED** on 25 December 2026 with Moto 5.2.7. Setup ran before permission checks. Each signed read ran with the count at 0.

- `owner` read `project report`.
- `clerk` was refused with `AccessDenied` and status `403`.
- `blocked` was refused with `AccessDenied` and status `403`.

The policy checker recorded: policy first, then Block Public Policy on, Restrict Public Buckets off, `allowed`. Flag first, then the public policy, Block Public Policy on, `refused`. Policy first, then Restrict Public Buckets on, `refused`.

An unsigned Moto read in permission mode raised `ClientError` with `403` and `Forbidden`. The traceback ended in `KeyError: 'HTTP_AUTHORIZATION'`. That call is not evidence that AWS refused or allowed the object.

After the object and the bucket were deleted, the bucket list was empty. Users `blocked`, `clerk` and `owner` were still listed.

Who can read the object in that signed run: `owner`. `clerk` and `blocked` cannot. On AWS, a public policy is a separate question. Block Public Policy rejects a new public policy and does not affect a policy that is already attached. Restrict Public Buckets cuts anonymous access under an existing public policy. The AWS request was **NOT RUN**.

### Rubric

The report names the three signed readers. It includes both checker results. It includes the clean-up lists. It does not include an access key. It does not start a paid resource. It says whether Moto was run or the offline route was used. It does not treat the anonymous Moto failure as an AWS public-access result.

### Offline route

Use the recorded signed outcomes and the two checker results. Moto version `5.2.7`.

### Optional account route

**NOT RUN.** If a later reader uses an account they already have, the route starts with a budget alert and a least-privilege role. It creates no root access key. It ends by deleting the bucket and checking the bucket list. This brief does not create that account.

### iTERMiNAL

The terminal can run the Moto script. Do not claim that a panel creates an AWS bucket.

---

## 8. Risks, disputed points and anything you could not verify

### Checked on the research machine

| Check | Result | Use in the chapter |
| --- | --- | --- |
| Signed `reader` | read `lab note` | Lab 4 |
| Signed `bare` | `AccessDenied` 403 | Lab 4 |
| Signed `denied` | `AccessDenied` 403 | Project mapping |
| Default dummy key with checks on | `InvalidAccessKeyId` 403 | Setup warning |
| Anonymous read with checks on | boto3 `403` `Forbidden`; traceback `KeyError: 'HTTP_AUTHORIZATION'` | Project explanation |
| Policy checker | the six cases in exercise B | Lab 5 and exercise B |
| Region listing | S3 `eu-west-1` listed `codex-region-east`; EC2 `eu-west-1` returned 0 reservations | Lab 1 and Thinking 1 |
| Role session | ARN above, key prefix `ASIA`, session token present | Lab 3 |
| EC2 | `pending`, TCP 443 from `10.0.0.0/16`, then `terminated` | Lab 6 |
| Lambda create | `lab-fn`, `python3.12`, `Active`; list empty after delete | Section 4 |
| Lambda invoke | Docker package missing | **NOT RUN** |
| Log, metric, trail | `lab started`, `Lab` / `Reads`, `lab-trail` then empty | Lab 7 |

### Could not verify

| Item | Why | What the chapter may say |
| --- | --- | --- |
| A real AWS account | No account was used | Quote the AWS pages. Mark account calls **NOT RUN**. |
| Lambda invoke in Moto | `docker` was not installed | Teach create, list and delete. Mark invoke **NOT RUN**. |
| Anonymous public read on AWS | No account, and Moto failed the unsigned call | Use the policy checker and label it as the documented rules. |

### Risks

- A reader may leave Moto permission checks off. The chapter turns them on for every signed read.
- Dummy value `testing` is for Moto setup. It is not a credential for an account.
- The cloud chapter stays provider-neutral.

### Split

One 162-minute chapter can teach the basics named in this brief. A second chapter is the right place for multi-account design, detailed cost control, and service-by-service operations. This brief does not cut a named topic to make room.

### Lead decisions

Do not choose file names, lab IDs or widget structure. Chapter ID `aws` is proposed.

### Decisions already made

1. New chapter after `#cloud`.
2. Needs `#cloud`.
3. Project: 90 minutes. Question: Who can read this storage object? Offline route required.
4. Planned time: 162 minutes.
5. Signed Moto reads use permission checks. Public access uses the policy checker.
6. No account is created by this brief.

### Still open

The coding agent recounts the finished chapter. The lead decides the reading-order number. The finished chapter recounts its own time.

### Deliverables

1. **Chapter shell** in the style guide shape.
2. **Labs 1 to 8**, offline, with the rules above.
3. **Python A and Python B**, four thinking exercises, eight checkpoint questions.
4. **Project**, 90 minutes.
5. **Time recount** to 160–180. The plan is 162.
6. **Links** to `#cloud`.

### Dependencies

- Labs after the sections they test.
- The project after the IAM, S3 and policy-checker sections.
- The time recount last.

---

*End of brief. AWS only.*
