from lib import *

blocks = [
    P("You need two configuration objects and one should refer to the other. An imperative script says which commands to run first. Terraform and OpenTofu describe the desired objects, compare them with recorded and observed state, and build a dependency graph for the work needed to reach that state."),
    CALLOUT('note', 'Read the plan before applying', 'The configuration states your intent. The plan includes effects of dependencies, provider rules and drift. A small text edit can still replace a resource.'),
    TABLE(['Input or output', 'What it records', 'Who owns it'], [
        ['Configuration', 'Resources and their desired inputs', 'The team, under review'],
        ['State', 'Bindings from resource addresses to real objects and recent attributes', 'The backend, with restricted access'],
        ['Plan', 'Proposed changes for this configuration and observation', 'The tool, reviewed before apply'],
    ]),
    H2('Describe the objects', 'hcl'),
    P('''The terraform block selects a compatible tool version, provider requirements and backend. Provider blocks configure access to a service. A resource manages an object, while a data block reads existing information. Variables accept input, locals name expressions and outputs return selected values to consumers.'''),
    FILE('main.tf', '''
    terraform {
      required_version = ">= 1.4"
    }

    variable "environment" {
      type    = string
      default = "lab"
    }

    locals {
      services = toset(["catalogue", "status"])
    }

    resource "terraform_data" "environment" {
      input = var.environment
    }

    resource "terraform_data" "service" {
      for_each = local.services
      input = {
        name        = each.key
        environment = terraform_data.environment.output
      }
    }

    output "services" {
      value = { for name, service in terraform_data.service : name => service.output }
    }
    '''),
    P('''count identifies repeated instances by a numeric index. Inserting an item in the middle can change which object an index describes. for_each lets a stable key identify each instance. Use create_before_destroy when an overlap is feasible and prevent_destroy where replacement must be reviewed explicitly. These lifecycle settings do not remove the need to inspect the plan.'''),
    H3('Name an instance before changing it'),
    P('Each building in a campus has a postal address. A resource has an address inside the configuration too. The state binds that address to a particular object. Renaming a block or changing the key can matter even when every property of the object looks familiar.'),
    ANAT('An address in the example module', [
        ('terraform_data', 'The built-in resource type. This lab stores values without a cloud account.'),
        ('.service', 'The local name shared by instances of this block.'),
        ('["catalogue"]', 'One instance keyed by the string catalogue.'),
        ('.output', 'A reference to an attribute of this instance. This suffix is outside the instance address.'),
    ]),
    P('Take three names in the order api, db, web. Insert cache at the front. Before touching the control, list the old and new object at index one. Now repeat with names as keys.'),
    WIDGET('tfkeys'),
    P('With `count`, address one used to refer to db and now refers to api. Three existing addresses acquire different inputs and a fourth appears. With `for_each` only the new key appears. The provider schema decides whether each changed attribute updates in place or needs a replacement.'),
    RUN('''
    old = ["api", "db", "web"]
    new = ["cache", *old]
    for before, after in [(dict(enumerate(old)), dict(enumerate(new))),
                          ({k:k for k in old}, {k:k for k in new})]:
        edits = [k for k in before if k in after and before[k] != after[k]]
        added = [k for k in after if k not in before]
        print("rebound", edits, "new", added)
    ''', "rebound [0, 1, 2] new [3]\nrebound [] new ['cache']"),
    CALLOUT('tip', 'Choose a durable key', 'If the display name can change, use a durable service ID as the key and store the label as a value. A set collapses duplicate names. Map keys must be available while planning, so an ID allocated only after creation is a poor key for this run.'),
    H2('Read the dependency graph', 'graph'),
    P('''The reference to terraform_data.environment.output supplies a dependency automatically. Use depends_on only when the dependency has no expression reference, for example when a policy must exist before a service can start but its ID is not an argument. Independent graph branches can run in parallel. A dependency cycle has no valid starting point.'''),
    H3('Trace the arrows in main.tf'),
    ASCII('''
    var.environment → environment ─┬→ service["catalogue"] ─┐
                                   └→ service["status"] ────┴→ output
    '''),
    P('Both services need the environment output. Neither service refers to the other. On a first plan the names are already known, while some values can display as `(known after apply)`. That means an attribute still needs to be determined. It is different from a known empty string.'),
    P('In the next graph, add a dependency on the policy. The first batch already contains both policy and network, so the batch diagram can look identical. Now make the network wait for the service. Identify the path back to the starting point and remove the unnecessary edge.'),
    WIDGET('tfdag'),
    H2('State, locking and drift', 'state'),
    P('''A local terraform.tfstate commonly holds instances, provider addresses and outputs. It can include sensitive data even when CLI output marks it sensitive. Keep it out of Git. Use an access-controlled remote backend such as S3 or GCS with encryption, versioning and the backend’s supported locking. A lock prevents competing state writes; it does not approve a change.'''),
    P('''Drift means observed infrastructure has changed outside this configuration. Review plan -refresh-only to see what would be recorded without changing objects. An import block maps an existing object to a managed address. A moved block records an address rename. A removed block can relinquish management without destruction when its lifecycle says destroy = false.'''),
    TABLE(['Plan symbol', 'Change', 'Review question'], [
        ['+', 'Create', 'Will quotas and names allow it?'],
        ['~', 'Update in place', 'What happens while settings change?'],
        ['-', 'Destroy', 'Which data, users or dependencies rely on it?'],
        ['-/+', 'Destroy then create replacement', 'Can the downtime and loss of identity be accepted?'],
        ['+/-', 'Create then destroy replacement', 'Can both objects exist at once?'],
    ]),
    WIDGET('tfplan'),
    H2('Rehearse a rename in a disposable directory', 'rename'),
    P('Save the first example as `main.tf` in a new empty directory with a local backend. It contains three built-in objects, and its only outputs describe values. Inspect the initial plan. With these exact resources and no existing state it should propose three additions.'),
    SH('''
    terraform init
    terraform validate
    terraform plan
    '''),
    P('For the local rehearsal only, run `terraform apply` after reviewing the three additions. Read `terraform state list` and run another plan. The second plan should converge on zero changes. With OpenTofu, use the corresponding `tofu` commands in a separate fresh directory.'),
    H3('Change the name twice on paper'),
    P('Rename the resource label `service` to `endpoint` and update the output expression to refer to `terraform_data.endpoint`. Run another plan and pause. Without a move declaration the old service addresses disappear and two new endpoint addresses appear. Now save the following beside the edited file and plan again.'),
    FILE('moves.tf', '''
    moved {
      from = terraform_data.service
      to   = terraform_data.endpoint
    }
    '''),
    P('The block describes how to interpret the old bindings under the new name. Both keyed instances move with the block. With the inputs identical you should see address moves and zero objects added, changed or destroyed. An attribute change that forces replacement can still appear alongside a move. Keep the declaration for users upgrading from an older module.'),
    TABLE(['What changed?', 'What to compare', 'Question before continuing'], [
        ['Configuration only', 'Previous and proposed addresses', 'Was a move intended?'],
        ['Remote object only', 'Observed value and approved configuration', 'Should we restore the old intent or adopt the observed change?'],
        ['Both while a plan waited', 'Fresh plan, state version and reviewed revision', 'Is the earlier approval still meaningful?'],
    ]),
    P('Read the examples of moving an entire block versus one keyed instance in [Terraform refactoring](https://developer.hashicorp.com/terraform/language/modules/develop/refactoring) and [OpenTofu refactoring](https://opentofu.org/docs/language/modules/develop/refactoring/). Sketch the move needed if only `"status"` became `"health"`.'),
    H2('Modules and delivery', 'delivery'),
    P('''A module exposes variables and outputs around a coherent set of resources. Pin module and provider versions, and commit the provider lockfile. Terraform CLI workspaces manage separate state instances for the same configuration. Strong environment isolation can also require separate accounts, backend credentials and root configurations. OpenTofu shares the configuration lineage; verify backend and provider compatibility before switching a real deployment.'''),
    P('''Run fmt and validate in CI. Tools such as TFLint and Checkov can add policy and provider checks. Run plans for authorised pull requests with a carefully scoped identity, and keep plan artifacts restricted because they can contain sensitive values. On merge, review and apply the tested configuration through a protected environment using its own deployment role.'''),
    H3('Where a plan can go stale'),
    P('Two people open pull requests from the same state. The first change is applied. The second saved plan now refers to an older state version and can be rejected as stale. Generate a fresh plan, inspect its new actions and review the exact version that will run. A state lock coordinates the writers while an operation is active. It cannot reserve an earlier view of the world for the whole code review.'),
    CALLOUT('warn', 'Review the whole replacement', 'A create-first strategy needs enough quota, a distinct name and a way to switch traffic. A destroy-first strategy can leave a gap. If the target stores data, document how that data is transferred and how to verify a restore before accepting either order.'),
    H3('Estimate capacity during replacement'),
    P('You have three running workers and quota for four. A rollout replaces one worker at a time. Compare creating the new worker first with removing the old one first. Follow the intentionally simplified schedule. The two plans finish at the same count but put different demands on the service.'),
    STEP('Count live workers through one replacement',
         '''
         live = 3
         for change in [1, -1]:
             live += change
             print(live)
         ''',
         '''
         let live = 3;
         for (const change of [1, -1]) {
             live += change;
             console.log(live);
         }
         ''',
         {3: 'The first operation creates a temporary fourth instance. The second retires the old one.',
          'end': 'Back to three. Peak capacity was four.'}),
    TRY('Test a rollout against quota and minimum capacity',
        '''
        live = 3
        for change in [-1, 1]:
            live += change
            if live < 3 or live > 4:
                print("outside limits")
        print(live)
        ''',
        '''
        let live = 3;
        for (const change of [-1, 1]) {
            live += change;
            if (live < 3 || live > 4) {
                console.log("outside limits");
            }
        }
        console.log(live);
        '''),
    P('Try `[1, 1, -1, -1]` next. Two simultaneous replacements break the quota. This simulation counts allocations. A newly created worker can exist for a minute before passing a health check. A real rollout needs a readiness condition as well as a capacity calculation.'),
    H2('Practice', 'practice'),
    EX('terraform-ex-keys', 'Identify changed bindings', 'py',
       'Compare two maps of address to service name. Return the sorted existing addresses whose names changed. Leave additions and removals out of this result.',
       '''
       def rebound(before, after):
           shared = before.keys() & after.keys()
           return sorted(key for key in shared if before[key] != after[key])
       ''',
       starter='def rebound(before, after):\n    return []',
       check='assert rebound({1:"b",0:"a",3:"d"}, {0:"x",1:"a",2:"b"}) == [0,1]\nassert rebound({"a":"a"},{"c":"c","a":"a"}) == []'),
    EX('terraform-ex-dag', 'Find the parallel batches', 'py',
       'Plan a dependency graph. Return the ready objects in sorted batches. Reject missing dependencies and cycles instead of looping.',
       '''
       def batches(graph):
           pending = {name: set(deps) for name, deps in graph.items()}
           if any(not deps <= pending.keys() for deps in pending.values()):
               raise ValueError("missing dependency")
           result = []
           while pending:
               ready = sorted(name for name, deps in pending.items() if not deps)
               if not ready:
                   raise ValueError("dependency cycle")
               result.append(ready)
               for name in ready:
                   del pending[name]
               for deps in pending.values():
                   deps.difference_update(ready)
           return result
       print(batches({"catalogue": ["environment"], "status": ["environment"], "environment": []}))
       ''',
       starter='def batches(graph):\n    return [sorted(graph)]',
       check='''
       assert batches({"b": ["a"], "a": [], "c": ["a"]}) == [["a"], ["b", "c"]]
       assert batches({}) == []
       for invalid in ({"a": ["absent"]}, {"a": ["a"]}, {"a": ["b"], "b": ["a"]}):
           try:
               batches(invalid)
           except ValueError:
               continue
           raise AssertionError("invalid graph was accepted")
       '''),
    EX('terraform-ex-plan', 'Classify a proposed object change', 'py',
       'Return + for creation, - for deletion, -/+ for a changed immutable field, ~ for another change and = for the same value.',
       '''
       def change(before, after, immutable):
           if before == after:
               return "="
           if before is None:
               return "+"
           if after is None:
               return "-"
           if any(before.get(field) != after.get(field) for field in immutable):
               return "-/+"
           return "~"

       print(change({"name": "old"}, {"name": "new"}, {"name"}))
       ''',
       starter='def change(before, after, immutable):\n    return "="',
       check='''
       assert change(None, {"name":"a"}, set()) == "+"
       assert change({"name":"a"}, None, set()) == "-"
       assert change({"name":"a"}, {"name":"b"}, {"name"}) == "-/+"
       assert change({"name":"a"}, {"name":"b"}, set()) == "~"
       assert change({}, {}, set()) == "="
       '''),
    CHECK('terraform-check', 'Check your understanding',
          Q('What supplies an implicit dependency?', [('A resource reference', True), ('Adjacent lines', False)], 'The tool derives graph edges from expressions.'),
          Q('What does -/+ warn about?', [('Format changes', False), ('A destroy and replacement', True)], 'The old instance goes away first.'),
          Q('What can state contain?', [('Sensitive values and resource bindings', True), ('Only harmless counts', False)], 'Protect state even if terminal output masks attributes.'),
          Q('Why prefer stable keys for named instances?', [('Renumbering a list cannot move those keys', True), ('It removes the provider', False)], 'The address follows the object’s key.'),
          Q('What does refresh-only plan?', [('A state refresh', True), ('A change to make remote objects match configuration', False)], 'It reconciles recorded state with what the tool observed.')),
    PROJECT('terraform-project', 'Review a local infrastructure plan', 'intermediate', 65, ['HCL', 'graph', 'state', 'plan review'],
            H3('Build a local graph'), P('Copy the terraform_data example into a fresh directory. Draw its graph and predict which instances can be created together.'),
            H3('Inspect change and state'), P('Apply only to the local example. Change a service key and compare the plan with one that changes an input value. Record why one change affects resource addresses.'),
            H3('Write the delivery policy'), P('Describe where reviewed plans and state would be stored in a team repository. Name who can read them, who can apply and how simultaneous writes are prevented.')),
    H2('See it for real: validate and plan', 'real'),
    CMD('terraform', 'srv-cloud', 'all', 'Validate an infrastructure configuration and inspect its plan.',
        'terraform <command>', ['Use terraform init in a fresh root module. Use OpenTofu with tofu for compatible configurations.'],
        examples=[('sh', 'Validate and read a local plan', 'terraform init\nterraform fmt -check\nterraform validate\nterraform plan')]),
    P('[Terraform dependency arguments](https://developer.hashicorp.com/terraform/language/meta-arguments/depends_on) describes when an explicit dependency is appropriate.'),
    H2('Glossary and next steps', 'glossary-and-next-steps'),
    P('Review [Servers and Cloud](#cloud/iac) for the underlying permissions and network boundaries. Apply [GitHub workflow rules](#github/actions) to review and delivery.'),
]

CHAPTER = chapter('terraform', 'Terraform and OpenTofu: Infrastructure as Code',
                  'Model desired infrastructure, inspect the graph and read plans before applying.',
                  'cloud', 90, ['Read HCL and infer dependencies', 'Recognise drift and protect state', 'Review a plan safely'],
                  blocks, [('resource address', 'the path identifying a resource or instance in a configuration'),
                           ('moved block', 'a declaration mapping an earlier address to its new location'),
                           ('state lock', 'coordination that prevents concurrent writers from updating the same state'),
                           ('state', 'the stored binding between a resource address and a real object'),
                           ('drift', 'an observed difference caused by a change outside configuration'),
                           ('plan', 'the tool’s proposal for changes before applying')],
                  part='srv', file='40a-terraform.gm')
