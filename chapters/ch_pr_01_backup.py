from buildkit import *

blocks = [
    P('Two kinds of people exist: those who have lost data, and those who will. Nearly everybody in the second group owns an external disk with a copy from the year before last. This project gives you a backup that runs every day without you, that keeps old states, that nobody can read who finds the disk, and that **proves regularly that it works**. The last point is the one most people leave out, and the only one that counts on the day you need it.'),
    TERM('''
    $ backup.zsh run
    2026-12-22 06:15:23  saving to /Volumes/Backup/restic
    2026-12-22 06:15:26  ok, now 2 states
    $ backup.zsh test
    2026-12-22 06:15:29  restore test: 22 equal, 0 changed since, 0 bad
    '''),
    TABLE(['You need', 'Details'], [
        ['Time', 'an afternoon'],
        ['Chapters', '[Files, Folders & Permissions](#files), [Shell Scripting in zsh](#scripting), [System, Processes & macOS Tools](#system); helpful: [Symmetric Encryption](#crypto-symmetric), [Python Data Structures](#py-data)'],
        ['Tools', '`brew install restic jq`, an external disk or a second computer'],
        ['You practise', 'reliable scripts, scheduling, encryption, testing the emergency'],
    ]),
    KIT('backup', 'The finished script with its settings and a test that plays through a whole week in a throw-away folder.', 'Backup'),
    H2('What can happen?', 'dangers'),
    P('A good backup is planned from the accident backwards. Go through the list and ask each time: would I get my photos back?'),
    TABLE(['Accident', 'What helps', 'What does not'], [
        ['Deleted the wrong folder', 'any copy that was not made a minute later', 'synchronisation such as iCloud: it deletes everywhere'],
        ['Disk dies', 'a second disk', 'a second folder on the same disk'],
        ['Fire, theft', 'a copy in another place', 'the external disk next to the computer'],
        ['Blackmail software encrypts everything it can reach', 'a copy it cannot reach or cannot change', 'a disk that is always plugged in'],
        ['A file has been broken for three months without anybody noticing', 'old states', 'a single copy that is overwritten daily'],
        ['You forgot the password', 'a sheet of paper in a safe place', 'hope'],
    ]),
    P('From this comes the old rule **3-2-1**: three copies, on two different kinds of storage, one of them somewhere else. A modern addition is a zero at the end: zero errors in the last restore test.'),
    H2('Deduplication: how can a year of states fit on one disk?', 'dedup'),
    P('`restic` cuts files into pieces, gives each piece its fingerprint as a name, and stores every piece only once. If you save the same 50 GB every day and change 20 MB, the copy grows by 20 MB. The clever part is **where** it cuts. If it cut after every million bytes, one letter inserted at the beginning would move all borders, and every piece would be new. So it cuts where the **content** says so. The program below is Python. The backup itself works without it.'),
    RUN('''
    import hashlib, random
    random.seed(3)

    def fixed(data, size=1000):
        return [data[i:i + size] for i in range(0, len(data), size)]

    def by_content(data, window=16, mask=0x3FF):
        """Cut wherever a running sum over the last 16 bytes happens to end in ten zero bits: about every 1,000 bytes."""
        pieces, start, h = [], 0, 0
        for i, byte in enumerate(data):
            h = (h * 31 + byte) % 2 ** 32
            if i >= window:
                h = (h - data[i - window] * pow(31, window, 2 ** 32)) % 2 ** 32     # what is behind the window is forgotten
            if h >> 5 & mask == 0 and i + 1 - start > 64:
                pieces.append(data[start:i + 1]); start = i + 1
        return pieces + [data[start:]]

    old = random.randbytes(200_000)
    new = old[:5000] + b"one sentence more" + old[5000:]
    for name, cut in [("every 1,000 bytes", fixed), ("by content", by_content)]:
        known = {hashlib.sha256(p).digest() for p in cut(old)}
        fresh = [p for p in cut(new) if hashlib.sha256(p).digest() not in known]
        print(f"{name:18} {len(cut(new)):3} pieces, {len(fresh):3} of them new, {sum(map(len, fresh)):>7,} bytes to store")
    '''),
    P('Seventeen new bytes. The simple method stores nearly everything again, the clever one a single piece. Everything is encrypted before it leaves your computer. So the copy may lie on a server you do not trust.'),
    H2('The first copy', 'first'),
    P('Create a long password, put it into the macOS keychain, and write it on paper. Without it nobody can read the copy, you included.'),
    SH('''
    security add-generic-password -s backup -a "$USER" -w "$(openssl rand -base64 24)"
    security find-generic-password -s backup -w                    # read it once and write it down
    export RESTIC_PASSWORD_COMMAND='security find-generic-password -s backup -w'
    restic init -r /Volumes/Backup/restic
    restic -r /Volumes/Backup/restic backup ~/Documents
    restic -r /Volumes/Backup/restic snapshots
    '''),
    P('That is a backup. What is missing is everything that makes it dependable.'),
    H2('The script', 'script'),
    SRC('backup', 'settings'),
    P('The settings are a file of their own, so that the program can be the same on all your computers. `KEEP` says what is kept: every day of the last week, one state per week for five weeks, one per month for a year, one per year for ten.'),
    SRC('backup', 'backup.zsh', 'say() {', '  return $failed', 'backup.zsh (part): saving'),
    UL('`set -eu` and `pipefail` at the top end the script at the first error instead of continuing cheerfully.',
       'If one disk is missing, the other copy is made all the same. Only then does the script report a failure.',
       '`check --read-data-subset=2%` reads a different fiftieth of the stored data each time. Disks forget, and this is how you find out in time.',
       'The time of the last success is written only if **everything** worked. The question “when did it last work?” is more useful than “was there an error?”, because a script that never starts reports no errors.'),
    EX('prbackup-ex-keep', 'Which states stay?', 'py',
       'Write `keep(days, daily, weekly, monthly)`. `days` is a list of `datetime.date`. Return the sorted list of those that are kept: the newest `daily` days, for the newest `weekly` calendar weeks that occur the latest state of each, and for the newest `monthly` months likewise. A state may be kept for several reasons.',
       '''
       def keep(days, daily, weekly, monthly):
           days, kept = sorted(set(days), reverse=True), set()
           for count, key in [(daily, lambda d: d), (weekly, lambda d: d.isocalendar()[:2]), (monthly, lambda d: (d.year, d.month))]:
               seen = set()
               for day in days:
                   if key(day) not in seen and len(seen) < count:
                       seen.add(key(day))
                       kept.add(day)
           return sorted(kept)
       ''',
       hints=['Go through the days from the newest to the oldest. The first of each week is the one to keep.', '`day.isocalendar()[:2]` is year and week number.', 'All three rules are the same loop with a different key.'],
       starter='def keep(days, daily, weekly, monthly):\n    return sorted(days)[-daily:]',
       check='''
       from datetime import date, timedelta
       D = [date(2026, 12, 22) - timedelta(n) for n in range(400)]
       k = keep(D, 7, 5, 12)
       assert D[0] in k and D[6] in k and D[7] not in k or D[7].isoweekday() == 7
       assert date(2026, 11, 30) in k and date(2026, 1, 31) in k and date(2025, 12, 31) not in k
       assert date(2026, 12, 13) in k and date(2026, 12, 12) not in k
       assert 18 <= len(k) <= 24, len(k)
       assert keep([date(2026, 1, 1)], 1, 1, 1) == [date(2026, 1, 1)] and keep([], 7, 5, 12) == []
       ''',
       why='Three simple rules, one after the other, on the same list. The union does the rest. The result keeps yesterday close at hand and last year at least roughly, and that with about twenty states instead of hundreds.'),
    H2('The test', 'test'),
    P('Now the part that nobody does. After every run the script fetches ten files chosen by chance from the copy and compares them with the originals. One extra file, the **canary**, was written a moment earlier with the current time. If it comes back, you know that this copy is from today.'),
    SRC('backup', 'backup.zsh', '    # the canary and ten files', '      fi', 'backup.zsh (part): getting back and comparing'),
    P('The three cases at the end are the interesting ones. Equal is good. Changed **since** the copy is normal, you do work with your files. But different although the original has not been touched means that one of the two is damaged. In the test for this script a file is spoilt secretly and its date is restored. The script notices.'),
    H2('Every day, by itself', 'schedule'),
    SRC('backup', 'com.example.backup.plist'),
    SH('''
    cp com.example.backup.plist ~/Library/LaunchAgents/
    launchctl bootstrap gui/$(id -u) ~/Library/LaunchAgents/com.example.backup.plist
    launchctl kickstart gui/$(id -u)/com.example.backup              # do not wait until 12:40, try it now
    tail -f ~/.config/backup/log.txt
    '''),
    CALLOUT('mac', 'Permission denied, although the script works in the terminal', 'macOS protects Documents, Pictures and external disks. Your terminal may read them, but a program started by `launchd` may not. Open System Settings, Privacy & Security, Full Disk Access, and add `/bin/zsh` (press ⌘⇧G in the dialog to type the path). That is a broad permission: any script started with zsh in the background then has it. Whoever wants to be stricter builds a small app around the script and gives the permission only to that.'),
    P('If the Mac is asleep at 12:40, `launchd` runs the job when it wakes. If it was switched off, the run is skipped. That is why there is `backup.zsh status`. Put it into your `~/.zshrc`, and every new terminal window tells you if the last success is too long ago.'),
    H2('Somewhere else', 'offsite'),
    P('The second repository belongs in another place: with a friend, in the office, at a storage provider. `restic` speaks SFTP and S3 and many more. Against blackmail software one thing helps in addition: a destination that accepts **only new** data. With `rest-server --append-only` or object lock in S3, not even you can delete old states from your computer. Whoever takes it over cannot either. The listed `backup.zsh` runs `forget --prune` on every repository, so do not point that script at an append-only repository. Run `forget` and `prune` there from a separate client that has delete access; the backup client that talks to the append-only server only adds snapshots.'),
    H2('Build it', 'build'),
    PROJECT('prbackup-project', 'A backup you have tested', 'basics', 120, ['zsh', 'restic', 'launchd', 'encryption'],
            H3('Decide'), P('Write down which folders would really hurt to lose. Look at their size with `du -sh`. Choose two destinations, one of them somewhere else.'),
            H3('Save by hand'), P('Install restic, create both repositories, save once. Put the password on paper, into an envelope, with a second person who is trustworthy.'),
            H3('Write the script'), P('Build `run` and test it with a throw-away folder. Unplug the disk while it is running and look at the message.'),
            H3('Add the test'), P('Write `test`. Then spoil an original on purpose as in the section The test, and do not give up until the script notices.'),
            H3('Schedule it'), P('Install the job. Look at the log the next day.'),
            H3('The fire drill'), P('The most important step. Take another computer, or a fresh user account, and the sheet of paper. Restore one folder without using anything from your own computer. Note how long it took and what was missing. Put a date for the next drill into your calendar, half a year from now.')),
    H2('Practice', 'practice'),
    CHECK('prbackup-check', 'Check your understanding',
          Q('Your folder is synchronised with a cloud service. Is that a backup?', [('No, deletions and damage are synchronised too', True), ('Yes, the data are in two places', False)], 'It protects against a broken disk, not against mistakes.'),
          Q('Why is “no error reported” not enough?', [('A script that never runs reports nothing', True), ('Errors are always false alarms', False)], 'So ask for the last success.'),
          Q('What does the canary prove?', [('That the copy was made today', True), ('That all files are complete', False)], 'For the rest there are the samples and `check`.'),
          Q('Why does restic cut files according to their content?', [('So that an insertion changes only one piece', True), ('So that the pieces are the same size', False)], 'You measured it: one new piece instead of nearly all.')),
    H2('Make it yours', 'yours'),
    UL('**One look**: let the script write a small HTML page with the age and size of every copy.',
       '**Databases** must not be copied while they are writing. Add `sqlite3 app.db ".backup copy.db"` before the run.',
       '**A family service**: every computer in the house saves to one machine, and that one sends you a mail if somebody is missing.'),
    H2('Key terms and what comes next', 'glossary-and-next-steps'),
    P('The [documentation of restic](https://restic.readthedocs.io/) is short and good. BorgBackup is the other well-known program of this kind. Next project: [A Game in the Browser](#pr-game).'),
]

CHAPTER = chapter('pr-backup', 'B01: A Backup You Have Tested',
                  'Encrypted copies in two places, every day by themselves, with a restore test that proves they work.', 'pr-map', 120,
                  ['Plan a backup from the accident backwards', 'Write a script that fails loudly', 'Schedule it with launchd', 'Prove that files can be restored'],
                  blocks, [('3-2-1 rule', 'three copies, two kinds of storage, one in another place'),
                           ('deduplication', 'storing equal pieces of data only once'),
                           ('snapshot (backup)', 'the state of all files at one moment'),
                           ('retention', 'the rule for which old states are kept'),
                           ('canary (backup check)', 'a small known file or value whose fate shows whether everything is in order'),
                           ('append-only', 'storage that accepts new data and does not allow old data to be changed or deleted')],
                  level='basics', part='proj', file='43p-1-01-backup.gm', section=SECTION,
                  needs=['files', 'scripting', 'system'],
                  summary=[
                      'A good backup is planned from the accident backwards. The rule 3-2-1 asks for three copies, on two kinds of storage, one of them somewhere else. A modern addition is zero errors in the last restore test.',
                      'restic stores equal pieces of data only once, so a year of states can fit on one disk.',
                      'A script that never runs reports no errors. The time of the last success is the question that counts.',
                      'After every run the script restores a canary and a sample of files and compares them with the originals.',
                      'launchd runs the job every day. A second repository belongs in another place.',
                  ])
