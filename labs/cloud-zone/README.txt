Two-zone capture, GitHub Ubuntu 24.04 runner, 26 December 2026.
The load balancer in this capture is nginx/1.27.5, not HAProxy.
With both copies stopped, the sample status is 502 and the body is the nginx page "502 Bad Gateway".
The research stand-in that printed 503 was HAProxy and is not this capture.
Counts are in cloud-counts.txt. Some requests are curl-fail rather than an HTTP status.
