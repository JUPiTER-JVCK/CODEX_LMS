#!/bin/sh
# The VNC password is a lab value printed in README.md. VNC passwords are cut to 8 bytes and the RFB
# session itself is not encrypted: that is why this server listens on loopback and you reach it through SSH.
x11vnc -storepasswd itp-lab1 /etc/x11vnc.pass >/dev/null 2>&1
Xvfb :0 -screen 0 1024x640x24 -nolisten tcp &
sleep 1
DISPLAY=:0 su lab -s /bin/sh -c 'xterm -geometry 100x30+20+20 -T itp-vnc -e "echo You are on itp-vnc, reached through the bastion.; sh"' &
x11vnc -display :0 -rfbauth /etc/x11vnc.pass -localhost -rfbport 5900 -forever -shared -quiet -bg -o /var/log/x11vnc.log
exec /usr/sbin/sshd -D -e
