from lib import *
import base64, hashlib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def shipped(rel, name):
    data = (ROOT / rel).read_bytes()
    return {'name': name, 'sha': hashlib.sha256(data).hexdigest(), 'b64': base64.b64encode(data).decode()}


def lab(name, ident, title, about):
    return WIDGET(name, id=ident, title=title, about=about)


files = [
    shipped('labs/aws/aws-project.py', 'aws-project.py'),
    shipped('labs/aws/aws-policy-check.py', 'aws-policy-check.py'),
    shipped('labs/aws/aws-project-recorded.txt', 'aws-project-recorded.txt'),
    shipped('labs/aws/requirements-aws.txt', 'requirements-aws.txt'),
]

blocks = [
    P('[Cloud Computing](#cloud) left you with a provider-neutral account, a Region, an IAM rule and a bucket. This chapter uses the AWS names for those ideas. The taught path needs no AWS account. The hands-on route is Moto 5.2.7, a local mock. A real console, a real bucket and a real bill are not part of that path. Where a step needs an account, the page says so.'),
    P('The main picture is a building. An account is that building. A Region is one site of the building, and a visit to one site does not show the rooms at another site. An IAM user is a named badge. A role is a visitor badge that expires. A profile is the note that says which site and which badge a command uses. A security group is the door rule on one room. CloudTrail is the visitor book. CloudWatch is the meter on the wall.'),
    WIDGET('awsregionsfig', title='An account with two Regions', about='The reader does not control this drawing. A visit names one site.'),

    H2('The account, the root user, and Billing', 'account'),
    P('An AWS account starts with one sign-in identity, the **root user**, which has complete access to the account. Everyday work uses IAM users and roles. The root user is kept for the few tasks that require it. This chapter never asks you to create a root access key.'),
    P('Billing console access needs two things. By default, IAM users and roles cannot open the Billing and Cost Management console, even when a policy mentions Billing. The root user turns on Activate IAM Access, once for the account. A Billing policy must also be attached. Activating IAM access alone does not grant the pages. A policy alone does not open the console while Activate IAM Access is off. This needs an account. No Billing console was opened for this chapter.'),
    P('A new account creates no roles by default. Services added later may add service-linked roles. Those facts come from the IAM roles page, read on 26 December 2026.'),

    H2('Regions, and the S3 bucket list', 'regions'),
    P('[Cloud Computing](#cloud) already uses the word region for a geographic area. On AWS the same idea is written **Region**. Each Region is isolated from the others. When you view resources, you see the resources tied to the Region you specified. An Availability Zone code is the Region code followed by a letter, such as `us-east-1a`. A subnet stays in one Availability Zone.'),
    P('An EC2 client lists the instances of the Region it names. S3 `ListBuckets` is different. That call returns the buckets owned by the authenticated sender. An optional `bucket-region` limits the list. An account whose general-purpose bucket quota is above 10,000 must send paginated requests. An unpaginated request from such an account is rejected.'),
    P('The lab asks you to name a client Region and a service, then to say what that pair of lists means. The lists stay hidden until Check. A real AWS listing needs an account.'),
    lab('awsregion', 'lab-aws-region', 'Which Region this client names', 'List EC2 in us-east-1, EC2 in eu-west-1 and S3 in eu-west-1. The list stays hidden until Check.'),

    H2('IAM users, roles and profiles', 'iam'),
    P('[Cloud Computing](#cloud) already treats IAM as the system of users, roles and policies. On AWS, an IAM user is the identity that can hold long-term access keys. An IAM role has no password and no long-term access keys. When a principal assumes a role, the role provides temporary security credentials for that session. A trust policy names who may assume the role. A permissions policy names what the role may do.'),
    WIDGET('awskeysfig', title='A user key beside a role session', about='The reader does not control this drawing. Lab 3 changes the credential card.'),
    P('The AWS CLI keeps settings in profiles. The default profile is named `default`. A named profile in the config file is written `[profile user1]`. The **credentials file** uses `[user1]`, without the word `profile`. A profile can name a Region and an output format. The sample below contains no access key.'),
    FILE('config', '[default]\nregion = us-east-1\noutput = json\n\n[profile lab]\nregion = eu-west-1\noutput = text\n'),
    P('A command that omits `--region` uses the Region of the profile it was given. The lab shows the file and asks which Region that command uses. The Region name stays hidden until Check.'),
    lab('awsprofile', 'lab-aws-profile', 'A profile and a command with no --region', 'Choose default or lab. The Region the command uses stays hidden until Check.'),
    P('The lab assumes the lab role and asks which card can keep a long-term key. The session card stays hidden until Check. The full key and the token are not written in this chapter.'),
    lab('awsrole', 'lab-aws-role', 'User card and role card', 'Assume the role. The session card stays hidden until Check.'),

    H2('S3, signed reads and Block Public Access', 's3'),
    P('A new bucket and its objects are private. Block Public Access is on by default for a new bucket. A bucket name in the shared namespace must be unique across accounts in a partition, unless the bucket uses the account regional namespace. A name you create in a real account uses `YOURNAME`. The Moto names in this chapter stay fixed, because the mock is local.'),
    P('A signed read is decided by the identity policy, the resource policy and any explicit deny. Identity-based policies and resource-based policies are a union. An explicit deny overrides an allow. If neither policy allows the action, the result is an implicit deny.'),
    P('Moto does not authenticate unless a permission count is set. The signed lab turns that count to 0 after the users, keys, bucket and object exist. Setup with the count already at 0 fails, because the dummy key `testing` is not an IAM user. Import `set_initial_no_auth_action_count` from `moto.core`. With checks on, the lab users were read on 26 December 2026. Those lines stay hidden in the lab until Check. A Moto read with checks off does not describe AWS.'),
    lab('awssigned', 'lab-aws-signed', 'Signed read of the lab note', 'Choose reader or bare. The read result stays hidden until Check.'),
    P('Block Public Access has four settings. This chapter uses two of them. `BlockPublicPolicy` rejects a new public policy and does not affect a policy that is already attached. `RestrictPublicBuckets` restricts public and cross-account access that comes from a public policy. Order matters. A public policy attached first stays attached when `BlockPublicPolicy` is turned on later. A public policy sent after `BlockPublicPolicy` is on is rejected.'),
    WIDGET('awspolicyfig', title='A public policy beside the block flags', about='The reader does not control this drawing. Lab 5 sets the order and the flags.'),
    P('Moto 5.2.7 did not apply those AWS defaults. A new Moto bucket had no public-access-block configuration, and a public policy was accepted after `BlockPublicPolicy` was set. Public access in this chapter is decided by the policy checker, labelled as the documented AWS rules. An anonymous Moto failure is not an AWS result.'),
    P('The lab shows the order and the two flags. It does not show allowed, refused or private until Check.'),
    lab('awspublic', 'lab-aws-public', 'Public policy and the two flags', 'Choose the order and the two flags. The checker result stays hidden until Check.'),

    H2('EC2, a subnet and a security-group rule', 'ec2'),
    P('An instance is launched into a Region and a VPC, then into a subnet. A security group is the allow rule attached to the instance. [Cloud Computing](#cloud) already defines VPC and security group. This lab uses one VPC, one subnet and one rule: TCP 443 from `10.0.0.0/16`.'),
    WIDGET('awsvpcfig', title='A VPC with one subnet and one rule', about='The reader does not control this drawing. Lab 6 launches, reads the rule and terminates.'),
    P('The Moto launch on 26 December 2026 printed a launch state, the rule, and a later state after terminate. The lab shows the subnet and the rule. It does not show the state after terminate until Check. A real EC2 launch needs an account.'),
    lab('awsinstance', 'lab-aws-instance', 'Launch, read the rule, terminate', 'Launch, read the rule, and terminate. The state after terminate stays hidden until Check.'),

    H2('Lambda', 'lambda'),
    P('[Cloud Computing](#cloud) already names Lambda as a function service and defines a cold start. This section creates a function in Moto, lists it, and deletes it. The capture on 26 December 2026 used this shape. The function name stayed `lab-fn` until the delete.'),
    P('On 26 December 2026 the Moto list after create was `lab-fn`. After delete, the function list was empty. Those lines are Moto results.'),
    P('Invoking the function needs Docker. Docker was not installed on the capture machine, so the invoke was not run. A missing Docker install is not an account. Creating a function in a real account needs an account.'),

    H2('CloudTrail, CloudWatch and teardown', 'records'),
    P('CloudWatch collects metrics. Alarms watch those metrics. Logs sit in log groups and streams. A custom metric can be published with `PutMetricData`. A log event whose timestamp is too old is rejected, so the lab uses the current time in milliseconds. The recorded log message was `lab started`. The metric list contained namespace `Lab` and name `Reads`.'),
    P('CloudTrail is enabled by default. Event history is a viewable record of the past 90 days of management events in a Region. Viewing it has no CloudTrail charge. Event history shows management events. It does not show data events. Event history is separate from any trail. Changing or deleting a trail does not change Event history. A trail is the ongoing delivery you create when 90 days is not enough.'),
    P('The lab writes the log, publishes the metric, creates trail `lab-trail`, and deletes that trail. After the delete, the trail list is empty. The lab does not say what Event history still holds. The question after Check asks for that.'),
    lab('awsrecords', 'lab-aws-records', 'Log, metric and trail', 'Write the records, create the trail, then delete the trail.'),
    P('A bucket that still holds an object cannot be deleted. Moto 5.2.7 returns `BucketNotEmpty` and status 409 for that delete. After the object is gone, the bucket delete can succeed. Deleting the bucket does not delete the IAM users created in the same mock. Those users stay listed until the mock ends.'),
    P('The lab shows the bucket and the object still in it. You try the bucket delete. The error name stays hidden until Check. After Check you can delete the object and the bucket, then read the lists.'),
    lab('awsteardown', 'lab-aws-teardown', 'Delete the bucket that still holds the object', 'Try the bucket delete while the object remains. The error stays hidden until Check.'),

    H2('Common mistakes', 'mistakes'),
    P('Treating a `eu-west-1` EC2 list as a view of every Region hides the instance that lives in `us-east-1`. Treating `ListBuckets` as the same kind of list hides the bucket that the other Region’s S3 client still names.'),
    P('Putting a long-term key on a role confuses the user card with the visitor badge. Leaving `--region` off a command does not remove the Region. The profile still names one.'),
    P('Reading a Moto object with permission checks off, or treating an anonymous Moto failure as a public-access result, teaches the mock rather than AWS. Turning on `BlockPublicPolicy` after a public policy is already attached does not remove that policy.'),
    P('Deleting a trail and concluding that CloudTrail now shows nothing skips Event history. Deleting a bucket that still holds an object fails until the object is gone.'),

    H2('Practice', 'practice'),
    EX('aws-ex-signed', 'Signed decision', 'py',
       'Write `signed_decision(identity, resource)`. Each argument is a list of `"allow"` or `"deny"` for one action. Return `"explicit-deny"` if either list contains `"deny"`. Otherwise return `"allow"` if either list contains `"allow"`. Otherwise return `"implicit-deny"`.',
       '''
def signed_decision(identity, resource):
    effects = list(identity) + list(resource)
    if "deny" in effects:
        return "explicit-deny"
    if "allow" in effects:
        return "allow"
    return "implicit-deny"
''',
       hints=['A deny in either list wins.', 'An allow in either list is enough when there is no deny.'],
       why='Identity and resource policies are a union. An explicit deny overrides an allow.',
       starter='''
def signed_decision(identity, resource):
    if "allow" in identity:
        return "allow"
    return "implicit-deny"
''',
       check='''
assert signed_decision(["allow"], []) == "allow"
assert signed_decision([], ["allow"]) == "allow"
assert signed_decision(["deny"], ["allow"]) == "explicit-deny"
assert signed_decision([], []) == "implicit-deny"
'''),
    EX('aws-ex-public', 'Public access decision', 'py',
       'Write `public_decision(order, policy_public, block_public_policy, restrict_public_buckets)`. `order` is `"policy-then-flag"` or `"flag-then-policy"`. Return `"refused"` when the order is `"flag-then-policy"`, `block_public_policy` is true, and the policy is public. Return `"private"` when the policy is not public. Return `"refused"` when a public policy is in place and `restrict_public_buckets` is true. Otherwise return `"allowed"`.',
       '''
def public_decision(order, policy_public, block_public_policy, restrict_public_buckets):
    if order == "flag-then-policy" and block_public_policy and policy_public:
        return "refused"
    if not policy_public:
        return "private"
    if restrict_public_buckets:
        return "refused"
    return "allowed"
''',
       hints=['Block Public Policy rejects a new public policy.', 'Restrict Public Buckets cuts anonymous access under a policy that is already attached.'],
       why='Block Public Policy does not affect a policy that is already attached. Order and the two flags decide the result.',
       starter='''
def public_decision(order, policy_public, block_public_policy, restrict_public_buckets):
    if block_public_policy or restrict_public_buckets:
        return "refused"
    return "allowed"
''',
       check='''
assert public_decision("policy-then-flag", True, False, False) == "allowed"
assert public_decision("policy-then-flag", True, True, False) == "allowed"
assert public_decision("policy-then-flag", True, False, True) == "refused"
assert public_decision("flag-then-policy", True, True, False) == "refused"
assert public_decision("flag-then-policy", True, False, True) == "refused"
assert public_decision("policy-then-flag", False, True, True) == "private"
'''),
    EX('aws-ex-billing', 'Billing console access', 'think',
       'An IAM user has a Billing policy. Activate IAM Access is off. Can that user open the Billing console?',
       'No. Console access needs both the Billing policy and Activate IAM Access, which the root user turns on.',
       hints=['A policy is one of the two conditions named in the Billing section.'],
       why='The Billing access page says IAM users and roles cannot open the console by default, and that activating IAM access alone does not grant the pages.'),
    EX('aws-ex-role', 'A role and a long-term key', 'think',
       'A role is assumed. Does the role keep a long-term access key of its own?',
       'No. A role has no long-term credentials. The session receives temporary credentials.',
       hints=['Look at the role card, not the user card.'],
       why='The roles page says a role does not have standard long-term credentials such as a password or access keys.'),
    EX('aws-ex-moto', 'Moto with checks off', 'think',
       'Moto permission checks are off. A user with no policy reads an object. Does that result describe AWS?',
       'No. Without the permission count, Moto never authenticates. The signed lab turns the count to 0 after setup.',
       hints=['Read the Moto sentence in the S3 section.'],
       why='Moto’s IAM page says that if the count is unset, Moto never authenticates.'),
    EX('aws-ex-region', 'An EC2 client in the other Region', 'think',
       'A profile names Region `eu-west-1`. The command describes EC2 instances. An instance was launched in `us-east-1`. What should that EC2 list show?',
       'It does not show that instance. An EC2 client sees the resources tied to the Region it specified.',
       hints=['The Regions section separates the EC2 list from the S3 bucket list.'],
       why='The EC2 Regions page says Regions are isolated and a view shows the resources of the Region you specified.'),
    CHECK('aws-check', 'AWS checkpoint',
          Q('A `eu-west-1` EC2 client looks for an instance launched in `us-east-1`. What does that list do?',
            [('It shows the instance, because EC2 lists the whole account', False),
             ('It does not show that instance', True),
             ('It shows the instance only if S3 is in the same Region', False),
             ('It fails, because EC2 cannot name a Region', False)],
            'An EC2 client sees the resources tied to the Region it specified. S3 ListBuckets still lists the account’s buckets.'),
          Q('What does assuming a role return?',
            [('A long-term access key stored on the role', False),
             ('Temporary security credentials for that session', True),
             ('The root user password', False),
             ('A new Region', False)],
            'A role has no long-term credentials. Assume returns temporary credentials, including a session token.'),
          Q('How is a named profile written in the config file?',
            [('[user1]', False), ('[profile user1]', True), ('[default user1]', False), ('profile = user1', False)],
            'The config file uses [profile user1]. The credentials file uses [user1].'),
          Q('In the signed lab, reader had a policy that allows the read and bare had no policy. What does that pair mean?',
            [('Both reads describe AWS only if permission checks are off', False),
             ('The allow on reader and the missing allow on bare decide the two reads', True),
             ('The object name decides which user is refused', False),
             ('Moto ignores every policy even when checks are on', False)],
            'The question asks what the pair of results means. It does not ask you to copy a printed line.'),
          Q('A public policy is attached, and then Block Public Policy is turned on. Restrict Public Buckets stays off. What does anonymous access do?',
            [('It is refused, because Block Public Policy removes the existing policy', False),
             ('It is allowed, because Block Public Policy does not affect a policy already attached', True),
             ('It is private, because every new bucket hides existing policies', False),
             ('It is refused, because Restrict Public Buckets is always on', False)],
            'Block Public Policy does not affect an existing policy. Restrict Public Buckets is the setting that cuts anonymous access.'),
          Q('After the lab instance is terminated, what is true of the security-group rule that allowed TCP 443?',
            [('The rule is deleted with the instance', False),
             ('The rule is still the rule that was attached to the group', True),
             ('The rule moves to the other Region', False),
             ('The rule becomes a deny rule', False)],
            'Terminate changes the instance. The rule belongs to the security group.'),
          Q('A trail has just been deleted. What does CloudTrail still show?',
            [('Nothing, because the trail was the only record', False),
             ('Event history, the past 90 days of management events in that Region', True),
             ('Every data event, with no time limit', False),
             ('Only the log group that CloudWatch deleted', False)],
            'Event history is separate from any trail. Deleting a trail does not change Event history.'),
          Q('A bucket still holds one object. What must happen before the bucket can be deleted?',
            [('Delete the IAM users first', False),
             ('Delete the object first', True),
             ('Rename the bucket', False),
             ('Turn off the Region', False)],
            'A bucket that still holds an object returns BucketNotEmpty until the object is gone.')),
    PROJECT('aws-project', 'Who can read this storage object?', 'intermediate', 90,
            ['signed read', 'policy checker', 'teardown'],
            P('The question is who can read `report.txt` in bucket `codex-project`. The taught path uses Moto and the policy checker. No AWS account.'),
            WIDGET('wavedl', title='AWS project files', about='Each download keeps its name and SHA-256.', files=files),
            H3('Question'),
            P('Write the question. Name the three users and the object. Say that a real account is not used.'),
            H3('Collect'),
            P('Download the four files. Check each SHA-256 with `shasum -a 256`. Then run `python3 -m pip install -r requirements-aws.txt`, `python3 aws-project.py` and `python3 aws-policy-check.py`. The scripts set dummy credentials and `us-east-1` in their own code. They do not use your AWS profile. Offline route: read `aws-project-recorded.txt` and say that the offline route was used.'),
            H3('Inspect'),
            P('Read the three signed lines. Read the two checker lines. Try to delete the project bucket while `report.txt` is still there, or read that line in the record. Then read the lists after the object and the bucket are deleted. Check each line against the script output or the recorded file, not against memory.'),
            H3('Explain'),
            P('Say who could read the object, and why the other two users could not. Say what the checker decided for each order. Say that an anonymous Moto failure is not an AWS result. Say what had to happen before the bucket could be deleted.'),
            H3('Report'),
            P('The report holds the question, the signed results, the checker results, the bucket-delete result, the clean-up lists, and whether the live scripts or the offline route were used. Pass: the report names who could read the object, labels Moto results as Moto and checker results as the documented AWS rules, records the failed bucket delete, and writes no real access key.')),

    H2('See it for real', 'real'),
    P('The live route runs the shipped project script and the checker. The Region capture on 26 December 2026, labelled Moto, was: a `us-east-1` S3 client and a `eu-west-1` S3 client both listed `codex-region-east`; a `us-east-1` EC2 client listed one reservation; a `eu-west-1` EC2 client listed 0 reservations. Assuming `lab-reader` returned ARN `arn:aws:sts::123456789012:assumed-role/lab-reader/lab-session`, key prefix `ASIA`, and a session token. The full key and the token are not written here.'),
    P('A real AWS account is optional. This needs an account. Do not create an account for this chapter. If you already have an account, start with a budget alert, create no root key, and end by deleting the bucket you created. Name that bucket with `YOURNAME`.'),
    SH('python3 -m pip install -r requirements-aws.txt\npython3 aws-project.py\npython3 aws-policy-check.py'),

    H2('Key terms and what comes next', 'glossary-and-next-steps'),
    P('Sources, read on 26 December 2026: Billing permissions, https://docs.aws.amazon.com/awsaccountbilling/latest/aboutv2/billing-permissions-ref.html and https://docs.aws.amazon.com/awsaccountbilling/latest/aboutv2/control-access-billing.html. Regions, https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/using-regions-availability-zones.html. ListBuckets, https://docs.aws.amazon.com/AmazonS3/latest/API/API_ListBuckets.html. Bucket names, https://docs.aws.amazon.com/AmazonS3/latest/userguide/bucketnamingrules.html. Default bucket settings, https://docs.aws.amazon.com/AmazonS3/latest/userguide/default-bucket-settings.html. Block Public Access, https://docs.aws.amazon.com/AmazonS3/latest/userguide/access-control-block-public-access.html. IAM evaluation, https://docs.aws.amazon.com/IAM/latest/UserGuide/reference_policies_evaluation-logic.html. Roles, https://docs.aws.amazon.com/IAM/latest/UserGuide/id_roles.html. CLI profiles, https://docs.aws.amazon.com/cli/latest/userguide/cli-configure-files.html. CloudTrail Event history, https://docs.aws.amazon.com/awscloudtrail/latest/userguide/view-cloudtrail-events.html. CloudWatch, https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/WhatIsCloudWatch.html. Moto IAM, https://docs.getmoto.org/en/latest/docs/iam.html.'),
    P('Pages named in this chapter were read on 26 December 2026. Moto lines are from that day. Next: [Terraform and OpenTofu: Infrastructure as Code](#terraform) describes resources in files. Review [IAM](#cloud/iam) and [Regions](#cloud/regions) for the provider-neutral homes.'),
]

terms = [
    ('root user', 'the first sign-in identity of an AWS account, with complete access'),
    ('Activate IAM Access', 'the root-user setting that lets IAM users and roles open the Billing console, together with a Billing policy'),
    ('Block Public Access', 'S3 settings that can reject a new public policy or cut anonymous access under a public policy'),
    ('Event history', 'the CloudTrail record of the past 90 days of management events in a Region, separate from any trail'),
]

CHAPTER = chapter('aws', 'AWS',
                  'Name the account, the Region, the badge and the door rule, then say who can read one object.',
                  'cloud', 125,
                  ['Say that a Region is isolated, and that an EC2 list follows the client Region',
                   'Tell an IAM user from a role, and read which Region a profile names',
                   'Decide a signed read and a public-policy case',
                   'Say what Event history still shows after a trail is deleted',
                   'Say who can read a supplied object, using the shipped Moto script and the policy checker'],
                  blocks, terms, part='srv', file='0782-aws.gm', needs=['cloud'],
                  summary=['An EC2 client lists the Region it names. S3 ListBuckets lists the account’s buckets.',
                           'A user can keep a long-term key. A role session receives temporary credentials.',
                           'Block Public Policy rejects a new public policy. Restrict Public Buckets cuts anonymous access under a policy already attached.',
                           'Deleting a trail leaves Event history. A bucket that still holds an object cannot be deleted.'])
