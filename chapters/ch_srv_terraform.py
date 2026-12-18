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
    H2('Read the dependency graph', 'graph'),
    P('''The reference to terraform_data.environment.output supplies a dependency automatically. Use depends_on only when the dependency has no expression reference, for example when a policy must exist before a service can start but its ID is not an argument. Independent graph branches can run in parallel. A dependency cycle has no valid starting point.'''),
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
    H2('Modules and delivery', 'delivery'),
    P('''A module exposes variables and outputs around a coherent set of resources. Pin module and provider versions, and commit the provider lockfile. Terraform CLI workspaces manage separate state instances for the same configuration. Strong environment isolation can also require separate accounts, backend credentials and root configurations. OpenTofu shares the configuration lineage; verify backend and provider compatibility before switching a real deployment.'''),
    P('''Run fmt and validate in CI. Tools such as TFLint and Checkov can add policy and provider checks. Run plans for authorised pull requests with a carefully scoped identity, and keep plan artifacts restricted because they can contain sensitive values. On merge, review and apply the tested configuration through a protected environment using its own deployment role.'''),
    H2('Practice', 'practice'),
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
                  blocks, [('state', 'the stored binding between a resource address and a real object'),
                           ('drift', 'an observed difference caused by a change outside configuration'),
                           ('plan', 'the tool’s proposal for changes before applying')],
                  part='srv', file='40a-terraform.gm')
