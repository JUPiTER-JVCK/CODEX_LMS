FROM ubuntu:24.04
ENV DEBIAN_FRONTEND=noninteractive
RUN apt-get update \
 && apt-get install -y --no-install-recommends openssh-server sudo cron findutils iproute2 procps \
 && rm -rf /var/lib/apt/lists/* \
 && mkdir -p /run/sshd \
 && ssh-keygen -A
# Mistakes made on purpose. Each is a chapter 7 or chapter 10 exercise.
RUN useradd -m -s /bin/bash deploy && echo 'deploy:password123' | chpasswd \
 && useradd -m -s /bin/bash alice \
 && echo 'alice:Tr0ub4dor&3-not-in-any-list' | chpasswd \
 && chmod u+s /usr/bin/find
COPY backup.sh /opt/backup.sh
RUN chmod 777 /opt/backup.sh \
 && echo '* * * * * root /opt/backup.sh >> /var/log/backup.log 2>&1' > /etc/cron.d/backup \
 && chmod 644 /etc/cron.d/backup \
 && echo 'LAB{you-are-root-now}' > /root/flag.txt && chmod 600 /root/flag.txt \
 && echo 'Maintenance notes: the backup job runs every minute as root.' > /home/deploy/notes.txt
COPY sshd_config /etc/ssh/sshd_config.d/lab.conf
COPY entrypoint.sh /entrypoint.sh
RUN chmod +x /entrypoint.sh
EXPOSE 22
ENTRYPOINT ["/entrypoint.sh"]
