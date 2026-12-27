from lib import *
import base64, hashlib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def shipped(rel, name):
    data = (ROOT / rel).read_bytes()
    return {'name': name, 'sha': hashlib.sha256(data).hexdigest(), 'b64': base64.b64encode(data).decode()}


def lab(name, ident, title, about):
    return WIDGET(name, id=ident, title=title, about=about)


files = [
    shipped('labs/gcp/gcp-local-service.py', 'gcp-local-service.py'),
    shipped('labs/gcp/gcp-port-service.py', 'gcp-port-service.py'),
    shipped('labs/gcp/gcp-inventory.json', 'gcp-inventory.json'),
    shipped('labs/gcp/gcp-leftovers.py', 'gcp-leftovers.py'),
    shipped('labs/gcp/gcp-project-recorded.txt', 'gcp-project-recorded.txt'),
]

blocks = [
    P('[AWS](#aws) used one account and two Regions. [Cloud Computing](#cloud) already named a project-neutral account, a region and a role. This chapter uses the Google Cloud names. You do not need a Google Cloud account. The commands that run here use Google Cloud SDK 596.0.2 with no login, a local Python service, and a leftover script. A real project, a real Cloud Run deploy and a real bill stay outside this path.'),
    P('An organisation is a company. A folder is a department. A project is the room where the work and the bill sit. A service account is the badge worn by a program. Artifact Registry is the shelf of images. Cloud Run takes one image off that shelf and gives it an address. Deleting the address does not empty the shelf.'),
    P('Install the Google Cloud CLI if `gcloud --version` does not print a line that starts with `Google Cloud SDK`. The commands below keep their own configuration folder, so a login already on your Mac is left alone. A project ID must be lower case. `YOURNAME` is refused.'),
    SH('gcloud --version\nmkdir -p "$HOME/codex-gcp-config"\nexport CLOUDSDK_CONFIG="$HOME/codex-gcp-config"'),
    CODE('text', '''
Google Cloud SDK 596.0.2
bq 2.1.43
bundled-python3-unix 3.14.11
core 2026.12.23
gcloud-crc32c 1.0.2
gsutil 5.39
'''),
    P('The first line is the SDK version. The other lines are the tools bundled with that SDK.'),
    TABLE(['Google Cloud name', 'What it is', 'What this chapter shows'], [
        ['Organisation', 'The usual root, when one exists', 'A project can exist without one'],
        ['Folder', 'A department under the organisation', 'A role on a folder is inherited inside it'],
        ['Project', 'The room that holds the work and the bill', '`gcloud config set project`'],
        ['Service account', 'The badge worn by a program', 'An email address, used with no person signed in'],
        ['Zone', 'One place inside a region', 'A zonal disk attaches only in its own zone'],
        ['Cloud Run', 'A service that receives an address', 'The process reads `PORT`'],
    ], 'Google Cloud names in this chapter'),

    H2('The project, and where a project sits', 'project'),
    P('A project is required to use Google Cloud. An organisation is the usual root when one exists. It is not required for every reader. A project has a name, a project ID and a project number. The commands use the project ID.'),
    P('Create a configuration and name a project. `configurations create` printed that it created `codex-lab` and activated it. Then try `YOURNAME`. The CLI refused it. A lower-case project ID was accepted.'),
    SH('gcloud config configurations create codex-lab\ngcloud config set project YOURNAME\ngcloud config set project codex-lab-project'),
    CODE('text', '''
Created [codex-lab].
Activated [codex-lab].
ERROR: (gcloud.config.set) The project property must be set to a valid project ID, not the project name [YOURNAME]
To set your project, run:

  $ gcloud config set project PROJECT_ID

or to unset it, run:

  $ gcloud config unset project
Updated property [core/project].
'''),
    P('Creating a project in Google Cloud needs an account. This needs an account.'),
    SH('gcloud projects create codex-lab-project'),
    P('A role granted on a folder is inherited by the projects and folders in that folder. A project in another folder does not inherit that grant.'),
    P('Choose the folder that receives Viewer. The projects that inherit the role appear at once. Then answer the question.'),
    lab('gcpfolder', 'lab-gcp-folder', 'A Viewer role on one folder', 'Choose the folder that receives Viewer. The projects appear at once. Then say whether a project in another folder receives the role.'),

    H2('Organisations, folders and inherited roles', 'hierarchy'),
    P('When an organisation exists, folders sit under it and projects sit in folders or directly under the organisation. Inheritance runs downward. A Viewer role on the organisation reaches the folders and projects below it. A Viewer role on one folder reaches only what is inside that folder.'),
    P('Everyday commands use the project on the active configuration. Only one configuration is active. Create a second configuration, set its project, then activate `codex-lab` again. Look at `IS_ACTIVE` and `PROJECT`.'),
    SH('gcloud config configurations create codex-notes\ngcloud config set project codex-notes-project\ngcloud config configurations activate codex-lab\ngcloud config configurations list\ngcloud config get-value project'),
    CODE('text', '''
Created [codex-notes].
Activated [codex-notes].
Updated property [core/project].
Activated [codex-lab].
NAME         IS_ACTIVE  ACCOUNT  PROJECT              COMPUTE_DEFAULT_ZONE  COMPUTE_DEFAULT_REGION
codex-lab    True                codex-lab-project
codex-notes  False               codex-notes-project
Your active configuration is: [codex-lab]
codex-lab-project
'''),
    P('Activate a recorded configuration. The active name and its project appear at once. Then answer the question.'),
    lab('gcpconfig', 'lab-gcp-config', 'The active configuration', 'Activate a configuration. The active name and its project appear at once. Then say which project the next command uses.'),

    H2('Service accounts and the badge a program wears', 'identity'),
    P('A service account is typically used by an application or a compute workload. It is identified by an email address. A person signs in with a user account. A scheduled job that must run with no person signed in uses a service account.'),
    WIDGET('gcpbadgefig', title='A person beside a service account', about='A person signs in. A service account is the badge a program wears.'),
    P('Listing the projects on a real account needs a login. This needs an account.'),
    SH('gcloud projects list'),
    P('Choose the person or the service account. The identity the job used appears at once. Then answer the question.'),
    lab('gcpidentity', 'lab-gcp-identity', 'The identity a job used', 'Choose the person or the service account. The identity appears at once. Then say which identity fits a job with no person signed in.'),

    H2('Cloud Storage, Compute Engine and a zonal disk', 'compute'),
    P('Every Cloud Storage bucket belongs to a project. A bucket name that you create on a real account must be unique. This needs an account. Use `YOURNAME` in a name you would create.'),
    SH('gcloud storage buckets create gs://codex-YOURNAME'),
    P('Each Compute Engine instance belongs to a project. Creating one specifies the zone, the operating system and the machine type. A VM is zonal. A zonal Persistent Disk is accessible only in one zone. An instance in another zone of the same region cannot attach that disk. Creating or deleting a VM needs an account. This needs an account.'),
    SH('gcloud compute instances create shop-vm --zone us-central1-a'),
    P('Choose an instance zone. Whether the zonal disk attaches appears at once. Then answer the question.'),
    lab('gcpdisk', 'lab-gcp-disk', 'A zonal disk and an instance', 'Choose an instance. The attach result appears at once. Then say whether a disk in one zone can attach in another zone of the same region.'),
    P('Deleting an instance removes it. If auto-delete is off, the disk is preserved. A static external IP can stay reserved. Preserved disks and reserved addresses keep charging.'),
    P('Delete the VM. The names that remain appear at once. Then answer the question.'),
    lab('gcpvm', 'lab-gcp-vm', 'What a VM delete leaves', 'Delete the VM. The names that remain appear at once. Then say what still charges.'),

    H2('Artifact Registry, Cloud Run and PORT', 'run'),
    P('Artifact Registry stores container images. Reusing a tag moves the tag to the new image. Tag immutability refuses a reused tag. A push with a new tag name is accepted. A live push needs an account. This needs an account.'),
    SH('gcloud artifacts docker tags add shop-image shop-image:shop'),
    P('Turn immutability off or on, then push the same tag. Whether the tag moves appears at once. Then answer the question.'),
    lab('gcptag', 'lab-gcp-tag', 'A tag pushed twice', 'Turn immutability off or on, then push the same tag. The result appears at once. Then say what a new tag name does.'),
    P('A first Cloud Run deploy creates the service. A source deploy uses buildpacks and Cloud Build, and creates the repository `cloud-run-source-deploy` if that repository is missing. The build-worker-pools page says the source is stored in Cloud Storage. This chapter keeps the lab name `source-bucket` for that store.'),
    P('Cloud Run injects `PORT`. The default port is 8080. The ingress container must listen on `0.0.0.0` on the port requests are sent to. The local service in this chapter stays on `127.0.0.1`. It shows the `PORT` rule. It is not Cloud Run.'),
    WIDGET('gcprunfig', title='A service, its revision, its image and a trigger', about='Deleting the service address does not empty the image shelf.'),
    P('Download `gcp-local-service.py`, `gcp-port-service.py`, `gcp-inventory.json`, `gcp-leftovers.py` and `gcp-project-recorded.txt`. Start the local service with `PORT` set to 18091, then ask it for a page. In another window, start it again with `PORT` set to 18092. Each reply names the port the process read.'),
    WIDGET('wavedl', title='Google Cloud project files', about='Each download keeps its name and SHA-256.', files=files),
    SH('PORT=18091 python3 gcp-local-service.py'),
    CODE('text', '''
listening on 127.0.0.1:18091
'''),
    SH('curl -sS http://127.0.0.1:18091/'),
    CODE('text', '''
shop ready on 18091
'''),
    SH('PORT=18092 python3 gcp-local-service.py'),
    CODE('text', '''
listening on 127.0.0.1:18092
'''),
    SH('curl -sS http://127.0.0.1:18092/'),
    CODE('text', '''
shop ready on 18092
'''),
    P('A deploy needs an account. This needs an account.'),
    SH('gcloud run deploy shop --source .'),
    P('Deleting a service deletes its revisions. It does not automatically remove Artifact Registry images or Eventarc triggers. Cloud Build builds can be approved, cancelled, created, read, listed and retried. They cannot be deleted. The leftover script has no `delete-build`.'),
    P('Use the inventory and the leftover script you downloaded. Run the quickstart list, then the fullest list. The fullest list still leaves `source-build`.'),
    SH('python3 gcp-leftovers.py delete-service delete-repository\npython3 gcp-leftovers.py delete-service delete-image delete-repository delete-bucket delete-logs'),
    CODE('text', '''
left: shop-image, source-bucket, source-build, service-logs, build-logs
left: source-build
'''),
    P('Choose a delete list. The names that remain appear at once. Then answer the question.'),
    lab('gcpleftover', 'lab-gcp-leftover', 'What a delete list leaves', 'Choose a delete list. The names that remain appear at once. Then say which name a list with no build command leaves.'),

    H2('Logs, budgets and shutting down a project', 'logs'),
    P('`projects.logs.delete` deletes the entries of one log in the global `_Default` bucket. The log reappears if it receives new entries. Entries written shortly before the delete might remain. The `_Required` bucket stores Admin Activity and System Event audit logs. Those writes cannot be turned off. `_Required` cannot be deleted, and its 400-day period cannot be changed. `_Default` cannot be deleted. It keeps other log entries for 30 days unless custom retention is set. An unlocked user-defined log bucket can be deleted. A locked log bucket cannot. A bucket with a link cannot be deleted until the link is removed.'),
    P('The lab names `service-logs` and `build-logs` stand for service log entries. Clearing those entries is not the same as deleting the `_Required` or `_Default` bucket. Reading a real log bucket needs an account. This needs an account.'),
    P('Choose `_Default` or `_Required`. The retention and the delete rule appear at once. Then answer the question.'),
    lab('gcplogs', 'lab-gcp-logs', 'Two log buckets', 'Choose a log bucket. The retention appears at once. Then say whether an unlocked user-defined bucket can be deleted.'),
    P('An alerts-only budget sends mail. It does not, by itself, stop spend. Creating a budget needs an account. This needs an account.'),
    P('Shutting down a project makes it unusable at once and disconnects billing. The project stays `DELETE_REQUESTED` for 30 days. After 30 days the project and its resources are permanently deleted. Cloud Storage and Pub/Sub may delete resources sooner. A project ID cannot be reused after the project is fully deleted. The quickstart names deleting the repository and the service, and also offers deleting the whole project. Deleting the project is the cleanup that can remove a build record. The named resource cleanup cannot.'),

    H2('Stop the local service', 'stop'),
    P('Press Control-C in each service window. Then ask again. The request fails because nothing is listening.'),
    SH('curl -sS http://127.0.0.1:18091/'),
    CODE('text', '''
curl: (7) Failed to connect to 127.0.0.1 port 18091 after 0 ms: Couldn't connect to server
'''),
    P('When you finish, close the windows and unset `CLOUDSDK_CONFIG`, so the lab configuration does not stay in front of your usual one.'),
    SH('unset CLOUDSDK_CONFIG'),

    H2('Common mistakes', 'mistakes'),
    UL('Treating a folder role as a grant on every project in the organisation.',
       'Leaving the wrong configuration active and reading its project as the one you meant.',
       'Giving a scheduled job a person account and expecting it to run with no one signed in.',
       'Attaching a zonal disk to an instance in another zone of the same region.',
       'Reusing an immutable tag and expecting the tag to move.',
       'Deleting a Cloud Run service and expecting the image and the build record to disappear.',
       'Reading an alerts-only budget as a spend cap.',
       'Hard-coding one port and expecting Cloud Run to reach it.'),

    H2('Practice', 'practice'),
    EX('gcp-ex-parent', 'Parent of a name', 'py',
       'Write `parent_of(name, parents)`. `parents` is a dictionary from a name to its parent. Return the parent, or `"missing"` when the name is absent.',
       '''
def parent_of(name, parents):
    return parents.get(name, "missing")
''',
       hints=['A dictionary can answer with a default.'],
       why='A project, a folder and an organisation each have a parent, or none.',
       starter='''
def parent_of(name, parents):
    return parents[name]
''',
       check='''
assert parent_of("shop", {"shop": "sales"}) == "sales"
assert parent_of("sales", {"shop": "sales"}) == "missing"
assert parent_of("root", {}) == "missing"
'''),
    EX('gcp-ex-leftovers', 'Names a delete list leaves', 'py',
       'Write `leftovers(inventory, commands)`. `inventory` is a list of `(name, command)` pairs. `command` is the delete command for that name, or `None` when no command exists. Return the names whose command is `None` or is not in `commands`, in the original order.',
       '''
def leftovers(inventory, commands):
    done = set(commands)
    return [name for name, command in inventory if command is None or command not in done]
''',
       hints=['A name with no command stays even when every listed command was run.', 'Keep the original order.'],
       why='The fullest delete list still leaves a build record, because that record has no delete command.',
       starter='''
def leftovers(inventory, commands):
    return [name for name, command in inventory if command not in commands and command is not None]
''',
       check='''
inv = [("shop", "delete-service"), ("source-build", None), ("shop-image", "delete-image")]
assert leftovers(inv, ["delete-service"]) == ["source-build", "shop-image"]
assert leftovers(inv, ["delete-service", "delete-image"]) == ["source-build"]
assert leftovers(inv, []) == ["shop", "source-build", "shop-image"]
'''),
    EX('gcp-ex-folder', 'A project in another folder', 'think',
       'Viewer is granted on the sales folder. A new project is created in the support folder. Does that project receive this Viewer role?',
       'No. The grant is inherited only inside the folder that received it.',
       hints=['Look at the folder that received the role.'],
       why='Inheritance follows the folder that received the grant.'),
    EX('gcp-ex-config', 'The active configuration', 'think',
       'Two configurations name two projects. `codex-lab` is active. A command names no `--project`. Which project does it use?',
       'The project on the active configuration, `codex-lab-project`.',
       hints=['Only one configuration is active.'],
       why='A command with no `--project` uses the project on the active configuration.'),
    EX('gcp-ex-budget', 'An alerts-only budget', 'think',
       'A budget is set to send mail when spend reaches the amount. Does that budget, by itself, stop spend?',
       'No. An alerts-only budget sends mail and does not stop spend.',
       hints=['Read the budget sentence in the logs section.'],
       why='An alert is not a cap.'),
    EX('gcp-ex-image', 'After the service is deleted', 'think',
       'The Cloud Run service is deleted. The image is still in Artifact Registry, and the build record is still listed. Does the service delete remove those two names?',
       'No. Deleting the service deletes its revisions. The image stays, and no command deletes the build record.',
       hints=['Look at the service drawing and the leftover list.'],
       why='Deleting the address does not empty the shelf, and a build record cannot be deleted.'),
    CHECK('gcp-check', 'Google Cloud checkpoint',
          Q('A project is required to use Google Cloud. Is an organisation required for every reader?',
            [('Yes. Every reader has an organisation', False),
             ('No. An organisation is the usual root when one exists', True),
             ('Yes, because a folder cannot exist without one', False),
             ('No, and a project is optional', False)],
            'A project is required. An organisation is the usual root when one exists.'),
          Q('A Viewer role is granted on one folder. Which projects inherit it?',
            [('Every project in the organisation', False),
             ('Only the projects and folders inside that folder', True),
             ('Only projects that share the billing account', False),
             ('No project, because roles are never inherited', False)],
            'A role granted on a folder is inherited by the projects and folders in that folder.'),
          Q('Which identity is typically used by an application or a compute workload?',
            [('The root user of the organisation', False),
             ('A reserved external IP', False),
             ('A service account', True),
             ('The `_Required` log bucket', False)],
            'A service account is typically used by an application or a compute workload.'),
          Q('A zonal disk sits in `us-central1-a`. An instance sits in `us-central1-b`. Can the disk attach?',
            [('Yes, because both zones are in one region', False),
             ('Yes, if the disk is renamed', False),
             ('No. A zonal disk attaches only in its own zone', True),
             ('No, because a disk cannot attach in `us-central1`', False)],
            'A zonal Persistent Disk is accessible only in one zone.'),
          Q('Tag immutability is on. A push reuses the tag `shop`. What happens?',
            [('The tag moves to the new image', False),
             ('The push is refused', True),
             ('The repository is deleted', False),
             ('The tag is accepted under a new name', False)],
            'Tag immutability refuses a reused tag.'),
          Q('Which log bucket cannot be deleted, and keeps a 400-day period that cannot be changed?',
            [('_Default', False),
             ('_Required', True),
             ('A user-defined unlocked bucket', False),
             ('The Cloud Run revision', False)],
            '_Required cannot be deleted, and its 400-day period cannot be changed.'),
          Q('An alerts-only budget reaches its amount. What does the budget do by itself?',
            [('It stops spend', False),
             ('It deletes the project', False),
             ('It sends mail', True),
             ('It unloads the service account', False)],
            'An alerts-only budget sends mail and does not, by itself, stop spend.'),
          Q('Cloud Run sends a request to the port it chose. Where must the ingress container listen?',
            [('Only on `127.0.0.1`', False),
             ('On a port written into the image and never changed', False),
             ('On `0.0.0.0`, on the port requests are sent to', True),
             ('On the Artifact Registry port', False)],
            'The ingress container must listen on `0.0.0.0`. The local run in this chapter stays on `127.0.0.1`.')),
    PROJECT('gcp-project', 'Which port does this service use?', 'intermediate', 90,
            ['PORT', 'two ports', 'leftover names'],
            P('The question is which port this service uses, and what the fullest delete list leaves. You fix a service that ignores `PORT`, prove it on two ports, and run the leftover script. No Google Cloud account.'),
            WIDGET('wavedl', title='Google Cloud project files', about='Each download keeps its name and SHA-256.', files=files),
            H3('Question'),
            P('Write the question. Say that the local service is not Cloud Run. Say that Cloud Run listens on `0.0.0.0`, and that this local run stays on `127.0.0.1`.'),
            H3('Collect'),
            P('Download the five files. Check each SHA-256 with `shasum -a 256`. Read `gcp-port-service.py`. It listens on 8080 and ignores `PORT`. Change it so it reads `PORT` from the environment, the way `gcp-local-service.py` does. Start your fixed service with `PORT=18091`, then with `PORT=18092`. Record each reply. Offline route: read `gcp-project-recorded.txt` and say that the offline route was used. The offline record shows the service that already reads `PORT`.'),
            H3('Inspect'),
            P('Run `python3 gcp-leftovers.py` with no commands, then with `delete-service delete-repository`, then with `delete-service delete-image delete-repository delete-bucket delete-logs`. Read the names that remain.'),
            H3('Explain'),
            P('Say why a fixed port would fail when Cloud Run chooses the port and injects `PORT`. Say that `source-build` remains after the fullest list. Say what shutting down the project does.'),
            H3('Report'),
            P('The report holds the question, the two ports, the two replies from your fixed service, the leftover names, and whether you ran the files or used the offline route. Pass: the fixed service answers on both ports, the fullest list leaves `source-build`, and the report says a fixed port would miss the port Cloud Run chose.'),
            P('Stop each service with Control-C and check that the port refuses the next request.')),

    H2('See it for real', 'real'),
    P('Run the local service and the leftover script from the downloads. You do not need a Google Cloud account. Creating a project, deploying Cloud Run, or deleting a VM needs an account. Do not create an account for this chapter. If you already have an account, create no paid resource for this path. Start the service in one window. It keeps running, so run the leftover script in a second window. Then press Control-C in the service window.'),
    SH('PORT=18091 python3 gcp-local-service.py'),
    SH('python3 gcp-leftovers.py delete-service delete-image delete-repository delete-bucket delete-logs'),

    H2('Key terms and what comes next', 'glossary-and-next-steps'),
    P('Sources and captures, 26 December 2026.'),
    UL('[Resource hierarchy](https://docs.cloud.google.com/resource-manager/docs/cloud-platform-resource-hierarchy)',
       '[Delete and restore projects](https://docs.cloud.google.com/resource-manager/docs/delete-restore-projects)',
       '[Cloud Build REST](https://docs.cloud.google.com/build/docs/api/reference/rest)',
       '[Logging buckets](https://docs.cloud.google.com/logging/docs/store-log-entries)',
       '[Delete log entries](https://docs.cloud.google.com/logging/docs/reference/v2/rest/v2/projects.logs/delete)',
       '[Manage log buckets](https://docs.cloud.google.com/logging/docs/buckets)',
       '[Container contract](https://docs.cloud.google.com/run/docs/container-contract)',
       '[CLI install](https://docs.cloud.google.com/sdk/docs/install-sdk)'),
    P('Next: [Cloudflare](#cloudflare) follows a name to the edge. Review [Cloud Computing](#cloud) for the provider-neutral home.'),
]

terms = [
    ('project', 'the Google Cloud room that holds the work and the bill; a project is required'),
    ('zonal disk', 'a Persistent Disk that attaches only in its own zone'),
]

CHAPTER = chapter('gcp', 'Google Cloud',
                  'Name the project, the badge and the leftover build, then prove a service on two ports.',
                  'aws', 125,
                  ['Say that a project is required, and that a folder role stays inside that folder',
                   'Read a configuration list and name the project the next command uses',
                   'Say that a zonal disk attaches only in its own zone',
                   'Say that the fullest delete list still leaves the build record',
                   'Fix a service that ignores PORT and prove it on two ports'],
                  blocks, terms, part='srv', file='0784-gcp.gm', needs=['cloud'],
                  summary=['A project is required. A role on a folder is inherited only inside that folder.',
                           'The active configuration names the project a command uses when --project is absent.',
                           'A zonal disk attaches only in its own zone. A preserved disk and a reserved address keep charging.',
                           'The fullest delete list still leaves source-build. The local service reads PORT.'])
