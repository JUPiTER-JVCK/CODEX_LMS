# An SSH host for the itp-lab: key login only, user "lab", forwarding allowed, agent forwarding refused.
FROM alpine:3.20
RUN apk add --no-cache openssh-server \
 && adduser -D -s /bin/sh lab && echo 'lab:*' | chpasswd -e \
 && ssh-keygen -A
COPY sshd_config /etc/ssh/sshd_config
EXPOSE 22
CMD ["/usr/sbin/sshd", "-D", "-e"]
