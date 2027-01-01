from lib import *

WORKFLOW = """
name: Check the catalogue
on:
  pull_request:
    branches: [main]
  push:
    branches: [main]
permissions:
  contents: read
jobs:
  check:
    runs-on: ubuntu-latest
    strategy:
      matrix:
        node: [24, 26]
    steps:
      - uses: actions/checkout@v7
      - uses: actions/setup-node@v7
        with:
          node-version: {{MATRIX}}
          cache: npm
      - run: npm ci
      - run: npm test
"""
WORKFLOW = WORKFLOW.replace('{{MATRIX}}', '$' + '{{ matrix.node }}')

# the project github-project: a check that needs neither Node nor a network
SHELL_TEST = '''#!/bin/zsh
# test.zsh: check.zsh has no syntax errors and names the host it asked
zsh -n check.zsh || exit 1

answer=$(./check.zsh localhost)
if [[ $answer != "localhost is "* ]]; then
  print -u2 "test failed, check.zsh said: $answer"
  exit 1
fi
print "all tests passed"
'''
SHELL_WORKFLOW = '''name: Check the script
on:
  pull_request:
    branches: [main]
permissions:
  contents: read
jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v7
      - run: sudo apt-get update && sudo apt-get install -y zsh
      - run: ./test.zsh
'''

blocks = [
    P('A plan tells you where a program is going. It does not bring back the version that worked yesterday. In [zsh Fundamentals](#zsh-basics) you copied `~/.zshrc` to `~/.zshrc.bak` before you changed it, so that you could go back. One copy is enough for one change. A project changes every day, often in several places at once, and copies of files soon stop telling you what changed and why. Git keeps every version you save together with a message, so you can try things freely and go back. GitHub puts the same history where other people can see a change, discuss it line by line and check it before it joins the rest.'),
    P('The first half of this chapter needs only your Mac: you record commits, work on branches, resolve a merge conflict and exchange commits with a remote. The second half takes the same history to GitHub, with pull requests, reviews and automatic checks.'),
    *BLOCKS('github-git'),
    H2('Local or on GitHub: where does a change live?', 'places-and-pointers'),
    P("So far the remote could be a folder on your own disk. From here on it is a repository on GitHub, and other people read it."),
    P('Open a catalogue in your editor and fix a misspelt heading. Then ask a teammate to look at the repository on GitHub. They still see the old heading. Save the file, stage it and make a commit. They refresh the page. Still the old heading. Which of those actions contacted GitHub?'),
    P('Start by drawing two boxes, one for your computer and one for the shared repository. Inside your box draw the three places from [Version control with Git](#github/git): the working tree, the staging area (also called the index) and the local repository. A perfectly usable project history can exist inside that first box while the computer is offline. In the table the correction is made on a **topic branch**, a branch for one change.'),
    TABLE(['Action', 'Where the corrected title now exists'], [
        ['Save in editor', 'Working tree'],
        ['Stage the file', 'Working tree and staging area'],
        ['Commit on a topic branch', 'Also in local history'],
        ['Push the branch successfully', 'Also on that remote branch'],
        ['Merge the proposal into main', 'In the shared main history'],
    ]),
    H3('Three labels that look like the same branch'),
    P('Suppose your local `main` points at snapshot A. The label `origin/main` is also stored on your computer. It records your local knowledge of the branch named main on the remote called origin. Meanwhile the actual remote branch can advance to B while you eat lunch. Until you communicate again, neither local label needs to change.'),
    P('An ordinary `git fetch origin` under the usual clone configuration downloads the missing history and moves `origin/main`, which Git calls a **remote-tracking** branch, to B. Your checked-out files can stay exactly as you left them. This separation lets you read someone else’s work before deciding how to combine it with yours. A pull goes further by fetching and then integrating according to your settings.'),
    P('Try explaining why a teammate can see your new branch on GitHub while the repository’s front page still shows the old heading. The front page usually opens the default branch. Publishing another branch makes its commits available under another name. Someone still has to decide whether those changes belong in the default view.'),
    H2('Repositories, forks and authentication', 'repository'),
    P('GitHub adds three things around a repository, and each answers a question of its own. The commands that start with `gh` belong to GitHub’s command-line tool, which [the section on the GitHub CLI](#github/real) describes. A **pull request** proposes to bring the commits of one branch, the **head branch**, into another, the **base branch**.'),
    TABLE(['Object', 'Question it answers', 'Starting point'], [
        ['Repository', 'Where do the commits, branches and permissions live?', 'git remote -v'],
        ['Issue', 'What problem are we deciding to solve?', 'gh issue list'],
        ['Pull request', 'What would this branch change against its base?', 'gh pr diff'],
        ['Workflow run', 'What did the checks do on this revision?', 'gh run view'],
    ]),
    CALLOUT('tip', 'Start with a small change', 'Use a repository you own for the examples. A one-line change with a focused check makes it easier to see what a pull request records.'),
    P('To work on somebody else’s project, clone its repository directly if you already have write access. Otherwise make a **fork**, a copy of the repository under your own account on GitHub, and clone that. A typical setup calls your fork `origin` and the original repository `upstream`. `git remote add upstream URL` records the original.'),
    P('Fetch `upstream`, then update your topic branch before you open or update the pull request. If the branch does not exist yet, the second line here starts it from the newest `main` of the original:'),
    SH('git fetch upstream\ngit switch -c fix/catalogue upstream/main'),
    P('GitHub also has to know who is asking. An **SSH key** is a pair of files: the private key stays on your Mac, and GitHub gets the public one ([Remote Access with SSH](#ssh) explains how that proves who you are). Over HTTPS it is a token, as [the section on remotes](#github/remotes) said. Each of these has its own job:'),
    TABLE(['Credential', 'What it is for', 'Keep it scoped'], [
        ['SSH key', 'Git over SSH', 'Keep the private key local and register only the public key'],
        ['Fine-grained personal access token', 'HTTPS Git or authorised API requests', 'Select the repositories, permissions and expiry it needs'],
        ['GITHUB_TOKEN', 'GitHub Actions jobs', 'Set job or workflow permissions explicitly'],
    ]),
    H3('Locate the change before publishing it'),
    P('You have changed the title of the catalogue from “Log” to “Journal”, and GitHub still shows “Log”. Find the last place your change reached before repeating a command.'),
    SH('''
    git status --short --branch
    git diff
    git diff --cached
    git log -3 --oneline --decorate
    git branch -vv
    '''),
    P('For `git diff`, `--cached` and `--staged` are two names for the same option. The table shows what each clue means.'),
    TABLE(['Clue', 'Where the title lives', 'What to inspect'], [
        ['` M catalogue.md`', 'Only the working copy has this edit', 'Read the unstaged diff'],
        ['`M  catalogue.md`', 'The staged snapshot differs from HEAD', 'Read the staged diff'],
        ['`MM catalogue.md`', 'You edited again after staging', 'Compare both diffs before deciding what belongs together'],
        ['Clean and ahead by one', 'At least one local commit is not on the remote branch, as far as your Mac knows', 'Fetch and confirm which remote and branch the pull request uses'],
    ]),
    P('The two status columns are easy to miss. Read the spaces inside the status codes as empty columns. The first compares the staging area with the current commit. The second compares your working file with the staging area. One file can have three different titles at the same time: one in the last commit, one in the staging area and one in your working tree.'),
    H3('What did the reviewer actually ask to merge?'),
    P('A pull request does not compare the two branches as they stand today. It starts at the **merge base**, the most recent commit that both branches have in common, and shows what the proposed branch changed since then. Three dots ask Git for the same comparison:'),
    ANAT('Read a comparison from left to right', [
        ('git diff', 'Compare the contents of two snapshots.'),
        ('main', 'The base branch in this example.'),
        ('...', 'Start at a merge base shared by these branches.'),
        ('topic', 'Finish at the head of the proposed branch.'),
    ]),
    P('At commit B everyone had a grey page named Log. Later main changed grey to blue. You changed Log to Journal on your branch. Before using the comparison below, predict what a direct comparison of the two tips, the newest commits of the branches, will say about colour.'),
    WIDGET('ghdiff'),
    P('With three dots the file view starts at B. With two dots the tips are compared directly, so the colour looks as if it went backwards. Merge main into topic in the simulation. C is now an ancestor of M, so both comparisons start at C. A clean three-dot patch can coexist with a conflict if both sides changed the same line.'),
    SH('''
    git fetch origin
    git merge-base origin/main HEAD
    git diff --stat origin/main...HEAD
    git diff origin/main...HEAD -- catalogue.md
    '''),
    CALLOUT('note', 'Three dots depend on the command', 'For `git diff` the three-dot form compares a merge base with the second tip. For `git log` it selects commits reachable from either tip but outside their common history. If your base lives in the original project, substitute `upstream/main`.'),
    H3('Put a project of your own on GitHub', 'own-repository'),
    P('Create an account at github.com and turn on two-factor authentication. Then install GitHub’s command-line tool and sign in. `gh auth login` asks a few questions: choose GitHub.com, then HTTPS or SSH for how Git should connect, say yes if it offers to let Git use this sign-in, and pick the web browser to finish.'),
    SH('''
    brew install gh
    gh auth login
    gh auth status
    '''),
    P('Now go to a project folder that already has at least one commit, and create the repository from it. `git remote -v` must not list `origin` yet. In `~/lab/hello-repo` it does, and points at the folder on your disk, so rename that one first with `git remote rename origin local`. `--private` keeps the new repository to you, `--source=.` takes the folder you are in, and `--push` sends the commits of the branch you are on. Replace `journal` with a name of your own.'),
    SH('''
    gh repo create journal --private --source=. --remote=origin --push
    git remote -v
    '''),
    P('`git remote -v` now lists `origin` with your account name in the address.'),
    H2('Pull requests: review and integrate', 'review'),
    P('In a pull request the base branch is where the change would go, and the head branch contains the proposed work. Open the pull request as a draft while checks or review are pending.'),
    P('The reviewer reads the patch in the “Files changed” view and leaves comments on single lines, where the author can act on them. The author answers with a follow-up commit on the same branch.'),
    P('When changes in the base conflict with yours, merge or rebase locally, whichever the repository’s policy asks for. Resolve the marked hunks and run the affected checks again.'),
    P('GitHub knows three ways to bring an approved change in, and a repository can be set to allow only some of them:'),
    TABLE(['Strategy', 'History after merging', 'When you might choose it'], [
        ['Merge commit', 'Preserves every branch commit and records the merge', 'The commits tell a useful sequence'],
        ['Squash and merge', 'Adds one commit for the branch’s complete patch', 'The intermediate commits were mostly revisions'],
        ['Rebase and merge', 'Replays individual commits onto the base with new identities', 'Individual commits matter and the project wants linear history'],
    ]),
    P('In the lab, change the rules and the state of the pull request. It names what still blocks the merge, or says how many commits each strategy adds to `main`.'),
    WIDGET('ghflow'),
    H3('Review a change that passes its tests'),
    P('A teammate fixed the missing title by filling in a default. The tests cover the case where the title is absent. Review the behaviour for a deliberate empty string before approving the change. In JavaScript `title || "Log"` gives `"Log"` whenever `title` counts as false, and an empty text does. `title ?? "Log"` gives `"Log"` only when `title` is `undefined` or `null`.'),
    JSRUN('''
    const titles = [undefined, "", "Journal"];
    for (const title of titles) {
      console.log(JSON.stringify([title || "Log", title ?? "Log"]));
    }
    ''', '["Log","Log"]\n["Log",""]\n["Journal","Journal"]'),
    P('A useful review comment names the input, the observed result and the requirement. “An empty title means hide this heading. With `||` the page displays Log. Could we use `??` and add a test for an empty title?” If the requirement is unclear, ask which behaviour the author intended before choosing an operator.'),
    H3('Resolve an overlapping edit'),
    TEXT('''
    <<<<<<< HEAD
    title: Journal
    =======
    title: Station log
    >>>>>>> origin/main
    '''),
    P('[Resolving a merge conflict](#github/resolving-a-merge-conflict) says which side is yours and how to finish. It cannot say which title is right. Check the issue and ask why both titles changed. If “Station journal” is the agreed result, replace the whole marked region with that line, stage just the resolved file, inspect the staged diff and run the title checks before finishing the merge.'),
    H2('Merge, squash or rebase: how much history to keep', 'integration-history'),
    P('The table in [the section on pull requests](#github/review) names the three strategies. Here is what each one leaves behind. A proposed change contains three commits. The first adds a failing example, the second fixes the calculation and the third corrects a spelling mistake in a test name. The resulting files look identical under several integration strategies. Six months later, the history a maintainer sees will depend on the choice made today.'),
    P('A merge commit normally has two parents in this situation. One records the prior tip of the receiving branch and the other the tip of the proposed work. The original commits remain reachable through the second parent. Someone who follows only the first parent of every merge can see when the proposal entered main. Someone investigating the calculation can step into the branch and see how the failing example prompted the fix.'),
    P('A squash merge makes a single new commit on the receiving branch with the combined change. Reading the main history can be pleasant when one commit describes one complete feature. The intermediate states are absent from that line of ancestry. Spend time on the combined message. A title such as “Fix rounding for half-dollar prices” is more useful to a future search than “Address review comments”.'),
    H3('Why the same change can have a new identifier'),
    P('With rebase and merge on GitHub the individual changes are replayed on the receiving history. A commit records its parentage along with a snapshot and metadata. A different parent can therefore give an otherwise familiar change a different identifier. Searching only for the old identifier in main can miss incorporated work.'),
    P('Choose a strategy by imagining a later investigation. Would you want to test each intermediate commit? Is every intermediate state usable? Would you usually undo the whole feature together? For a small correction with several spelling fixes, one carefully described change may answer all three needs. For a long migration, preserving separate working stages can help someone isolate the first unexpected behaviour.'),
    H2('Semantic conflicts: when a clean merge breaks the catalogue', 'semantic-conflict'),
    P('Git stops when both sides changed the same lines. It does not stop when two changes fit together as text and contradict each other in meaning. Two people work from the same catalogue. One changes the price exporter to store whole cents so that arithmetic avoids fractional currency values. A second adds a page showing the total cost of the catalogue in dollars. Each works in a different file. Both branches pass the tests that existed when their authors started. Git combines the files cleanly. A book that costs twelve dollars now appears to cost twelve hundred.'),
    P('A text merge can combine edits to separate regions without knowing what a number means. Follow one value across the boundary. The exporter used to write 12 for twelve dollars. The new exporter writes 1200 for the same amount. The new reader prints the number and prepends a currency symbol. Both edits make sense under their authors’ assumptions. The assumptions disagree. This is a **semantic conflict**: the lines fit together and their meaning does not, so Git has nothing to report.'),
    H3('What should the reviewer ask to see?'),
    P('A useful review comment names the boundary and supplies a small example. “Our display treats price as dollars. Can we run a twelve-dollar book from this exporter through the display and check what the visitor sees?” That gives the author a reproducible question and leaves room to discuss the design.'),
    P('One repair is to name the field `price_cents` and convert it exactly once where the price is formatted for a reader. Another is to preserve the original published format and convert only inside the calculation. Decide which programs consume the files and whether yesterday’s exports must still open. Test a price of 1250 cents as well. It catches a display that discards the fifty cents during conversion.'),
    P('Write down which revision of the base branch was used in the test. If the base changes again, the evidence describes an older combination. A check run on a proposed merge can catch interactions that a check of the topic branch alone will miss. This is one practical reason a team may require an up-to-date branch or use a **merge queue**, which tests each approved change together with the newest base and the changes ahead of it before it merges them.'),
    H2('Issues, ownership and rules', 'rules'),
    P('An **issue** describes a problem or a task, and labels on it make ownership and state visible. Issue templates collect reproducible evidence, while pull request templates prompt authors to describe behaviour, tests and rollout, the way the change will reach its users.'),
    P('Asking for a review and enforcing one are two things. A file called `CODEOWNERS` says who looks after which paths, and GitHub asks those people for a review when a change touches the paths. A review request alone does not enforce approval. Branch protection or a **ruleset** can: they can require reviews, successful checks, up-to-date branches or a particular merge method. If several lines of the file match a path, only the last of them counts. So in this example the docs team is asked about the folder `docs`, and the maintainers about everything else:'),
    FILE('.github/CODEOWNERS', '''
    * @example-org/maintainers
    /docs/ @example-org/docs
    '''),
    H2('Workflow triggers: read a workflow from the event backwards', 'workflow-event'),
    P('GitHub can run the checks for you. A **workflow** is a file that says which event starts the work and what the work is. A teammate opens a pull request from `fix-title` into `main`. The checks run. They then push a second commit to `fix-title`. Another set of checks starts even though the workflow appears to be restricted to main. How did GitHub decide that this push qualified?'),
    P('The word “branch” plays two different roles in this story. For a push event the filter asks which branch received the commits. For a pull request event the branches filter asks which branch the proposal would enter. We call that destination the base branch. The branch carrying the proposed work is the head branch. A change to the head can cause GitHub to issue a pull request event describing the updated proposal.'),
    TABLE(['Action', 'Event to consider', 'Matches the filters in the next section?'], [
        ['Push to fix-title before opening a proposal', 'push to fix-title', 'No'],
        ['Open the proposal into main', 'pull request targeting main', 'Yes'],
        ['Add a commit to the open proposal', 'pull request synchronised with main as base', 'Yes'],
        ['Merge into main', 'push to main', 'Yes'],
    ]),
    P('A single action can produce several events. Read each event against its own filter. If you remove the branch restriction on pushes, an update to an open proposal can start both a push run and a pull request run. Two green marks may be answering slightly different questions because the checkouts can describe different combinations of files.'),
    P('Now suppose the same change is proposed against a maintenance branch called `release`. Which row changes first? Opening the proposal no longer matches the pull request filter. Adding a second commit does not fix the missing run. If the team expects checks on maintenance work, they need to express that expectation in the workflow and review any required check rules for that branch.'),
    P('Read the configuration in the next section once as a list of events and again as a list of jobs. The first reading tells you whether work should begin. The second tells you which environments will run that work. A missing event and a failing job leave very different evidence on the Actions page.'),
    H2('GitHub Actions: the same checks on each revision', 'actions'),
    P('GitHub’s name for this machinery is **Actions**. A workflow lives in `.github/workflows` and is written in YAML, a text format that shows by indentation what belongs to what. It contains **jobs**, and each job runs on a **runner**, the machine that carries it out. The **steps** of a job run one after another and share one workspace, the folder with the files. A **matrix** makes several separate jobs out of one description.'),
    P('The [zsh project](#github/github-project) uses a single job. It installs zsh and runs the project’s test script on each pull request targeting main.'),
    FILE('.github/workflows/check.yml', SHELL_WORKFLOW, literal=True),
    P('The next workflow tests the same application twice, on versions 24 and 26 of Node, the program that runs JavaScript outside the browser ([Node.js Fundamentals](#node) has a chapter of its own). `npm ci` installs exactly what the **lockfile** records, a list of every package with its version, so both jobs test with the same packages. `npm test` runs the tests of the project.'),
    P('Two kinds of storage are easy to mix up. A cache speeds up repeated downloads. An **artifact** preserves the output of one particular run, so that you can inspect it later.'),
    FILE('.github/workflows/check.yml', WORKFLOW, literal=True),
    P('A pull request can come from a stranger, so treat its code, and event fields such as its title, as untrusted data. The `pull_request` event can check code from a fork using read-only permissions. Repository secrets, the passwords and keys you store for your workflows, are generally withheld from those runs. A token, a secret and a cache serve different purposes: a token gives a job its permissions, a secret must stay hidden, and a cache only saves time.'),
    P('Keep workflows that deploy, and therefore hold more rights, on trusted branches and tags, and in environments where somebody has to approve the run. The event `pull_request_target` is the exception to remember: it runs with your secrets, so it must never run code from the proposal. Since version 7 `actions/checkout` refuses to fetch a fork’s code there.'),
    P('The lab follows the same Node workflow shown above: one `check` job expanded into a matrix for Node 24 and Node 26, using the same two filters.'),
    WIDGET('ghactions'),
    H3('Read a run from the first failure'),
    P('In the lab, choose a pull request targeting main and advance the batch. Both matrix jobs (`check / Node 24` and `check / Node 26`) run independently, so one can pass while the other fails on a version-specific difference. Open the failing matrix job, identify the command and reproduce it with the same runtime and lockfile. On the command line these three show the checks and the newest runs:'),
    SH('''
    gh pr status
    gh pr checks
    gh run list --limit 5
    '''),
    P('In a local checkout with GitHub CLI access, compare the commit shown on the run with the head revision. Some pull request workflows test a temporary merge commit. A green check on yesterday’s head cannot tell you whether today’s patch passes.'),
    P('Follow the pictures in [GitHub’s branch comparison guide](https://docs.github.com/en/pull-requests/collaborating-with-pull-requests/proposing-changes-to-your-work-with-pull-requests/about-comparing-branches-in-pull-requests). Then use [About merge methods](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/configuring-pull-request-merges/about-merge-methods-on-github) to predict which commit IDs a future reader can find on main.'),
    H2('Outdated checks: which commit did the green tick test?', 'revisions'),
    P('On a busy branch an older test may finish last. The newest notification can belong to the oldest change. Imagine two pushes D and E. E fails quickly and D passes a minute later. Should the green result unlock the merge?'),
    STEP('Ignore results for an earlier revision',
         '''
         head = "E"
         status = "pending"
         for event in ["E:failed", "D:passed"]:
             revision = event[0]
             if revision == head:
                 status = event[2:]
         print(status)
         ''',
         '''
         const head = "E";
         let status = "pending";
         for (const event of ["E:failed", "D:passed"]) {
             const revision = event[0];
             if (revision === head) {
                 status = event.slice(2);
             }
         }
         console.log(status);
         ''',
         {4: 'The example uses single letters in place of full commit IDs.',
          5: 'Check the identity before accepting the outcome.',
          'end': 'The passing result belongs to D. E is still failing.'}),
    P('Production checks also distinguish job names, the app reporting the status and re-runs of the same job. A merge queue can create its own candidate combining several approved changes. Check which revision and event the required workflow actually ran against.'),
    TABLE(['Symptom', 'First question'], [
        ['A required job never appeared', 'Did the workflow filter match this event and base branch?'],
        ['Only one matrix entry failed', 'Which runtime and dependency versions did that entry resolve?'],
        ['A review disappeared after a push', 'Does the ruleset dismiss stale approvals?'],
        ['Local tests pass but the merge candidate fails', 'Did another change on the base alter the same behaviour?'],
    ]),
    H2('Common mistakes', 'mistakes'),
    UL('**Committing with `git add .` without looking.** Run `git status` and `git diff --staged` every time.',
       '**Committing secrets or big binaries.** Use `.gitignore`; if a secret was pushed, rotate it, which means replacing it with a new one.',
       '**Giant commits with a message of "stuff".** One logical change per commit, a message that finishes the sentence "This commit will...".',
       '**Leaving conflict markers in a file.** Search for `<<<<<<<` before committing a resolution.',
       '**Treating `git restore file` as undoable.** It throws away uncommitted edits for good.'),
    H2('Practice', 'practice'),
    P('The exercises and the first project need only your Mac. The second project needs [a repository of your own on GitHub](#github/own-repository). Plan about 25 minutes for the first project and 45 for the second, on top of the time stated for the chapter.'),
    *BLOCKS('github-conflict'),
    EX('github-ex-diff', 'Report the files in the proposed change', 'py',
       'Two dictionaries map paths to file contents at the common ancestor and the topic tip. Return a sorted list of added, changed and removed paths. A file can be empty.',
       '''
       def changed(base, topic):
           paths = base.keys() | topic.keys()
           return sorted(path for path in paths if base.get(path) != topic.get(path))
       ''',
       starter='def changed(base, topic):\n    return sorted(topic)',
       check='assert changed({"a":"", "b":"old", "c":"same"},{"b":"new","c":"same","d":""}) == ["a","b","d"]\nassert changed({},{}) == []',
       hints=['`base.keys() | topic.keys()` gives every path that occurs on either side.', '`base.get(path)` returns `None` for a path that does not exist. That is different from `""`, an empty file.'],
       why='Added, removed and changed files are one case if a missing file is treated as `None`. A test with `if base[path]` would overlook empty files, because an empty string counts as false.'),
    EX('github-ex-workflow', 'Read a small workflow outline', 'py',
       'Extract unindented keys from this restricted example. Skip blank lines, comments and nested lines. For full YAML use a YAML parser.',
       '''
       workflow = "name: check\\non:\\n  pull_request:\\njobs:\\n  check:\\n"
       def root_keys(source):
           return [line.partition(":")[0] for line in source.splitlines()
                   if line and not line[0].isspace() and not line.startswith("#") and ":" in line]
       print(root_keys(workflow))
       ''',
       starter='def root_keys(source):\n    return []',
       check='assert root_keys("name: check\\n# comment: x\\non:\\n  push:\\njobs:\\n") == ["name", "on", "jobs"]\nassert root_keys("") == []',
       hints=['A line belongs to the top level if its first character is not a space.', '`line.partition(":")[0]` is everything before the first colon.'],
       why='This reads the outline of one simple file. Real YAML has quoted keys, several documents and references, and a parser knows them all. Use such a shortcut only for files you wrote yourself.'),
    EX('github-ex-rules', 'Evaluate a required-review rule', 'py',
       'A change is eligible when it is out of draft, has no conflicts, every required check passed and two distinct reviewers approved it.',
       '''
       def eligible(draft, conflicts, required, statuses, reviewers):
           return (not draft and not conflicts and len(set(reviewers)) >= 2
                   and all(statuses.get(check) == "success" for check in required))
       print(eligible(False, False, ["test"], {"test": "success"}, ["ada", "lee"]))
       ''',
       starter='def eligible(draft, conflicts, required, statuses, reviewers):\n    return False',
       check='''
       assert eligible(False, False, ["test"], {"test": "success"}, ["a", "b"])
       assert not eligible(True, False, ["test"], {"test": "success"}, ["a", "b"])
       assert not eligible(False, True, ["test"], {"test": "success"}, ["a", "b"])
       assert not eligible(False, False, ["test"], {}, ["a", "b"])
       assert not eligible(False, False, [], {}, ["a", "a"])
       ''',
       hints=['`set(reviewers)` counts each person once, however often they approved.', '`statuses.get(check) == "success"` is false for a check that never ran.'],
       why='The dangerous case is the check that never reported. Asking “did any check fail?” would let it pass. The rule has to ask “did every required check succeed?”.'),
    CHECK('github-check', 'Check your understanding',
          Q('Which command undoes a `git add` but keeps your edits in the file?', [],
            '`git restore --staged {{file}}` removes the file from the staging area only. Plain `git restore file` would discard the edits.',
            answers=('git restore --staged', 'git restore --staged file', 'git reset')),
          Q('What does `git pull` do?', [('Uploads local commits to the remote', False), ('Shows the difference with the remote', False), ('Fetches new commits from the remote and merges them into the current branch', True), ('Deletes the remote branch', False)],
            '`git pull` is `git fetch` followed by a merge (or a rebase with `--rebase`).'),
          Q('Where does a pull request propose to land?', [('Head', False), ('Base', True)], 'The base receives the changes from the head.'),
          Q('Which output can you download from a completed run?', [('Artifact', True), ('Permission', False)], 'Artifacts belong to a run and can hold reports or binaries.'),
          Q('What does a matrix create?', [('Multiple job configurations', True), ('One process with all runtimes', False)], 'Each included configuration runs as its own job.'),
          Q('What enforces approval before a merge?', [('A README note', False), ('A configured ruleset', True)], 'A note communicates intent, while a rule evaluates the merge.'),
          Q('What happens to the individual commits when squashing?', [('They are replayed individually', False), ('Their combined changes become one commit', True)], 'The destination history receives the combined patch.')),
    *BLOCKS('github-hello-repo'),
    PROJECT('github-project', 'Open and review a checked change', 'core', 45, ['Git', 'GitHub Actions', 'review'],
            H3('Make the initial change'), P('Use `hello-repo` from the project above. If it is not on GitHub yet, [put it there first](#github/own-repository). Look at `git status -s` first: it should print nothing. If something is left over, commit it on `main` and push, or discard it, so that it does not slip into the pull request. Then create a topic branch, `git switch -c add-check`, and add a small test. It starts `check.zsh` and looks at what it prints. Whether `localhost` answers does not matter, so the test gives the same result on every machine:'),
            FILE('test.zsh', SHELL_TEST, literal=True),
            P('Make it executable with `chmod +x test.zsh` and run it once on your Mac. Then create the folder for the workflow, `mkdir -p .github/workflows`, and in it a workflow that does the same for every pull request into `main`. The one in [GitHub Actions](#github/actions) is for a Node project; yours needs only zsh, which is not on the list of programs of GitHub’s Ubuntu runner, so the first command installs it:'),
            FILE('.github/workflows/check.yml', SHELL_WORKFLOW, literal=True),
            P('A step fails when its command ends with an exit status other than 0, and that is why the test ends with `exit 1` when something is wrong. Commit both files; `git add test.zsh .github/workflows/check.yml` stages them. Open a draft pull request and read the diff against main. To open one, push the branch with `git push -u origin add-check` and run `gh pr create --draft`. On the website, click “Compare & pull request”, select “Create Draft Pull Request” in the drop-down and then click “Draft Pull Request”.'),
            H3('Read both outcomes'), P('Make the test fail on purpose: change `localhost is ` in `test.zsh` to `localhost was `, commit and push. `gh run list` shows the runs with their IDs, and `gh run view ID --log-failed` prints the log of the step that failed. Find the line that the test printed. Then change the word back, commit and push again. Record the ID of the failed run and of the one that passed after it, and the exact change that made the check pass.'),
            H3('Practise review'), P('Ask a collaborator for a review or do a written self-review. Record which rules the repository enforces and which merge method fits the change.')),
    H2('Command reference', 'reference'),
    P('The Git cards of this chapter, in the order of its sections. They are for looking a command up, not for reading in one go.'),
    *BLOCKS('github-reference'),
    H2('See it for real: the GitHub CLI and releases', 'real'),
    P('`gh` does on the command line much of what the buttons of the website do. You installed it and signed in when you [put a project of your own on GitHub](#github/own-repository). After `gh` comes the thing to work on and then what to do with it: `gh pr diff 12` shows the patch of pull request 12, `gh issue list` the open issues and `gh run view` one run of a workflow.'),
    CMD('gh', 'found-github', 'all', 'Work with GitHub repositories, pull requests, issues, runs and releases.', 'gh <command>', [
        'Run gh auth status to confirm the selected account. Give explicit repository context when a command runs outside its checkout.',
        'Use gh repo view, gh pr diff, gh issue list and gh run view to inspect work. gh release view inspects a release; gh api can query a REST resource.',
    ], examples=[('sh', 'Inspect a pull request and its checks', 'gh pr diff 12\ngh pr checks 12')]),
    P('''A **tag** is a name for one source revision that does not move on with new commits. A semantic tag is a version number such as `v1.4.0`. A **release** adds notes and downloadable files to a tag. GitHub Pages serves documentation from a branch you configure or from an Actions deployment. Dependabot proposes updates for the packages a project depends on. Secret scanning helps to detect exposed credentials, which should be revoked even if the commit is later rewritten.'''),
    P('[Workflow syntax](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax) describes the event filters, job permissions and matrix settings.'),
    H2('Key terms and what comes next', 'glossary-and-next-steps'),
    P('Your changes now pass a review and automatic checks before they are merged. What you need next is more programs worth reviewing. Next: [Getting Started with Python](#py-start) sets up the interpreter, the editor and a clean environment for each project. Later, [Terraform](#terraform) applies the same review pattern to infrastructure plans, and the project [Ship It](#pr-ship) builds a complete release with Actions.'),
]

CHAPTER = chapter('github', 'Git and GitHub',
                  'Keep the history of your work with Git, then take a commit through review and repeatable checks on GitHub', 'thinking', 130,
                  ['Track your work in a Git repository with branches, merges and a remote', 'Resolve a merge conflict', 'Set up a fork and identify base and head', 'Read review and merge rules', 'Trace a workflow run'],
                  blocks, [('repository', 'A folder under version control, holding your files and their full history in a hidden .git directory'),
                           ('commit', 'A saved snapshot of the staged files with a message, author and pointer to its parent'),
                           ('branch (Git)', 'A movable label pointing at a commit, used to develop changes in parallel'),
                           ('merge conflict', 'A state where two branches changed the same lines and Git needs you to choose the result'),
                           ('remote', 'A named copy of the repository elsewhere, conventionally called origin'),
                           ('staging area', 'The set of changes selected with git add that the next commit will contain'),
                           ('merge base', 'a best common ancestor of two Git commits'),
                           ('head branch', 'the source branch containing a proposed change'),
                           ('job matrix', 'a set of parameter combinations used to create workflow jobs'),
                           ('pull request', 'a proposal to integrate a head branch into a base branch'),
                           ('ruleset', 'repository rules that apply to matching branches or tags'),
                           ('workflow artifact', 'a file retained from a workflow run')],
                  level='core', part='found', file='05a-github.gm',
                  needs=['files', 'scripting', 'code-dicts'],
                  summary=['A commit is a snapshot of what you staged, with a message. `git status` and `git diff --staged` show what will go into it.',
                           '`git restore --staged` takes a change out of the staging area. `git restore` throws an edit away for good.',
                           'A branch is a label on a commit. `git merge` brings two branches together, and when both changed the same lines, you decide which text is right.',
                           '`git push` sends your commits to a remote and `git pull` fetches and integrates those of others. Nothing reaches GitHub before you push.',
                           'A pull request proposes to bring a head branch into a base branch. Reviews and rules decide whether it may land, and the merge method decides which commits `main` shows afterwards.',
                           'A workflow runs the same checks for each event that matches its filters. A green tick counts only for the revision it tested.'])
