"""Lab cards for the Wave 1 chapters. Evidence is a simplified model or a labelled capture."""


def choice(label, options, empty=None):
    return {'id': label.lower().replace(' ', '-'), 'label': label, 'kind': 'choice', 'options': options, 'empty': empty or (label + ' is empty. Choose an answer, then check again.')}


def typed(label, accept, miss, wrong=()):
    return {'id': label.lower().replace(' ', '-'), 'label': label, 'kind': 'text', 'accept': list(accept), 'miss': miss, 'wrong': list(wrong), 'empty': label + ' is empty.'}


def opt(v, text, ok, msg=''):
    return {'v': v, 'text': text, 'ok': ok, 'msg': msg}


DOCKER = {
    'lab-dock-digest': dict(
        title='Name, tag and digest',
        about='The digest column is the evidence. The short labels are not real manifest hashes.',
        evidence='Asked hello:1 on arm64. Got digest D1.\nThe publisher moved the tag. The same name now gets digest D2. A warning is on screen.\nlegacy:1 is amd64 only. Its command is a script. On an arm64 host the lab marks needs emulation.',
        fields=[
            choice('What to pull after the move', [
                opt('digest', 'Pull the digest recorded before the move', True),
                opt('tag', 'Pull hello:1 again', False, 'A tag can move. Use the digest from before the move.'),
                opt('latest', 'Pull latest', False, 'latest is another tag. It can move as well.'),
            ]),
            choice('Why the tag is not enough', [
                opt('moves', 'A tag can move to a different digest', True),
                opt('label', 'The digest column is only a label and the tag is the image', False, 'The digest names the bytes. The tag does not.'),
                opt('deleted', 'The warning means the image was deleted', False, 'The moved-tag warning says the bytes behind the tag changed.'),
            ]),
            choice('legacy:1 on arm64', [
                opt('emu', 'It needs emulation, even though the command is a script', True),
                opt('script', 'A script runs natively on any host', False, 'The interpreter inside an amd64 image is amd64.'),
                opt('fail', 'The pull fails, so there is nothing to run', False, 'The lab marks needs emulation. It does not mark the pull as failed.'),
            ]),
            typed('Digest before the move', ['D1', 'd1'], 'The digest box is the label from before the move. Look at the first got column.'),
        ],
    ),
    'lab-dock-order': dict(
        title='Dockerfile order, context and base',
        about='Move the cards, then read the context size. Teaching units are not megabytes.',
        evidence='Careful result: .git and .env ignored, slim base, lock file copied before the source, exec-form start.\nContext with .env present and ignored, slim base: context 9, no secret mark, added 10.\nDistroless has no shell, so a shell-form CMD is rejected.',
        fields=[
            typed('Base', ['slim', 'python slim', 'python:3.13-slim'], 'The base box is the careful base. Look at the slim line.'),
            typed('Ignore path', ['.env', './.env', '.env*'], 'That box is the ignore list. Look at the secret mark. .env is still in the context.',
                  wrong=[{'match': ['.git'], 'msg': 'That box is the ignore list. Look at the secret mark. .env is still in the context.'}]),
            typed('Start command', ['exec', 'exec form', 'json', 'cmd ["python", "app.py"]'], 'That box is the start command. Distroless has no shell. Look at the start-command line.'),
            typed('Context size', ['9', '9 units'], 'That box is the size. These units are a model. Look at the note under the size.',
                  wrong=[{'match': ['40', '40 mb', '9 mb'], 'msg': 'That box is the size. These units are a model. Look at the note under the size.'}]),
        ],
    ),
    'lab-dock-cache': dict(
        title='Cache invalidation',
        about='The seconds are teaching weights, not a timed build.',
        evidence='Careful order, then app.py changes, no cache mount:\nFROM CACHED\nCOPY requirements CACHED\nRUN pip CACHED\nCOPY app RUN\nCMD RUN\nTeaching seconds: 1\nCareless order, same change: the install RUN is marked RUN again.',
        fields=[
            typed('Teaching seconds', ['1', '1 second', 'one'], 'That box is the time. The seconds are teaching weights. Look at the model note.',
                  wrong=[{'match': ['40', '40 seconds'], 'msg': 'That box is the time. The seconds are teaching weights. Look at the model note.'}]),
            typed('First changed step', ['copy app', 'copy app.py', 'copy the app'], 'That box is the first changed step. Look at the CACHED and RUN marks from that step onward.',
                  wrong=[{'match': ['run pip', 'cmd'], 'msg': 'That box is the first changed step. Look at the CACHED and RUN marks from that step onward.'}]),
        ],
    ),
    'lab-dock-stage': dict(
        title='Multi-stage size and platform',
        about='Sizes 52, 120 and 840 are teaching sizes. The script toggle does not clear emulation.',
        evidence='Binary only: 52. Binary and sources: 120. Whole build tree: 840.\nHost arm64, image amd64: needs emulation.\nThe image command is a Python script. The platform line still says needs emulation.',
        fields=[
            choice('What the small image left out', [
                opt('compiler', 'The compiler and the sources', True),
                opt('nothing', 'Nothing, because 52 is smaller than 840', False, 'The size is already on the card. Say what the small image left out.'),
                opt('binary', 'The binary, and it kept the compiler', False, 'The small image holds the binary. The compiler and the sources stay in the build stage.'),
            ]),
            choice('Architecture mismatch', [
                opt('emu', 'Run it under emulation. A script does not skip that', True),
                opt('script', 'A Python script skips emulation', False, 'The script toggle does not change the architecture line.'),
                opt('host', 'Rebuild the host to match the image', False, 'The host stays as it is. The image architecture is the mismatch.'),
            ]),
            typed('Small teaching size', ['52'], 'The size is already on the card. Say what the small image left out.'),
        ],
    ),
    'lab-dock-volume': dict(
        title='Volume, bind and tmpfs',
        about='After Remove, read where the row still is. There is no slowdown number.',
        evidence='A row stored on the writable layer is gone after Remove.\nA named volume still has the row.\ntmpfs loses the row.\nA bind keeps the row in the host folder, and hides files that were already at the mount path.\nMac plus bind plus a database: prefer a volume. The write crosses into the Linux virtual machine.',
        fields=[
            typed('Store that survives Remove', ['named volume', 'volume', 'named'], 'That box is the store. Look at the mount after Remove. The writable layer went with the container.',
                  wrong=[{'match': ['writable layer', 'container layer', 'tmpfs'], 'msg': 'That box is the store. Look at the mount after Remove. The writable layer went with the container.'}]),
            choice('Database files on a Mac', [
                opt('volume', 'Prefer a named volume', True),
                opt('bind', 'A bind mount is the right home', False, 'That box is the mount type. Look at the Mac note. The write crosses into the Linux virtual machine.'),
                opt('layer', 'The writable layer is enough', False, 'That box is the store. Look at the mount after Remove. The writable layer went with the container.'),
            ]),
        ],
    ),
    'lab-dock-net': dict(
        title='Names and published ports',
        about='The AirPlay line is a model of the macOS conflict, not a live port check.',
        evidence='From web, db:5432 works only when Compose DNS is on.\nFrom web, localhost:5432 is refused on loopback.\nRegistry publish 5000:5000 fails in this lab: host port 5000 is held by AirPlay.\n127.0.0.1:5001:5000 succeeds. The container still listens on 5000.',
        fields=[
            typed('Target from web', ['db:5432', 'db', 'the db service'], 'That box is the target. Inside web, localhost is web. Look at the service name.',
                  wrong=[{'match': ['localhost:5432', '127.0.0.1:5432', 'localhost'], 'msg': 'That box is the target. Inside web, localhost is web. Look at the service name.'}]),
            typed('Registry publish', ['127.0.0.1:5001:5000', '5001:5000'], 'That box is the host port. Look at the AirPlay line. Use 5001 on the Mac. The container still listens on 5000.',
                  wrong=[{'match': ['5000', '5000:5000'], 'msg': 'That box is the host port. Look at the AirPlay line. Use 5001 on the Mac. The container still listens on 5000.'}]),
        ],
    ),
    'lab-dock-compose': dict(
        title='Compose health and secrets',
        about='Health in this lab is a timer, not pg_isready.',
        evidence='db is healthy at step 3.\nShort depends_on starts web at step 2, and the first connect fails.\nservice_healthy starts web at step 4.\nInspect sketch: password in the environment, or /run/secrets/db_password.\ndocker compose down keeps the volume. docker compose down -v deletes it.',
        fields=[
            typed('depends_on', ['service_healthy', 'healthy', 'wait for health'], 'That box is depends_on. Look at the timeline. The web service started before the database was healthy.'),
            typed('Secret', ['secret', 'secret file', '/run/secrets/db_password', 'run/secrets/db_password'], 'That box is the secret. Look at the inspect sketch. The password is in the container environment.',
                  wrong=[{'match': ['environment', 'env'], 'msg': 'That box is the secret. Look at the inspect sketch. The password is in the container environment.'}]),
            choice('What down does to the volume', [
                opt('keeps', 'docker compose down keeps the volume', True),
                opt('deletes', 'docker compose down deletes the volume', False, 'Look at the volume line. down keeps it. down -v deletes it.'),
                opt('same', 'down and down -v do the same thing', False, 'Look at the volume line. down keeps it. down -v deletes it.'),
            ]),
        ],
    ),
    'lab-dock-scan': dict(
        title='Read a scan',
        about='Finding IDs in this lab are FIXTURE labels, not a live scan.',
        evidence='fat-root: two base findings, one old library, USER root, port on 0.0.0.0.\nhello:1: fewer findings, USER 10001, publish on 127.0.0.1.\nScanner versions 0.69.4, 0.69.5 and 0.69.6 are marked unsafe. v0.77.0 is the release recorded on 26 December 2026.',
        fields=[
            choice('Safe to ship', [
                opt('no', 'No. It runs as root and publishes the port on every interface', True),
                opt('count', 'Yes, because the finding count is the whole review', False, 'A scan is not a configuration review. Look at USER and the published port.'),
                opt('copy', 'Yes, if the reader copies USER root and stops', False, 'The card already shows the user. Say whether the image is safe to ship.'),
            ]),
            choice('What to check next', [
                opt('user', 'USER and the published port', True),
                opt('filter', 'Only the severity filter', False, 'The filter hides findings. It does not show who the process runs as.'),
                opt('old', 'Install 0.69.4, 0.69.5 or 0.69.6', False, 'Those three scanner versions are unsafe.'),
            ]),
            typed('Safe scanner version', ['0.77.0', 'v0.77.0'], 'Those three scanner versions are unsafe.',
                  wrong=[{'match': ['0.69.4', 'v0.69.4', '0.69.5', '0.69.6'], 'msg': 'Those three scanner versions are unsafe.'}]),
        ],
    ),
    'lab-dock-stop': dict(
        title='The stop that still waits',
        about='The scenario cards name the form. Stop results here follow the documented rule. The chapter quotes the runner timings beside this lab.',
        evidence='Shell form: the shell is PID 1.\nExec form, no SIGTERM handler: the brackets are already there, and the stop still waits.\nExec form with a handler: the program can stop without that wait.\nExec form with --init: the init receives the signal.',
        fields=[
            choice('Why labapi waits', [
                opt('pid1', 'PID 1 ignores SIGTERM unless the program handles it', True),
                opt('shell', 'Exec form still starts a shell, so the signal never arrives', False, 'Look at the scenario with exec form and no handler. The brackets are already there.'),
                opt('always', 'docker stop always waits ten seconds, even when the program handles the signal', False, 'The handler scenario is the one that can stop without that wait.'),
            ]),
            choice('What to change', [
                opt('handler', 'Add a SIGTERM handler, or run with --init', True),
                opt('brackets', 'Change only the start command to exec form', False, 'The card already names exec form. The wait is still there.'),
                opt('copy', 'Copy the scenario name and stop', False, 'The card already names the form. Say what to change.'),
            ]),
        ],
    ),
}

CLOUD = {
    'lab-cloud-patch': dict(
        title='Who patches the machine',
        about='Three model cards. Mark who patches the operating system.',
        evidence='IaaS card: you receive a machine.\nPaaS card: the provider runs the runtime.\nSaaS card: the provider runs the application.',
        fields=[
            typed('IaaS', ['you', 'the customer', 'the reader', 'i'], 'The IaaS box is wrong. In IaaS the operating system is on your side of the line. Look at the service-model table in this section.',
                  wrong=[{'match': ['provider', 'the provider', 'the cloud provider'], 'msg': 'The IaaS box is wrong. In IaaS the operating system is on your side of the line. Look at the service-model table in this section.'}]),
            typed('PaaS', ['provider', 'the provider', 'the cloud provider'], 'The PaaS box is wrong. The provider runs the runtime. Look at the PaaS row.'),
            typed('SaaS', ['provider', 'the provider', 'the cloud provider'], 'The SaaS box is wrong. For SaaS the provider runs the application and the machine under it. Look at the SaaS row of the same table.',
                  wrong=[{'match': ['you', 'the customer', 'the reader'], 'msg': 'The SaaS box is wrong. For SaaS the provider runs the application and the machine under it. Look at the SaaS row of the same table.'}]),
        ],
    ),
    'lab-cloud-addresses': dict(
        title='Usable addresses on three providers',
        about='Subnet 10.20.0.0/20 has 4,096 addresses. Some are reserved.',
        start={'provider': 'aws'},
        selects=[{'key': 'provider', 'label': 'Provider', 'options': ['aws', 'azure', 'google']}],
        evidence='AWS reserves the first four addresses and the last. Usable count is hidden until Check.\nAzure reserves five.\nGoogle Cloud reserves 10.20.0.0, 10.20.0.1, 10.20.15.254 and 10.20.15.255.',
        fields=[
            typed('AWS usable', ['4091', '4091 addresses'], 'The count box is wrong. AWS and Azure each reserve five addresses. Look at the reserved list for the provider you chose.',
                  wrong=[{'match': ['4096'], 'msg': 'The count box is wrong. 4,096 is the size of the subnet. Some addresses are reserved. Read the reserved list for the provider you chose.'},
                         {'match': ['4092'], 'msg': 'The count box is wrong. AWS and Azure each reserve five addresses. Look at the reserved list for the provider you chose.'}]),
            typed('Azure usable', ['4091', '4091 addresses'], 'The count box is wrong. AWS and Azure each reserve five addresses. Look at the reserved list for the provider you chose.',
                  wrong=[{'match': ['4096'], 'msg': 'The count box is wrong. 4,096 is the size of the subnet. Some addresses are reserved. Read the reserved list for the provider you chose.'},
                         {'match': ['4092'], 'msg': 'The count box is wrong. AWS and Azure each reserve five addresses. Look at the reserved list for the provider you chose.'}]),
            typed('Google Cloud usable', ['4092', '4092 addresses'], 'The count box is wrong. Google Cloud reserves four addresses in a primary range, not five. Look at the four addresses listed for this /20.',
                  wrong=[{'match': ['4096'], 'msg': 'The count box is wrong. 4,096 is the size of the subnet. Some addresses are reserved. Read the reserved list for the provider you chose.'},
                         {'match': ['4091'], 'msg': 'The count box is wrong. Google Cloud reserves four addresses in a primary range, not five. Look at the four addresses listed for this /20.'}]),
        ],
    ),
    'lab-cloud-deny': dict(
        title='Which firewall can deny',
        about='Add deny, then read whether the control accepts it. All three controls are stateful.',
        evidence='AWS security group: Add deny is refused. Allow rules only.\nAzure network security group: Add deny is accepted.\nGoogle Cloud VPC firewall rule: Add deny is accepted.\nA reply to an allowed request is allowed.',
        fields=[
            typed('AWS security group', ['refused', 'no', 'cannot deny', 'allow only'], 'The AWS security group box is wrong. That control stores allow rules only. Look at the AWS security-group card, then try Add deny again.'),
            typed('Azure network security group', ['accepted', 'yes', 'can deny'], 'The Azure box is wrong. A network security group rule’s action is Allow or deny. Look at the Azure card.'),
            typed('Google Cloud VPC firewall', ['accepted', 'yes', 'can deny'], 'The Google Cloud box is wrong. A VPC firewall rule can deny. Look at the Google Cloud card.'),
            typed('Stateful', ['yes', 'stateful'], 'The stateful box is wrong. These three controls remember an allowed request and allow the reply. Look at the note under the cards.'),
        ],
    ),
    'lab-cloud-zone': dict(
        title='Lose one zone',
        about='The evidence lines are the zone failure. Answer yes or no. There is no separate Fail zone button.',
        evidence='Two copies in zone A. Fail zone A: both copies disappear.\nOne copy in zone A and one in zone B. Fail zone A: one copy remains.\nA load balancer with no healthy copy cannot answer.',
        fields=[
            typed('Two copies in one zone', ['no', 'does not survive', '0 copies'], 'The placement box is wrong. Both copies sit in the zone that failed. Put one copy in the other zone, then fail a zone again.'),
            typed('One copy in each zone', ['yes', 'survives', '1 copy'], 'The answer box is wrong. One copy remains when the copies are in different zones. Look at the second evidence line.',
                  wrong=[{'match': ['no', 'does not survive'], 'msg': 'The placement box is wrong. Both copies sit in the zone that failed. Put one copy in the other zone, then fail a zone again.'}]),
        ],
    ),
    'lab-cloud-recovery': dict(
        title='Recovery point and recovery time',
        about='Labelled fixture timeline, not a provider measurement.',
        evidence='Backup at minute 0.\nBackup at minute 60.\nFailure at minute 95.\nRestore takes 40 minutes.',
        fields=[
            typed('Last backup', ['60', 'minute 60'], 'Mark the last backup on the timeline.'),
            typed('Recovery-point gap', ['35', '35 minutes', '35 min'], 'The recovery-point box is wrong. The failure minute is not the amount of data lost. Mark the last backup on the timeline, then subtract.',
                  wrong=[{'match': ['95', '40'], 'msg': 'The recovery-point box is wrong. The failure minute is not the amount of data lost. Mark the last backup on the timeline, then subtract.'}]),
            typed('Recovery time', ['40', '40 minutes', '40 min'], 'Those two boxes are swapped, or one of them is. Recovery point is the gap back to the last backup. Recovery time is how long the restore takes. Read both marks on the timeline.',
                  wrong=[{'match': ['35'], 'msg': 'Those two boxes are swapped, or one of them is. Recovery point is the gap back to the last backup. Recovery time is how long the restore takes. Read both marks on the timeline.'}]),
        ],
    ),
    'lab-cloud-scale': dict(
        title='Autoscaling changes the copy count',
        about='Teaching group: minimum 2, desired 2, maximum 4. Not a provider metric.',
        evidence='Load below the scale-out line: the group keeps 2 copies.\nLoad above the line: the group rises to 4, and not above 4.',
        fields=[
            typed('Copies below the line', ['2', 'two'], 'The copy-count box is wrong. This group’s maximum is 4. Read the maximum on the group card.'),
            typed('Copies above the line', ['4', 'four'], 'The copy-count box is wrong. This group’s maximum is 4. Read the maximum on the group card.',
                  wrong=[{'match': ['5', '1'], 'msg': 'The copy-count box is wrong. This group’s maximum is 4. Read the maximum on the group card.'}]),
        ],
    ),
    'lab-cloud-match': dict(
        title='Match the name',
        about='One idea, three provider names.',
        evidence='Idea on the card: object storage.\nThe matching table in this chapter names S3, Blob Storage and Cloud Storage.',
        fields=[
            typed('AWS', ['s3', 'amazon s3'], 'The AWS box is wrong. Cloud Storage is the Google Cloud name. Look at the object-storage row of the matching table.',
                  wrong=[{'match': ['cloud storage', 'blob storage'], 'msg': 'The AWS box is wrong. Cloud Storage is the Google Cloud name. Look at the object-storage row of the matching table.'}]),
            typed('Azure', ['blob storage', 'azure blob storage', 'blobs'], 'The three name boxes do not match. Each provider has its own name. Fill AWS, Azure and Google Cloud from the same row.'),
            typed('Google Cloud', ['cloud storage', 'google cloud storage', 'gcs'], 'The three name boxes do not match. Each provider has its own name. Fill AWS, Azure and Google Cloud from the same row.'),
        ],
    ),
    'lab-cloud-designs': dict(
        title='A different pair of designs',
        about='Design C puts both copies in one zone. Design D puts one copy in each of two zones. Check says which design still serves.',
        evidence='Design C puts both copies in one zone.\nDesign D puts one copy in each of two zones.\nFail one zone. Design D still has a copy. Design C does not.',
        fields=[
            choice('Which design still serves', [
                opt('d', 'Design D', True),
                opt('c', 'Design C, because it is cheaper', False, 'Read the zone line, then say whether a copy remains.'),
                opt('neither', 'Neither, because a load balancer cannot use two zones', False, 'Design D still has a copy in the zone that did not fail.'),
            ]),
            choice('What the cheaper design gives up', [
                opt('copy', 'It gives up the copy that would still serve. Design D costs more', True),
                opt('nothing', 'Nothing, because both designs keep a copy', False, 'Design C puts both copies in the zone that failed.'),
                opt('price', 'The monthly figure from the cost example', False, 'The choice is not a price copied from the cost example. Say which design still serves.'),
            ]),
        ],
    ),
}

DEVTOOLS = {
    'lab-devtools-consoles': dict(
        title='The same broken page in both browsers',
        about='The error lines are evidence. Safari’s own line stays NOT RUN until Gotti sends it.',
        evidence='Summary on the page: loading...\nChrome 159, 26 December 2026: TypeError: Cannot read properties of undefined (reading \'online\') at app.js:12:17.\nSafari: NOT RUN.',
        fields=[
            choice('The cause', [
                opt('loop', 'The loop reads past the last device, so list[i] is undefined and the read of online throws before the summary is written', True),
                opt('render', 'render never runs because the summary starts as loading...', False, 'The summary is written only after countOnline returns. Look at the loop bound.'),
                opt('line', 'The Chrome error line is the cause, and nothing in the loop is wrong', False, 'The error line is the evidence. The loop bound is the cause.'),
            ]),
            choice('The change', [
                opt('bound', 'Change i <= list.length to i < list.length', True),
                opt('summary', 'Change only the summary line', False, 'Changing the summary line leaves the loop as it is.'),
                opt('copy', 'Copy the error line into the change box', False, 'Copying the error line does not say what to edit.'),
            ]),
        ],
    ),
    'lab-devtools-cors': dict(
        title='The other server answered',
        about='Both URLs in this lab are HTTP. Safari’s line stays NOT RUN.',
        evidence='Page origin http://127.0.0.1:8777.\nRequest http://127.0.0.1:8778/data.json.\nThe other server answered 200 and {"ok":true}.\ncurl showed no Access-Control-Allow-Origin.\nChrome: the page catch was TypeError: Failed to fetch.',
        fields=[
            choice('Why the page failed', [
                opt('header', 'The browser hid the body because the other origin sent no Access-Control-Allow-Origin header', True),
                opt('down', 'The other server did not answer, because the page failed', False, 'The other server’s card shows 200, and this page still failed. Look at the missing header.'),
                opt('status', 'Status 200 means this page already read the JSON', False, 'Status 200 is not permission for this page to read the body.'),
            ]),
            choice('What the other server must send', [
                opt('acao', 'Access-Control-Allow-Origin naming this page’s origin', True),
                opt('again', 'The same 200 and {"ok":true} again', False, 'The other server already sent that body. The page still could not read it.'),
                opt('mixed', 'A mixed-content warning', False, 'Both URLs in this lab are HTTP. Look at the missing CORS header.'),
            ]),
        ],
    ),
    'lab-devtools-edit': dict(
        title='The edit disappears',
        about='The heading card is the evidence.',
        evidence='Heading before the edit: Router status.\nHeading after the edit: Lab router.\nAfter Reload the heading is Router status again. The file on the server did not change.',
        fields=[
            typed('Before reload', ['lab router'], 'The before-reload box is wrong. The heading card still shows the edit.'),
            typed('After reload', ['router status', 'gone', 'the original heading'], 'The after-reload box is wrong. Reload puts the original heading back.'),
            typed('The file', ['the file did not change', 'unchanged'], 'The file box is wrong. The edit lived in the page, not in the file.'),
        ],
    ),
    'lab-devtools-summary': dict(
        title='Why the summary stays loading',
        about='Count the devices. Do not copy a line that is already the answer you were asked to find.',
        evidence='Devices in app.js: four.\nWhen i is 4, list[i] is undefined.\nThe summary stays loading... until the loop is exclusive.',
        fields=[
            typed('List length', ['4'], 'The length box is wrong. Count the devices in app.js.'),
            typed('list[i] when i is 4', ['undefined'], 'The list[i] box is wrong. When i is 4 the list has no item 4.'),
            typed('Summary after the throw', ['loading...'], 'The summary box is wrong. The throw happens before render writes the summary.'),
            typed('Summary after the exclusive loop', ['3 of 4 online', '3 of 4'], 'Changing only the summary line leaves the loop as it is.'),
        ],
    ),
    'lab-devtools-cache': dict(
        title='First load and revalidation',
        about='The two rows are evidence.',
        evidence='First row: 200 text/javascript 675\nSecond row: 304 0',
        fields=[
            choice('What the second response means', [
                opt('reval', 'A revalidation. The browser can use the copy it already has, and a 304 sends no body', True),
                opt('fail', 'The file failed, because the second size is 0', False, 'A 304 is not a failed download. Read the second row.'),
                opt('again', 'The server sent the whole file again', False, 'The second row has no body. The browser already had the file.'),
            ]),
            choice('Did the file fail', [
                opt('no', 'No', True),
                opt('status', 'Yes, because the status is not 200', False, 'The status is 304. Say what that means for the download.'),
                opt('console', 'Yes, because the Console is empty', False, 'An empty Console does not mean the download failed.'),
            ]),
        ],
    ),
    'lab-devtools-har': dict(
        title='What the HAR leaves out',
        about='A sanitised export note. Headed Chrome export was not run for this chapter.',
        evidence='Chrome’s Network reference says a default sanitised HAR excludes Cookie, Set-Cookie and Authorization.\nThe export can still hold URLs and bodies.',
        fields=[
            choice('What to do next', [
                opt('hold', 'Do not publish the HAR until the URLs and bodies have been checked', True),
                opt('publish', 'Publish it, because Cookie, Set-Cookie and Authorization are already gone', False, 'A sanitised HAR is still not safe to publish.'),
                opt('copy', 'Copy the three header names and stop', False, 'Copying the three header names does not say whether the file is safe to share.'),
            ]),
            choice('Why the header list is not enough', [
                opt('bodies', 'The export can still hold URLs, bodies and other secrets', True),
                opt('empty', 'The sanitised export holds no page data', False, 'Leaving cookies and Authorization out is not a publish check.'),
                opt('status', 'A HAR is only a status list', False, 'The export can still hold bodies. Look at what the sanitised note leaves in.'),
            ]),
        ],
    ),
    'lab-devtools-cookie': dict(
        title='The cookie the script cannot read',
        about='This lab uses the teaching rule already in the chapter. A live HttpOnly set was not newly captured.',
        evidence='document.cookie shows session=lab.\nThe cookie list in Application or Storage also shows sid, marked HttpOnly.',
        fields=[
            typed('What document.cookie shows', ['session=lab', 'session', 'the readable cookie'], 'The document.cookie box is wrong. That string shows only cookies scripts can read.'),
            typed('What the cookie list shows', ['both', 'session and sid', 'httponly', 'sid'], 'The cookie-list box is wrong. Application or Storage lists the HttpOnly cookie as well.'),
        ],
    ),
    'lab-devtools-stores': dict(
        title='Three stores, two browsers',
        about='Chrome’s panel is Application. Safari’s tab is Storage. Safari storage stays NOT RUN.',
        evidence='Page line: indexedDB pi | cache cached-app\nChrome registered scope http://127.0.0.1:8790/\nIndexedDB held pi under router. Cache lab-cache held cached-app.\nSafari: NOT RUN.',
        fields=[
            choice('Where pi is stored', [
                opt('idb', 'IndexedDB, not Local Storage', True),
                opt('local', 'Local Storage, because the page line mentions storage', False, 'Open IndexedDB, not Local Storage.'),
                opt('cache', 'Only in the cache named on the page line', False, 'The cache holds cached-app. pi is the database value.'),
            ]),
            choice('What to do next', [
                opt('unreg', 'Unregister the worker, because a leftover worker can serve an old file', True),
                opt('leave', 'Leave the worker, because the check is finished', False, 'Remove the test service worker after the check.'),
                opt('local', 'Clear Local Storage and leave the worker', False, 'The leftover worker is the thing that can serve an old file.'),
            ]),
        ],
    ),
    'lab-devtools-longtask': dict(
        title='Find the long task',
        about='Chrome’s observer line is a capture. Safari’s brief recording is labelled and is not proof that Safari has no long tasks. Gotti’s Safari result stays NOT RUN.',
        evidence='The page blocks for about 80 ms.\nChrome 159: long tasks ms: 80.\nSafari 26.6.2 brief recording, 25 December 2026: no long task reported.\nBook Safari recheck: NOT RUN.',
        fields=[
            typed('Duration', ['80', '80 ms', 'long tasks ms: 80'], 'The duration box is wrong. The observer card shows 80.'),
            choice('Is 80 over the long-task line', [
                opt('over', 'Yes. 80 is over 50', True),
                opt('under', 'No. 80 ms is under the line', False, 'The 50 ms box is wrong. 80 is over 50.'),
                opt('safari', 'The labelled Safari line proves there was no long task', False, 'The Safari box is wrong. Use the labelled Safari recording, and do not treat a missing observer report as a short loop.'),
            ]),
        ],
    ),
}

HDMI = {
    'lab-hdmi-limit': dict(
        title='Which limit is the narrowest',
        about='The payload is labelled as the payload, not as the cable rate.',
        evidence='Asked mode: 4K60 at 8-bit 4:4:4. TMDS rate 17.82 Gbit/s.\nVisible-pixel payload 11.944 Gbit/s.\nCable: High Speed, up to 10.2 Gbit/s.\nTelevision: constructed dump maximum TMDS clock 300 MHz.\n300 MHz × 30 bits = 9.0 Gbit/s.',
        fields=[
            choice('Narrowest limit', [
                opt('tv', 'The television', True),
                opt('cable', 'The cable', False, 'The cable stops at 10.2 Gbit/s. The television stops at 9.0 Gbit/s. Both refuse 17.82.'),
                opt('both', 'Both, because both refuse 17.82', False, 'Both refuse the mode. The narrowest limit is the lower one.'),
            ]),
            typed('Converted television rate', ['9.0', '9.0 gbit/s', '9 gbit/s'], 'The television box is a clock, not a cable rating. Multiply 300 MHz by 30 bits.',
                  wrong=[{'match': ['11.944', '300', '17.82'], 'msg': 'The payload box is the visible pixels only. Look at the TMDS rate, which uses the totals and the encoding.'}]),
        ],
    ),
    'lab-hdmi-panel': dict(
        title='LCD or OLED',
        about='Use a word from the card. LCD: backlight. OLED black pixel: switched off, OLED, or pixel.',
        evidence='LCD card: a backlight and a shutter. A black pixel still depends on the backlight. Switching the backlight off darkens the panel.\nOLED card: pixels emit. A black pixel can be switched off. There is no backlight to switch.',
        fields=[
            typed('LCD light', ['lcd', 'backlight'], 'The LCD box is the shutter. Look at the backlight card.',
                  wrong=[{'match': ['led', 'oled'], 'msg': 'The panel box is the pixel, not the marketing name. Look at whether a backlight is still required.'}]),
            typed('OLED black pixel', ['oled', 'emissive', 'switched off', 'yes', 'pixel', 'emits', 'emit'], 'The OLED box is the pixel that can be switched off. Look at the OLED card.'),
        ],
    ),
    'lab-hdmi-chroma': dict(
        title='Chroma changes the rate',
        about='The lab stays at 8-bit rates.',
        evidence='4:4:4 card: pixel clock 594 MHz, TMDS rate 17.82 Gbit/s.\n4:2:0 card: CTA-861 halves the pixel rate.\nSupplied dump: VIC 97 is listed only in the YCbCr 4:2:0 video data block.',
        fields=[
            typed('4:2:0 pixel clock', ['297', '297 mhz'], 'The pixel-clock box is the rate after the CTA-861 half. Look at half of 594 MHz.',
                  wrong=[{'match': ['594'], 'msg': 'The pixel-clock box is the rate after the CTA-861 half. Look at half of 594 MHz.'}]),
            typed('4:2:0 TMDS rate', ['8.91', '8.91 gbit/s'], 'That box is the visible-pixel payload. Look at the TMDS rate.',
                  wrong=[{'match': ['11.944', '17.82'], 'msg': 'That box is the visible-pixel payload. Look at the TMDS rate.'}]),
            typed('Where VIC 97 is listed', ['420', '4:2:0', 'ycbcr 4:2:0'], 'The list box is the block that names VIC 97. Look at the YCbCr 4:2:0 video data block, not the ordinary video data block.'),
        ],
    ),
    'lab-hdmi-rate': dict(
        title='Why 4K60 needs 18 Gbit/s',
        about='The payload stays on screen, labelled as the visible pixels.',
        evidence='Visible frame 3840 × 2160.\nTotals 4400 × 2250.\nRefresh 60 Hz, then 30 Hz.\nPayload 11.944 Gbit/s, labelled as the visible pixels.\nTMDS stops at 18 Gbit/s. 4K120 is not a TMDS mode.',
        fields=[
            typed('Pixel clock at 60 Hz', ['594000000', '594 000 000', '594 mhz'], 'The totals box is 4400 × 2250. Look at the blanking outside the visible frame.',
                  wrong=[{'match': ['11.944', '11.94'], 'msg': 'The rate box is the TMDS rate. Look at the totals, then at 24-bit colour and 8b/10b encoding.'}]),
            typed('TMDS rate at 60 Hz', ['17.82', '17.82 gbit/s'], 'The rate box is the TMDS rate. Look at the totals, then at 24-bit colour and 8b/10b encoding.'),
            typed('TMDS rate at 30 Hz', ['8.91', '8.91 gbit/s'], 'The rate box is the TMDS rate. Look at the totals, then at 24-bit colour and 8b/10b encoding.'),
        ],
    ),
    'lab-hdmi-cable': dict(
        title='Read the cable name and the version limit',
        about='4K120 shows an FRL figure, not a TMDS rate.',
        evidence='High Speed: up to 10.2 Gbit/s, including 4K at 30 Hz.\nPremium High Speed: up to 18 Gbit/s, including 4K60.\nUltra High Speed: up to 48 Gbit/s.\n4K120 8-bit FRL figure: 32.076 Gbit/s.\nA version number is not a feature list.',
        fields=[
            typed('Cable for 4K60 at 17.82', ['premium high speed', 'premium high speed hdmi cable'], 'The cable box is the rating. Look at the High Speed card, which stops at 10.2 Gbit/s.',
                  wrong=[{'match': ['high speed', 'hdmi 2.1'], 'msg': 'The version box is not a feature list. Look at the cable name and at the features the product lists.'}]),
            choice('What 32.076 is', [
                opt('frl', 'An FRL figure', True),
                opt('tmds', 'A TMDS rate', False, 'The 4K120 box is an FRL figure. Look at the label on that rate.'),
                opt('payload', 'The visible-pixel payload', False, 'The 4K120 box is an FRL figure. Look at the label on that rate.'),
            ]),
        ],
    ),
    'lab-hdmi-edid': dict(
        title='Decode the constructed dump',
        about='Constructed for this book. Maker ZXQ is invented. No serial number. Decoded lines stay beside the lab; this check asks what the bytes mean.',
        evidence='Project dump: 256 bytes. Base checksum byte 0x36. Extension checksum byte 0x77.\nPreferred timing 3840x2160 at 30 Hz, pixel clock 297 MHz.\nOrdinary list starts with VIC 95. VIC 97 is only in the YCbCr 4:2:0 block. VIC 118 is absent. No HDMI Forum block.\nMaximum TMDS clock 300 MHz. HDR names SMPTE ST2084 and Hybrid Log-Gamma.',
        fields=[
            choice('What a zero remainder means', [
                opt('sum', 'The sum of the 128 bytes, including the checksum byte, is 0 modulo 256', True),
                opt('equal', 'The checksum byte must equal the sum of the other 127 bytes, and the checksum byte is left out of the sum', False, 'The sum box is the sum of all 128 bytes, including the checksum byte.'),
                opt('mode', 'A zero remainder means the dump supports 4K120', False, 'The remainder checks the bytes. It does not list a mode.'),
            ]),
            typed('Base checksum byte', ['0x36', '36', '36h'], 'The checksum box is the named block. Look at byte 127 for the base block, and at the last byte of the dump for the extension.'),
            typed('Extension checksum byte', ['0x77', '77', '77h'], 'The checksum box is the named block. Look at byte 127 for the base block, and at the last byte of the dump for the extension.'),
            typed('Preferred size', ['3840x2160', '3840 × 2160'], 'Look at the preferred timing on the constructed dump.'),
            typed('Preferred refresh', ['30', '30 hz'], 'Look at the preferred timing on the constructed dump.'),
            typed('VIC 97 list', ['97'], 'The VIC 97 box is the 4:2:0 list. Look at the YCbCr 4:2:0 video data block.'),
        ],
    ),
    'lab-hdmi-range': dict(
        title='The range is not a mode list',
        about='The range line is on the constructed project dump.',
        evidence='Display range: 24-120 Hz.\nVideo lists: VIC 95, VIC 1, VIC 16, and VIC 97 only as 4:2:0. VIC 118 is not in those lists.\nHDR block names a transfer function.',
        fields=[
            choice('Does 24-120 Hz mean 4K120', [
                opt('no', 'No. The range is not a mode list, and VIC 118 is absent', True),
                opt('range', 'Yes, because the range includes 120 Hz', False, 'The range box is not a mode list. Look for VIC 118 in the video data blocks.'),
                opt('hdr', 'Yes, because the HDR block names a transfer function', False, 'The HDR box is a transfer function. Look at the video lists for 4K120.'),
            ]),
        ],
    ),
    'lab-hdmi-return': dict(
        title='Picture, control and return audio',
        about='The eARC cable note stays visible.',
        evidence='One cable can carry the picture, CEC commands, and return audio.\nCEC is optional.\nARC sends television audio upstream.\neARC is not defined to be backwards compatible with ARC.\nBoth Ultra cables are designed for eARC. A Standard or High Speed cable with Ethernet is not certified for eARC.',
        fields=[
            typed('CEC', ['optional'], 'The CEC box is optional. Look at the archived HDMI FAQ sentence.',
                  wrong=[{'match': ['required'], 'msg': 'The CEC box is optional. Look at the archived HDMI FAQ sentence.'}]),
            choice('ARC and eARC', [
                opt('different', 'They are two features. eARC is not defined to be backwards compatible with ARC', True),
                opt('same', 'ARC and eARC are the same feature', False, 'The return-audio box names two features. Look at the sentence that eARC is not defined to be backwards compatible with ARC.'),
                opt('any', 'Any HDMI cable is certified for eARC', False, 'The eARC box is the cable note. Look at which cables HDMI.org certifies for eARC.'),
            ]),
        ],
    ),
    'lab-hdmi-frl': dict(
        title='The FRL figure and what the formula leaves out',
        about='This lab does not use the supplied dump. AMD’s worked example on the cited page is 8K at 30 Hz; VIC 118 has the same 1188 MHz pixel clock.',
        evidence='Formula: pixel clock × bits × 3 × 18/16.\nBits control: 8, then 10.\nOmitted: blanking repeat count, FEC, FRL packet overhead, audio and metadata.',
        fields=[
            typed('8-bit FRL figure', ['32.076', '32.076 gbit/s'], 'The rate box is an FRL figure. Look at 16/18 encoding, not 8b/10b.',
                  wrong=[{'match': ['17.82', '35.64'], 'msg': 'The rate box is an FRL figure. Look at 16/18 encoding, not 8b/10b.'}]),
            typed('10-bit FRL figure', ['40.095', '40.095 gbit/s'], 'The rate box is an FRL figure. Look at 16/18 encoding, not 8b/10b.'),
            choice('Does 40.095 prove a fit', [
                opt('no', 'The simple formula does not prove that 10-bit 4K120 fits in 40 Gbit/s', True),
                opt('fits', '40.095 is under 48, so it fits an Ultra High Speed cable', False, 'The fit box is not decided by the simple formula. Look at the omitted list.'),
                opt('tmds', 'A TMDS rate decides the fit', False, 'The rate box is an FRL figure. Look at 16/18 encoding, not 8b/10b.'),
            ]),
        ],
    ),
    'lab-hdmi-settings': dict(
        title='Software, picture mode and the input setting',
        about='The four notes are quoted from the cited pages, not from a live television menu.',
        evidence='Note: a software update can change what the set does.\nNote: Game Mode.\nNote: Picture Mode.\nNote: Input Signal Plus is turned on for one HDMI port.\nThe two constructed dumps were not shown to be the same port.',
        fields=[
            choice('A missing 4K mode', [
                opt('software', 'The input setting or the television software can hide the mode', True),
                opt('panel', 'The panel type', False, 'Look at the four notes before you name the panel.'),
                opt('cable', 'The cable rating', False, 'The notes name a software update, Game Mode, Picture Mode and Input Signal Plus. They do not name the cable.'),
            ]),
            typed('Input Signal Plus', ['input setting', 'input signal plus', 'uhd hdmi color'], 'The Input Signal Plus box is an input setting. Look at the Samsung connection note, which names one HDMI port.',
                  wrong=[{'match': ['cable', 'panel'], 'msg': 'The Input Signal Plus box is an input setting. Look at the Samsung connection note, which names one HDMI port.'}]),
        ],
    ),
}
