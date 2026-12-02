#!/bin/sh
# cron in the background, sshd in the foreground with its log on stderr so `docker compose logs ssh-target` shows every login attempt.
cron
exec /usr/sbin/sshd -D -e
