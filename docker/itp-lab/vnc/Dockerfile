# itp-vnc: SSH plus a small X desktop served by x11vnc on 127.0.0.1:5900 only, with a lab password.
FROM alpine:3.20
RUN apk add --no-cache openssh-server xvfb x11vnc xterm font-misc-misc \
 && adduser -D -s /bin/sh lab && echo 'lab:*' | chpasswd -e \
 && ssh-keygen -A
COPY sshd_config /etc/ssh/sshd_config
COPY start.sh /start.sh
EXPOSE 22
CMD ["/bin/sh", "/start.sh"]
