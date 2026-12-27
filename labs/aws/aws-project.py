"""Who can read report.txt? Moto 5.2.7. Dummy credentials and the Region are set here.
With no argument, clerk has no policy. With a policy file, clerk receives that policy and the bucket also holds notes.txt.
"""
import json
import os
import sys

os.environ['AWS_ACCESS_KEY_ID'] = 'testing'
os.environ['AWS_SECRET_ACCESS_KEY'] = 'testing'
os.environ['AWS_DEFAULT_REGION'] = 'us-east-1'
os.environ['AWS_REGION'] = 'us-east-1'
os.environ.pop('AWS_PROFILE', None)
os.environ.pop('AWS_DEFAULT_PROFILE', None)
os.environ.pop('AWS_ENDPOINT_URL', None)

import boto3
from botocore.exceptions import ClientError
from moto import mock_aws
from moto.core import set_initial_no_auth_action_count

BUCKET = 'codex-project'
KEY = 'report.txt'
BODY = b'project report'
SECOND = 'notes.txt'
SECOND_BODY = b'project notes'


def policy(effect):
    return json.dumps({
        'Version': '2012-10-17',
        'Statement': [{
            'Effect': effect,
            'Action': 's3:GetObject',
            'Resource': 'arn:aws:s3:::%s/%s' % (BUCKET, KEY),
        }],
    })


def client_for(iam, name):
    key = iam.create_access_key(UserName=name)['AccessKey']
    return boto3.client(
        's3',
        region_name='us-east-1',
        aws_access_key_id=key['AccessKeyId'],
        aws_secret_access_key=key['SecretAccessKey'],
    )


def read_as(s3, name, key=KEY):
    try:
        body = s3.get_object(Bucket=BUCKET, Key=key)['Body'].read().decode()
        if key == KEY:
            print('%s read %s' % (name, body))
        else:
            print('%s read %s: %s' % (name, key, body))
    except ClientError as err:
        code = err.response['Error']['Code']
        status = err.response['ResponseMetadata']['HTTPStatusCode']
        if key == KEY:
            print('%s refused %s %s' % (name, code, status))
        else:
            print('%s refused %s %s %s' % (name, key, code, status))


@mock_aws
def main():
    iam = boto3.client('iam', region_name='us-east-1')
    s3 = boto3.client('s3', region_name='us-east-1')
    for name in ('owner', 'clerk', 'blocked'):
        iam.create_user(UserName=name)
    iam.put_user_policy(UserName='owner', PolicyName='read', PolicyDocument=policy('Allow'))
    iam.put_user_policy(
        UserName='blocked',
        PolicyName='deny-read',
        PolicyDocument=json.dumps({
            'Version': '2012-10-17',
            'Statement': [
                {'Effect': 'Allow', 'Action': 's3:GetObject', 'Resource': 'arn:aws:s3:::%s/%s' % (BUCKET, KEY)},
                {'Effect': 'Deny', 'Action': 's3:GetObject', 'Resource': 'arn:aws:s3:::%s/%s' % (BUCKET, KEY)},
            ],
        }),
    )
    policy_file = sys.argv[1] if len(sys.argv) == 2 else None
    if policy_file:
        with open(policy_file, encoding='utf-8') as handle:
            iam.put_user_policy(UserName='clerk', PolicyName='clerk-read', PolicyDocument=handle.read())
    s3.create_bucket(Bucket=BUCKET)
    s3.put_object(Bucket=BUCKET, Key=KEY, Body=BODY)
    if policy_file:
        s3.put_object(Bucket=BUCKET, Key=SECOND, Body=SECOND_BODY)
    readers = {name: client_for(iam, name) for name in ('owner', 'clerk', 'blocked')}

    @set_initial_no_auth_action_count(0)
    def signed():
        for name in ('owner', 'clerk', 'blocked'):
            read_as(readers[name], name)
        if policy_file:
            read_as(readers['clerk'], 'clerk', SECOND)

    signed()
    try:
        s3.delete_bucket(Bucket=BUCKET)
        print('delete while object present: succeeded')
    except ClientError as err:
        print('delete while object present: %s %s' % (
            err.response['Error']['Code'],
            err.response['ResponseMetadata']['HTTPStatusCode'],
        ))
    s3.delete_object(Bucket=BUCKET, Key=KEY)
    if policy_file:
        s3.delete_object(Bucket=BUCKET, Key=SECOND)
    s3.delete_bucket(Bucket=BUCKET)
    names = [b['Name'] for b in s3.list_buckets().get('Buckets', [])]
    print('buckets: ' + (', '.join(names) if names else 'none'))
    users = sorted(u['UserName'] for u in iam.list_users()['Users'])
    print('users: ' + ', '.join(users))


if __name__ == '__main__':
    main()
