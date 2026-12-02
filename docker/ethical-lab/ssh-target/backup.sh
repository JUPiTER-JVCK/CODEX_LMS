#!/bin/sh
# Runs as root every minute. The file is writable by everyone: that is the vulnerability.
tar czf /tmp/home-backup.tgz /home 2>/dev/null
