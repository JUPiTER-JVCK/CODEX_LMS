# itp-web: SSH plus an nginx that listens on 127.0.0.1:80 only. From your Mac, the only way in is a tunnel.
FROM alpine:3.20
RUN apk add --no-cache openssh-server nginx \
 && adduser -D -s /bin/sh lab && echo 'lab:*' | chpasswd -e \
 && ssh-keygen -A
COPY sshd_config /etc/ssh/sshd_config
COPY nginx.conf /etc/nginx/nginx.conf
COPY index.html /srv/www/index.html
COPY start.sh /start.sh
EXPOSE 22
CMD ["/bin/sh", "/start.sh"]
