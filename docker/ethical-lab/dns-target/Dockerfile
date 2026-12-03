FROM ubuntu:24.04
ENV DEBIAN_FRONTEND=noninteractive
RUN apt-get update \
 && apt-get install -y --no-install-recommends bind9 \
 && rm -rf /var/lib/apt/lists/*
COPY named.conf /etc/bind/named.conf
COPY db.lab.test /etc/bind/db.lab.test
EXPOSE 53/tcp 53/udp
CMD ["named", "-g", "-u", "bind", "-c", "/etc/bind/named.conf"]
