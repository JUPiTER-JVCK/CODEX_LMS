"""Second teaching pass for Cloud Computing."""
from lib import *

CLOUD_MORE2 = {
    'regions': [
        P('Choose the region for the users and for the services the design needs. A region far from the users adds latency that no larger machine removes. A region that lacks the managed database you planned forces a different design. The chapter does not list every region. It asks the reader to look the region up, and to notice whether that region has more than one zone.'),
        P('Zones are the unit of the failure exercise. A load balancer can send traffic to copies in two zones. A database with one primary in one zone still has a single database failure domain, even when the API copies are spread out. The zone-and-database exercise asks what happens to writes if that database zone is lost. The API copies do not replace the database.'),
        P('A second copy in the same zone is not the repair. The same-zone exercise asks why that copy disappears with the first. Both copies share the zone’s failure domain. The repair is a copy in another zone, and a load balancer that can reach it.'),
    ],
    'firewalls': [
        P('Write the firewall after the placement. Public subnets hold the load balancer. Private subnets hold the API. More private subnets hold the database. The load balancer’s firewall accepts 443 from the internet. The API’s firewall accepts the application port only from the load balancer. The database firewall accepts 5432 only from the API. A database firewall that accepts 5432 from the internet has skipped those hops.'),
        P('Name the control when you write the rule. On AWS, a security group allow is the rule you can write, and a deny is not. On Azure, the network security group rule can deny. On Google Cloud, the VPC firewall rule can deny. The deny lab shows an Add deny attempt. AWS refuses it. Azure and Google Cloud accept it. All three still allow the reply to an allowed request, because they are stateful.'),
        P('Do not use an AWS network ACL as if it were a security group. The ACL is stateless and can deny. A reply rule that a stateful control would have remembered must be written on the ACL. This chapter stops at that distinction.'),
    ],
    'failure': [
        P('Read the two-zone capture as five runs. Both zones up: every request got 200, and both bodies appeared. Zone B stopped: the surviving body was `zone-a`, and one request was `curl-fail`. Both copies stopped: the answers were nginx 502, plus one `curl-fail`. Same zone, copies up: every body was `zone-a`. Same zone, both copies stopped: nginx 502, plus two `curl-fail` answers. The chapter prints 502 because that is what nginx returned. It does not print the HAProxy 503 from the research stand-in.'),
        P('A load balancer with one healthy copy still answers. The zone B stop shows that. A load balancer with no healthy copy returns the error the proxy is configured to return. In this capture that error was 502. Autoscaling did not run in that capture. The scale lab is a separate model of minimum and maximum copies.'),
        P('Backups belong in the same design as zones. A zone-redundant API does not restore a database that was never backed up. Write the recovery point and the recovery time as two numbers. The fixture’s 35 minutes and 40 minutes are the worked example. A real schedule needs its own backup times and its own restore time. Those provider times were not measured for this chapter.'),
        P('The public-copies exercise asks what happens when every copy has a public address. Each copy is reachable without the load balancer, and each copy’s firewall becomes the only remaining control. The design keeps public addresses on the load balancer and leaves the copies private.'),
    ],
    'names': [
        P('Use the matching table when a sentence names only one provider. “Security group” is the AWS name. The same idea is a network security group on Azure and a VPC firewall rule on Google Cloud. “Availability zone” is the AWS and Azure name. Google Cloud says zone. The checkpoint uses those names, so the table is part of the reading, not an appendix.'),
        P('Object storage names are the other common mix-up. S3 is AWS. Blob Storage is Azure. Cloud Storage is Google Cloud. The match lab asks for all three names from one row. A right AWS name and a wrong Google Cloud name still fail, because the row is one idea with three names.'),
        P('Reserved addresses are part of the subnet plan. A `/20` does not give 4096 usable addresses. Subtract five on AWS and Azure, and four on Google Cloud. The usable-addresses exercise checks `/20` and `/24` for those providers. The starter that always subtracts five fails the Google Cloud cases.'),
    ],
    'cost': [
        P('Cost follows the same resources. A machine left running is billed for the hours it runs. A disk left behind after the machine is deleted can still be billed. A public address and a load balancer can be billed while they exist. The day-one habit is a budget alarm and a tag on every resource, so an unused copy can be found. The chapter’s rate table is labelled as a teaching table. Live prices change, and a live bill was not read for this expansion.'),
        P('The scale-back exercise asks what to do when traffic falls. Copies above the minimum can be removed. Copies below the minimum should not. The maximum is the ceiling, not the target. Scaling back is part of the cost habit, and it is also part of the failure design, because the minimum is what remains when traffic is quiet.'),
    ],
}
