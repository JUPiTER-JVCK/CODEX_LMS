"""Who can read report.txt? Moto 5.2.7. Dummy credentials and the Region are set here."""
import json
import os

os.environ['AWS_ACCESS_KEY_ID'] = 'testing'
os.environ['AWS_SECRET_ACCESS_KEY'] = 'testing'
os.environ['AWS_DEFAULT_REGION'] = 'us-east-1'
os.environ['AWS_REGION'] = 'us-east-1'
os.environ.pop('AWS_PROFILE', None)
os.environ.pop('AWS_DEFAULT_PROFILE', None)

import boto3
from botocore.exceptions import ClientError
from moto import mock_aws
from moto.core import set_initial_no_auth_action_count

BUCKET = 'codex-project'
KEY = 'report.txt'
BODY = b'project report'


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


def read_as(s3, name):
    try:
        body = s3.get_object(Bucket=BUCKET, Key=KEY)['Body'].read().decode()
        print('%s read %s' % (name, body))
    except ClientError as err:
        code = err.response['Error']['Code']
        status = err.response['ResponseMetadata']['HTTPStatusCode']
        print('%s refused %s %s' % (name, code, status))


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
    s3.create_bucket(Bucket=BUCKET)
    s3.put_object(Bucket=BUCKET, Key=KEY, Body=BODY)
    readers = {name: client_for(iam, name) for name in ('owner', 'clerk', 'blocked')}

    @set_initial_no_auth_action_count(0)
    def signed():
        for name in ('owner', 'clerk', 'blocked'):
            read_as(readers[name], name)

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
    s3.delete_bucket(Bucket=BUCKET)
    names = [b['Name'] for b in s3.list_buckets().get('Buckets', [])]
    print('buckets: ' + (', '.join(names) if names else 'none'))
    users = sorted(u['UserName'] for u in iam.list_users()['Users'])
    print('users: ' + ', '.join(users))


if __name__ == '__main__':
    main()
