PASS

Independent check of `test/forensics.py` in commit `92e7f52`. The checker did not write the change. The new file was tested on `expand/media` at `a400b52`, against the version that the branch has now.

## 1. Does the new test check everything the old one checked?

Yes. On a quiet run, both versions printed the same 231 lines in the same order: 230 checks and "all ok". A line-by-line comparison found no difference.

The same labs, 32 files, hashes and names are checked. The list of files still comes from `data/forensics`, not from the page. The checks for `book.raw` (its hash and 67108864 bytes) are the same. Both page widths, 1280 and 390 pixels, and both motion settings are the same.

Only the place of the downloads changed. The new test opens a fresh page for each group of ten files, so it opens four pages.

## 2. Is the cause right, and does the change remove it?

Yes. The cause was measured in Chromium 159 with the real buttons of the case lab.

| Clicks in one page | Downloads that arrived |
| --- | --- |
| 10 at once | 10 |
| 11 at once | 10 |
| 20 at once | 10 |
| 20, one every 95 ms | 19 (the eleventh is missing) |
| 20, one every 105 ms | 20 |
| 10 at once in each of two fresh pages | 20 |

Chromium drops every download after the tenth within one second in the same page and gives no error. The test then waits 30 seconds for a download that never starts. After a pause, the same page downloads again.

The old loop often starts 11 downloads within one second. In a separate run of only that loop, it stopped three times out of four, always at `istat-staff-roster.txt`. So speed causes the hang, not a slow machine. Other tests beside it only change the rhythm.

A fresh page has its own count, and no page now gets more than ten downloads. The limit cannot be reached. The change has no retry, no skipped file, no longer waiting time and no caught error. `finally` only closes the page, and an error still stops the test.

## 3. Does it still fail when it should?

Yes. Each fault was put into a throwaway copy of the built page, which the test opens as a file. An unchanged copy passed.

| Fault | New test |
| --- | --- |
| One wrong bit in `banners.txt` (first group) | Fails, names the file |
| One wrong bit in `kernel-version.txt` (third group) | Fails, names the file |
| One wrong bit in `windows-plugins.txt` (last file) | Fails, names the file |
| `mmls.txt` missing from the page, so no button | Fails, the click times out |
| `usnjls.txt` saved as `usnjls-2.txt` | Fails, gives both names |
| Button of `partial-check.txt` does nothing | Fails, the download times out |

The old test also failed on all six. In three of them it stopped earlier, at the download limit, and never reached the fault.

## 4. Does it hold under load?

The download fault is gone. Each version ran four times beside `links.py`, `uipolish.py` and `sound.py`, in turns. Other work on the same four-core machine raised the load to between 14 and 31.

| Round | Old | New |
| --- | --- | --- |
| 1 | 55 s, download timeout | 72 s, all downloads right, one other check failed |
| 2 | 67 s, all downloads right, one other check failed | 69 s, all downloads right, one other check failed |
| 3 | 53 s, passed | 54 s, passed |
| 4 | 52 s, download timeout | 49 s, passed |

On a quieter machine the old test took 46 s and the new one 53 s.

Over all complete runs of the test file, the old version stopped at a download in 5 of 12. The new version never did in 12, apart from the dead button planted for question 3.

The new download step also ran 118 more times on a busy machine, most of the time four at once on one processor core. Every file arrived every time.

One old run is not explained. It timed out at a download although the checker had added pauses that keep it below the limit. This happened once in 34 such runs on one crowded core. 42 further runs of the download loop with the same pauses did not repeat it. It was never seen with the new version.

## A second, older weakness that this change does not touch

Under heavy load, a different check sometimes fails: "result is on screen after Check at desktop width with no-preference motion". It failed twice with the new test and once with the old one in the table above.

To see whether the change makes it worse, both versions ran 34 times up to that check, four at a time on one processor core. It failed 9 times with the new version and 7 times with the old one, in different labs. That is no clear difference, so it is not a reason to hold this change back.

Waiting longer does not help: after 12 seconds the result still stood just below the lower edge of the screen. The smooth scroll to the result seems to be lost when the machine is very busy. This cause is not proven. It needs its own look, because `test/forensics.py` can still fail now and then on a very busy machine.
