"""AWS labs: controls change the evidence, the outcome stays hidden until Check, and project downloads keep their hashes.

usage: python3 test/aws.py        (needs dist/ served, see test/served.py)
"""
import hashlib
import re
from pathlib import Path

from playwright.sync_api import sync_playwright
from served import BASE

ROOT = Path(__file__).resolve().parents[1]
bad = []


def check(cond, msg):
    print('ok  ' if cond else 'FAIL', msg)
    if not cond:
        bad.append(msg)


def mount(page, widget):
    return page.locator('.wmount[data-w="%s"]' % widget).first


def evidence(lab):
    return lab.locator('.aws-evidence').first.inner_text()


def result(lab):
    return lab.locator('.aws-result').first.inner_text()


def press(lab, name):
    lab.get_by_role('button', name=name, exact=True).click()


def choose(lab, label, value):
    lab.locator('label', has_text=label).locator('select').select_option(value)


def pick(lab, field_id, value):
    lab.locator('#' + field_id).select_option(value)


def main():
    with sync_playwright() as play:
        browser = play.chromium.launch()
        page = browser.new_page()
        page.goto(BASE + 'aws')
        page.wait_for_timeout(600)

        region = mount(page, 'awsregion')
        check(region.count() == 1, 'region lab is on the page')
        check('reservations' not in evidence(region), 'region lab hides the list before Check')
        choose(region, 'Client Region', 'us-east-1')
        choose(region, 'Service', 'ec2')
        press(region, 'List')
        choose(region, 'Client Region', 'eu-west-1')
        choose(region, 'Service', 'ec2')
        press(region, 'List')
        choose(region, 'Service', 's3')
        press(region, 'List')
        check('codex-region-east' not in evidence(region), 'region lab still hides the S3 list before Check')
        pick(region, 'lab-aws-region-what', 'both')
        press(region, 'Check')
        check('wrong' in result(region).lower() or 'EC2' in result(region), 'region lab rejects the both-hide answer')
        pick(region, 'lab-aws-region-what', 'follow')
        press(region, 'Check')
        check('codex-region-east' in evidence(region), 'region lab shows the list after Check')
        check('0 reservations' in result(region) or 'codex-region-east' in result(region), 'region lab accepts the right choice')

        profile = mount(page, 'awsprofile')
        check('[profile lab]' in evidence(profile), 'profile lab shows the config file')
        check('Region used' not in evidence(profile), 'profile lab hides the Region before Check')
        choose(profile, 'Profile', 'lab')
        press(profile, 'Run a command that omits --region')
        check('eu-west-1' not in evidence(profile).split('Command:')[-1], 'profile lab does not name the command Region before Check')
        pick(profile, 'lab-aws-profile-region', 'us-east-1')
        press(profile, 'Check')
        check('wrong' in result(profile).lower(), 'profile lab rejects the default Region for lab')
        pick(profile, 'lab-aws-profile-region', 'eu-west-1')
        press(profile, 'Check')
        check('Region used: eu-west-1' in evidence(profile), 'profile lab shows the Region after Check')

        role = mount(page, 'awsrole')
        check('ASIA' not in evidence(role), 'role lab hides the session before Check')
        press(role, 'Assume lab-reader')
        check('ASIA' not in evidence(role), 'role lab still hides the prefix before Check')
        pick(role, 'lab-aws-role-keeps', 'role')
        press(role, 'Check')
        check('wrong' in result(role).lower(), 'role lab rejects the role card')
        pick(role, 'lab-aws-role-keeps', 'user')
        press(role, 'Check')
        check('ASIA' in evidence(role), 'role lab shows the prefix after Check')
        check('temporary' in result(role), 'role lab accepts the user card')

        signed = mount(page, 'awssigned')
        press(signed, 'Read note.txt')
        choose(signed, 'User', 'bare')
        press(signed, 'Read note.txt')
        check('AccessDenied' not in evidence(signed), 'signed lab hides the read result before Check')
        pick(signed, 'lab-aws-signed-who', 'reader')
        press(signed, 'Check')
        check('wrong' in result(signed).lower(), 'signed lab rejects reader as the refused user')
        pick(signed, 'lab-aws-signed-who', 'bare')
        press(signed, 'Check')
        check('AccessDenied' in evidence(signed), 'signed lab shows the result after Check')

        public = mount(page, 'awspublic')
        check('Checker:' not in evidence(public), 'public lab hides the checker result before Check')
        public.locator('#lab-aws-public-block').check()
        pick(public, 'lab-aws-public-access', 'allowed')
        press(public, 'Check')
        check('Checker: allowed' in evidence(public), 'public lab shows allowed after Check for policy then flag')
        choose(public, 'Order', 'flag-then-policy')
        check('Checker:' not in evidence(public), 'public lab hides the result again after the order changes')
        pick(public, 'lab-aws-public-access', 'refused')
        press(public, 'Check')
        check('refused' in result(public) or 'documented' in result(public), 'public lab accepts refused when the flag comes first')

        instance = mount(page, 'awsinstance')
        check('terminated' not in evidence(instance), 'instance lab hides the state after terminate before Check')
        press(instance, 'Launch')
        press(instance, 'Read the rule')
        press(instance, 'Terminate')
        check('terminated' not in evidence(instance), 'instance lab still hides terminated before Check')
        pick(instance, 'lab-aws-instance-after', 'rule')
        press(instance, 'Check')
        check('wrong' in result(instance).lower(), 'instance lab rejects the deleted-rule answer')
        pick(instance, 'lab-aws-instance-after', 'gone')
        press(instance, 'Check')
        check('terminated' in evidence(instance), 'instance lab shows terminated after Check')

        records = mount(page, 'awsrecords')
        press(records, 'Write the log')
        press(records, 'Publish the metric')
        press(records, 'Create the trail')
        press(records, 'Delete the trail')
        check('Trail list: empty' in evidence(records), 'records lab shows the empty trail list')
        check('90 days' not in evidence(records), 'records lab does not print the Event history answer')
        pick(records, 'lab-aws-records-still', 'gone')
        press(records, 'Check')
        check('wrong' in result(records).lower(), 'records lab rejects the nothing-left answer')
        pick(records, 'lab-aws-records-still', 'history')
        press(records, 'Check')
        check('Event history' in result(records), 'records lab accepts Event history')

        teardown = mount(page, 'awsteardown')
        check('note.txt' in evidence(teardown), 'teardown lab shows the object still in the bucket')
        press(teardown, 'Try to delete the bucket')
        check('BucketNotEmpty' not in evidence(teardown), 'teardown lab hides the error before Check')
        pick(teardown, 'lab-aws-teardown-first', 'users')
        press(teardown, 'Check')
        check('wrong' in result(teardown).lower(), 'teardown lab rejects deleting the users first')
        pick(teardown, 'lab-aws-teardown-first', 'object')
        press(teardown, 'Check')
        check('BucketNotEmpty' in evidence(teardown), 'teardown lab shows BucketNotEmpty after Check')
        press(teardown, 'Delete the object, then the bucket')
        check('Users: bare, denied, reader' in evidence(teardown), 'teardown lab lists the users after the bucket is gone')

        downloads = page.locator('.wmount[data-w="wavedl"]').first
        check(downloads.count() == 1, 'project download widget is on the page')
        for name in ('aws-project.py', 'aws-policy-check.py', 'aws-project-recorded.txt', 'requirements-aws.txt'):
            data = (ROOT / 'labs/aws' / name).read_bytes()
            digest = hashlib.sha256(data).hexdigest()
            line = downloads.locator('p.wave-dl', has_text=name)
            check(line.count() == 1, 'download line for ' + name)
            printed = line.inner_text()
            match = re.search(r'SHA-256 ([0-9a-f]{64})', printed)
            check(match is not None and match.group(1) == digest, 'printed hash matches ' + name)
            with page.expect_download() as pending:
                line.get_by_role('button', name='Download ' + name, exact=True).click()
            got = Path(pending.value.path()).read_bytes()
            check(got == data, 'download bytes match ' + name)
            check(pending.value.suggested_filename == name, 'download name is ' + name)

        browser.close()
    if bad:
        raise SystemExit('%d AWS checks failed' % len(bad))
    print('all AWS checks passed')


if __name__ == '__main__':
    main()
