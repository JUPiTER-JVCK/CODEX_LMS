FROM ubuntu:24.04
ENV DEBIAN_FRONTEND=noninteractive
RUN echo "wireshark-common wireshark-common/install-setuid boolean false" | debconf-set-selections \
 && apt-get update \
 && apt-get install -y --no-install-recommends \
      ca-certificates nmap bind9-dnsutils whois curl netcat-openbsd openssh-client \
      tcpdump tshark openssl iproute2 iputils-ping traceroute socat jq python3 \
      hydra sqlmap nikto dsniff \
      less vim-tiny procps bash-completion \
 && rm -rf /var/lib/apt/lists/*
COPY wordlists/ /usr/share/lab-wordlists/
RUN mkdir -p /root/engagement/scope /root/engagement/recon /root/engagement/evidence /root/engagement/report
COPY motd.txt /etc/motd
COPY bashrc /root/.bashrc
WORKDIR /root/engagement
CMD ["sleep", "infinity"]
