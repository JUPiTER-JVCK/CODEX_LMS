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
    H2('Review and integrate', 'review'),
    P('''The base branch is where the change would go. The head branch contains the proposed work. Open a draft while checks or review are pending. Use the Files changed view for the patch and leave line comments where the author can act on them. Push a follow-up commit after review. When changes in the base conflict, merge or rebase locally under the repository’s policy, resolve the marked hunks and rerun the affected checks.'''),
    TABLE(['Strategy', 'History after merging', 'When you might choose it'], [
        ['Merge commit', 'Preserves every branch commit and records the merge', 'The commits tell a useful sequence'],
        ['Squash and merge', 'Adds one commit for the branch’s complete patch', 'The intermediate commits were mostly revisions'],
        ['Rebase and merge', 'Replays individual commits onto the base with new identities', 'Individual commits matter and the project wants linear history'],
    ]),
    WIDGET('ghflow'),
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
    H2('Practice', 'practice'),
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
                  blocks, [('pull request', 'a proposal to integrate a head branch into a base branch'),
                           ('ruleset', 'repository rules that apply to matching branches or tags'),
                           ('workflow artifact', 'a file retained from a workflow run')],
                  level='core', part='found', file='05a-github.gm')
