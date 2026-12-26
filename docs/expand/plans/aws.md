# Build plan: AWS

This plan is for a new chapter. It is a build plan. It is not chapter text. Do not build the chapter until Gotti approves this plan.

Brief: `docs/expand/research/aws.md`. Checks: `docs/expand/research/aws-checks.py`. Copied from PR #95 without merging that pull request. The brief is unverified. Every claim the chapter prints is rechecked on the day of writing. Do not invent command output. Run it, or mark it NOT RUN.

Access date for sources fetched for this plan: **26 December 2026** (America/New_York). The brief’s access date was 25 December 2026. The four check scripts printed `all checks passed` on 26 December 2026.

British spelling in prose. Code, commands, product names and interface labels stay as they are. Wave 1 rules in `docs/expand/PLAN.md` apply. The brief’s 162 minutes and 12,000 words are not a target.

## Identity

| Item | Value |
| --- | --- |
| ID | `aws` |
| Title | AWS |
| Part | Servers and Cloud (`srv`) |
| Place | After `#cloud`, before `#gcp`. See Positions. |
| Proposed file number | `0782`, between `0780` (`cloud`) and the later `gcp` file. The lead chooses the number. |
| Level | intermediate |
| Planned time | 120 to 180 minutes. Recount after the text exists. |
| Project time | 90 minutes, stated on the project, outside the chapter total. |

Proposed `needs`: `#cloud`. At most three. `#cloud` already teaches region, availability zone, object storage, VPC, security group and IAM. Link those homes. Define an AWS name only when the paragraph needs the AWS form.

The lead places the chapter. The lead updates the Next link of `#cloud`, which now names `#terraform`, so that it names `#aws` if this place is approved. The chapter’s own Next link names `#gcp`. Reading-order numbers are a lead decision. `data/placements.json`, `docs/restructure/BLUEPRINT.md`, the Apple chapter count and `test/navviz.py` change in the same commit that adds the chapter. This Gate A pull request does not change those files. Permanent IDs stay. Locked warning boxes stay. Do not write the `hardware` chapter.

Curriculum numbers on this checkout, from `dist/toc.json`: `#cloud` is 84, `#terraform` is 85. The book has 198 chapters.

## Positions

Keep the suggested place: `aws`, then `gcp`, then `cloudflare`, after `#cloud` and before `#terraform`.

`#cloud` has just taught the provider-neutral names. `#terraform` then describes resources in files. AWS is the first provider chapter, so the Region, IAM and S3 names have a home before Google Cloud uses the matching ideas. A place next to a later networking chapter would separate AWS from the cloud chapter the reader has just finished.

## What the reader can do

- Say that a Region is isolated, and that an EC2 client lists the instances of the Region it names.
- Say that S3 `ListBuckets` returns the buckets owned by the authenticated sender, and that an account above the default bucket quota must use a paginated request.
- Tell an IAM user from a role. A role issues temporary credentials when it is assumed.
- Read a config profile and say which Region a named command uses.
- Decide a signed read from the identity policy, the resource policy and any explicit deny.
- Decide a public-policy case with the documented Block Public Access rules.
- Say that Billing console access needs both a Billing policy and the account’s Activate IAM Access setting.
- Answer who can read a supplied object, using the shipped Moto script and the policy checker.

## Sections

1. The account, the root user, and Billing access.
2. Regions, and the S3 bucket list.
3. IAM users, roles, temporary credentials and CLI profiles.
4. S3, signed reads and Block Public Access.
5. EC2, a subnet and a security-group rule.
6. Lambda: create, list and delete. Invoke stays NOT RUN unless Docker is present on the capture machine.
7. CloudTrail, CloudWatch and what teardown leaves.
8. Common mistakes, See it for real, terms. Sources sit at the end.

`#cloud` already defined region, IAM, bucket and security group. This chapter uses the AWS names.

## Labs

Every lab control changes the evidence. Neither the lab nor the text just above it shows the answer. A wrong answer says where to look. Teach the rule in the section before the lab. Typed boxes are only for numbers, checksums and short names. Every other answer is a choice, and exactly one option is right. Accept common names.

The brief’s labs often print the result the question asks for. The chapter rewrites those labs as below. Lab IDs are new. The lead does not need to approve each ID before the chapter is written, as long as no existing ID is reused.

| Lab | Control | Question | Answer |
| --- | --- | --- | --- |
| 1 Region | Choose the client Region, then choose EC2 or S3. The selected list changes. | What does this client show, and why does the other service differ? | Choice: the EC2 list follows the client Region; the S3 list still names the bucket created in the other Region. |
| 2 Profile | Choose `default` or `lab`, then choose a command that omits `--region`. | Which Region does that command use? | Choice of Region. The file stays on screen. The question is the command’s Region, which the file does not print as a command result. |
| 3 Role | Assume the lab role, or read the user card. The credential card changes. | Which card can keep a long-term key? | Choice: the user. The session card shows a token is present and hides the key. |
| 4 Signed read | Choose `reader` or `bare`. The read result changes. | Which user is refused, and which policy fact caused that? | Choice. The result for the selected user is the evidence. The lab does not print both results at once. |
| 5 Public policy | Choose the order, then set the two flags. The checker result changes. | What does anonymous access do in this order? | Choice: allowed, refused or private. |
| 6 Instance | Launch, read the rule, terminate. State and rule change. | After terminate, what is true of the instance and of the rule? | Choice. The lab does not print the word the question asks for as the only line. |
| 7 Records | Write the log, publish the metric, create the trail, then delete one record. The lists change. | Which record is gone after this delete? | Choice. |
| 8 Teardown | Delete the object and the bucket, then list buckets and users. | What remains after the bucket delete? | Choice: the users remain until the mock ends. |

Lab 4 and the project turn Moto permission checks on with `set_initial_no_auth_action_count(0)` after setup. Setup with checks already on fails, because the dummy key `testing` is not an IAM user. Import the decorator from `moto.core`.

This planning pass reran Moto 5.2.7 on 26 December 2026. A `us-east-1` S3 client and a `eu-west-1` S3 client both listed `codex-region-east`. The `us-east-1` EC2 client listed the instance launched there. The `eu-west-1` EC2 client returned 0 reservations. With permission checks on, `reader` read `lab note` and `bare` was refused with `AccessDenied` and status 403. The project users matched the brief: `owner` read `project report`; `clerk` and `blocked` were refused with `AccessDenied` and status 403. Assuming a role returned `AccessKeyId`, `SecretAccessKey`, `SessionToken` and `Expiration`. The full key and the token are not written into the book.

The same pass, with permission checks off, found that a new Moto bucket had no public-access-block configuration, a public policy was accepted after `BlockPublicPolicy` was set, and a user with no policy could still read. Public access is decided by the policy checker, labelled as the documented AWS rules. A Moto read is not an AWS public-access result.

## Exercises

- Python A, `signed_decision(identity, resource)`. Return `explicit-deny`, `allow` or `implicit-deny`. The starter ignores deny and the resource list.
- Python B, `public_decision(...)`. The starter refuses whenever either flag is true. The order and the two flags decide the result.
- Four thinking exercises. Billing: a policy alone is not enough for the console. A role has no long-term key. Moto with checks off does not describe AWS. An EC2 client in `eu-west-1` does not list a `us-east-1` instance.
- Eight checkpoint questions. Rewrite the brief’s checkpoints 4, 5 and 7 so they ask what the result means, not for a line the lab already printed. Checkpoint answers are choices, except a short name or a number.

Each exercise has a starter that fails, a solution that passes, and a hint that does not give the answer.

## Project

**Question.** Who can read this storage object?

**Time.** 90 minutes. No AWS account.

**Files to ship**, each downloadable from the book, with its exact name and hash:

- `aws-project.py`, the Moto script. It creates users `owner`, `clerk` and `blocked`, bucket `codex-project`, and object `report.txt`. Setup runs before permission checks. Each signed read runs inside the decorator.
- `aws-policy-check.py`, the checker. It does not call Moto. One case attaches a public policy and then turns Block Public Policy on, with Restrict Public Buckets off. The other case turns Block Public Policy on first.
- `aws-project-recorded.txt`, the offline record: the three signed results, the checker results, and the clean-up lists.
- `requirements-aws.txt`, pinning `moto==5.2.7` and the boto3 version used on the capture day.

A name the reader must create in a real account uses `YOURNAME`. The Moto lab names stay fixed, because the mock is local.

**Loop.** Write the question. Run the script. Run the checker. Say who could read the object. Say what the checker decided. Say that an anonymous Moto failure is not an AWS result. Delete the object and the bucket. List buckets and users.

**Recorded answer, from the 26 December 2026 rerun.** `owner` read `project report`. `clerk` and `blocked` were refused. After the delete, the bucket list was empty and the three users were still listed. The brief’s checker results stay the documented decisions: policy first, then Block Public Policy on and Restrict Public Buckets off, `allowed`; flag first, then the public policy, `refused`. The chapter recaptures the checker output from the shipped script on the day of writing.

**Offline route.** Use `aws-project-recorded.txt`. The report says the offline route was used.

**Optional account route.** NOT RUN. Do not create an account. If a later reader uses an account they already have, the route starts with a budget alert. It creates no root key. It ends by deleting the bucket.

Before the chapter is reported, do this project from the built book, start to finish, using only the downloads.

## Claims checked

Confirmed on 26 December 2026 against the linked pages:

- Regions are isolated. An EC2 client sees the resources of the Region it specified.
- `ListBuckets` returns all buckets owned by the authenticated sender. Optional `bucket-region` limits the list.
- New buckets and objects are private. Block Public Access is on by default for a new bucket.
- `BlockPublicPolicy` rejects a new public policy and does not affect a policy already attached. `RestrictPublicBuckets` blocks public and cross-account access from an existing public policy.
- Identity and resource policies are a union. An explicit deny overrides an allow.
- A role has no long-term credentials. Assume returns temporary credentials. A new account creates no roles by default. Services added later may add service-linked roles.
- A named profile in the config file is `[profile user1]`. The credentials file uses `[user1]`.
- CloudTrail Event history keeps the past 90 days of management events in a Region. Viewing it has no CloudTrail charge.
- CloudWatch covers metrics, alarms, log groups and streams, and `PutMetricData`.
- Moto’s current docs page is 5.2.8.dev. If the no-auth count is unset, Moto never authenticates. PyPI’s current release on 26 December 2026 is still 5.2.7.

## Corrections

1. Billing. By default, users and roles lack permission to create or modify Billing resources. Console access also needs Activate IAM Access, turned on by the root user. The brief’s “need a Billing policy before they can use Billing” is incomplete. Thinking exercise 2 and the Billing section use both conditions.
2. `ListBuckets`. An account with a general-purpose bucket quota above 10,000 must send paginated requests. Unpaginated requests are rejected. The brief omitted pagination.
3. Bucket names in the shared namespace must be unique across accounts in a partition, unless the bucket uses the account regional namespace. A name the reader creates uses `YOURNAME`.
4. Moto docs are 5.2.8.dev. The installed and pinned package stays 5.2.7, which is still the current PyPI release.
5. Time. Plan 120 to 180 minutes. Do not target 162 or 12,000 words.
6. Labs and checkpoints. Rewrite any item whose answer is printed in the lab or in the text just above it. See Labs.
7. Needs. `#cloud` only. Python is useful. It is not a `needs` slot.
8. Moto public access. This pass found that Moto 5.2.7 did not apply the AWS Block Public Access defaults. The chapter keeps the policy checker and does not teach the Moto public-policy result as AWS.

## What must be captured

On the day the chapter is written, from the shipped files:

- Region listing for S3 and EC2, both client Regions.
- Role assume: ARN shape, key prefix, and that a session token is present. Do not ship the key or the token.
- Signed reads for the lab users and the project users, with permission checks on.
- Policy-checker output for the project cases.
- EC2 launch state, the security-group rule, and the state after terminate.
- Log message, metric names, trail list, and the lists after delete.
- Clean-up lists for the project.
- Lambda create, list and delete, if the capture script is shipped.

Label every Moto result as Moto. Label every checker result as the documented AWS rules.

## What cannot be run

- A real AWS account, Billing console, bucket, instance, trail or public read. NOT RUN. Do not create an account.
- Lambda invoke. The brief needed Docker, and Docker was not installed on this planning Mac. NOT RUN unless the capture machine has Docker.
- Anonymous public read on AWS. NOT RUN. Use the checker.

## Sources to recheck on the day of writing

Billing permissions, https://docs.aws.amazon.com/awsaccountbilling/latest/aboutv2/billing-permissions-ref.html and https://docs.aws.amazon.com/awsaccountbilling/latest/aboutv2/control-access-billing.html. Regions, https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/using-regions-availability-zones.html. ListBuckets, https://docs.aws.amazon.com/AmazonS3/latest/API/API_ListBuckets.html. Bucket names, https://docs.aws.amazon.com/AmazonS3/latest/userguide/bucketnamingrules.html. Default bucket settings and Block Public Access, the two S3 pages named in the brief. IAM evaluation and roles, the IAM pages named in the brief. CLI profiles, https://docs.aws.amazon.com/cli/latest/userguide/cli-configure-files.html. CloudTrail and CloudWatch, the pages named in the brief. Moto IAM, https://docs.getmoto.org/en/latest/docs/iam.html.
