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
        node: [22, 24]
    steps:
      - uses: actions/checkout@v5
      - uses: actions/setup-node@v5
        with:
          node-version: {{MATRIX}}
          cache: npm
      - run: npm ci
      - run: npm test
"""
WORKFLOW = WORKFLOW.replace('{{MATRIX}}', '$' + '{{ matrix.node }}')

blocks = [
    P("You changed a file locally and committed it. Another person is changing the same project. GitHub gives both of you a place to propose a branch, inspect the difference, discuss a particular line and run the same checks before the change joins the shared branch."),
    CALLOUT('tip', 'Start with a small change', 'Use a repository you own for the examples. A one-line change with a focused check makes it easier to see what a pull request records.'),
    TABLE(['Object', 'Question it answers', 'Starting point'], [
        ['Repository', 'Where do the commits, branches and permissions live?', 'git remote -v'],
        ['Issue', 'What problem are we deciding to solve?', 'gh issue list'],
        ['Pull request', 'What would this branch change against its base?', 'gh pr diff'],
        ['Workflow run', 'What did the checks do on this revision?', 'gh run view'],
    ]),
    H2('Repositories, forks and authentication', 'repository'),
    P('''Clone the upstream repository directly if you already have write access. Otherwise, fork it into your own namespace and clone that fork. A typical setup calls your fork origin and the original repository upstream. Fetch upstream, then update your topic branch before opening or updating the pull request.'''),
    TABLE(['Credential', 'What it is for', 'Keep it scoped'], [
        ['SSH key', 'Git over SSH', 'Keep the private key local and register only the public key'],
        ['Fine-grained personal access token', 'HTTPS Git or authorised API requests', 'Select the repositories, permissions and expiry it needs'],
        ['GITHUB_TOKEN', 'GitHub Actions jobs', 'Set job or workflow permissions explicitly'],
    ]),
    SH('git fetch upstream\ngit switch -c fix/catalogue upstream/main'),
    H3('Locate the change before publishing it'),
    P('You have corrected the title of a catalogue. A teammate reviewing GitHub still sees “Log” instead of “Journal”. There are several places the change could be waiting. Find the last place it reached before repeating a command.'),
    ASCII('''
    working tree  →  staging area  →  local branch  →  branch on GitHub
                 add              commit            push
    '''),
    SH('''
    git status --short --branch
    git diff
    git diff --cached
    git log -3 --oneline --decorate
    git branch -vv
    '''),
    TABLE(['Clue', 'Where the title lives', 'What to inspect'], [
        ['` M catalogue.md`', 'Only the working copy has this edit', 'Read the unstaged diff'],
        ['`M  catalogue.md`', 'The staged snapshot differs from HEAD', 'Read the cached diff'],
        ['`MM catalogue.md`', 'You edited again after staging', 'Compare both diffs before deciding what belongs together'],
        ['Clean and ahead by one', 'At least one local commit is ahead of the tracked tip', 'Fetch and confirm which remote and branch the pull request uses'],
    ]),
    P('The two status columns are easy to miss. Read the spaces inside the status codes as empty columns. The first compares the index with the current commit. The second compares your working file with the index. A file can contain three different titles at the same time.'),
    H3('What did the reviewer actually ask to merge?'),
    ANAT('Read a comparison from left to right', [
        ('git diff', 'Compare the contents of two snapshots.'),
        ('main', 'The base branch in this example.'),
        ('...', 'Start at a merge base shared by these branches.'),
        ('topic', 'Finish at the head of the proposed branch.'),
    ]),
    P('At commit B everyone had a grey page named Log. Later main changed grey to blue. You changed Log to Journal on your branch. Before using the comparison below, predict what a direct comparison of the two tips will say about colour.'),
    WIDGET('ghdiff'),
    P('With three dots the file view starts at B. With two dots the tips are compared directly, so the colour looks as if it went backwards. Merge main into topic in the simulation. C is now an ancestor of M, so both comparisons start at C. A clean three-dot patch can coexist with a conflict if both sides changed the same line.'),
    SH('''
    git fetch origin
    git merge-base origin/main HEAD
    git diff --stat origin/main...HEAD
    git diff origin/main...HEAD -- catalogue.md
    '''),
    CALLOUT('note', 'Three dots depend on the command', 'For `git diff` the three-dot form compares a merge base with the second tip. For `git log` it selects commits reachable from either tip but outside their common history. If your base lives in the original project, substitute `upstream/main`.'),
    H2('Review and integrate', 'review'),
    P('''The base branch is where the change would go. The head branch contains the proposed work. Open a draft while checks or review are pending. Use the Files changed view for the patch and leave line comments where the author can act on them. Push a follow-up commit after review. When changes in the base conflict, merge or rebase locally under the repository’s policy, resolve the marked hunks and rerun the affected checks.'''),
    TABLE(['Strategy', 'History after merging', 'When you might choose it'], [
        ['Merge commit', 'Preserves every branch commit and records the merge', 'The commits tell a useful sequence'],
        ['Squash and merge', 'Adds one commit for the branch’s complete patch', 'The intermediate commits were mostly revisions'],
        ['Rebase and merge', 'Replays individual commits onto the base with new identities', 'Individual commits matter and the project wants linear history'],
    ]),
    WIDGET('ghflow'),
    H3('Review a change that passes its tests'),
    P('A teammate fixed the missing title by filling in a default. The tests cover the case where the title is absent. Review the behaviour for a deliberate empty string before approving the change.'),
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
    P('During a merge into your topic branch, the top section is your checked-out version. The bottom is the incoming change. Check the issue and ask why both titles changed. If “Station journal” is the agreed result, replace the whole marked region with that line, stage just the resolved file, inspect the cached diff and run the title checks before finishing the merge.'),
    H2('Issues, ownership and rules', 'rules'),
    P('''Use labelled issues to make ownership and state visible. Issue templates collect reproducible evidence, while pull request templates prompt authors to describe behaviour, tests and rollout. CODEOWNERS requests the appropriate reviews for paths. Branch protection or rulesets can require reviews, successful checks, up-to-date branches or a particular merge method. A review request alone does not enforce approval.'''),
    FILE('.github/CODEOWNERS', '''
    * @example-org/maintainers
    /docs/ @example-org/docs
    '''),
    H2('Run the same checks on each revision', 'actions'),
    P('''A workflow in .github/workflows is triggered by an event. Jobs run on runners. Steps share their job’s workspace, while a matrix creates separate job instances. The example tests the same application twice, with the exact lockfile on both runtimes. Caches speed up repeated downloads. Artifacts preserve outputs from a particular run for inspection.'''),
    FILE('.github/workflows/check.yml', WORKFLOW, literal=True),
    P('''The pull request event can check code from a fork using read-only permissions. Repository secrets are generally withheld from those runs. A token, a secret and a cache serve different purposes. Treat code and event fields in a pull request as untrusted data. Keep privileged deployment workflows on trusted refs and reviewed environments.'''),
    WIDGET('ghactions'),
    H3('Read a run from the first failure'),
    P('Choose a pull request targeting main. Advance one batch. The matrix workers can run together, but the package job needs every prerequisite. A skipped package step may be the consequence of an earlier failure. Open the first failing job, identify the command and reproduce it with the same runtime and lockfile.'),
    SH('''
    gh pr status
    gh pr checks
    gh run list --limit 5
    '''),
    P('In a local checkout with GitHub CLI access, compare the commit shown on the run with the head revision. Some pull request workflows test a temporary merge commit. A green check on yesterday’s head cannot tell you whether today’s patch passes.'),
    P('Follow the pictures in [GitHub’s branch comparison guide](https://docs.github.com/en/pull-requests/collaborating-with-pull-requests/proposing-changes-to-your-work-with-pull-requests/about-comparing-branches-in-pull-requests). Then use [About merge methods](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/configuring-pull-request-merges/about-merge-methods-on-github) to predict which commit IDs a future reader can find on main.'),
    H2('Follow a check across two pushes', 'revisions'),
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
    H2('Practice', 'practice'),
    EX('github-ex-diff', 'Report the files in the proposed change', 'py',
       'Two dictionaries map paths to file contents at the common ancestor and the topic tip. Return a sorted list of added, changed and removed paths. A file can be empty.',
       '''
       def changed(base, topic):
           paths = base.keys() | topic.keys()
           return sorted(path for path in paths if base.get(path) != topic.get(path))
       ''',
       starter='def changed(base, topic):\n    return sorted(topic)',
       check='assert changed({"a":"", "b":"old", "c":"same"},{"b":"new","c":"same","d":""}) == ["a","b","d"]\nassert changed({},{}) == []'),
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
       check='assert root_keys("name: check\\n# comment: x\\non:\\n  push:\\njobs:\\n") == ["name", "on", "jobs"]\nassert root_keys("") == []'),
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
       '''),
    CHECK('github-check', 'Check your understanding',
          Q('Where does a pull request propose to land?', [('Head', False), ('Base', True)], 'The base receives the changes from the head.'),
          Q('Which output can you download from a completed run?', [('Artifact', True), ('Permission', False)], 'Artifacts belong to a run and can hold reports or binaries.'),
          Q('What does a matrix create?', [('Multiple job configurations', True), ('One process with all runtimes', False)], 'Each included configuration runs as its own job.'),
          Q('What enforces approval before a merge?', [('A README note', False), ('A configured ruleset', True)], 'A note communicates intent, while a rule evaluates the merge.'),
          Q('What happens to the individual commits when squashing?', [('They are replayed individually', False), ('Their combined changes become one commit', True)], 'The destination history receives the combined patch.')),
    PROJECT('github-project', 'Open and review a checked change', 'core', 45, ['Git', 'GitHub Actions', 'review'],
            H3('Make the initial change'), P('Create a topic branch in your own repository. Add a small test and this workflow. Open a draft pull request and read the diff against main.'),
            H3('Read both outcomes'), P('Run an intentionally failing assertion on the branch, inspect its job log, then fix it. Record the two run IDs and the exact change that made the check pass.'),
            H3('Practise review'), P('Ask a collaborator for a review or do a written self-review. Record which rules the repository enforces and which merge method fits the change.')),
    H2('See it for real: GitHub CLI and delivery', 'real'),
    CMD('gh', 'found-github', 'all', 'Work with GitHub repositories, pull requests, issues, runs and releases.', 'gh <command>', [
        'Run gh auth status to confirm the selected account. Give explicit repository context when a command runs outside its checkout.',
        'Use gh repo view, gh pr diff, gh issue list and gh run view to inspect work. gh release view inspects a release; gh api can query a REST resource.',
    ], examples=[('sh', 'Inspect a pull request and its checks', 'gh pr diff 12\ngh pr checks 12')]),
    P('''A semantic tag names a source revision. A release adds notes and downloadable artifacts to a tag. GitHub Pages serves documentation from a configured source or Actions deployment. Dependabot proposes dependency updates; secret scanning helps detect exposed credentials, which should be revoked even if the commit is later rewritten.'''),
    P('[Workflow syntax](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax) describes the event filters, job permissions and matrix settings.'),
    H2('Glossary and next steps', 'glossary-and-next-steps'),
    P('Return to [Thinking Like a Programmer](#thinking) for local Git. Use [Terraform](#terraform) to apply the same review pattern to infrastructure plans.'),
]

CHAPTER = chapter('github', 'GitHub: Pull Requests, Collaboration & Actions',
                  'Take a local commit through review and repeatable checks.', 'thinking', 65,
                  ['Set up a fork and identify base and head', 'Read review and merge rules', 'Trace a workflow run'],
                  blocks, [('merge base', 'a best common ancestor of two Git commits'),
                           ('head branch', 'the source branch containing a proposed change'),
                           ('job matrix', 'a set of parameter combinations used to create workflow jobs'),
                           ('pull request', 'a proposal to integrate a head branch into a base branch'),
                           ('ruleset', 'repository rules that apply to matching branches or tags'),
                           ('workflow artifact', 'a file retained from a workflow run')],
                  level='core', part='found', file='05a-github.gm')
