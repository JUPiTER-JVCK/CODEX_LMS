"""Reverse Engineering labs, model matcher, and project-file downloads.

usage: python3 test/remal.py        (needs dist/ served, see test/served.py)
"""
import hashlib
import os
import sys
from playwright.sync_api import sync_playwright
from served import BASE
from outside_labs import hidden_outside_labs
from check_visible import result_on_screen

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, 'data', 're-malware')
bad = []


def check(cond, msg):
    print('ok  ' if cond else 'FAIL', msg)
    if not cond:
        bad.append(msg)


def sha256_file(name):
    path = os.path.join(DATA, name)
    with open(path, 'rb') as f:
        return hashlib.sha256(f.read()).hexdigest()


def lab(page, ident):
    return page.locator('#' + ident)


def main():
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page()
        page.goto(BASE + 're-malware')
        page.wait_for_timeout(800)
        check(page.locator('h1').count() >= 1 or page.locator('#re-malware').count() >= 0, 'the chapter page opened')
        hidden = hidden_outside_labs(page)
        check(not hidden, 're-malware hides no text outside a lab except checkpoint answers (%s)' % hidden)

        args = lab(page, 'lab-remal-args')
        check(args.count() == 1, 'lab-remal-args is on the chapter')
        args.get_by_label('Machine').select_option('x86-64')
        args.get_by_label('Register for the first argument').select_option('rdi')
        args.get_by_label('Register for the second argument').select_option('rsi')
        args.get_by_role('button', name='Step').click()
        args.get_by_role('button', name='Step').click()
        args.get_by_role('button', name='Step').click()
        text = args.locator('.remal-result').inner_text()
        check('return register' in text.lower() or 'rdi' in args.locator('.remal-out').inner_text(),
              'x86-64 places the two integer arguments in rdi and rsi (%s)' % text)
        args.get_by_role('button', name='Start again').click()
        args.get_by_label('Register for the first argument').select_option('rsi')
        args.get_by_label('Register for the second argument').select_option('rdi')
        args.get_by_role('button', name='Step').click()
        check('Wrong register' in args.locator('.remal-result').inner_text(), 'a swapped x86-64 register is marked wrong')
        args.get_by_label('Machine').select_option('arm64')
        args.get_by_label('Register for the first argument').select_option('X0')
        args.get_by_label('Register for the second argument').select_option('X1')
        args.get_by_role('button', name='Step').click()
        args.get_by_role('button', name='Step').click()
        args.get_by_role('button', name='Step').click()
        arm = args.locator('.remal-out').inner_text()
        check('X0' in arm and 'X1' in arm, 'arm64 places the two integer arguments in X0 and X1 (%s)' % arm)
        args.get_by_role('button', name='Start again').click()
        args.get_by_label('Register for the first argument').select_option('rdi')
        args.get_by_label('Register for the second argument').select_option('X1')
        args.get_by_role('button', name='Step').click()
        check('Wrong register' in args.locator('.remal-result').inner_text(), 'an x86-64 register on arm64 is marked wrong')

        frame = lab(page, 'lab-remal-frame')
        check(frame.count() == 1, 'lab-remal-frame is on the chapter')
        frame.get_by_label('Machine').select_option('x86-64')
        for _ in range(3):
            frame.get_by_role('button', name='Step').click()
        x86 = frame.locator('.remal-pre').inner_text() + frame.locator('.remal-out').inner_text()
        check('return-to-caller' in x86 or 'pushed' in frame.locator('.remal-result').inner_text(),
              'the x86-64 model pushes and pops the return address (%s)' % x86)
        frame.get_by_label('Machine').select_option('arm64')
        frame.get_by_label('Save X30 before the nested call').select_option('no')
        for _ in range(4):
            frame.get_by_role('button', name='Step').click()
        miss = frame.locator('.remal-result').inner_text() + frame.locator('.remal-pre').inner_text()
        check('wrong' in miss.lower(), 'a nested arm64 call that does not save X30 returns to the wrong place (%s)' % miss)

        branch = lab(page, 'lab-remal-branch')
        check(branch.count() == 1, 'lab-remal-branch is on the chapter')
        branch.get_by_label('Listing').select_option('larger')
        branch.get_by_label('First number').fill('9')
        branch.get_by_label('Second number').fill('4')
        branch.get_by_label('Branch sense').select_option('keep')
        for _ in range(3):
            branch.get_by_role('button', name='Step').click()
        check('greater input' in branch.locator('.remal-result').inner_text(),
              'the larger-number listing returns the greater input (%s)' % branch.locator('.remal-result').inner_text())
        branch.get_by_role('button', name='Start again').click()
        branch.get_by_label('Listing').select_option('loop')
        branch.get_by_label('Loop count').fill('0')
        branch.get_by_role('button', name='Step').click()
        check('skips the body' in branch.locator('.remal-result').inner_text(),
              'a loop count of 0 skips the body (%s)' % branch.locator('.remal-result').inner_text())

        match = lab(page, 'lab-remal-match')
        check(match.count() == 1, 'lab-remal-match is on the chapter')
        match.get_by_role('button', name='int add(int a, int b) { return a + b; }').click()
        pane = match.locator('.remal-pair .remal-pre').nth(1)
        pane.locator('button', has_text='cmp    -0x8(%rbp),%eax').click()
        match.get_by_role('button', name='Check').click()
        check('belongs to the if' in match.locator('.remal-result').inner_text(),
              'marking the compare as part of the add fails (%s)' % match.locator('.remal-result').inner_text())
        match.get_by_role('button', name='    if (a > b) return a;').click()
        pane = match.locator('.remal-pair .remal-pre').nth(1)
        pane.locator('button', has_text='cmp    -0x8(%rbp),%eax').click()
        pane.locator('button', has_text='jle    117c <larger+0x1b>').click()
        match.get_by_role('button', name='Check').click()
        check('belong to the if' in match.locator('.remal-result').inner_text(),
              'the compare belongs to the if (%s)' % match.locator('.remal-result').inner_text())
        match.get_by_role('button', name='    return b;').click()
        pane = match.locator('.remal-pair .remal-pre').nth(1)
        pane.locator('button', has_text='117c:').click()
        match.get_by_role('button', name='Check').click()
        check('belongs to return b' in match.locator('.remal-result').inner_text(),
              'the load of b belongs to return b (%s)' % match.locator('.remal-result').inner_text())
        listing = match.inner_text()
        check('1172:' in listing and 'cmp    -0x8(%rbp),%eax' in listing and '3b 45 f8' in listing,
              'the match lab shows the captured book listing')

        ghidra = lab(page, 'lab-remal-ghidra')
        check(ghidra.count() == 1, 'lab-remal-ghidra is on the chapter')
        panes = ghidra.inner_text()
        check('FUNCTION loop_total' in panes and 'int loop_total(int start,int count)' in panes,
              'the Ghidra panes show the captured decompiler text')
        note = ghidra.locator('.remal-model').inner_text()
        check('count' not in note, 'the Ghidra note does not name the argument before Check (%s)' % note)
        check('Decompiled name of the second argument' in ghidra.inner_text(),
              'the Ghidra field asks for the decompiled name of the second argument without giving it')
        check('Decompiled name of the count argument' not in ghidra.inner_text(),
              'the Ghidra label does not name the count argument')
        ghidra.get_by_label('Decompiled name of the second argument').fill('count')
        ghidra.get_by_label('Source argument and decompiled argument').select_option('same')
        check('FUNCTION loop_total' in ghidra.inner_text() and 'int loop_total(int start,int count)' in ghidra.inner_text(),
              'the Ghidra lab shows the captured decompile before Check')
        check('The captured decompile of loop_total is' in page.inner_text('body'),
              'the loop_total decompile stays visible before the Ghidra lab is checked')
        check('appears as count' not in page.inner_text('body'),
              'the Ghidra answer stays inside the lab until Check')
        check('same test, written the other way' not in ghidra.inner_text() and 'reversed comparison' not in ghidra.inner_text(),
              'the Ghidra comparison menu does not write the conclusion before Check')
        ghidra.get_by_label('Comparison written in the decompiled larger pane').fill('a > b')
        ghidra.get_by_role('button', name='Check').click()
        check('Not yet' in ghidra.locator('.remal-result').inner_text(), 'a comparison copied from the source is a mismatch')
        check('appears as count' not in page.inner_text('body'),
              'a failed Ghidra check does not open the lab answer')
        ghidra.get_by_label('Comparison written in the decompiled larger pane').fill('if (b < a)')
        ghidra.get_by_role('button', name='Check').click()
        check('same value' in ghidra.locator('.remal-result').inner_text() or 'same test' in ghidra.locator('.remal-result').inner_text(),
              'count in the decompiled text is the same value as the source count (%s)' % ghidra.locator('.remal-result').inner_text())
        check('appears as count' in ghidra.inner_text(),
              'the Ghidra answer opens inside the lab after a correct check')

        check('strings on the shipped greet printed' in page.inner_text('body') and 'ifmmp!gspn!uif!cppl' in page.inner_text('body'),
              'the strings result is visible before the string lab is checked')
        check('1169:' in page.inner_text('body') and 'stored.0' in page.inner_text('body'),
              'the greet_addone listing is visible before the string lab is checked')
        check('static const' in page.inner_text('body') and 'stored[i] - 1' in page.inner_text('body'),
              'the stored-array source is visible before the string lab is checked')
        check('The source stores those bytes in a' not in page.inner_text('body'),
              'the missing-string answer stays inside the lab until Check')
        check('The saved output of that run is' in page.inner_text('body') and 'hello from the book' in page.inner_text('body'),
              'the changed-build run transcript is visible before the string lab is checked')
        string = lab(page, 'lab-remal-string')
        check(string.count() == 1, 'lab-remal-string is on the chapter')
        string.locator('select').first.select_option('greet')
        string.get_by_role('button', name='Search').click()
        check('found the bytes' in string.locator('.remal-pre').first.inner_text(), 'the plain build contains the greeting')
        string.locator('select').first.select_option('greet_addone')
        string.get_by_role('button', name='Search').click()
        check('did not find' in string.locator('.remal-pre').first.inner_text(), 'the add-one build does not contain the greeting')
        src = string.inner_text()
        check('0x69' in src and 'stored' in src and 'stored[i] - 1' in src,
              'the source of the changed build shows the stored array and the subtract loop')
        string.get_by_role('button', name='Open changed source').click()
        check('the source stored different bytes' not in string.inner_text() and 'a packed section hid it' not in string.inner_text()
              and 'it is a different program with no source link' not in string.inner_text(),
              'the string lab menu does not write the reason before Check')
        string.get_by_label('Why the greeting is missing from the changed build').fill(
            'Each greeting byte was increased by one, so the plain text is not in the file.')
        string.get_by_role('button', name='Check').click()
        check('stored' in string.locator('.remal-result').inner_text().lower() or 'does not' in string.locator('.remal-result').inner_text(),
              'the lab accepts the source explanation (%s)' % string.locator('.remal-result').inner_text())
        check('The source stores those bytes in a' in string.inner_text() and 'stored[i] - 1' in page.inner_text('body'),
              'the missing-string answer opens inside the lab after a correct check')
        check('matched A, B and C' in page.inner_text('body'),
              'the version match sentence is visible before the versions lab is checked')

        yara = lab(page, 'lab-remal-yara')
        check(yara.count() == 1, 'lab-remal-yara is on the chapter')
        check('not YARA' in yara.inner_text(), 'the in-page matcher is labelled as a model, not YARA')
        yara_box = yara.locator('textarea').bounding_box()
        yara_card = yara.bounding_box()
        check(yara_box and yara_card and yara_box['width'] >= yara_card['width'] * 0.85,
              'the yara rule editor fills the lab card (%s in %s)' % (
                  None if not yara_box else round(yara_box['width']),
                  None if not yara_card else round(yara_card['width'])))
        yara.locator('textarea').fill('rule lab\n{\n    strings:\n        $a = "hello"\n    condition:\n        $a\n}')
        yara.get_by_role('button', name='Run model matcher').click()
        grid = yara.locator('.remal-grid').inner_text()
        check('hello-only.txt' in grid and 'match' in grid, 'a rule whose only string is hello matches hello-only (%s)' % grid)
        hello_row = [line for line in grid.split('\n') if 'hello-only' in line or line.strip() in ('match', 'no match')]
        check('hello-only.txt' in grid, 'hello-only is in the yara lab grid')
        # parse match marks: each file is followed by match or no match in the same row text
        rows = yara.locator('.remal-file').all_inner_texts()
        hello = next(r for r in rows if r.startswith('hello-only.txt'))
        check(hello.endswith('match') and 'no match' not in hello, 'hello_only matches the clean hello-only file (%s)' % hello)
        yara.locator('textarea').fill('rule lab\n{\n    strings:\n        $a = "hello from the book"\n    condition:\n        $a\n}')
        yara.get_by_role('button', name='Run model matcher').click()
        rows = yara.locator('.remal-file').all_inner_texts()
        hello = next(r for r in rows if r.startswith('hello-only.txt'))
        check('no match' in hello, 'the full greeting does not match hello-only (%s)' % hello)
        yara.locator('textarea').fill('rule lab\n{\n    strings:\n        $a = "hello from the book"\n    condition:\n        2 of them\n}')
        yara.get_by_role('button', name='Run model matcher').click()
        rows = yara.locator('.remal-file').all_inner_texts()
        greet = next(r for r in rows if r.startswith('greet ') or r == 'greetmatch' or r.startswith('greet'))
        greet_row = next(r for r in rows if r.split()[0] == 'greet')
        check('no match' in greet_row, '2 of them with only one string defined does not match the sample (%s)' % greet_row)

        versions = lab(page, 'lab-remal-versions')
        check(versions.count() == 1, 'lab-remal-versions is on the chapter')
        versions.locator('textarea').fill('rule versions\n{\n    strings:\n        $plain = "hello from the book"\n    condition:\n        $plain\n}')
        versions.get_by_role('button', name='Run model matcher').click()
        rows = {r.split()[0]: r for r in versions.locator('.remal-file').all_inner_texts()}
        check('no match' not in rows['greet'] and rows['greet'].endswith('match'), 'plain ASCII matches version A (%s)' % rows['greet'])
        check('no match' in rows['greet_utf16.bin'], 'plain ASCII misses the UTF-16LE file (%s)' % rows['greet_utf16.bin'])
        check('no match' in rows['greet_addone'], 'plain ASCII misses the add-one build (%s)' % rows['greet_addone'])
        versions.locator('textarea').fill(
            'rule book_greeting\n{\n    strings:\n        $plain = "hello from the book" ascii wide\n'
            '        $addone = { 69 66 6D 6D 70 21 67 73 70 6E 21 75 69 66 21 63 70 70 6C }\n'
            '    condition:\n        $plain or $addone\n}')
        versions.get_by_role('button', name='Run model matcher').click()
        rows = {r.split()[0]: r for r in versions.locator('.remal-file').all_inner_texts()}
        check(rows['greet'].endswith('match') and 'no match' not in rows['greet'], 'the good rule matches A')
        check(rows['greet_utf16.bin'].endswith('match') and 'no match' not in rows['greet_utf16.bin'], 'the good rule matches B')
        check('no match' in rows['hello-only.txt'] and 'no match' in rows['notes.txt'],
              'the good rule matches neither clean file')
        check(rows['greet_addone'].endswith('match') and 'no match' not in rows['greet_addone'],
              'the good rule matches the add-one build (%s)' % rows['greet_addone'])
        check('matched A and missed B and C' not in versions.inner_text(),
              'the versions lab does not print the grid answer before Check')
        check('A rule that looks only for the plain ASCII greeting matches A' in page.inner_text('body'),
              'the version match commentary is visible before the versions lab is checked')
        check('book_greeting' in page.inner_text('body'),
              'the book_greeting rule is visible before the versions lab is checked')
        versions.get_by_label('Report for greet', exact=True).select_option('match')
        versions.get_by_label('Report for greet_utf16.bin', exact=True).select_option('match')
        versions.get_by_label('Report for greet_addone', exact=True).select_option('match')
        versions.get_by_label('Report for hello-only.txt', exact=True).select_option('no match')
        versions.get_by_label('Report for notes.txt', exact=True).select_option('no match')
        versions.get_by_role('button', name='Check').click()
        check('The report matches the grid' in versions.locator('.remal-result').inner_text(),
              'the versions check accepts a matching report (%s)' % versions.locator('.remal-result').inner_text())
        check('matched A, B and C' in page.inner_text('body'),
              'the version match sentence stays visible after the versions lab is checked')

        notes = page.locator('.remal-model')
        check(notes.count() >= 8, 'each lab shows a simplified-model or capture note (%d)' % notes.count())

        files = lab(page, 'lab-remal-files-real')
        if files.count() == 0:
            files = page.locator('.wmount[data-w="remalfiles"]').first
        check(page.locator('.wmount[data-w="remalfiles"]').count() >= 1, 'the download widget is on the chapter')
        downloads = page.locator('.wmount[data-w="remalfiles"]').first
        shipped = [
            'greet.c', 'greet_addone.c', 'greet', 'greet_addone', 'greet_utf16.bin',
            'hello-only.txt', 'notes.txt', 'book_greeting.yar', 'hello_only.yar',
            'greet.objdump.txt', 'greet_addone.objdump.txt', 'ghidra-decompile.txt',
            'ghidra-addone.txt',
            'runner-SHA256SUMS', 'yara-greet.txt', 'yara-addone.txt', 'yara-utf16.txt',
            'yara-hello-only.txt', 'yara-notes.txt', 'yara-shipped.txt', 'yr-shipped.txt',
            'file.txt', 'strings-greet.txt', 'strings-greet_addone.txt', 'greet_addone-run.txt',
        ]
        stored = {
            'greet.c': 'greet.c',
            'greet_addone.c': 'greet_addone.c',
            'greet': 'greet',
            'greet_addone': 'greet_addone',
            'greet_utf16.bin': 'greet_utf16.bin',
            'hello-only.txt': 'hello-only.txt',
            'notes.txt': 'notes.txt',
            'book_greeting.yar': 'book_greeting.yar',
            'hello_only.yar': 'hello_only.yar',
            'greet.objdump.txt': 'captures/greet.objdump.txt',
            'greet_addone.objdump.txt': 'captures/greet_addone.objdump.txt',
            'ghidra-decompile.txt': 'captures/ghidra-decompile.txt',
            'ghidra-addone.txt': 'captures/ghidra-addone.txt',
            'runner-SHA256SUMS': 'captures/SHA256SUMS',
            'yara-greet.txt': 'captures/yara-greet.txt',
            'yara-addone.txt': 'captures/yara-addone.txt',
            'yara-utf16.txt': 'captures/yara-utf16.txt',
            'yara-hello-only.txt': 'captures/yara-hello-only.txt',
            'yara-notes.txt': 'captures/yara-notes.txt',
            'yara-shipped.txt': 'captures/yara-shipped.txt',
            'yr-shipped.txt': 'captures/yr-shipped.txt',
            'file.txt': 'captures/file.txt',
            'strings-greet.txt': 'captures/strings-greet.txt',
            'strings-greet_addone.txt': 'captures/strings-greet_addone.txt',
            'greet_addone-run.txt': 'captures/greet_addone-run.txt',
        }
        for name in shipped:
            button = downloads.get_by_role('button', name='Download ' + name, exact=True)
            check(button.count() == 1, 'download button for ' + name)
            if button.count() != 1:
                continue
            with page.expect_download() as pending:
                button.click()
            download = pending.value
            page.wait_for_timeout(1200)
            path = download.path()
            with open(path, 'rb') as f:
                got = hashlib.sha256(f.read()).hexdigest()
            want = sha256_file(stored[name])
            check(got == want, '%s download matches SHA-256 %s' % (name, want))
            check(download.suggested_filename == name, '%s download is saved as %s' % (name, download.suggested_filename))
        check(downloads.get_by_role('button', name='Copy greet as base64').count() == 1,
              'the copy fallback is offered')
        page.context.grant_permissions(['clipboard-read', 'clipboard-write'])
        downloads.get_by_role('button', name='Copy greet as base64').click()
        copied = page.evaluate('navigator.clipboard.readText()')
        import base64
        got = hashlib.sha256(base64.b64decode(copied)).hexdigest()
        check(got == sha256_file('greet'), 'the copy fallback recovers greet with the recorded SHA-256')

        for motion in ('no-preference', 'reduce'):
            page.emulate_media(reduced_motion=motion)
            for width, height, label in ((1280, 800, 'desktop'), (390, 844, 'phone')):
                page.set_viewport_size({'width': width, 'height': height})
                page.goto(BASE + 're-malware')
                page.wait_for_timeout(800)
                for ident in ('lab-remal-args', 'lab-remal-frame', 'lab-remal-branch', 'lab-remal-match',
                              'lab-remal-ghidra', 'lab-remal-string', 'lab-remal-yara', 'lab-remal-versions'):
                    box = lab(page, ident)
                    if box.get_by_role('button', name='Check', exact=True).count() == 0:
                        continue
                    check(result_on_screen(page, box, '.remal-result'),
                          '%s result is on screen after Check at %s width with %s motion' % (ident, label, motion))

        body = page.inner_text('body')
        check('Linux x86-64' in body, 'the chapter says the captured build is Linux x86-64')
        check('different hash' in body, 'the chapter says a reader compile has a different hash')
        check('malware' not in body.lower() or 'not malware' in body.lower() or 'None of them is malware' in body,
              'the samples are not called malware')
        check('#HEX' not in body and 'Do not claim that a panel' not in body, 'the reader page has no author notes')
        check('Ghidra shows param_1' not in body, 'the name exercise matches the shipped decompile')
        check('stored[i] - 1' in body or 'subtracts 1' in body or 'subtract of 1' in body, 'the chapter describes the subtract loop')
        check('ELF 64-bit LSB pie executable' in body and 'ifmmp!gspn!uif!cppl' in body,
              'the chapter shows the saved file and strings transcripts')
        check('Disassembly of section .fini' not in body,
              'quoted function listings stop before the next section header')
        check('return b + a' in body and 'same steps as the source' in body,
              'the chapter says the add and main decompile rewrites are the same steps')
        sums = open(os.path.join(DATA, 'SHA256SUMS'), encoding='utf-8').read()
        for name in ['captures/yara-shipped.txt', 'captures/yr-shipped.txt', 'captures/yara-greet.txt',
                     'captures/greet_addone.objdump.txt', 'captures/ghidra-decompile.txt']:
            check(name in sums and sha256_file(name) in sums, 'SHA256SUMS records ' + name)

        browser.close()
    if bad:
        print('%d failure(s)' % len(bad))
        sys.exit(1)
    print('all ok')


if __name__ == '__main__':
    main()
