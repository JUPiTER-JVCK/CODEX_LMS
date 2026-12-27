from lib import *

blocks = [
    P("[AWS](#aws) left you with a storage object, a signed read and a bucket that cannot be deleted while the object remains. [Cloud Computing](#cloud) described one storage bucket in a file, and named the commands `plan`, `apply` and `destroy`. Clicking through a web console is fine for learning and terrible for anything you need twice. This chapter shows how the tool decides what to do."),
    P("You need two configuration objects and one should refer to the other. An imperative script says which commands to run first. Terraform and OpenTofu describe the desired objects, compare them with recorded and observed state, and build a dependency graph for the work needed to reach that state. You only read the S3 file in [Cloud Computing](#cloud/iac), because it needs an account. The file in this chapter uses built-in objects and needs none."),
    CALLOUT('note', 'Read the plan before applying', 'The configuration states your intent. The plan includes effects of dependencies, provider rules and drift. A small text edit can still replace a resource.'),
    TABLE(['Input or output', 'What it records', 'Who owns it'], [
        ['Configuration', 'Resources and their desired inputs', 'The team, under review'],
        ['State', 'Bindings from resource addresses to real objects and recent attributes', 'The backend, with restricted access'],
        ['Plan', 'Proposed changes for this configuration and observation', 'The tool, reviewed before apply'],
    ]),
    H2('HCL: describe the objects', 'hcl'),
    P('''The terraform block selects a compatible tool version, provider requirements and backend. A **provider** block configures access to a service, such as AWS; the S3 file in [Cloud Computing](#cloud/iac) has one, and the file below does not, because it uses only built-in objects. A resource manages an object, while a data block reads existing information. Variables accept input, locals name expressions and outputs return selected values to consumers.'''),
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
    H2('How can a plan contain an unknown value?', 'plan-unknowns'),
    P('A builder can order two doors before the supplier assigns a serial number to either one. The design specifies how many openings exist and which door belongs in each. Serial numbers become important when the building is handed over. Planning infrastructure involves a similar distinction between knowing which objects should exist and knowing every detail those objects will eventually have.'),
    P('Look at the two service names in the configuration above. The expression `toset(["catalogue", "status"])` gives Terraform the complete set of keys before it changes anything. It can give each instance an address and compare those addresses with the bindings it already holds. An attribute such as the ID of a new object might be assigned only when the provider creates it.'),
    TABLE(['Expression on the first plan', 'What the planner can know'], [
        ['Number of distinct service names', 'Two'],
        ['Name for the catalogue instance', 'catalogue'],
        ['ID assigned to a new environment object', 'May be known only after apply'],
        ['Whether the service refers to the environment', 'Known from the expression'],
    ]),
    P('An unknown value is a placeholder for information expected later. A known `null` generally represents an absence or omission. An empty string is a specific value containing no characters. Try describing each of these to a form designer. A field waiting for an assigned number, an optional field that was omitted and a submitted blank string can require three different treatments.'),
    H3('The point where uncertainty blocks planning'),
    P('Suppose we replace the service names with a set of IDs that a provider will generate for new objects. The plan now needs those IDs to name the very instances it must compare with state. Even knowing the number of IDs may be insufficient because a set can collapse duplicates and the keys themselves determine identity.'),
    P('Use known service names as the keys of a map and put generated IDs in its values. A consumer can refer to each instance by its stable name while allowing the corresponding ID to arrive later. Each time a plan reports an unknown, ask whether the missing information determines an address or simply supplies a property of an already identified object.'),
    H2('Read the dependency graph', 'graph'),
    P('''The reference to terraform_data.environment.output supplies a dependency automatically. Use depends_on only when the dependency has no expression reference, for example when a policy must exist before a service can start but its ID is not an argument. Independent graph branches can run in parallel. A dependency cycle has no valid starting point. [Algorithms](#algorithms/graphs) is the home of ordering a graph; this section reads the graph the tool builds.'''),
    H3('Trace the arrows in main.tf'),
    ASCII('''
    var.environment → environment ─┬→ service["catalogue"] ─┐
                                   └→ service["status"] ────┴→ output
    '''),
    P('Both services need the environment output. Neither service refers to the other. On a first plan the names are already known, while some values can display as `(known after apply)`. That means an attribute still needs to be determined. It is different from a known empty string.'),
    P('In the next graph, add a dependency on the policy. The first batch already contains both policy and network, so the batch diagram can look identical. Now make the network wait for the service. Identify the path back to the starting point and remove the unnecessary edge.'),
    WIDGET('tfdag'),
    H2('State, locking and drift', 'state'),
    P('''A local terraform.tfstate commonly holds instances, provider addresses and outputs. It can include sensitive data even when CLI output marks it sensitive. Keep it out of Git. Use an access-controlled remote backend such as S3 or GCS (Google Cloud Storage) with encryption, versioning and the backend’s supported locking. A lock prevents competing state writes; it does not approve a change.'''),
    P('''Drift means observed infrastructure has changed outside this configuration. Review plan -refresh-only to see what would be recorded without changing objects. An import block maps an existing object to a managed address. A moved block records an address rename. A removed block can relinquish management without destruction when its lifecycle says destroy = false.'''),
    TABLE(['Plan symbol', 'Change', 'Review question'], [
        ['+', 'Create', 'Will quotas (the provider’s limits on how many objects you may have) and names allow it?'],
        ['~', 'Update in place', 'What happens while settings change?'],
        ['-', 'Destroy', 'Which data, users or dependencies rely on it?'],
        ['-/+', 'Destroy then create replacement', 'Can the downtime and loss of identity be accepted?'],
        ['+/-', 'Create then destroy replacement', 'Can both objects exist at once?'],
    ]),
    WIDGET('tfplan'),
    H2('Drift: read a disagreement between three records', 'drift-decisions'),
    P('A service had three workers after the last successful apply. Someone raised it to five in the service console during a busy afternoon. The configuration still says three. Open a fresh ordinary plan with access to the service. What should the tool suggest? First separate three statements that often get compressed into the word “current”.'),
    P('The configuration describes the desired count under review. The saved state records a previous understanding of the object bound to a particular address. The provider can read what the service reports now. During a normal plan with refresh enabled the observed five can become the starting point for a proposed move back to three.'),
    TABLE(['Source', 'Worker count', 'Question to ask'], [
        ['Reviewed configuration', '3', 'Is this still the intended capacity?'],
        ['Earlier state', '3', 'Which object did the last run manage?'],
        ['Fresh provider read', '5', 'Who changed the service and why?'],
    ]),
    H3('Two reasonable decisions from the same plan'),
    P('If five workers were needed only for a one-hour event, returning to three may be exactly right after the event ends. If five fixed a recurring capacity problem, returning to three could recreate an outage. Update the configuration through review and inspect a new plan if five is now the agreed target. The software can show the discrepancy. It cannot recover the operator’s reason from the number alone.'),
    P('A refresh-only plan asks a narrower question about recording observed changes in state and outputs. Applying that plan can record five while leaving the configuration at three. The next ordinary plan can still propose going back to three. Recording an observation and changing the desired count are separate decisions.'),
    P('Imagine an automatic scaler is also adjusting the worker count every minute. Two controllers now have competing ideas of what the number should be. Agree which controller owns capacity after creation. If the team deliberately delegates later changes, document the boundary and consider a narrowly scoped lifecycle rule for that attribute. Ignoring all changes would also hide unrelated differences the team still needs to see.'),
    H2('Rehearse a rename in a disposable directory', 'rename'),
    P('Save the first example as `main.tf` in a new empty folder (Terraform and Unix call it a directory) with a local backend. It contains three built-in objects, and its only outputs describe values. Inspect the initial plan. With these exact resources and no existing state it should propose three additions.'),
    SH('''
    terraform init
    terraform validate
    terraform plan
    '''),
    P('For the local rehearsal only, run `terraform apply` after reviewing the three additions. Read `terraform state list` and run another plan. The second plan should converge on zero changes. With OpenTofu, use the corresponding `tofu` commands in a separate fresh folder.'),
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
    P('''Run fmt and validate in CI. Tools such as TFLint and Checkov can add policy and provider checks: TFLint looks for mistakes the provider schema does not catch, and Checkov looks for unsafe defaults. Run plans for authorised pull requests with a carefully scoped identity, and keep plan artefacts restricted because they can contain sensitive values. On merge, review and apply the tested configuration through a protected environment using its own deployment role.'''),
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
    H2('Draw a boundary around a module', 'module-boundary'),
    P('Two teams need a catalogue service. One calls its environment “training” and the other “production”. A first attempt gives each team a copy of the same resource files. Six months later a naming rule changes. One copy gets the fix. The other keeps generating old names. A module offers a way to share that decision while leaving the environment name to each caller.'),
    P('Think of a module as a folder of configuration with a public contract. Input variables describe decisions the caller makes. Inside the folder, expressions and resources implement the shared behaviour. Outputs name the results other configurations are allowed to depend on. A caller can include two instances of the same module under different names.'),
    CODE('hcl', '''
    module "training" {
      source      = "./service"
      environment = "training"
    }

    module "production" {
      source      = "./service"
      environment = "production"
    }
    '''),
    P('This sketch assumes a neighbouring `service` folder that declares the environment input. Both instances read the same source and have distinct addresses. An internal resource named `terraform_data.environment` in the first instance would live at `module.training.terraform_data.environment`. Changing the source can affect both instances in the next plan. Sharing code and sharing an object are different commitments.'),
    P('Suppose another component needs a display name. An output called `display_name` lets the caller use `module.training.display_name` even if the module later computes the name in a different way. Returning every internal object would encourage callers to rely on implementation details. Change one of those details and the supposed local refactor spreads into several callers.'),
    P('Before creating a module, list two likely callers and mark what they genuinely need to vary. If every resource argument becomes a variable, the module may be adding a second vocabulary without making any decisions easier. A useful boundary keeps a rule together, explains the few choices that remain and exposes enough information for the next piece of the configuration to work.'),
    H2('What survives a half-finished apply?', 'partial-apply'),
    P('The plan proposes an environment and two services. Creation of the environment succeeds. The catalogue service succeeds. The status service fails because the project has reached a quota. The command exits with an error. Which objects would you expect to find if you inspected the project now?'),
    P('A graph orders work and allows independent operations to run concurrently. It does not provide one database transaction across every service involved. Earlier successful operations can remain in place when a later operation fails. Where possible Terraform records completed changes in state. The final error describes the outcome of the run as a whole. It is a poor inventory.'),
    H3('Reconstruct the last reliable observation'),
    P('Begin with the operation log. Distinguish an explicit refusal before creation from a time-out after a request was sent. In the quota case, confirm which instances the service actually lists and compare their identities with the bindings recorded by the tool. A fresh plan after the quota is resolved may show only the missing status service to create. Read it as a new proposal.'),
    P('A network break creates a harder case. The remote service might have accepted the status request while the provider never received its identifier. The next plan may propose creation because state has no binding for that address. Check the service’s activity record and the exact project before accepting another creation. If the object exists, follow the provider’s supported reconciliation or import procedure after verifying ownership.'),
    P('For a paper rehearsal, put three columns beside the dependency graph labelled proposed, confirmed by service and recorded in state. Mark the boxes after each simulated response. Interrupt the run just before recording the second service. Which boxes disagree now? Repeat with a failure before the request ever leaves the machine. Those two interruptions can print similar messages and still demand different recovery work.'),
    P('State locking reduces the risk of simultaneous writers to the same state. It cannot roll back a remote operation or prevent a different administrator from using the service console. Keep the record of what happened until the observed objects, bindings and intended configuration agree again.'),
    H2('Practice', 'practice'),
    EX('terraform-ex-keys', 'Identify changed bindings', 'py',
       'Compare two maps of address to service name. Return the sorted existing addresses whose names changed. Leave additions and removals out of this result.',
       '''
       def rebound(before, after):
           shared = before.keys() & after.keys()
           return sorted(key for key in shared if before[key] != after[key])
       ''',
       starter='def rebound(before, after):\n    return []',
       check='assert rebound({1:"b",0:"a",3:"d"}, {0:"x",1:"a",2:"b"}) == [0,1]\nassert rebound({"a":"a"},{"c":"c","a":"a"}) == []',
       hints=['`before.keys() & after.keys()` contains the addresses that exist on both sides.', 'Compare the two names for each of them and sort the result.'],
       why='Such a change looks harmless in a plan and is the dangerous one: the address stays, but something else now stands behind it. Additions and removals are at least noticed.'),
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
       ''',
       hints=['Keep a set of open dependencies for each object. An empty set means ready.', 'After each batch remove its names from all other sets.', 'If something is left and nothing is ready, there is a cycle.'],
       why='Everything in one batch can be created at the same time, which is how a plan with a hundred objects finishes in minutes. The two checks turn an endless loop into an error message that names the reason.'),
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
       ''',
       hints=['Deal with the simple cases first: equal, new, gone.', 'For the rest check whether one of the immutable fields has changed.'],
       why='The sign `-/+` is the one to look for in every plan. It means that the object is destroyed and built anew, and with a database that is the difference between a change and a loss.'),
    CHECK('terraform-check', 'Check your understanding',
          Q('What supplies an implicit dependency?', [('A resource reference', True), ('Adjacent lines', False)], 'The tool derives graph edges from expressions.'),
          Q('What does -/+ warn about?', [('Format changes', False), ('A destroy and replacement', True)], 'The old instance goes away first.'),
          Q('What can state contain?', [('Sensitive values and resource bindings', True), ('Only harmless counts', False)], 'Protect state even if terminal output masks attributes.'),
          Q('Why prefer stable keys for named instances?', [('Renumbering a list cannot move those keys', True), ('It removes the provider', False)], 'The address follows the object’s key.'),
          Q('What does refresh-only plan?', [('A state refresh', True), ('A change to make remote objects match configuration', False)], 'It reconciles recorded state with what the tool observed.')),
    PROJECT('terraform-project', 'Review a local infrastructure plan', 'intermediate', 65, ['HCL', 'graph', 'state', 'plan review'],
            H3('Build a local graph'), P('Copy the terraform_data example into a fresh folder. Draw its graph and predict which instances can be created together.'),
            H3('Inspect change and state'), P('Apply only to the local example. Change a service key and compare the plan with one that changes an input value. Record why one change affects resource addresses.'),
            H3('Write the delivery policy'), P('Describe where reviewed plans and state would be stored in a team repository. Name who can read them, who can apply and how simultaneous writes are prevented.')),
    H2('See it for real: validate and plan', 'real'),
    CMD('terraform', 'srv-cloud', 'all', 'Validate an infrastructure configuration and inspect its plan.',
        'terraform <command>', ['Use terraform init in a fresh root module. Use OpenTofu with tofu for compatible configurations.'],
        examples=[('sh', 'Validate and read a local plan', 'terraform init\nterraform fmt -check\nterraform validate\nterraform plan')]),
    P('[Terraform dependency arguments](https://developer.hashicorp.com/terraform/language/meta-arguments/depends_on) describes when an explicit dependency is appropriate.'),
    H2('Key terms and what comes next', 'glossary-and-next-steps'),
    P('Next: [Distributed Systems](#distributed) asks what happens when the machines you just described have to agree. Review [IAM](#cloud/iam) and [VPCs](#cloud/vpc) for the underlying permissions and network boundaries. Apply [GitHub workflow rules](#github/actions) to review and delivery.'),
]

CHAPTER = chapter('terraform', 'Terraform and OpenTofu: Infrastructure as Code',
                  'Model desired infrastructure, inspect the graph and read plans before applying.',
                  'aws', 90, ['Read HCL and infer dependencies', 'Recognise drift and protect state', 'Review a plan safely'],
                  blocks, [('resource address', 'the path identifying a resource or instance in a configuration'),
                           ('moved block', 'a declaration mapping an earlier address to its new location'),
                           ('state lock', 'coordination that prevents concurrent writers from updating the same state'),
                           ('state', 'the stored binding between a resource address and a real object'),
                           ('drift (infrastructure)', 'an observed difference caused by a change outside configuration'),
                           ('plan', 'the tool’s proposal for changes before applying')],
                  part='srv', file='40a-terraform.gm',
                  needs=['cloud', 'github', 'algorithms'],
                  summary=['Terraform and OpenTofu describe the desired objects, compare them with recorded and observed state, and build a dependency graph for the work.',
                           'A resource address binds a name in the configuration to one object. `for_each` keeps that binding when a list grows; `count` can rebound every later index.',
                           'A plan may contain unknown values. An unknown that decides an address blocks planning; an unknown that is only a property of an identified object can wait until apply.',
                           'State can hold secrets and never belongs in Git. Drift is a disagreement among configuration, state and what the provider reads now.',
                           'Read the plan before apply. `-/+` means destroy and replace. A half-finished apply can leave earlier objects in place.'])
