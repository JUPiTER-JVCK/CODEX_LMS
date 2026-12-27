#!/usr/bin/env python3
"""AWS chapter: labs show a control result at once, downloads match the shipped files.
Needs dist/ served, see test/served.py."""
import hashlib, os, re, sys
from pathlib import Path
from playwright.sync_api import sync_playwright
from served import BASE

ROOT = Path(__file__).resolve().parents[1]
bad = []


def check(ok, what):
    if not ok:
        bad.append(what)
        print('FAIL', what)


def mount(page, name):
    return page.locator('.wmount[data-w="%s"]' % name)


def press(lab, name):
    lab.get_by_role('button', name=name, exact=True).click()


def choose(lab, label, value):
    lab.locator('label', has_text=label).locator('select').select_option(value)


def evidence(lab):
    return lab.locator('.aws-evidence').inner_text()


def result(lab):
    return lab.locator('.aws-result').inner_text()


def pick(lab, field_id, value):
    lab.locator('#' + field_id).select_option(value)


def main():
    with sync_playwright() as play:
        browser = play.chromium.launch()
        page = browser.new_page()
        page.goto(BASE + 'aws')
        page.wait_for_timeout(600)

        for name in ('awsregionsfig', 'awskeysfig', 'awspolicyfig', 'awsvpcfig'):
            fig = mount(page, name)
            check(fig.locator('.aws-fig.art').count() == 1, name + ' has the art class')
        regions = mount(page, 'awsregionsfig').inner_text()
        check('both Regions' in regions and 'empty' in regions, 'regions figure shows the EC2 lists and the bucket list')
        vpc = mount(page, 'awsvpcfig').inner_text()
        check('203.0.113.10' in vpc and 'instance' in vpc, 'VPC figure shows the incoming address and the instance')
        sources = page.locator('main a', has_text='ListBuckets')
        check(sources.count() == 1, 'Sources names the ListBuckets link')
        check(page.locator('main').inner_text().find('https://docs.aws.amazon.com/') < 0, 'Sources does not print a raw AWS URL')
        check('press Control-C in the server window' in page.locator('main').inner_text(), 'the chapter says how to stop the server')

        region = mount(page, 'awsregion')
        choose(region, 'Client Region', 'eu-west-1')
        press(region, 'List')
        check('Reservations: none' in evidence(region), 'region lab shows the empty list at once')
        pick(region, 'lab-aws-region-what', 'gone')
        press(region, 'Check')
        check('wrong' in result(region).lower() or 'empty list' in result(region).lower(), 'region lab rejects the gone answer')
        pick(region, 'lab-aws-region-what', 'region')
        press(region, 'Check')
        check('launch Region' in result(region), 'region lab accepts the Region check')

        profile = mount(page, 'awsprofile')
        press(profile, 'Run with this profile')
        check('Region used: eu-west-1' in evidence(profile), 'profile lab shows the profile Region at once')
        press(profile, 'Add --region us-east-1')
        check('--region us-east-1' in evidence(profile) and 'Region used: us-east-1' in evidence(profile), 'profile lab shows the --region override at once')
        pick(profile, 'lab-aws-profile-region', 'eu-west-1')
        press(profile, 'Check')
        check('wrong' in result(profile).lower() or 'setting' in result(profile).lower(), 'profile lab rejects the profile Region for the flag')
        pick(profile, 'lab-aws-profile-region', 'us-east-1')
        press(profile, 'Check')
        check('us-east-1' in result(profile), 'profile lab accepts the --region override')

        role = mount(page, 'awsrole')
        press(role, 'Assume lab-reader')
        check('ASIA' in evidence(role), 'role lab shows the session at once')
        pick(role, 'lab-aws-role-keeps', 'reuse')
        press(role, 'Check')
        check('expir' in result(role).lower(), 'role lab rejects reusing the expired session')
        pick(role, 'lab-aws-role-keeps', 'again')
        press(role, 'Check')
        check('Assume the role again' in result(role), 'role lab accepts a new session')

        signed = mount(page, 'awssigned')
        press(signed, 'Read note.txt')
        check('read succeeded' in evidence(signed), 'signed lab shows the reader result at once')
        choose(signed, 'User', 'bare')
        press(signed, 'Read note.txt')
        check('AccessDenied' in evidence(signed), 'signed lab shows the bare refusal at once')
        check('reader policy' in evidence(signed) and 'bare policy' in evidence(signed), 'signed lab shows both policies')
        pick(signed, 'lab-aws-signed-who', 'star')
        press(signed, 'Check')
        check('every other object' in result(signed), 'signed lab rejects a bucket-wide grant')
        pick(signed, 'lab-aws-signed-who', 'one')
        press(signed, 'Check')
        check('one object' in result(signed), 'signed lab accepts the one-object grant')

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
        press(instance, 'Launch')
        press(instance, 'Read the rule')
        press(instance, 'Terminate')
        check('terminated' in evidence(instance), 'instance lab shows terminated at once')
        pick(instance, 'lab-aws-instance-after', 'none')
        press(instance, 'Check')
        check('group' in result(instance).lower(), 'instance lab rejects the deleted-rule answer')
        pick(instance, 'lab-aws-instance-after', 'same')
        press(instance, 'Check')
        check('same rule' in result(instance), 'instance lab accepts the same rule')

        records = mount(page, 'awsrecords')
        press(records, 'Write the log')
        press(records, 'Publish the metric')
        press(records, 'Create the trail')
        press(records, 'Delete the trail')
        check('Trail list: empty' in evidence(records), 'records lab shows the empty trail list')
        pick(records, 'lab-aws-records-still', 'read')
        press(records, 'Check')
        check('data event' in result(records), 'records lab rejects the object read')
        pick(records, 'lab-aws-records-still', 'stop')
        press(records, 'Check')
        check('20 days' in result(records), 'records lab accepts the stop from 20 days ago')

        teardown = mount(page, 'awsteardown')
        press(teardown, 'Try to delete the bucket')
        check('BucketNotEmpty' in evidence(teardown), 'teardown lab shows BucketNotEmpty at once')
        pick(teardown, 'lab-aws-teardown-first', 'users')
        press(teardown, 'Check')
        check('users' in result(teardown).lower(), 'teardown lab rejects deleting the users first')
        pick(teardown, 'lab-aws-teardown-first', 'object')
        press(teardown, 'Check')
        check('Delete the object' in result(teardown), 'teardown lab accepts deleting the object next')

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
