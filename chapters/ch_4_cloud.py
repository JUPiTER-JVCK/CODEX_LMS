from lib import *
import base64, hashlib
from pathlib import Path

LABS = {
    'lab-cloud-patch': ('cloudpatch', 'Who patches the machine', 'Mark who patches the operating system on each service model.'),
    'lab-cloud-addresses': ('cloudaddr', 'Usable addresses on three providers', 'Choose a provider and count the usable addresses of 10.20.0.0/20.'),
    'lab-cloud-deny': ('clouddeny', 'Which firewall can deny', 'Try Add deny on each instance firewall.'),
    'lab-cloud-zone': ('cloudzone', 'Lose one zone', 'Place the copies, then fail a zone.'),
    'lab-cloud-recovery': ('cloudrecover', 'Recovery point and recovery time', 'Read the labelled backup timeline.'),
    'lab-cloud-scale': ('cloudscale', 'Autoscaling changes the copy count', 'Set the load and read the copy count.'),
    'lab-cloud-match': ('cloudmatch', 'Match the name', 'Name one idea on AWS, Azure and Google Cloud.'),
    'lab-cloud-designs': ('clouddesign', 'A different pair of designs', 'Fail one zone on design C and design D.'),
}

def lab(ident):
    name, title, about = LABS[ident]
    return WIDGET(name, id=ident, title=title, about=about)

def shipped(rel, name):
    data = (Path(__file__).resolve().parents[1] / rel).read_bytes()
    return {'name': name, 'sha': hashlib.sha256(data).hexdigest(), 'b64': base64.b64encode(data).decode()}


blocks = [
    P('''The cloud is other people's computers, rented by the minute through an API, a way for one program to ask another for a service. [Web APIs](#apis) teaches that idea. A container packages an application with what it needs to run. Docker is the tool that builds and runs containers. [Docker in Depth](#docker) is the chapter just read. A container image is the packaged application. Kubernetes is the system that runs containers across machines. The container image from [Containers and Kubernetes](#containers) is still the starting point. Everything so far still applies. Cloud servers
    are Linux machines, computers running the Linux operating system, running services behind reverse proxies, servers that receive a request and pass it on. Those services are managed through REST APIs, web APIs that use ordinary web requests. TLS, Transport Layer Security, is the encryption [Cryptography Foundations](#crypto) uses for HTTPS, the encrypted form of web traffic. Those services are protected with TLS and signed requests. [Server Basics](#servers) covers Linux services and reverse proxies. A signed request carries a signature that shows who sent it.
    What changes is that the network, the disks, the firewalls and even the permissions are now software you configure, mostly with
    JSON, the text format those APIs use, and mistakes are one API call away from the whole internet. AWS, Azure and Google Cloud are the three providers whose names this chapter maps. This chapter teaches the idea first, then those names. A VPC is a private network. IAM is the permission check on each API call. A runtime is the program that runs the application code. A region is a geographic area. A failure domain is a part that can fail on its own. A zone is one failure domain inside a region. You do not need an account to do the labs: the VPC and IAM simulators and the
    Python work, written in the programming language used earlier in this book, all run on your Mac or in this page.'''),
    P('If one zone is lost, does the service still answer? A zone is a group of data centres with its own power. A load balancer sends each request to one of several copies. The twenty-request counts sit with that explanation, later in this chapter. The labs on this page are models. A command that needs a real AWS, Azure or Google Cloud account can be skipped.'),

    H2('What you are actually renting', 'models'),
    P('''NIST, the US National Institute of Standards and Technology, published a definition numbered SP 800-145. In plain words: you get resources through an API in seconds, from anywhere, sharing hardware
    with other customers, scaling up and down, and paying for what you use. It names those five characteristics as on-demand self-service, broad network access, resource pooling,
    rapid elasticity and measured service. Services come in layers, and the higher you go the less you
    manage and the less you control. The shared-responsibility line is the split between what you manage and what the provider manages. OS means operating system. SP 800-145 is the number of that NIST definition. A virtual machine is a rented computer. Virtualisation means running several virtual machines on one computer. On-premises means machines you run yourself, on your own site. A homelab is a set of machines you run yourself. A Raspberry Pi is a small computer. A NAS is network storage. A rack is a frame that holds servers. A VPS is a rented virtual server. IaaS, PaaS and SaaS mean infrastructure, platform and software as a service. CaaS means containers as a service. Orchestration starts and replaces containers. FaaS means functions as a service. GitHub is a site that stores code. A patch is a fix applied to installed software. Each example in the table is a provider product name for that row:'''),
    TABLE(['Model', 'You manage', 'Provider manages', 'Examples'], [
        ['On-premises (your homelab)', 'everything, down to power and disks', 'nothing', 'your Raspberry Pi, a NAS, a rack'],
        ['**IaaS**: infrastructure', 'OS, patches, runtime, app, data', 'hardware, network, virtualisation', 'EC2, Azure Virtual Machines, Compute Engine, a VPS'],
        ['**CaaS**: containers', 'container images, app, data', 'plus the OS and orchestration', 'ECS/Fargate, Cloud Run, Azure Container Apps'],
        ['**PaaS**: platform', 'app code and data', 'plus runtime, scaling, deploys', 'Elastic Beanstalk, App Service, App Engine, Fly.io, Render'],
        ['**FaaS**: functions', 'single functions and data', 'plus servers entirely; billed per call', 'Lambda, Azure Functions, Cloud Run functions'],
        ['**SaaS**: software', 'your settings and data', 'the whole application', 'Gmail, GitHub, Microsoft 365'],
    ], 'Service models'),
    P('The hypervisor is the program that runs virtual machines on shared hardware. On IaaS the provider runs the hypervisor, and you still patch the operating system. On PaaS and SaaS the provider runs more of the layers above that.'),
    ASCII('''
                    ⟪w:SHARED RESPONSIBILITY⟫ (IaaS shown; it shifts left as you move up to PaaS and SaaS)

      ⟪y:YOU⟫  data  ·  who can access it (IAM)  ·  application  ·  OS patches  ·  firewall rules  ·  encryption settings
      ─────────────────────────────────────────────────────────────────────────────────────────────────────────
      ⟪c:PROVIDER⟫  physical security  ·  hardware  ·  hypervisor  ·  the network between data centres  ·  the API itself
    '''),
    WIDGET('cloudmodels', title='Who patches the machine', about='IaaS leaves the operating system on your side. PaaS and SaaS put it on the provider’s side.'),
    P('''A credential is a secret that proves who is calling. An access key is a long-lived credential. An instance is one running virtual machine. A security group is the instance firewall named later. A bucket is a named store of files, defined in the storage section. Most cloud breaches happen on the *you* side of
    that line: a storage bucket left public, an access key committed to GitHub, a security group open to the world, an unpatched virtual machine. The
    provider's side rarely fails. A virtual machine is a rented computer, defined again in the compute section. That is why this chapter spends as long on networks and permissions as on servers.'''),
    lab('lab-cloud-patch'),

    H2('Regions, zones and the wait', 'regions'),
    P('''Latency is the wait before an answer comes back. A **region** is a geographic area such as `us-east-1` (northern Virginia) or `eu-west-2` (London). Each region has several failure domains. AWS and Azure call one an **availability zone**. Google Cloud calls one a **zone**: separate data centres with their own power and cooling, a few milliseconds apart. Spread a service across
    two or more availability zones, written AZ, and one building can fail without taking you down. Pick a region by where your users are,     which laws apply to the data,
    which services exist there and the price, which differs between regions. A database is the store of records. RTT means round-trip time, the wait there and back. The example below uses that name.'''),
    RUN('''
    # Light in fibre covers about 200 km per millisecond, and real paths are longer than straight lines.
    ROUTES = {"London to Dublin": 460, "London to Frankfurt": 640, "London to N. Virginia": 5900, "London to Sydney": 17000}
    for route, km in ROUTES.items():
        best_rtt = 2 * km / 200                      # there and back, at the speed of light in glass
        print(f"{route:<24} {km:>6} km   round trip at least {best_rtt:5.1f} ms")
    print("A page that needs 10 sequential requests to Sydney waits at least", round(10 * 2 * 17000 / 200), "ms")
    '''),
    P('''No amount of money removes that floor. It is why CDNs (content delivery networks) cache content near users, why chatty APIs
    feel slow across oceans, and why the database should sit in the same region (ideally the same AZ) as the code that queries it.'''),

    P('Some Azure regions have no availability zones. Look the region up before you plan two zones. A second region can shorten the wait for distant users, and it also creates a second copy of the data. The labs stay inside one region and ask what happens when one zone is lost.'),
    H2('Compute: virtual machines, containers and functions', 'compute'),
    P('''A **virtual machine**, written VM, (EC2 instance, Azure VM, Compute Engine instance) is the closest thing to your own server. An image here is the disk the machine starts from. Ubuntu, Debian and Amazon Linux are Linux systems. A CPU is the processor. You pick an image
    (Ubuntu, Debian, Amazon Linux), a size (CPUs and memory), a disk and a network, and you get SSH access, a secure login to the machine. Everything from [the Server Basics
    chapter](#servers) applies unchanged. A **container** packages an application with its dependencies so it runs the same on your Mac and in the cloud. [Containers](#containers/containers) shows how to build and run one.
    A handler is the function that receives one event. A **function** is a single handler that the platform runs on demand.'''),
    H3('Functions', 'functions'),
    P('''With **FaaS** you upload a handler, and the platform runs it when an event arrives: an HTTP request, a web request, a file landing in storage,
    a message on a queue, a waiting line of messages, a timer. You pay per invocation, each time the function runs, and per millisecond, and nothing runs (or costs) when there are no events. The
    catch is the **cold start**: the first call after a quiet period waits while the platform starts a fresh environment. An AWS Lambda
    handler in Python is just a function, so you can call it locally with a sample event exactly as the platform would. In that sample, GET is the web method that asks for a page, 200 means the request succeeded, and 400 means the request was refused. `rawPath` is the path of the request. `queryStringParameters` are the values after the question mark. `requestContext` holds request details such as the method. `Content-Type` names the kind of the reply body:'''),
    RUN('''
    import json

    def handler(event, context):
        """Lambda behind an HTTP API: event is the request, the return value is the response."""
        params = event.get("queryStringParameters") or {}
        name = params.get("name", "world")
        if len(name) > 40:
            return {"statusCode": 400, "body": json.dumps({"error": "name too long"})}
        return {
            "statusCode": 200,
            "headers": {"Content-Type": "application/json"},
            "body": json.dumps({"message": f"hello, {name}", "path": event["rawPath"]}),
        }

    event = {"rawPath": "/hello", "queryStringParameters": {"name": "lab"},
             "requestContext": {"http": {"method": "GET"}}}
    print(handler(event, context=None))
    print(handler({"rawPath": "/hello", "queryStringParameters": None}, None)["body"])
    print(handler({"rawPath": "/hello", "queryStringParameters": {"name": "x" * 50}}, None)["statusCode"])
    '''),
    P('''Same idea as the WSGI app, a small Python web handler, in [Server Basics](#servers): keep the logic in a plain function, and the platform becomes a detail you can test
    without the platform. Functions suit spiky or occasional work (webhooks, automatic calls from another service, thumbnails, scheduled jobs). Long-running, steady or latency-critical
    services are usually cheaper and simpler as containers or VMs.'''),

    H2('Storage: three kinds', 'storage'),
    P('Block storage is a raw disk attached to one machine. File storage is a shared folder. Object storage keeps whole files, each addressed by a name. A key-value store finds a whole file by its key, the name of that file.'),
    P('A network share is a folder served to other machines. NFS, Network File System, and SMB, Server Message Block, are two ways to serve that share. S3 is Amazon object storage. EBS is Amazon block storage. EFS and FSx are Amazon file storage. Managed Disks, Persistent Disk, Azure Files, Filestore, Blob Storage and Cloud Storage are the matching Azure and Google Cloud product names. A data lake is a store kept for later analysis. A VM here is a virtual machine. GB means gigabyte. GB-month means one gigabyte stored for one month.'),
    TABLE(['Kind', 'Looks like', 'Typical use', 'AWS', 'Azure', 'Google Cloud'], [
        ['Block', 'a raw disk attached to one VM', 'the OS disk, a database\'s data files', 'EBS', 'Managed Disks', 'Persistent Disk'],
        ['File', 'a network share (NFS or SMB)', 'files shared by several servers', 'EFS, FSx', 'Azure Files', 'Filestore'],
        ['Object', 'a key-value store of whole files over HTTPS', 'backups, media, logs, static sites, data lakes', 'S3', 'Blob Storage', 'Cloud Storage'],
    ]),
    P('''**Object storage** is the cloud's most important invention. A **bucket** holds objects addressed by a **key** such as
    `reports/2026/q3.csv`: the slashes are just characters, not real folders. You read and write whole objects through a REST API. `PUT` writes an object and `GET` reads it. It scales to any size, and Durability is the chance the stored bytes are still there. S3 is designed for 99.999999999% (eleven nines) durability by storing copies across several AZs.
    Objects are private by default. A new bucket blocks public access unless that block is turned off.'''),
    P('''To give someone temporary access to one private object without making it public or sharing your keys, generate a **presigned
    URL**, a web address: a link whose query string, the part after the question mark, carries an expiry time and a signature made with your credentials. That signature is an HMAC, a signature made with a shared secret, the same idea as the webhook
    signatures in [the APIs chapter](#apis). Anyone with the link can download that object until it expires, and nothing else. Bucket names must be unique across the provider, so replace `YOURNAME` with a name of your own. In the commands below, `mb` means make bucket, `cp` copies a file, `ls` lists, and `sync` copies a folder.'''),
    SH('''
    aws s3 mb s3://lab-reports-YOURNAME
    aws s3 cp report.csv s3://lab-reports-YOURNAME/2026/q3.csv
    aws s3 ls s3://lab-reports-YOURNAME --recursive --human-readable
    aws s3 presign s3://lab-reports-YOURNAME/2026/q3.csv --expires-in 3600
    aws s3 sync ./site s3://lab-reports-YOURNAME/site --delete
    '''),
    P('In the commands below, `sts` is the security token service, and `0.0.0.0/0` means every IPv4 address. IPv4 is the common form of internet address. `CidrIp` is the address-range field in the security-group query. Environment variables are named settings outside the program. `curl` is the command that sends a web request. `brew` is the Mac package installer, and `awscli` is the package that installs the AWS command-line interface.'),
    CMD('aws', 'srv-cloud', 'brew:awscli', 'The AWS command-line interface: every AWS API, as subcommands, from your terminal.',
        'aws SERVICE COMMAND [--options] [--profile NAME] [--region REGION] [--output json|table|text]',
        ['`aws` turns each AWS API call into a command: `aws ec2 describe-instances` is the `DescribeInstances` API. It signs every request with your credentials using SigV4, a signing scheme that uses HMAC, sends it over HTTPS, and prints the JSON response. `--query` filters the output with JMESPath, a query language for JSON, so you rarely need `jq`, a command-line JSON filter.',
         'Credentials come from `aws configure sso` (single sign-on, preferred), environment variables, or `~/.aws/credentials`. `--profile` picks a named set. Long-lived access keys on a laptop are the classic way accounts get compromised: prefer SSO with short-lived credentials.',
         'Azure has `az`, its command-line tool, and Google Cloud has `gcloud`, its command-line tool; they follow the same pattern of service, verb and JSON output.'],
        flags=[('--profile NAME', 'use a named credential profile'), ('--region REGION', 'override the default region'), ('--query EXPR', 'JMESPath filter on the JSON output'),
               ('--output table', 'readable tables instead of JSON'), ('sts get-caller-identity', 'print which account and identity you are using: run it first, every time')],
        examples=[('ex', 'Who am I, and in which account?', 'aws sts get-caller-identity'),
                  ('ex', 'Running instances as a table', "aws ec2 describe-instances --filters Name=instance-state-name,Values=running --query 'Reservations[].Instances[].[InstanceId,InstanceType,PublicIpAddress]' --output table"),
                  ('pipe', 'Find security group rules open to the whole internet', "aws ec2 describe-security-groups --query 'SecurityGroups[].IpPermissions[?IpRanges[?CidrIp==`0.0.0.0/0`]].[FromPort]' --output text | sort -nu")],
        gotchas=['Commands act on whatever account and region your profile points at. A habit of `aws sts get-caller-identity` before anything destructive prevents the worst mistakes.'],
        see=['curl', 'jq'], tags=['cloud']),

    H2('Networking: private networks, address ranges and security groups', 'vpc'),
    P('''A **VPC** (virtual private cloud; Azure calls the same idea a VNet, a virtual network) is your own private network in a region, with an address range you choose from
    the private blocks you met in [the addressing chapter](#addressing). You divide it into **subnets**, smaller address ranges, each in one availability zone. What makes a subnet
    "public" or "private" is not a setting on the subnet but its **route table**, the list of where packets, the pieces of data sent on the network, go for each destination. An IP address is an internet address. NAT, network address translation, lets a private machine use a shared public address for outbound traffic. A stateful firewall remembers an allowed request and allows the reply. A stateless filter needs its own rule for the reply. An ACL, an access control list, is a list of allow and deny rules. A network interface is the connection from the machine to the network. A `/20` or `/24` names how many bits of that address are the network part. [Addressing](#addressing) already defines the broadcast address, the last address of a block, and a `/32`, a single host:'''),
    TABLE(['Piece', 'What it does', 'Lives where'], [
        ['Route table', 'decides where packets for each destination go; every table has a `local` route for the VPC range', 'attached to subnets'],
        ['Internet gateway (IGW)', 'connects the VPC to the internet and translates public IPs', 'the VPC edge'],
        ['Public subnet', 'its route table sends `0.0.0.0/0` to the IGW', 'one AZ'],
        ['NAT gateway', 'lets instances without public IPs start outbound connections (updates, APIs), but accepts none inbound', 'a public subnet'],
        ['Private subnet', 'its route table sends `0.0.0.0/0` to a NAT gateway, or nowhere', 'one AZ'],
        ['Security group', 'a **stateful** firewall on each instance: allow rules only, deny by default, replies allowed automatically', 'each network interface'],
        ['Network ACL', 'a **stateless** filter on each subnet: allow and deny rules, both directions checked', 'each subnet'],
    ], 'The parts of a VPC'),
    P('''Planning the address space is the `ipaddress` work from [the addressing chapter](#addressing). Leave room to grow: you cannot shrink a VPC later,
    and overlapping ranges make it impossible to connect two VPCs or your home network over a VPN, a virtual private network. LAN means the local network. A prefix is the number after the slash:'''),
    RUN('''
    import ipaddress

    vpc = ipaddress.ip_network("10.20.0.0/16")
    subnets = list(vpc.subnets(new_prefix=20))         # 16 blocks of 4096 addresses
    plan = {
        "public-a": subnets[0], "public-b": subnets[1],
        "private-a": subnets[4], "private-b": subnets[5],
        "data-a": subnets[8], "data-b": subnets[9],
    }
    for name, net in plan.items():
        usable = net.num_addresses - 5                  # AWS and Azure reserve 5; Google Cloud reserves 4
        print(f"{name:<10} {str(net):<15} {usable:>5} usable")
    print("spare /20 blocks for later:", len(subnets) - len(plan))
    print("overlaps home LAN 192.168.1.0/24?", vpc.overlaps(ipaddress.ip_network("192.168.1.0/24")))
    print("Google Cloud usable on public-a:", subnets[0].num_addresses - 4)
    ''', out='''public-a   10.20.0.0/20     4091 usable
public-b   10.20.16.0/20    4091 usable
private-a  10.20.64.0/20    4091 usable
private-b  10.20.80.0/20    4091 usable
data-a     10.20.128.0/20   4091 usable
data-b     10.20.144.0/20   4091 usable
spare /20 blocks for later: 10
overlaps home LAN 192.168.1.0/24? False
Google Cloud usable on public-a: 4092
'''),
    P('A `/20` holds 4,096 addresses. AWS and Azure reserve five, so 4,091 are usable. Google Cloud reserves four in a primary range, the main address range of the subnet, so 4,092 are usable. For `10.20.0.0/20` those four are `10.20.0.0`, `10.20.0.1`, `10.20.15.254` and `10.20.15.255`. 4,096 is the size, not the usable count.'),
    lab('lab-cloud-addresses'),
    P('''Now wire it up. The lab below is a small VPC: a web server and a NAT gateway in a public subnet, a database in a private one. Postgres is the PostgreSQL database in that lab. TCP is the transport that carries the connection. Ports 80, 22, 443 and 5432 are the web, login, HTTPS and database ports. A bastion is a hardened jump host used to reach a private machine. A session manager is the provider login that opens a machine without a public SSH port. The
    seven tests show who can reach what, and each one expands to the reasoning a cloud network actually applies. Break it on purpose: remove
    routes, add public IPs, open ports to the world, and read which step fails.'''),
    WIDGET('vpclab'),
    CALLOUT('try', 'Questions the lab answers', '''Why does giving `db` a public IP not make it reachable? Why does removing the public route break `db`'s updates even though `db` is in
    the *private* subnet? Which single rule in `db-sg` is better than "Postgres from the whole VPC", and why? Why does a blocked connection look
    like a time-out to the client, not a refusal?'''),

    H2('IAM: who may do what', 'iam'),
    P('MFA means multi-factor authentication. The permission check below can require it.'),
    P('A deny that matches is an explicit deny. A call that nothing allows is an implicit deny. The exercises below use those two names for the answer.'),
    P('''Every cloud API call is checked against **IAM** (identity and access management). A **principal** (a user, a role assumed by a
    service or a person, or another account) makes a **request**: an action such as `s3:GetObject` on a **resource**. The resource is named by an ARN, an Amazon Resource Name, such as
    `arn:aws:s3:::lab-reports/2026/q3.csv`. Policies, JSON documents of statements, decide. A statement is one allow or deny rule. `Effect` is the field that says Allow or Deny. `Version` is the policy language version, always `2012-10-17`, not a date you change. `Condition` is an extra test on the statement. `Sid` is a name for the statement:'''),
    JSON_('''
    {
      "Version": "2012-10-17",
      "Statement": [
        {
          "Sid": "ReadReports",
          "Effect": "Allow",
          "Action": ["s3:GetObject"],
          "Resource": "arn:aws:s3:::lab-reports/*",
          "Condition": { "IpAddress": { "aws:SourceIp": "203.0.113.0/24" } }
        },
        {
          "Sid": "NeverDelete",
          "Effect": "Deny",
          "Action": "s3:DeleteObject",
          "Resource": "*"
        }
      ]
    }
    '''),
    P('''The evaluation logic, simplified to one account, has three rules. Everything starts **denied**. A matching `Allow` statement
    allows. A matching `Deny` statement overrides any number of allows. An identity policy is attached to a user or a role. A resource-based policy is attached to the resource, such as a bucket. Test that in the simulator below, then try the "Far too broad" preset with `iam:CreateAccessKey`: `"Action": "*"` on
    `"Resource": "*"` is a full administrator, and is the policy most often found attached to leaked keys.'''),
    P('In a bucket policy, `Principal` names who the statement applies to. `"Principal": "*"` means anyone.'),
    WIDGET('iamsim'),
    UL('**Least privilege**: grant the specific actions on the specific resources a job needs, and nothing else. Start narrow and add; it is much harder to take permissions away later.',
       '**Roles, not keys**: give a VM, container or function a *role*, and the platform hands it short-lived credentials that rotate automatically. Nothing to leak in code.',
       '**Humans through single sign-on (SSO) with MFA (multi-factor authentication)**, never through long-lived access keys in `~/.aws/credentials`.',
       '**Guardrails at the top**: organisations can attach policies (AWS SCPs, service control policies, and Azure Policy) that no one below can override, for example "never disable logging" or "only these regions".'),
    EX('cloud-ex-a-tiny-policy-evaluator', 'A tiny policy evaluator', 'py',
       '''Write `decide(policy, action, resource)` that returns `"allow"`, `"explicit-deny"` or `"implicit-deny"` for a policy shaped like the
       JSON above, without conditions. `Action` and `Resource` may be a string or a list. Wildcards: `*` matches any run of characters, and
       actions compare case-insensitively (resources do not). Use `fnmatch.fnmatchcase`, the Python function that matches a pattern, and lower-case the action and pattern yourself.''',
       '''
       from fnmatch import fnmatchcase

       def as_list(x):
           return x if isinstance(x, list) else [x]

       def matches(statement, action, resource):
           ok_action = any(fnmatchcase(action.lower(), a.lower()) for a in as_list(statement["Action"]))
           ok_resource = any(fnmatchcase(resource, r) for r in as_list(statement["Resource"]))
           return ok_action and ok_resource

       def decide(policy, action, resource):
           hits = [s for s in as_list(policy["Statement"]) if matches(s, action, resource)]
           if any(s["Effect"] == "Deny" for s in hits):
               return "explicit-deny"
           if any(s["Effect"] == "Allow" for s in hits):
               return "allow"
           return "implicit-deny"
       ''',
       hints=['Collect every statement that matches first, then decide: any Deny wins, then any Allow, otherwise the default.',
              '`fnmatchcase("s3:getobject", "s3:get*")` is True; `fnmatch` without `case` would follow the operating system\'s case rules, which differ between macOS and Linux.'],
       why='''Evaluating all matching statements before deciding is the point: the order of statements in a policy never matters, and one
       Deny anywhere beats every Allow. `NotAction` names every action except the listed ones. A permission boundary is a second policy that caps what an identity may be allowed. Organisation policies are rules set above one account, and no one below can override them. Real IAM adds conditions, `NotAction`, resource policies, permission boundaries and organisation
       policies, but each of those is another place a Deny can come from or an Allow must also exist.''',
       starter='''
       from fnmatch import fnmatchcase

       def decide(policy, action, resource):
           return "allow"
       ''',
       check='''
       P = {"Version": "2012-10-17", "Statement": [
           {"Effect": "Allow", "Action": "s3:Get*", "Resource": "arn:aws:s3:::lab/*"},
           {"Effect": "Allow", "Action": ["s3:PutObject", "s3:DeleteObject"], "Resource": "arn:aws:s3:::lab/*"},
           {"Effect": "Deny", "Action": "s3:DeleteObject", "Resource": "arn:aws:s3:::lab/keep/*"}]}
       assert decide(P, "s3:GetObject", "arn:aws:s3:::lab/a.txt") == "allow", "Get* should allow GetObject"
       assert decide(P, "S3:GETOBJECT", "arn:aws:s3:::lab/a.txt") == "allow", "Actions compare case-insensitively"
       assert decide(P, "s3:GetObject", "arn:aws:s3:::LAB/a.txt") == "implicit-deny", "Resources compare case-sensitively"
       assert decide(P, "s3:DeleteObject", "arn:aws:s3:::lab/a.txt") == "allow", "DeleteObject on lab/a.txt is allowed"
       assert decide(P, "s3:DeleteObject", "arn:aws:s3:::lab/keep/x") == "explicit-deny", "The Deny must override the Allow"
       assert decide(P, "s3:ListBucket", "arn:aws:s3:::lab") == "implicit-deny", "Nothing allows ListBucket"
       one = {"Statement": {"Effect": "Allow", "Action": "*", "Resource": "*"}}
       assert decide(one, "iam:CreateUser", "anything") == "allow", "Statement may be a single object, and * matches everything"
       '''),

    H2('Describing the setup in files', 'iac'),
    P('''Clicking through a web console is fine for learning and terrible for anything you need twice. **Infrastructure as code** describes
    resources in files that live in Git, the version control that stores the file history: you review changes like code, recreate an environment from scratch, and see exactly what will change
    before it changes. Terraform is the tool that reads those files and creates the resources. A fork is a separate project copied from another. Its open-source fork OpenTofu does the same job. Both use HCL, HashiCorp Configuration Language, and work with every major cloud. This file creates
    a private, versioned S3 bucket:'''),
    FILE('main.tf', '''
    terraform {
      required_providers {
        aws = { source = "hashicorp/aws", version = "~> 6.0" }
      }
    }

    provider "aws" {
      region = "eu-west-2"
    }

    resource "aws_s3_bucket" "reports" {
      bucket = "lab-reports-YOURNAME"
      tags   = { project = "lab", owner = "learner" }
    }

    resource "aws_s3_bucket_versioning" "reports" {
      bucket = aws_s3_bucket.reports.id
      versioning_configuration { status = "Enabled" }
    }

    resource "aws_s3_bucket_public_access_block" "reports" {
      bucket                  = aws_s3_bucket.reports.id
      block_public_acls       = true
      block_public_policy     = true
      ignore_public_acls      = true
      restrict_public_buckets = true
    }

    output "bucket_arn" {
      value = aws_s3_bucket.reports.arn
    }
    '''),
    P('`terraform init` prepares the folder. `terraform fmt` rewrites the files into the usual layout. `terraform validate` checks the files. `terraform plan` prints what would change. `terraform apply` makes the change. `terraform destroy` removes what those files created.'),
    SH('''
    brew install hashicorp/tap/terraform
    terraform init
    terraform fmt && terraform validate
    terraform plan
    terraform apply
    terraform destroy
    '''),
    P('''`plan` is the important one: it compares the files with what exists and prints every create, change and destroy before anything
    happens. Read it every time, especially lines that say `must be replaced`, which means the old resource is destroyed and a new one is created. Terraform records what it manages in a **state** file; for
    anything shared, keep state in remote storage with locking, so two changes cannot write the state at once, never in Git, because it can contain secrets. OpenTofu installs with
    `brew install opentofu` and uses `tofu` in place of `terraform`. The chapter
    [Terraform and OpenTofu](#terraform) continues from here: how the tool works out the order of things, what the state is for, and how to read a longer plan.'''),

    H2('Cost and safety', 'cost'),
    P('''Cloud bills are usage-based, which is wonderful until something runs that you forgot about. New AWS accounts now start on a
    credit-based free plan with spending limits, and Azure and Google Cloud offer trial credits plus always-free tiers; the details change
    often, so read each provider's current terms before you create resources. Whatever the provider, these habits keep a learning account
    cheap. A vCPU is a virtual processor.'''),
    OL('**Set a budget alarm on day one** (AWS Budgets, Azure Cost Management, Google Cloud Billing budgets) at a figure you would not mind losing.',
       '**Turn on MFA for the root account**, the first account, which can do everything, then stop using it. Work as an SSO user or IAM user with limited permissions.',
       '**Tag everything** with `project` and `owner`, so you can find and delete it later.',
       '**Destroy what you are not using**: `terraform destroy`, or delete the stack, the set of resources those files created. Stopped VMs still pay for their disks and public IPv4 addresses.',
       '**Watch the quiet costs**: NAT gateways bill by the hour and per gigabyte, data leaving the cloud (egress) costs money, and public IPv4 addresses are charged by the hour on AWS.'),
    RUN('''
    # Example rates for illustration only: real prices differ by provider, region and date.
    RATES = {
        "small VM (2 vCPU, 4 GB)": (0.04, "hour"),
        "public IPv4 address": (0.005, "hour"),
        "NAT gateway": (0.045, "hour"),
        "NAT data processed": (0.045, "GB"),
        "object storage": (0.023, "GB-month"),
        "data out to the internet": (0.09, "GB"),
    }
    usage = {"small VM (2 vCPU, 4 GB)": 730, "public IPv4 address": 730, "NAT gateway": 730,
             "NAT data processed": 50, "object storage": 200, "data out to the internet": 100}

    total = 0
    for item, qty in usage.items():
        rate, unit = RATES[item]
        cost = rate * qty
        total += cost
        print(f"{item:<26} {qty:>5} {unit:<9} ${cost:7.2f}")
    print(f"{'monthly total':<42} ${total:7.2f}")
    print(f"the NAT gateway alone is {100 * (RATES['NAT gateway'][0] * 730 + 0.045 * 50) / total:.0f}% of the bill")
    '''),
    P('''The example rate uses two virtual processors. The surprise in that estimate is typical: the NAT gateway costs more than the server it serves. In a learning account, a private
    subnet that needs only occasional updates can use VPC endpoints (private connections from your VPC to the provider's own services)
    for those services, or simply be short-lived.'''),

    P('The designs lab calls two placements Design C and Design D. Design C puts both copies in one zone. Design D puts one copy in each of two zones. They use their own illustration rates. Those rates are not the rates in the monthly example above, and they are not a checked provider price. Fail one zone, then say which design still serves and what the cheaper design gives up. A monthly figure copied from the example above is not the answer.'),
    lab('lab-cloud-designs'),
    H2('Cloud, homelab or both?', 'homelab'),
    P('DNS is the system that turns names into addresses. Port forwarding sends an internet port to a machine at home. Dynamic DNS is a name that follows a changing address. A tunnel is an outbound connection that carries traffic back in.'),
    TABLE(['Question', 'Homelab', 'Cloud'], [
        ['Upfront cost', 'hardware you buy once', 'nothing'],
        ['Running cost', 'electricity; predictable', 'per hour and per GB; can surprise you'],
        ['Reachable from the internet', 'needs port forwarding, dynamic DNS or a tunnel. Port forwarding sends an internet port to a machine at home. Dynamic DNS is a name that follows a changing address. DNS is the system that turns names into addresses. A tunnel is an outbound connection that carries traffic back in', 'public IPs and load balancers (a load balancer sends each request to one of several copies) on demand'],
        ['Scaling', 'buy more hardware', 'an API call'],
        ['Resilience', 'one house, one power supply, one connection', 'multiple AZs and regions'],
        ['What you learn', 'hardware, networks, Linux end to end', 'managed services, IAM, infrastructure as code (IaC), the skills employers ask for'],
    ]),
    P('''You do not have to choose. A common path is to learn Linux, services and networking on a Raspberry Pi or a homelab VM, where
    mistakes cost nothing, then reproduce the same service in the cloud with Terraform. Tools such as Tailscale or Cloudflare Tunnel connect
    the two without opening ports on your router. Both tools make the outbound connection named above.'''),


    H2('Which rules can deny', 'firewalls'),
    P('An instance firewall decides which packets reach a machine. An AWS security group stores allow rules only. An Azure network security group rule can allow or deny. A Google Cloud VPC firewall rule can allow or deny. All three are stateful: a reply to an allowed request is allowed. An AWS network ACL is a different control, attached to a subnet. It can allow or deny, and it is stateless, so a reply needs its own rule. This chapter does not ask you to write ACL rules.'),
    P('Write the firewall rule after you know where each machine sits. TCP is the transport that carries the connection. Port 443 is HTTPS. The load balancer accepts 443 from the internet. The application accepts its port only from the load balancer. The database accepts 5432 only from the application. A database rule that accepts 5432 from the internet has skipped those hops, the steps from one machine to the next.'),
    lab('lab-cloud-deny'),
    H2('Zones, load balancing, scaling the copy count, backups, recovery', 'failure'),
    P('A zone is a failure domain inside a region. Two copies in one zone disappear together when that zone is lost. One copy in each of two zones leaves one copy. A load balancer sends requests to healthy copies. If no copy is healthy, it cannot answer. Autoscaling changes how many copies run, between a minimum and a maximum. The scale-out line is the load at which the group adds copies. Below that line the group stays at the desired count. Above it the group rises toward the maximum. The scale-in line is the load at which the group removes copies, not below the minimum. Autoscaling does not by itself survive a zone loss.'),
    H3('Twenty requests, then one zone stopped', 'twenty-requests'),
    P('The capture used nginx 1.27.5, a web server acting as the load balancer, on an Ubuntu runner on 26 December 2026. Ubuntu is a Linux system. A runner here is the Linux machine that ran the capture. It is not a cloud account and not a real region. Status 200 means the request succeeded. Status 502 means the load balancer had no healthy copy to ask. With both copies up, 20 of 20 requests returned 200. Eleven bodies were `zone-a` and nine were `zone-b`. After zone B stopped, 19 requests returned 200 with body `zone-a`, and 1 request was `curl-fail`, which means no HTTP status came back. curl is the command that sent those requests. With both copies stopped, 19 requests returned 502 and 1 was `curl-fail`. The sample error body was the nginx page `502 Bad Gateway`. A 20-request run can show 19 statuses when one request gets no status at all.'),
    TABLE(['Run', 'What answered', 'What the count says'], [
        ['both zones up', '20 of 20 returned 200', '11 bodies `zone-a`, 9 bodies `zone-b`'],
        ['zone B stopped', '19 returned 200, body `zone-a`', '1 request was `curl-fail`'],
        ['both copies stopped', '19 returned 502', '1 request was `curl-fail`'],
        ['both copies in one zone, then stopped', '18 returned 502', '2 requests were `curl-fail`'],
    ], 'The two-zone capture'),
    P('One copy in the zone that did not fail kept the service answering. Two copies that shared the lost zone disappeared together. A request that returned no status is counted apart from the 502 answers.'),
    P('A recovery point objective names the point in time to which data must be recovered after an outage. A recovery time objective names the time allowed to restore service. On the labelled fixture, a worked example rather than a provider backup, backups sit at minute 0 and minute 60, the failure is at minute 95, and the restore ends at minute 135. The gap and the restore time are arithmetic on those marks. They are not a provider measurement.'),
    P('The capture above is the evidence for the API placement. A database primary is the copy that accepts writes. A database with one primary in one zone is still one database failure domain, even when the API copies sit in two zones. The capture has no database.'),
    lab('lab-cloud-zone'),
    WIDGET('cloudzones', title='Two zones and one load balancer', about='Two copies in one zone disappear together. One copy in each zone leaves a copy the load balancer can still reach.'),
    WIDGET('cloudrecoverfig', title='Recovery point and recovery time', about='Backups at minute 0 and minute 60. Failure at minute 95. Restore ends at minute 135.'),
    lab('lab-cloud-recovery'),
    lab('lab-cloud-scale'),
    H2('Matching services across AWS, Azure and Google Cloud', 'names'),
    TABLE(['Idea', 'AWS', 'Azure', 'Google Cloud'], [
        ['virtual machine', 'EC2', 'Virtual Machines', 'Compute Engine'],
        ['object storage', 'S3', 'Blob Storage', 'Cloud Storage'],
        ['private network', 'VPC', 'Virtual Network', 'VPC'],
        ['zone inside a region', 'Availability Zone', 'availability zone', 'zone'],
        ['instance firewall', 'security group', 'network security group', 'VPC firewall rule'],
        ['managed Kubernetes', 'EKS, Elastic Kubernetes Service', 'AKS, Azure Kubernetes Service', 'GKE, Google Kubernetes Engine'],
    ], 'Matching names'),
    P('The table is a map of names. The services are not identical. A right AWS name and a wrong Google Cloud name still miss the row.'),
    lab('lab-cloud-match'),
    H2('Common mistakes', 'mistakes'),
    UL('Treating two copies in one zone as if they sat in separate zones.',
       'Expecting an AWS security group to store a deny rule.',
       'Using 4,096 as the usable count of a `/20`.',
       'Reading a recovery time as the amount of data lost.'),

    H2('Practice', 'practice'),
    EX('cloud-ex-design-a-small-deployment', 'Design a small deployment', 'think',
       '''You are deploying the lab API with a PostgreSQL database, a database server, for a small team. Describe: which subnets the API, the database and a load
       balancer go in; which zones those copies use; the inbound rules of each firewall, naming the AWS, Azure and Google Cloud control;
       how the API gets the database password; how you would deploy a new version; where the backup sits; and two things you would set up
       on day one to avoid a surprise bill or breach.''',
       '''Load balancer in public subnets in two availability zones, or two Google Cloud zones; the firewall allows 443 from 0.0.0.0/0. On AWS that firewall is a security group, which stores allow rules only. On Azure it is a network security group, which can allow or deny. On Google Cloud it is a VPC firewall rule, which can allow or deny.
API containers (or VMs) in private subnets in two AZs; security group allows 8080, the port this exercise uses for the API, only from the load balancer's security group.
Database (managed, e.g. RDS, Amazon's managed database) in private data subnets; security group allows 5432 only from the API's security group. No public IPs anywhere except the load balancer.
Database password in a secret store, the service that holds secrets (Secrets Manager on AWS, Key Vault on Azure, Secret Manager on Google Cloud), read at start-up by the API through its IAM role; nothing in the image or the repository.
Deploy by building and pushing a new image tag, the version label, then updating the service with a rolling update, replacing copies a few at a time, behind the health check, which asks the service whether it is ready, all described in Terraform and applied after reading terraform plan.
Backup: a scheduled copy of the database in the same region, with the recovery point and the recovery time written down before the first deploy.
Day one: a budget alarm, MFA on the root account with SSO for people, CloudTrail (audit logging) on, and tags on every resource.''',
       hints=['Follow a request from the internet inward and allow only the previous hop at each layer.', 'Every secret needs a home that is not code, an image or Git.'],
       why='''The pattern, public entry point, private application, more private data, each layer accepting traffic only from the layer in
       front of it, is the same whether you use VMs, containers or functions. Referring to security groups instead of IP ranges keeps the rules
       correct as instances come and go.'''),


    EX('cloud-ex-deny-and-boundary', 'Allow, deny and a boundary', 'py',
       'Write `effective(allow, deny, boundary)`. A boundary here is the permission boundary: the allow counts only when the boundary also allows it. Return `"explicit-deny"` if deny is true, `"allow"` if allow is true and boundary is true and deny is false, and `"implicit-deny"` otherwise.',
       'def effective(allow, deny, boundary):\n    if deny:\n        return "explicit-deny"\n    if allow and boundary:\n        return "allow"\n    return "implicit-deny"\n',
       hints=['A deny wins before the boundary is considered.', 'An allow also needs the boundary.'],
       why='The boundary is another place an allow must also exist.',
       starter='def effective(allow, deny, boundary):\n    return "allow"\n',
       check='assert effective(True, False, True) == "allow"\nassert effective(True, True, True) == "explicit-deny"\nassert effective(True, False, False) == "implicit-deny"\nassert effective(False, False, True) == "implicit-deny"\n'),
    EX('cloud-ex-usable-addresses', 'Usable addresses', 'py',
       'A prefix is the number after the slash. Write `usable_addresses(provider, prefix)`. The subnet size is `2 ** (32 - prefix)`. AWS and Azure reserve five addresses. Google Cloud reserves four in a primary range.',
       'def usable_addresses(provider, prefix):\n    size = 2 ** (32 - prefix)\n    reserved = 4 if provider == "google" else 5\n    return size - reserved\n',
       hints=['Google Cloud reserves four, not five.'],
       why='The reserved count depends on the provider.',
       starter='def usable_addresses(provider, prefix):\n    return 2 ** (32 - prefix) - 5\n',
       check='assert usable_addresses("aws", 20) == 4091\nassert usable_addresses("azure", 20) == 4091\nassert usable_addresses("google", 20) == 4092\nassert usable_addresses("google", 24) == 252\nassert usable_addresses("azure", 24) == 251\n'),
    EX('cloud-ex-zone-and-database', 'A zone and a database', 'think',
       'The API copies sit in two zones, and the database sits in one zone. What happens to writes if that database zone is lost?',
       'The database zone is a single failure domain. The API copies do not replace a database that lived in the lost zone.',
       hints=['Name the failure domain of the database.'],
       why='A zone loss takes every resource that lived only in that zone.'),
    EX('cloud-ex-public-copies', 'Public copies', 'think',
       'Both API copies have public addresses and no load balancer. Is that the same as a load balancer in front of private copies?',
       'No. Public copies expose each machine. A load balancer can keep the copies private and send requests only to healthy ones.',
       hints=['Say who holds the public address.'],
       why='The entry point and the copies are different jobs.'),
    EX('cloud-ex-scale-back', 'Scale back', 'think',
       'Load falls below the scale-in line. What should the group do, and what does it not do?',
       'It reduces the copy count, not below the minimum. It does not move a remaining copy into another zone by itself.',
       hints=['Autoscaling changes the count.'],
       why='Scaling and zone placement are different controls.'),
    EX('cloud-ex-same-zone-copy', 'A second copy in the same zone', 'think',
       'A second copy is added in the same zone as the first. Does that survive losing the zone?',
       'No. Both copies sit in the zone that failed.',
       hints=['Count the zones, not the copies.'],
       why='Two copies in one zone are still one failure domain.'),

    CHECK('cloud-ch-cloud-checkpoint', 'Cloud checkpoint',
          Q('In IaaS, who patches the operating system?', [('The provider', False), ('You', True), ('Nobody', False), ('The hypervisor', False)],
            'In IaaS the operating system is on your side of the line.'),
          Q('What is a zone?', [('A whole region', False), ('A failure domain inside a region', True), ('A bucket', False), ('A billing account', False)],
            'AWS and Azure call it an availability zone. Google Cloud calls it a zone.'),
          Q('How many addresses does Google Cloud reserve in a primary subnet range?', [('Five', False), ('Four', True), ('None', False), ('Two', False)],
            'Google Cloud reserves four. AWS and Azure reserve five.'),
          Q('Can an AWS security group rule deny traffic?', [('Yes', False), ('No', True), ('Only for SSH', False), ('Only in a private subnet', False)],
            'A security group stores allow rules only.'),
          Q('Can a Google Cloud VPC firewall rule deny traffic?', [('No', False), ('Yes', True), ('Only on AWS', False), ('Only for object storage', False)],
            'A VPC firewall rule can allow or deny.'),
          Q('An allow and a deny both match. Which wins?', [('The allow', False), ('The deny', True), ('The first statement', False), ('Neither', False)],
            'A matching deny overrides an allow.'),
          Q('What does the recovery point objective name?', [('How long the restore takes', False), ('The point in time to which data must be recovered after an outage', True), ('The monthly bill', False), ('The zone count', False)],
            'Recovery time is how long the restore takes.'),
          Q('Which command shows the plan before a change?', [('terraform apply', False), ('terraform plan', True), ('terraform destroy', False), ('terraform init', False)],
            'plan shows every create, change and destroy before it happens.')),

    PROJECT('cloud-pr-ship-the-lab-api', 'Ship the lab API: container, scan, deploy', 'intermediate', 60,
            ['Docker', 'health checks, which ask whether a service is ready', 'infrastructure as code', 'least privilege', 'cost control'],
            P('''Take the API from [Server Basics](#servers) all the way to something deployable, with every step reproducible from files in one Git
            repository. Parts 1 to 3 need only your Mac. Part 4 is optional and uses a cloud account with a budget alarm set first.'''),
            H3('1. Containerise'),
            P('''Make the bind address, the address the service listens on, and the port come from environment variables, named settings outside the code, build the image with the `Dockerfile` from [Containers](#containers/containers), the file that says how to build the image, run it with
            the port published to `127.0.0.1`, this machine only, and confirm `docker ps`, which lists running containers, shows the container as `healthy` after the health check has run. A health check asks the service whether it is ready.'''),
            H3('2. Make it twelve-factor friendly'),
            P('''Twelve-factor is a set of habits for a service. Here it means the habits in this step. Log to stdout, the standard output, only (the platform collects it), read every setting from the environment, and handle `SIGTERM`, the stop signal, by finishing the
            current request and exiting, which is how platforms stop containers during a deploy. Test with `docker stop`, which sends `SIGTERM`
            and waits ten seconds before killing.'''),
            H3('3. Check what you ship'),
            P('''List the image's size and layers, the steps the image was built from, with `docker history labapi:1.0`. `labapi:1.0` is the image name and tag. A tag is the version label. Scan the image with the method in [Docker in Depth](#docker). Trivy is the image scanner named there. Do not treat this step as a fresh Trivy install. A clean scan is not a configuration review.'''),
            H3('4. Deploy (optional, with a budget alarm in place)'),
            UL('Push the image to a registry, a store of container images (GitHub Container Registry is free for public images).',
               'Run it on a managed container platform (Cloud Run on Google Cloud, Azure Container Apps, or Amazon ECS on Fargate), described in Terraform or OpenTofu.',
               'Give it a role with no permissions at all, since it needs none, and confirm with the provider\'s IAM tools.',
               'Point `watch_api.zsh`, the watch script from Server Basics, at the public URL, then `terraform destroy` and check the bill the next day.'),
            H3('5. Stretch goals'),
            UL('Add a managed database in a private subnet and store its password in the platform\'s secret store, the service that holds secrets.', 'A certificate is the document that proves the name of the service. Put the service behind a custom domain with an automatically renewed certificate, and check it with `openssl s_client`, which opens a TLS connection and shows the certificate.')),
]

blocks += [

    PROJECT('cloud-pr-lose-a-zone', 'Which design survives losing a zone?', 'intermediate', 90,
            ['zones', 'load balancer', 'local containers'],
            P('Which design survives losing a zone? No cloud account is needed. Nothing is created in a provider account, no access key is written, and no paid resource is started. The shipped capture used nginx. When both copies are down, the status is 502. HAProxy is a different load balancer. Status 503 means the service is unavailable. The research note in the shipped README used HAProxy and 503. That note is not this capture. `buildx_buildkit_wave10` in the process list is a Docker build helper, not one of the zone copies. In the shipped capture files, LIMIT_S is the time limit in seconds, and UTC is Coordinated Universal Time.'),
            WIDGET('wavedl', title='Two-zone capture files', about='Each download keeps its name and SHA-256, a hash of the file. Base64 is a text form of the file bytes, used when a download does not start.', files=[
                shipped('labs/cloud-zone/cloud-counts.txt', 'cloud-counts.txt'),
                shipped('labs/cloud-zone/cloud-ps.txt', 'cloud-ps.txt'),
                shipped('labs/cloud-zone/cloud-cleanup-ps.txt', 'cloud-cleanup-ps.txt'),
                shipped('labs/cloud-zone/both-stopped-body.txt', 'both-stopped-body.txt'),
                shipped('labs/cloud-zone/README.txt', 'README.txt'),
            ]),
            H3('Question'),
            P('Write the question. The live route uses two local copies behind a load balancer. The offline route reads the shipped counts.'),
            H3('Collect'),
            P('With a runtime, start the two zone copies and the load balancer in front of both, on `127.0.0.1`. The shipped capture publishes the load balancer on port 18080, zone A on 18081 and zone B on 18082. Run 20 requests against the load balancer and count successes and failures. Check the count by writing it down from the replies, not from memory. Offline route: read the shipped counts for both copies up, and say that the local containers were not started.'),
            H3('Inspect'),
            P('Stop one zone copy and run the same 20 requests. Record whether answers continue, and which body returns. Then stop both copies. That is the case where both copies sit in the zone that failed. Run 20 requests again. Record successes, failures and the load balancer status. Check each row against the shipped count file if you used the offline route.'),
            H3('Explain'),
            P('Say why the two-zone design still answered, and why both copies in one zone did not. Say what the local run does not prove about a real region. Check the explanation against the counts: a design that lost every copy cannot be the one that kept answering.'),
            H3('Report'),
            P('The report holds the question, the counts, the comparison, the clean-up check, and whether containers or the offline route were used. Stop the load balancer and both copies. Check that nothing from the project is still listening on 18080, 18081 or 18082. Pass: the report names the design that survived, includes the counts and the clean-up check, writes no access key, and starts no paid resource.')),

    H2("See it for real: your cloud account", "real"),
    H3("Your cloud account"),
    P("An account is optional. A provider CLI is the command-line interface for that provider. If it is already set up, the two commands below print who and where you are. If the CLI is missing, skip those two commands. The taught path needs no account."),
    SH("aws sts get-caller-identity"),
    SH("gcloud config list"),

    H2('Key terms and what comes next', 'glossary-and-next-steps'),
    P("You can now explain IaaS, PaaS, SaaS and functions and where the shared-responsibility line falls for each; plan a VPC and predict reachability from routes, public IPs and security groups; read and write IAM policies; and describe infrastructure as code while keeping a learning account safe and cheap."),
    P("The files in this chapter are short enough to read again when you need them. Next: [Terraform and OpenTofu: Infrastructure as Code](#terraform) takes the files you just read apart: state, the dependency graph, the order the resources depend on each other, and plan. For what a container is made of, go back to [Containers and Kubernetes](#containers). Later, [Cryptography Foundations](#crypto) begins a closer look at tokens, short-lived proofs of identity, signed webhooks, SSH keys and HTTPS. For how a cloud setup looks to an attacker, [Privilege Escalation: Machines, Containers and Cloud](#hack-priv/iam) audits IAM and containers the way a tester would."),
]

terms = [
    ('IaaS / PaaS / SaaS', 'infrastructure, platform and software as a service: how much of the stack the provider runs for you'),
    ('region', 'a geographic area containing several availability zones'),
    ('availability zone', 'one or more data centres in a region with independent power and networking'),
    ('cold start', 'the extra delay when a serverless platform, one that runs the code without a server you manage, must start a fresh environment for a function'),
    ('object storage', 'a service that stores whole files as objects addressed by key in buckets, over an HTTP API'),
    ('presigned URL', 'a time-limited link to one private object, authorised by a signature in its query string'),
    ('VPC', 'virtual private cloud: a private network in a region, divided into subnets'),
    ('security group', 'a stateful, allow-only firewall attached to cloud instances'),
    ('NAT gateway', 'lets private instances make outbound connections without accepting inbound ones'),
    ('IAM (identity and access management)', "a cloud provider's system of principals (users and roles), policies and the rules that decide who may do what to which resource"),
    ('least privilege', 'granting only the permissions a task needs, on only the resources it needs'),
    ('infrastructure as code', 'describing cloud resources in versioned files that a tool such as Terraform applies'),
]

CHAPTER = chapter('cloud', 'Cloud Computing',
                  'Choose between rented machines, packaged applications and single pieces of code that run on demand, plan a private network, lock down access, describe the setup in files and keep the bill under control',
                  'apis', 180,
                  ['Explain the three kinds of rented service, and where the line falls between what you manage and what the provider manages',
                   'Plan the addresses of a private network and predict which machines can reach each other from the path each address takes, the public addresses and the firewall, the rule that decides which connections reach a machine',
                   'Read and write the permission rules, and explain how a written deny, an allow and a deny that is there until something allows the call combine',
                   'Describe the resources in files, and keep a learning account safe and cheap'],
                  blocks, terms, file='40-cloud.gm',
                  needs=['servers', 'containers', 'addressing'],
                  summary=['The cloud is other people’s computers, rented by the minute through an API. In IaaS you still patch the operating system; higher up the layers the provider runs more of it.',
                           'A region holds several availability zones. Distance still sets a floor on latency, which is why content is cached near users.',
                           'A VPC is a private network divided into subnets. A subnet is public when its route table sends `0.0.0.0/0` to an internet gateway. A security group is a stateful, allow-only firewall.',
                           'IAM starts denied. A matching Allow allows; a matching Deny overrides any number of allows. Least privilege grants only the actions a job needs.',
                           'Infrastructure as code describes resources in files. `plan` shows every create, change and destroy before anything happens. A learning account needs a budget alarm, MFA, tags, and a habit of destroying what is idle.'])
