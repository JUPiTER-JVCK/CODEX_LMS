# Build plan: AWS

This plan is for a new chapter. Gotti approved it on 26 December 2026, with the corrections in that approval. The chapter may now be built from this plan.

Brief: `docs/expand/research/aws.md`. Checks: `docs/expand/research/aws-checks.py`. Copied from PR #95 without merging that pull request. The brief is unverified. Every claim the chapter prints is rechecked on the day of writing. Do not invent command output. Run it, or mark it NOT RUN in this plan. The reader's text never says NOT RUN. Where a step needs an account, the chapter writes "This needs an account".

Access date for sources fetched for this plan: **26 December 2026** (America/New_York). The brief’s access date was 25 December 2026.

British spelling in prose. Code, commands, product names and interface labels stay as they are. Wave 1 rules in `docs/expand/PLAN.md` apply. The brief’s 162 minutes and 12,000 words are not a target.

Gotti approved the position, the needs, the AWS policy checker, and keeping harmful reply bodies out of the book.

## Identity

| Item | Value |
| --- | --- |
| ID | `aws` |
| Title | AWS |
| Part | Servers and Cloud (`srv`) |
| Place | After `#cloud`, before `#gcp`. Approved. |
| File number | `0782`, between `0780` (`cloud`) and the later `gcp` file. |
| Level | intermediate |
| Planned time | 120 to 180 minutes. Recount after the text exists. |
| Project time | 90 minutes, stated on the project, outside the chapter total. |

`needs`: `#cloud` only. `#cloud` already teaches region, availability zone, object storage, VPC, security group and IAM. Link those homes. Define an AWS name only when the paragraph needs the AWS form. Python is useful. It is not a `needs` slot.

The lead places the chapter. The lead updates the Next link of `#cloud`, which now names `#terraform`, so that it names `#aws`. While only `aws` is added, the chapter’s own Next link names `#terraform`. When `gcp` is added later, that Next link changes to `#gcp`. `data/placements.json`, `docs/restructure/BLUEPRINT.md`, the Apple chapter count and `test/navviz.py` change in the same commit that adds the chapter. Permanent IDs stay. Locked warning boxes stay. Do not write the `hardware` chapter.

Curriculum numbers before this chapter: `#cloud` is 84, `#terraform` is 85. The book has 198 chapters. After `aws` alone, the book has 199 chapters.

## Positions

Approved: `aws`, then `gcp`, then `cloudflare`, after `#cloud` and before `#terraform`.

`#cloud` has just taught the provider-neutral names. `#terraform` then describes resources in files. AWS is the first provider chapter, so the Region, IAM and S3 names have a home before Google Cloud uses the matching ideas.

## Analogy and pictures

Main analogy, from the brief. An account is a building. A Region is one site of that building, and a visit to one site does not show the rooms at another site. An IAM user is a named badge. A role is a visitor badge that expires. A profile is the note that says which site and which badge a command uses. A security group is the door rule on one room. CloudTrail is the visitor book. CloudWatch is the meter on the wall.

Opening picture: an account with two Regions. The reader sees both sites and that a visit names one site. The reader does not control this drawing.

Other pictures, all original drawings. Do not copy the AWS console.

- A user key beside a role session. The reader does not control this drawing. Lab 3 is the control that changes the credential card.
- A VPC with one subnet and one security-group rule. The reader does not control this drawing. Lab 6 is the control that launches, reads the rule and terminates.
- A public policy beside the Block Public Access flags. The reader does not control this drawing. Lab 5 is the control that sets the order and the two flags.

The reader controls the eight labs. The reader does not control the four drawings.

## What the reader can do

- Say that a Region is isolated, and that an EC2 client lists the instances of the Region it names.
- Say that S3 `ListBuckets` returns the buckets owned by the authenticated sender, and that an account above the default bucket quota must use a paginated request.
- Tell an IAM user from a role. A role issues temporary credentials when it is assumed.
- Read a config profile and say which Region a named command uses.
- Decide a signed read from the identity policy, the resource policy and any explicit deny.
- Decide a public-policy case with the documented Block Public Access rules.
- Say that Billing console access needs both a Billing policy and the account’s Activate IAM Access setting.
- Say what CloudTrail Event history still shows after a trail is deleted.
- Say that a bucket that still holds an object cannot be deleted until the object is gone.
- Answer who can read a supplied object, using the shipped Moto script and the policy checker.

## Sections

1. The account, the root user, and Billing access. Opening picture: the account with two Regions.
2. Regions, and the S3 bucket list.
3. IAM users, roles, temporary credentials and CLI profiles.
4. S3, signed reads and Block Public Access.
5. EC2, a subnet and a security-group rule.
6. Lambda: create, list and delete. Invoke needs Docker on the capture machine. If Docker is absent, the chapter says "This needs an account" only when the missing piece is an account. A missing local Docker install is not an account.
7. CloudTrail, CloudWatch and what teardown leaves.
8. Common mistakes, See it for real, terms. Sources sit at the end.

`#cloud` already defined region, IAM, bucket and security group. This chapter uses the AWS names.

## Labs

Every lab control changes the evidence. Neither the lab nor the text just above it shows the answer. Before Check, the lab shows only the setup. After Check, the lab may show the outcome. A wrong answer says where to look. Teach the rule in the section before the lab. Typed boxes are only for numbers, checksums and short names. Every other answer is a choice, and exactly one option is right. Accept common names.

Lab IDs are new. No existing ID is reused.

| Lab | Before Check | After Check | Question | Answer |
| --- | --- | --- | --- | --- |
| 1 Region | Choose the client Region and EC2 or S3. Show the client Region and the service. Do not show the list. | Show the list that client returned. | What does this client show, and why does the other service differ? | Choice: the EC2 list follows the client Region; the S3 list still names the bucket created in the other Region. |
| 2 Profile | Show the config file. Choose `default` or `lab`, then a command that omits `--region`. Do not name the Region the command will use. | Show the Region that command used. | Which Region does that command use? | Choice of Region. |
| 3 Role | Show the user card and the role card. Do not show the session result. | After Assume, show the ARN shape, the key prefix and that a token is present. Hide the key and the token. | Which card can keep a long-term key? | Choice: the user. |
| 4 Signed read | Choose `reader` or `bare`. Show the selected user and the object name. Do not show the read result. | Show that user’s read result. | Which user is refused, and which policy fact caused that? | Choice. |
| 5 Public policy | Choose the order and the two flags. Show the order and the flags. Do not show allowed, refused or private. | Show the checker result. | What does anonymous access do in this order? | Choice: allowed, refused or private. |
| 6 Instance | Show the subnet and the rule. The reader launches, reads the rule and terminates. Do not show the state after terminate before Check. | Show the launch state, the rule and the state after terminate. | After terminate, what is true of the instance and of the rule? | Choice. |
| 7 Records | Write the log, publish the metric, create the trail, then delete the trail. Show that the trail list is empty. Do not say what Event history still holds. | After Check, the lab may repeat that the trail list is empty. | After the trail is deleted, what does CloudTrail still show? | Choice: Event history, the past 90 days of management events in that Region. |
| 8 Teardown | Show the bucket and the object still in it. The reader tries to delete the bucket. Do not name the error before Check. | Show `BucketNotEmpty`. Then the reader deletes the object and the bucket, and lists buckets and users. | What must happen before the bucket can be deleted? | Choice: delete the object first. |

Lab 4 and the project turn Moto permission checks on with `set_initial_no_auth_action_count(0)` after setup. Setup with checks already on fails, because the dummy key `testing` is not an IAM user. Import the decorator from `moto.core`.

Every Moto script sets the dummy credentials and a Region in its own code. It sets `AWS_ACCESS_KEY_ID` and `AWS_SECRET_ACCESS_KEY` to `testing`, sets `AWS_DEFAULT_REGION`, and passes `region_name` to each client. It does not read `AWS_PROFILE`, and it does not use the reader’s real AWS profile. The dummy value is for Moto. It is not a credential for an account.

This planning pass reran Moto 5.2.7 on 26 December 2026. A `us-east-1` S3 client and a `eu-west-1` S3 client both listed `codex-region-east`. The `us-east-1` EC2 client listed the instance launched there. The `eu-west-1` EC2 client returned 0 reservations. With permission checks on, `reader` read `lab note` and `bare` was refused with `AccessDenied` and status 403. The project users matched the brief: `owner` read `project report`; `clerk` and `blocked` were refused with `AccessDenied` and status 403. Assuming a role returned `AccessKeyId`, `SecretAccessKey`, `SessionToken` and `Expiration`. The full key and the token are not written into the book.

The same day, deleting bucket `codex-lab-auth` while it still held `note.txt` returned `BucketNotEmpty` and status 409. After the object was deleted, the bucket delete succeeded and the bucket list was empty.

The same pass, with permission checks off, found that a new Moto bucket had no public-access-block configuration, a public policy was accepted after `BlockPublicPolicy` was set, and a user with no policy could still read. Public access is decided by the policy checker, labelled as the documented AWS rules. A Moto read is not an AWS public-access result.

Lab 7 uses the CloudTrail Event history page, rechecked 26 December 2026. Event history is separate from any trail. Deleting a trail does not change Event history. Event history shows the past 90 days of management events in an AWS Region. It does not show data events.

Other labs were checked for the same fault. Labs 2, 3 and 6 now keep the outcome off the screen until Check. The text above each lab teaches the rule and does not print the lab’s answer.

## Exercises

- Python A, `signed_decision(identity, resource)`. Return `explicit-deny`, `allow` or `implicit-deny`. The starter ignores deny and the resource list.
- Python B, `public_decision(...)`. The starter refuses whenever either flag is true. The order and the two flags decide the result.
- Four thinking exercises. Billing: a policy alone is not enough for the console. A role has no long-term key. Moto with checks off does not describe AWS. An EC2 client in `eu-west-1` does not list a `us-east-1` instance.
- Eight checkpoint questions. Rewrite the brief’s checkpoints 4, 5 and 7 so they ask what the result means, not for a line the lab already printed. Checkpoint 7 does not ask which record is gone. It asks what Event history still shows. Checkpoint answers are choices, except a short name or a number.

Each exercise has a starter that fails, a solution that passes, and a hint that does not give the answer.

## Project

**Question.** Who can read this storage object?

**Time.** 90 minutes. No AWS account.

**Files to ship**, each downloadable from the book, with its exact name and hash:

- `aws-project.py`, the Moto script. It sets the dummy credentials and `us-east-1` in its own code. It creates users `owner`, `clerk` and `blocked`, bucket `codex-project`, and object `report.txt`. Setup runs before permission checks. Each signed read runs inside the decorator.
- `aws-policy-check.py`, the checker. It does not call Moto. One case attaches a public policy and then turns Block Public Policy on, with Restrict Public Buckets off. The other case turns Block Public Policy on first.
- `aws-project-recorded.txt`, the offline record: the three signed results, the checker results, the `BucketNotEmpty` result, and the clean-up lists.
- `requirements-aws.txt`, pinning `moto==5.2.7` and the boto3 version used on the capture day.

A name the reader must create in a real account uses `YOURNAME`. The Moto lab names stay fixed, because the mock is local.

**Loop.** Write the question. Run the script. Run the checker. Say who could read the object. Say what the checker decided. Say that an anonymous Moto failure is not an AWS result. Try to delete the bucket while the object is still there, and record `BucketNotEmpty`. Delete the object, then the bucket. List buckets and users.

**Recorded answer, from the 26 December 2026 rerun.** `owner` read `project report`. `clerk` and `blocked` were refused. A bucket delete while the object remained returned `BucketNotEmpty` and 409 in the lab bucket. After the object and the project bucket were deleted, the bucket list was empty and the three users were still listed. The brief’s checker results stay the documented decisions: policy first, then Block Public Policy on and Restrict Public Buckets off, `allowed`; flag first, then the public policy, `refused`. The chapter recaptures the checker output and the project `BucketNotEmpty` result from the shipped scripts on the day of writing.

**Offline route.** Use `aws-project-recorded.txt`. The report says the offline route was used.

**Optional account route.** This needs an account. Do not create an account. If a later reader uses an account they already have, the route starts with a budget alert. It creates no root key. It ends by deleting the bucket.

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
- CloudTrail Event history keeps the past 90 days of management events in a Region. Viewing it has no CloudTrail charge. Event history is separate from any trail. Changes to a trail do not affect Event history.
- CloudWatch covers metrics, alarms, log groups and streams, and `PutMetricData`.
- Moto’s current docs page is 5.2.8.dev. If the no-auth count is unset, Moto never authenticates. PyPI’s current release on 26 December 2026 is still 5.2.7.
- Moto 5.2.7 returns `BucketNotEmpty` when a bucket that still holds an object is deleted.

## Corrections

1. Billing. By default, users and roles lack permission to create or modify Billing resources. Console access also needs Activate IAM Access, turned on by the root user. The brief’s “need a Billing policy before they can use Billing” is incomplete. Thinking exercise 2 and the Billing section use both conditions.
2. `ListBuckets`. An account with a general-purpose bucket quota above 10,000 must send paginated requests. Unpaginated requests are rejected. The brief omitted pagination.
3. Bucket names in the shared namespace must be unique across accounts in a partition, unless the bucket uses the account regional namespace. A name the reader creates uses `YOURNAME`.
4. Moto docs are 5.2.8.dev. The installed and pinned package stays 5.2.7, which is still the current PyPI release.
5. Time. Plan 120 to 180 minutes. Do not target 162 or 12,000 words.
6. Labs and checkpoints. Rewrite any item whose answer is printed in the lab or in the text just above it. Before Check, show only the setup. See Labs.
7. Needs. `#cloud` only.
8. Moto public access. Moto 5.2.7 did not apply the AWS Block Public Access defaults. The chapter keeps the policy checker and does not teach the Moto public-policy result as AWS.
9. Lab 7. Do not ask which record is gone. After the trail is deleted, ask what CloudTrail still shows: Event history, 90 days of management events.
10. Lab 8. Let the reader try to delete the bucket while it still holds the object. Ask what must happen first.
11. Every Moto script sets dummy credentials and a Region in its own code.
12. The analogy and the four pictures are in the chapter. The opening picture is the account with two Regions. The reader controls the labs, not the drawings.
13. The reader’s text says "This needs an account". It does not say NOT RUN.

## What must be captured

On the day the chapter is written, from the shipped files:

- Region listing for S3 and EC2, both client Regions.
- Role assume: ARN shape, key prefix, and that a session token is present. Do not ship the key or the token.
- Signed reads for the lab users and the project users, with permission checks on.
- Policy-checker output for the project cases.
- EC2 launch state, the security-group rule, and the state after terminate.
- Log message, metric names, trail list, and the empty trail list after the trail is deleted.
- `BucketNotEmpty` when the project bucket is deleted while the object remains, then the lists after the object and the bucket are deleted.
- Lambda create, list and delete, if the capture script is shipped.

Label every Moto result as Moto. Label every checker result as the documented AWS rules.

## What cannot be run

- A real AWS account, Billing console, bucket, instance, trail or public read. NOT RUN. Do not create an account. The chapter says "This needs an account".
- Lambda invoke. Docker was not installed on this planning Mac. NOT RUN unless the capture machine has Docker.
- Anonymous public read on AWS. NOT RUN. Use the checker.

## Sources to recheck on the day of writing

Billing permissions, https://docs.aws.amazon.com/awsaccountbilling/latest/aboutv2/billing-permissions-ref.html and https://docs.aws.amazon.com/awsaccountbilling/latest/aboutv2/control-access-billing.html. Regions, https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/using-regions-availability-zones.html. ListBuckets, https://docs.aws.amazon.com/AmazonS3/latest/API/API_ListBuckets.html. Bucket names, https://docs.aws.amazon.com/AmazonS3/latest/userguide/bucketnamingrules.html. Default bucket settings and Block Public Access, the two S3 pages named in the brief. IAM evaluation and roles, the IAM pages named in the brief. CLI profiles, https://docs.aws.amazon.com/cli/latest/userguide/cli-configure-files.html. CloudTrail Event history, https://docs.aws.amazon.com/awscloudtrail/latest/userguide/view-cloudtrail-events.html. CloudWatch, the pages named in the brief. Moto IAM, https://docs.getmoto.org/en/latest/docs/iam.html.
