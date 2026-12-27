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
    P('[Cloud Computing](#cloud) left you with a provider-neutral account, a Region, an IAM rule and a bucket. This chapter uses the AWS names for those ideas. You do not need an AWS account. You run the real AWS CLI against Moto 5.2.7 on your Mac. A real console, a real bucket and a real bill stay outside this path.'),
    P('An account is a building. A Region is one site of that building, and a visit to one site does not show the rooms at another site. An IAM user is a named badge. A role is a visitor badge that expires. A profile is the note that says which site and which badge a command uses. A security group is the door rule on one room. CloudTrail is the visitor book. CloudWatch is the meter on the wall.'),
    P('The commands need AWS CLI version 2. `aws --version` should print a line that starts with `aws-cli/2`. Install the local server, then start it in one Terminal window. Leave that window open. If pip says this environment is externally managed, create a virtual environment, activate it, and run the same install.'),
    SH('python3 -m pip install \'moto[server]==5.2.7\'\nmoto_server -H 127.0.0.1 -p 5555'),
    P('In a second Terminal window, point the CLI at that server. The endpoint is `127.0.0.1`, so every command stays on your Mac. The dummy keys are not real account keys. Unset `AWS_PROFILE` so a profile on your Mac does not send the command somewhere else.'),
    SH('export AWS_ENDPOINT_URL=http://127.0.0.1:5555\nexport AWS_ACCESS_KEY_ID=testing\nexport AWS_SECRET_ACCESS_KEY=testing\nexport AWS_DEFAULT_REGION=us-east-1\nunset AWS_PROFILE AWS_DEFAULT_PROFILE'),
    TABLE(['AWS name', 'What it is', 'Command that shows it'], [
        ['Account', 'The building that owns the users and the bill', '`aws sts get-caller-identity`'],
        ['Region', 'One site of the account', '`aws ec2 describe-instances --region eu-west-1`'],
        ['IAM user', 'A named badge that can keep a long-term key', '`aws iam create-user --user-name reader`'],
        ['Role', 'A visitor badge that expires', '`aws sts assume-role`'],
        ['Bucket', 'A named store for objects', '`aws s3 ls`'],
        ['Security group', 'The door rule on a room', '`aws ec2 describe-security-groups`'],
        ['Function', 'A Lambda handler you upload', '`aws lambda list-functions`'],
        ['Trail', 'The ongoing CloudTrail delivery you create', '`aws cloudtrail describe-trails`'],
    ], 'AWS names in this chapter'),

    H2('The account, the root user, and Billing', 'account'),
    P('An AWS account starts with one sign-in identity, the **root user**, which has complete access to the account. Everyday work uses IAM users and roles. You are never asked here to create a root access key.'),
    P('Billing console access needs two things. By default, IAM users and roles cannot open the Billing and Cost Management console, even when a policy mentions Billing. The root user turns on Activate IAM Access, once for the account. A Billing policy must also be attached. Activating IAM access alone does not grant the pages. A policy alone does not open the console while Activate IAM Access is off. This needs an account.'),
    P('Ask the local server who is calling. Look at `Account` and `Arn`.'),
    CODE('sh', 'aws sts get-caller-identity', out='''
{
    "UserId": "AKIAIOSFODNN7EXAMPLE",
    "Account": "123456789012",
    "Arn": "arn:aws:sts::123456789012:user/moto"
}
'''),
    P('A new account creates no roles by default. Services added later may add service-linked roles.'),

    H2('Regions, and the S3 bucket list', 'regions'),
    P('[Cloud Computing](#cloud) already uses the word region for a geographic area. On AWS the same idea is written **Region**. Each Region is isolated from the others. When you view resources, you see the resources tied to the Region you specified. An Availability Zone code is the Region code followed by a letter, such as `us-east-1a`.'),
    P('Create a bucket, copy a file into it, and list the file. `s3 ls` with no bucket lists buckets. A list of one bucket shows the object name and its size.'),
    SH('printf \'region note\\n\' > note.txt\naws s3 mb s3://codex-aws-lab\naws s3 cp note.txt s3://codex-aws-lab/note.txt\naws s3 ls s3://codex-aws-lab'),
    CODE('text', '''
make_bucket: codex-aws-lab
upload: ./note.txt to s3://codex-aws-lab/note.txt
2026-12-26 17:10:55         12 note.txt
'''),
    P('Launch one instance, then describe instances in two Regions. Look at the state and the Availability Zone. The `eu-west-1` describe printed nothing. A new run prints a different instance id. The copy speed and the list time also change.'),
    SH('aws ec2 run-instances --image-id ami-12345678 --instance-type t2.micro --count 1 --query \'Instances[0].[InstanceId,State.Name,Placement.AvailabilityZone]\' --output text\naws ec2 describe-instances --region us-east-1 --query \'Reservations[].Instances[].[InstanceId,State.Name,Placement.AvailabilityZone]\' --output text\naws ec2 describe-instances --region eu-west-1 --query \'Reservations[].Instances[].[InstanceId,State.Name]\' --output text'),
    CODE('text', '''
i-7331597c580c96d20	pending	us-east-1a
i-7331597c580c96d20	running	us-east-1a
'''),
    P('An EC2 client lists the instances of the Region it names. S3 `ListBuckets` is different. That call returns the buckets owned by the authenticated sender. An optional `bucket-region` limits the list.'),
    WIDGET('awsregionsfig', title='EC2 lists one Region. The bucket list covers the account.', about='Each EC2 list covers one Region. The S3 bucket list covers both.'),
    P('List one Region in the lab. The list appears at once. Then answer the question.'),
    lab('awsregion', 'lab-aws-region', 'An empty EC2 list in eu-west-1', 'List a Region. The list appears at once. Then say what you check before you call an instance gone.'),

    H2('IAM users, roles and profiles', 'iam'),
    P('[Cloud Computing](#cloud) already treats IAM as the system of users, roles and policies. On AWS, an IAM user is the identity that can hold long-term access keys. An IAM role has no password and no long-term access keys. When a principal assumes a role, the role provides temporary security credentials for that session. A trust policy names who may assume the role. A permissions policy names what the role may do.'),
    WIDGET('awskeysfig', title='A user key beside a role session', about='The user card can keep a long-term key. The role session expires.'),
    P('Create two users and a role. The trust policy names `reader`. Look at each user ARN, then at the role ARN, then at the assumed-role ARN and the expiration. The temporary key starts with `ASIA`. A new run prints a different temporary key and a different expiration.'),
    SH('aws iam create-user --user-name reader --query \'User.[UserName,Arn]\' --output text\naws iam create-user --user-name bare --query \'User.[UserName,Arn]\' --output text'),
    CODE('text', '''
reader	arn:aws:iam::123456789012:user/reader
bare	arn:aws:iam::123456789012:user/bare
'''),
    FILE('trust.json', '''
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Principal": { "AWS": "arn:aws:iam::123456789012:user/reader" },
      "Action": "sts:AssumeRole"
    }
  ]
}
'''),
    SH('aws iam create-role --role-name lab-reader --assume-role-policy-document file://trust.json --query \'Role.[RoleName,Arn]\' --output text\naws sts assume-role --role-arn arn:aws:iam::123456789012:role/lab-reader --role-session-name lab --query \'[AssumedRoleUser.Arn,Credentials.AccessKeyId,Credentials.Expiration]\' --output text'),
    CODE('text', '''
lab-reader	arn:aws:iam::123456789012:role/lab-reader
arn:aws:sts::123456789012:assumed-role/lab-reader/lab	ASIARZPUZDIKDJ3FQICI	2026-12-27T02:10:57.696556+00:00
'''),
    P('The AWS CLI keeps settings in profiles. The default profile is named `default`. A named profile in the config file is written `[profile user1]`. The **credentials file** uses `[user1]`, without the word `profile`. A profile can name a Region and an output format.'),
    FILE('config', '[default]\nregion = us-east-1\noutput = json\n\n[profile lab]\nregion = eu-west-1\noutput = text\n'),
    FILE('credentials', '[default]\naws_access_key_id = testing\naws_secret_access_key = testing\n\n[lab]\naws_access_key_id = testing\naws_secret_access_key = testing\n'),
    P('Save the first file as `config` and the second as `credentials`, in the folder you are in. Unset `AWS_DEFAULT_REGION`, `AWS_REGION`, `AWS_ACCESS_KEY_ID` and `AWS_SECRET_ACCESS_KEY` before these profile commands. An environment Region wins over the profile. Point the CLI at the two files, then put the dummy keys and `us-east-1` back before the next section.'),
    SH('unset AWS_DEFAULT_REGION AWS_REGION AWS_ACCESS_KEY_ID AWS_SECRET_ACCESS_KEY\nexport AWS_CONFIG_FILE="$PWD/config"\nexport AWS_SHARED_CREDENTIALS_FILE="$PWD/credentials"\naws configure get region --profile lab\naws ec2 describe-instances --profile lab --query \'Reservations[].Instances[].[InstanceId,State.Name]\' --output text\naws ec2 describe-instances --profile lab --region us-east-1 --query \'Reservations[].Instances[].[InstanceId,State.Name]\' --output text\nunset AWS_CONFIG_FILE AWS_SHARED_CREDENTIALS_FILE\nexport AWS_ACCESS_KEY_ID=testing\nexport AWS_SECRET_ACCESS_KEY=testing\nexport AWS_DEFAULT_REGION=us-east-1'),
    CODE('text', '''
eu-west-1
i-7331597c580c96d20	running
'''),
    P('The first line is the profile Region. The describe with no `--region` printed nothing, because profile `lab` names `eu-west-1`. The same profile with `--region us-east-1` listed the instance.'),
    P('Run the profile in the lab, then add `--region us-east-1`. The Region appears at once. Then answer the question.'),
    lab('awsprofile', 'lab-aws-profile', 'A profile and a --region flag', 'Run the profile, then add --region. The Region appears at once. Then say which Region that command uses.'),
    P('Assume the role in the lab. The session appears at once. Then answer the question.'),
    lab('awsrole', 'lab-aws-role', 'User card and role card', 'Assume the role. The session appears at once. Then say what to do when it has expired.'),

    H2('S3, signed reads and Block Public Access', 's3'),
    P('A new bucket and its objects are private. Block Public Access is on by default for a new bucket. A bucket name in the shared namespace must be unique across accounts in a partition, unless the bucket uses the account regional namespace. A name you create in a real account uses `YOURNAME`. The local names in this chapter stay fixed.'),
    P('A signed read is decided by the identity policy, the resource policy and any explicit deny. Identity-based policies and resource-based policies are a union. An explicit deny overrides an allow. If neither policy allows the action, the result is an implicit deny.'),
    P('Put this policy on `reader`. It allows one action on one object. Then create an access key for `reader` and for `bare`.'),
    FILE('read-note.json', '''
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Action": "s3:GetObject",
      "Resource": "arn:aws:s3:::codex-aws-lab/note.txt"
    }
  ]
}
'''),
    SH('aws iam put-user-policy --user-name reader --policy-name read-note --policy-document file://read-note.json\naws iam create-access-key --user-name reader\naws iam create-access-key --user-name bare'),
    P('`put-user-policy` printed nothing. Each `create-access-key` reply prints `AccessKeyId` and `SecretAccessKey`. Until now the local server accepted the dummy key without checking a policy. Turn the checks on:'),
    SH('curl -X POST -H \'Content-Type: text/plain\' --data 0 http://127.0.0.1:5555/moto-api/reset-auth'),
    CODE('text', '''
{"status": "ok", "PREVIOUS_INITIAL_NO_AUTH_ACTION_COUNT": "inf"}
'''),
    P('Export the access key of `reader` and read the object. Then export the access key of `bare` and read the same object. Replace the two values with the reply for that user. Look at `ContentLength` for `reader`, and at `AccessDenied` for `bare`.'),
    SH('export AWS_ACCESS_KEY_ID=ACCESS_KEY_ID\nexport AWS_SECRET_ACCESS_KEY=SECRET_ACCESS_KEY\naws s3api get-object --bucket codex-aws-lab --key note.txt reader-note.txt'),
    CODE('text', '''
{
    "AcceptRanges": "bytes",
    "LastModified": "2026-12-27T01:10:55+00:00",
    "ContentLength": 12,
    "ETag": "\\"4697140fb5c8c1e24412f305731f9eac\\"",
    "ContentType": "text/plain",
    "Metadata": {}
}
'''),
    SH('aws s3api get-object --bucket codex-aws-lab --key note.txt bare-note.txt'),
    CODE('text', '''
aws: [ERROR]: An error occurred (AccessDenied) when calling the GetObject operation: Access Denied
'''),
    P('The dummy key `testing` is refused while the checks are on. Stop `moto_server` and start it again before the later sections, then export the dummy keys again. A new server starts empty, so the later sections create what they need.'),
    P('Read the note as both users in the lab. Both results appear at once. Then answer the question.'),
    lab('awssigned', 'lab-aws-signed', 'Signed read of the lab note', 'Read the note as both users. Both results appear at once. Then choose the change that lets bare read only this object.'),
    P('Block Public Access has four settings. This chapter uses two of them. `BlockPublicPolicy` rejects a new public policy and does not affect a policy that is already attached. `RestrictPublicBuckets` restricts public and cross-account access that comes from a public policy. Order matters. A public policy attached first stays attached when `BlockPublicPolicy` is turned on later. A public policy sent after `BlockPublicPolicy` is on is rejected.'),
    WIDGET('awspolicyfig', title='A public policy beside the block flags', about='Order decides whether a new public policy is refused. Restrict Public Buckets cuts anonymous access under a policy already attached.'),
    P('Moto 5.2.7 did not apply those AWS defaults. Public access in this chapter is decided by the policy checker, which follows the documented AWS rules.'),
    P('Choose the order and the two flags, then Check. The checker result appears after Check.'),
    lab('awspublic', 'lab-aws-public', 'Public policy and the two flags', 'Choose the order and the two flags. The checker result appears after Check.'),

    H2('EC2, a subnet and a security-group rule', 'ec2'),
    P('An instance is launched into a Region and a VPC, then into a subnet. A security group is the allow rule attached to the instance. [Cloud Computing](#cloud) already defines VPC and security group. Start the server again if you stopped it.'),
    WIDGET('awsvpcfig', title='A VPC with one subnet and one rule', about='Traffic from 203.0.113.10 passes the security group and reaches the instance.'),
    P('Find the default VPC and launch one instance. Then create the group in that VPC, allow TCP 443 from one address, terminate the instance, and describe the group. Look at the port and the CIDR after terminate. The rule is still there. The instance state becomes `terminated`. A new run prints different ids.'),
    SH('aws ec2 describe-vpcs --query \'Vpcs[?IsDefault].[VpcId,IsDefault]\' --output text\naws ec2 run-instances --image-id ami-12345678 --instance-type t2.micro --count 1 --query \'Instances[0].[InstanceId,VpcId]\' --output text'),
    CODE('text', '''
vpc-b1b57ebc385cc7273	True
i-336868b133278a2cd	vpc-b1b57ebc385cc7273
'''),
    SH('aws ec2 create-security-group --group-name web-door --description \'port 443 from one address\' --vpc-id VPC_ID --query GroupId --output text\naws ec2 authorize-security-group-ingress --group-id GROUP_ID --protocol tcp --port 443 --cidr 203.0.113.10/32 --query \'SecurityGroupRules[0].[IpProtocol,FromPort,CidrIpv4]\' --output text\naws ec2 terminate-instances --instance-ids INSTANCE_ID --query \'TerminatingInstances[0].[InstanceId,PreviousState.Name,CurrentState.Name]\' --output text\naws ec2 describe-instances --instance-ids INSTANCE_ID --query \'Reservations[0].Instances[0].[InstanceId,State.Name]\' --output text\naws ec2 describe-security-groups --group-ids GROUP_ID --query \'SecurityGroups[0].[GroupId,GroupName,IpPermissions[0].IpProtocol,IpPermissions[0].FromPort,IpPermissions[0].ToPort,IpPermissions[0].IpRanges[0].CidrIp]\' --output text'),
    CODE('text', '''
sg-55e3080dc8ca6fcee
tcp	443	203.0.113.10/32
i-336868b133278a2cd	running	shutting-down
i-336868b133278a2cd	terminated
sg-55e3080dc8ca6fcee	web-door	tcp	443	443	203.0.113.10/32
'''),
    P('Replace `VPC_ID`, `GROUP_ID` and `INSTANCE_ID` with the values your commands printed.'),
    P('Launch, read the rule and terminate in the lab. Each result appears at once. Then answer the question.'),
    lab('awsinstance', 'lab-aws-instance', 'A security group after terminate', 'Launch, read the rule and terminate. Each result appears at once. Then say what can reach a new instance in the same group.'),

    H2('Lambda', 'lambda'),
    P('[Cloud Computing](#cloud) already names Lambda as a function service and defines a cold start. Write a short handler, zip it, create the function, list it, and delete it.'),
    FILE('handler.py', '''
def handler(event, context):
    return {"ok": True, "name": event.get("name", "reader")}
'''),
    FILE('lambda-trust.json', '''
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Principal": { "Service": "lambda.amazonaws.com" },
      "Action": "sts:AssumeRole"
    }
  ]
}
'''),
    SH('zip -j handler.zip handler.py\naws iam create-role --role-name lambda-role --assume-role-policy-document file://lambda-trust.json --query Role.Arn --output text\naws lambda create-function --function-name greeter --runtime python3.12 --role arn:aws:iam::123456789012:role/lambda-role --handler handler.handler --zip-file fileb://handler.zip --query \'[FunctionName,Runtime,Handler]\' --output text\naws lambda list-functions --query \'Functions[].[FunctionName,Runtime,Handler]\' --output text\naws lambda delete-function --function-name greeter\naws lambda list-functions --query \'Functions[].FunctionName\' --output text'),
    CODE('text', '''
  adding: handler.py (deflated 10%)
arn:aws:iam::123456789012:role/lambda-role
greeter	python3.12	handler.handler
greeter	python3.12	handler.handler
{
    "StatusCode": 204
}
'''),
    P('After the delete, `list-functions` printed nothing. Look at the function name before the delete, and at the empty list after it. Creating the function in a real account needs an account.'),

    H2('CloudTrail, CloudWatch and teardown', 'records'),
    P('CloudWatch collects metrics. Logs sit in log groups. Publish one metric, list metrics in that namespace, create a log group, and list that group. `put-metric-data` and `create-log-group` printed nothing. Look at the namespace and the metric name, then at the log group name.'),
    SH('aws cloudwatch put-metric-data --namespace CodexLab --metric-name Reads --value 1\naws cloudwatch list-metrics --namespace CodexLab --query \'Metrics[].[Namespace,MetricName]\' --output text\naws logs create-log-group --log-group-name /codex/lab\naws logs describe-log-groups --log-group-name-prefix /codex/lab --query \'logGroups[].logGroupName\' --output text'),
    CODE('text', '''
CodexLab	Reads
/codex/lab
'''),
    P('CloudTrail is enabled by default. Event history is a viewable record of the past 90 days of management events in a Region. Viewing it has no CloudTrail charge. Event history shows management events. It does not show data events. Event history is separate from any trail. Changing or deleting a trail does not change Event history. A trail is the ongoing delivery you create when 90 days is not enough.'),
    P('Create a trail that writes to a bucket, then delete the trail. `delete-trail` printed nothing. Look at the trail name before the delete, and at the empty list after it.'),
    SH('aws s3 mb s3://codex-aws-trail\naws cloudtrail create-trail --name lab-trail --s3-bucket-name codex-aws-trail --query \'[Name,S3BucketName]\' --output text\naws cloudtrail describe-trails --query \'trailList[].[Name,S3BucketName]\' --output text\naws cloudtrail delete-trail --name lab-trail\naws cloudtrail describe-trails --query \'trailList[].Name\' --output text'),
    CODE('text', '''
make_bucket: codex-aws-trail
lab-trail	codex-aws-trail
lab-trail	codex-aws-trail
'''),
    P('The second `describe-trails` printed nothing.'),
    P('`aws cloudtrail lookup-events` does not work on this local server. Read Event history from the CloudTrail documentation named at the end of the chapter. This needs an account if you open Event history in a real console.'),
    P('Write the records, create the trail and delete it. The trail list updates at once. Then answer the question.'),
    lab('awsrecords', 'lab-aws-records', 'Log, metric and trail', 'Write the records, create the trail, then delete the trail. Then say which event Event history can still show.'),
    P('Try the bucket delete while the object is still there. The error appears at once. Then answer the question.'),
    lab('awsteardown', 'lab-aws-teardown', 'Delete the bucket that still holds the object', 'Try the bucket delete while the object remains. The error appears at once. Then say what you do next.'),
    P('A bucket that still holds an object cannot be deleted. The local server returns `BucketNotEmpty`. The restart emptied the server, so create the bucket and the object again. Then remove the object and delete the bucket. After the object is gone, the bucket delete succeeds.'),
    SH('printf \'region note\\n\' > note.txt\naws s3 mb s3://codex-aws-lab\naws s3 cp note.txt s3://codex-aws-lab/note.txt\naws s3 rb s3://codex-aws-lab\naws s3 rm s3://codex-aws-lab/note.txt\naws s3 rb s3://codex-aws-lab'),
    CODE('text', '''
make_bucket: codex-aws-lab
upload: ./note.txt to s3://codex-aws-lab/note.txt
remove_bucket failed: s3://codex-aws-lab An error occurred (BucketNotEmpty) when calling the DeleteBucket operation: The bucket you tried to delete is not empty
delete: s3://codex-aws-lab/note.txt
remove_bucket: codex-aws-lab
'''),
    P('When you finish, press Control-C in the server window, then close both windows, so the dummy settings do not stay behind.'),

    H2('Common mistakes', 'mistakes'),
    UL('Treating an empty EC2 list in one Region as proof that the instance is gone.',
       'Leaving `--region` off a command and thinking the command has no Region.',
       'Putting a long-term key on a role.',
       'Reading a local object while permission checks are off, and treating that as an AWS result.',
       'Turning on Block Public Policy after a public policy is already attached, and expecting that policy to disappear.',
       'Deleting a trail and concluding that Event history is gone.',
       'Deleting a bucket that still holds an object.'),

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
       why='IAM users and roles cannot open the console by default. Activating IAM access alone does not grant the pages.'),
    EX('aws-ex-role', 'A role and a long-term key', 'think',
       'A role is assumed. Does the role keep a long-term access key of its own?',
       'No. A role has no long-term credentials. The session receives temporary credentials.',
       hints=['Look at the role card, not the user card.'],
       why='A role does not have standard long-term credentials such as a password or access keys.'),
    EX('aws-ex-moto', 'Permission checks off', 'think',
       'The local server is still accepting the dummy key with no policy check. A user with no policy reads an object. Does that result describe AWS?',
       'No. Turn the checks on before you treat a signed read as a permission result.',
       hints=['Read the curl command in the S3 section.'],
       why='A read with checks off does not decide the request by the user policy.'),
    EX('aws-ex-region', 'An EC2 client in the other Region', 'think',
       'A profile names Region `eu-west-1`. The command describes EC2 instances. An instance was launched in `us-east-1`. What should that EC2 list show?',
       'It does not show that instance. An EC2 client sees the resources tied to the Region it specified.',
       hints=['The Regions section separates the EC2 list from the S3 bucket list.'],
       why='Regions are isolated. A view shows the resources of the Region you specified.'),
    CHECK('aws-check', 'AWS checkpoint',
          Q('A `eu-west-1` EC2 client looks for an instance launched in `us-east-1`. What does that list do?',
            [('It shows the instance, because EC2 lists the whole account', False),
             ('It does not show that instance', True),
             ('It shows the instance only if S3 is in the same Region', False),
             ('It fails, because EC2 cannot name a Region', False)],
            'An EC2 client sees the resources tied to the Region it specified. S3 ListBuckets still lists the account’s buckets.'),
          Q('What does assuming a role return?',
            [('A long-term access key stored on the role', False),
             ('The root user password', False),
             ('Temporary security credentials for that session', True),
             ('A new Region', False)],
            'A role has no long-term credentials. Assume returns temporary credentials, including a session token.'),
          Q('How is a named profile written in the config file?',
            [('[profile user1]', True), ('[user1]', False), ('[default user1]', False), ('profile = user1', False)],
            'The config file uses [profile user1]. The credentials file uses [user1].'),
          Q('reader had a policy that allows the read and bare had no policy. What does that pair mean?',
            [('Both reads are allowed, because the object name is enough', False),
             ('The object name decides which user is refused', False),
             ('The allow on reader and the missing allow on bare decide the two reads', True),
             ('Every user is refused when the bucket name is local', False)],
            'The allow on reader and the missing allow on bare decide the two reads.'),
          Q('A public policy is attached, and then Block Public Policy is turned on. Restrict Public Buckets stays off. What does anonymous access do?',
            [('It is refused, because Block Public Policy removes the existing policy', False),
             ('It is allowed, because Block Public Policy does not affect a policy already attached', True),
             ('It is private, because every new bucket hides existing policies', False),
             ('It is refused, because Restrict Public Buckets is always on', False)],
            'Block Public Policy does not affect an existing policy. Restrict Public Buckets is the setting that cuts anonymous access.'),
          Q('After the lab instance is terminated, what is true of the security-group rule that allowed TCP 443?',
            [('The rule is still the rule that was attached to the group', True),
             ('The rule is deleted with the instance', False),
             ('The rule moves to the other Region', False),
             ('The rule becomes a deny rule', False)],
            'Terminate changes the instance. The rule belongs to the security group.'),
          Q('A trail has just been deleted. What does CloudTrail still show?',
            [('Nothing, because the trail was the only record', False),
             ('Every data event, with no time limit', False),
             ('Event history, the past 90 days of management events in that Region', True),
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
            P('The question is who can read `report.txt` in bucket `codex-project`. You use the local mock and the policy checker. No AWS account.'),
            WIDGET('wavedl', title='AWS project files', about='Each download keeps its name and SHA-256.', files=files),
            H3('Question'),
            P('Write the question. Name the three users and the object. Say that a real account is not used.'),
            H3('Collect'),
            P('Download the four files. Check each SHA-256 with `shasum -a 256`. They use their own local mock, not the server from the hands-on route, and they ignore a leftover `AWS_ENDPOINT_URL`. Then run `python3 -m pip install -r requirements-aws.txt`, `python3 aws-project.py` and `python3 aws-policy-check.py`. The scripts set dummy credentials and `us-east-1` in their own code. They do not use your AWS profile. Offline route: read `aws-project-recorded.txt` and say that the offline route was used.'),
            H3('Inspect'),
            P('Read the three signed lines. Read the two checker lines. Read the bucket-delete line while `report.txt` is still there. Then read the lists after the object and the bucket are deleted.'),
            P('Write a policy file that lets `clerk` read `report.txt` and does not let `clerk` read a second object. Run `python3 aws-project.py clerk-read.json` with your file name in place of `clerk-read.json`. Show that `clerk` can read `report.txt`, that `notes.txt` is refused, and that `blocked` is still refused.'),
            H3('Explain'),
            P('Say who could read the object, and why the other two users could not. Say what the checker decided for each order. Say what had to happen before the bucket could be deleted. Say why your clerk policy refuses the second object.'),
            H3('Report'),
            P('The report holds the question, the signed results, the checker results, the bucket-delete result, the clean-up lists, the clerk policy run, and whether the live scripts or the offline route were used. Pass: the report names who could read the object, records the failed bucket delete, shows the clerk read and the refused second object, and shows that blocked is still refused.')),

    H2('See it for real', 'real'),
    P('Run the project script and the checker from the downloads. You do not need an AWS account. Opening Event history or the Billing console needs an account. Do not create an account for this chapter. If you already have an account, start with a budget alert, create no root key, and end by deleting the bucket you created. Name that bucket with `YOURNAME`.'),
    SH('python3 -m pip install -r requirements-aws.txt\npython3 aws-project.py\npython3 aws-policy-check.py'),

    H2('Key terms and what comes next', 'glossary-and-next-steps'),
    P('Sources and captures, 26 December 2026.'),
    UL('[Billing permissions](https://docs.aws.amazon.com/awsaccountbilling/latest/aboutv2/billing-permissions-ref.html)',
       '[Control access to Billing](https://docs.aws.amazon.com/awsaccountbilling/latest/aboutv2/control-access-billing.html)',
       '[Regions and Availability Zones](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/using-regions-availability-zones.html)',
       '[ListBuckets](https://docs.aws.amazon.com/AmazonS3/latest/API/API_ListBuckets.html)',
       '[Bucket names](https://docs.aws.amazon.com/AmazonS3/latest/userguide/bucketnamingrules.html)',
       '[Default bucket settings](https://docs.aws.amazon.com/AmazonS3/latest/userguide/default-bucket-settings.html)',
       '[Block Public Access](https://docs.aws.amazon.com/AmazonS3/latest/userguide/access-control-block-public-access.html)',
       '[IAM policy evaluation](https://docs.aws.amazon.com/IAM/latest/UserGuide/reference_policies_evaluation-logic.html)',
       '[IAM roles](https://docs.aws.amazon.com/IAM/latest/UserGuide/id_roles.html)',
       '[CLI profiles](https://docs.aws.amazon.com/cli/latest/userguide/cli-configure-files.html)',
       '[CloudTrail Event history](https://docs.aws.amazon.com/awscloudtrail/latest/userguide/view-cloudtrail-events.html)',
       '[CloudWatch](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/WhatIsCloudWatch.html)'),
    P('Commands in this chapter were run with AWS CLI 2.44.8 against Moto 5.2.7 on 127.0.0.1.'),
    P('Next: [Google Cloud](#gcp) uses the provider names for the project, the badge and the leftover build. Review [IAM](#cloud/iam) and [Regions](#cloud/regions) for the provider-neutral homes.'),
]

terms = [
    ('root user', 'the first sign-in identity of an AWS account, with complete access'),
    ('Activate IAM Access', 'the root-user setting that lets IAM users and roles open the Billing console, together with a Billing policy'),
    ('Block Public Access', 'S3 settings that can reject a new public policy or cut anonymous access under a public policy'),
    ('Event history', 'the CloudTrail record of the past 90 days of management events in a Region, separate from any trail'),
]

CHAPTER = chapter('aws', 'AWS',
                  'Name the account, the Region, the badge and the door rule, then say who can read one object.',
                  'cloud', 150,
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
