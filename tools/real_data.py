"""Compact descriptions of the "See it for real" sections, and the two ways to turn one into book content.

A section is a dict:
  title   H2 text (always starts with "See it for real")
  intro   one paragraph
  steps   list of (h3 or None, text before or None, [command, ...], text after or None); each command is one code block
  callout optional (kind, title, text)
blocks(sec) builds the JSON blocks for chapters stored in data/book.json (used by tools/add_real.py).
source(sec) builds the Python source for chapters written in chapters/*.py (pasted in once, with the same content).
"""
import json
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'chapters'))
from lib import H2, H3, P, SH, CALLOUT  # noqa: E402


def blocks(sec):
    out = [H2(sec['title'], 'real'), P(sec['intro'])]
    for h3, pre, cmds, post in sec['steps']:
        if h3:
            out.append(H3(h3))
        if pre:
            out.append(P(pre))
        for c in cmds:
            out.append(SH(c))
        if post:
            out.append(P(post))
    if sec.get('callout'):
        out.append(CALLOUT(*sec['callout']))
    return out


def _s(text):
    return json.dumps(text, ensure_ascii=False)


def source(sec):
    """Python source lines (4-space indent) for a chapters/*.py block list."""
    L = ['    H2(%s, %s),' % (_s(sec['title']), _s('real')), '    P(%s),' % _s(sec['intro'])]
    for h3, pre, cmds, post in sec['steps']:
        if h3:
            L.append('    H3(%s),' % _s(h3))
        if pre:
            L.append('    P(%s),' % _s(pre))
        for c in cmds:
            assert "'''" not in c
            L.append("    SH(r'''" + c + "'''),") if '\n' in c or '\\' in c else L.append('    SH(%s),' % _s(c))
        if post:
            L.append('    P(%s),' % _s(post))
    if sec.get('callout'):
        k, t, x = sec['callout']
        L.append('    CALLOUT(%s, %s, %s),' % (_s(k), _s(t), _s(x)))
    return '\n'.join(L) + '\n\n'


IF = "route -n get default | awk '/interface:/ {print $2}'"
GW = "route -n get default | awk '/gateway:/ {print $2}'"

# chapters stored in data/book.json: id -> (heading id the section goes before, section)
JSON_SECTIONS = {
    'net-local': ('sim', dict(
        title='See it for real: your own network',
        intro='Every address and table in this chapter exists on your Mac right now. Print them and match each to the sections above.',
        steps=[
            (None, None, ['ifconfig en0', 'ipconfig getifaddr en0', 'networksetup -listallhardwareports'],
             'Use the interface name `route -n get default` reports if yours is not `en0`. The `inet` line is your address, `ether` is your hardware (MAC) address, and `mtu` is the largest packet.'),
            ('The path out', None, ['route -n get default', 'netstat -rn | head -20', 'arp -a'],
             'The first shows the router (`gateway`) and the interface used to reach it. `netstat -rn` is the whole routing table, and `arp -a` lists the neighbours your Mac has talked to recently with their MAC addresses.'),
            ('Name servers and Wi-Fi', None, ['scutil --dns | head -20', 'system_profiler SPAirPortDataType | head -40'],
             'In the menu bar, hold [[Option]] and click the Wi-Fi icon for the channel, signal (RSSI), noise and transmit rate.')],
        callout=('try', 'Keep it private', 'MAC addresses and network names identify your devices. Blur or leave them out when you paste output into a forum or a bug report.'))),
    'net-reach': ('sim', dict(
        title='See it for real: reach, latency and path',
        intro='Run these against a public host. A few packets to `example.com` or `1.1.1.1` are harmless.',
        steps=[
            ('Is it there, and how long does it take?', None, ['ping -c 4 1.1.1.1', 'ping -c 4 example.com'],
             'Compare the two: the second adds a DNS lookup first. Read `time=` for latency and the last line for loss and the spread (min/avg/max/stddev).'),
            ('The path', None, ['traceroute -n example.com'],
             'Each line is one hop and its three round trips; `* * *` means a router did not answer, which is not always a fault. Hops in the 10.x, 172.16-31.x and 192.168.x ranges are private networks, usually your own router first and your provider next.'),
            ('Is the service reachable?', None, ['nc -vz example.com 443', 'sudo mtr -rw -c 10 example.com'],
             '`nc -vz` tests the TCP port without sending data. `mtr` (`brew install mtr`) is ping and traceroute combined: loss and latency per hop over ten rounds. Loss that starts at one hop and continues on every later hop is real; loss only at one hop is usually just that router ignoring probes.'),
            ('How big a packet fits?', None, ['ping -D -s 1472 -c 2 1.1.1.1'],
             '`-D` forbids fragmentation and `-s` sets the payload. 1472 plus 28 bytes of headers is 1500, the usual Ethernet MTU. Raise the number until it fails to find your path MTU.')])),
    'ports': ('sim', dict(
        title='See it for real: what is listening on your own Mac',
        intro='The safest scan is the one you run on yourself. These show the same open ports an outsider would find, from the inside.',
        steps=[
            ('From the inside', None, ['sudo lsof -nP -iTCP -sTCP:LISTEN', 'netstat -an -p tcp | grep LISTEN'],
             'Each line is a program (`COMMAND`) listening on an address and port. `127.0.0.1` or `[::1]` means only this Mac can reach it; `*` means any network the Mac is on.'),
            ('From the outside, against yourself', None, ['nmap -p 1-1024 localhost', 'nc -vz localhost 22'],
             'Compare nmap\'s open ports with the `lsof` list. A port that appears in one and not the other is worth explaining. Scan only your own machine, your own network or `scanme.nmap.org`.')])),
    'troubleshoot': ('sim', dict(
        title='See it for real: the ladder, run on your own connection',
        intro='Work up from the bottom and stop at the first rung that fails. That rung names the layer to fix.',
        steps=[
            (None, None, ['ipconfig getifaddr en0',
                          'ping -c 3 $(' + GW + ')',
                          'ping -c 3 1.1.1.1',
                          'dig +short example.com',
                          'curl -sI https://example.com | head -1'],
             'In order they ask: do I have an address, can I reach my router, can I reach the internet by number, does DNS answer, does the web answer. If `1.1.1.1` works and `dig` does not, it is DNS. If `dig` works and `curl` does not, look at the proxy, the firewall or the certificate.'),
            ('When it is only slow', None, ['networkQuality'], '`networkQuality` (macOS 12 or later) measures throughput, responsiveness and queueing under load, the real cause of many "slow internet" complaints.')])),
    'files': ('sim', dict(
        title='See it for real: permissions, attributes and a checksum',
        intro='Look at a real file the way the chapter describes it, then verify a real download.',
        steps=[
            (None, None, ['ls -l ~/Downloads | head', "stat -f '%Sp %Su:%Sg %z bytes  %N' ~/Downloads/*.pdf", 'xattr -l ~/Downloads/*.dmg'],
             'The first characters are the type and permission bits, then owner and group. `xattr -l` lists extended attributes; `com.apple.quarantine` is what makes macOS ask "are you sure you want to open it?" for a download.'),
            ('Check a download', None, ['shasum -a 256 ~/Downloads/some-file.dmg'],
             'Compare the result, character for character, with the checksum on the publisher\'s page, which must be a different channel from the download itself. One changed byte gives a completely different hash.')])),
    'ssh': ('glossary-and-next-steps', dict(
        title='See it for real: a handshake, a key and a host fingerprint',
        intro='Look at what SSH is doing for real. You need a machine to connect to; your own Mac works if Remote Login is on (**System Settings**, **General**, **Sharing**).',
        steps=[
            ('The handshake, narrated', None, ['ssh -v localhost 2>&1 | grep -E "Remote protocol|kex|cipher|host key|Authentications|Offering|Server accepts"'],
             'Swap `localhost` for any server you may use. The lines name the key exchange, cipher, the server\'s host key type and each authentication method tried. If the connection is refused, Remote Login is off.'),
            ('Your keys and what you already trust', None,
             ['ssh-keygen -lf ~/.ssh/id_ed25519.pub', 'ssh-add -l', 'ssh -G github.com | head -20', 'ssh-keyscan -t ed25519 github.com | ssh-keygen -lf -'],
             'The first two show the fingerprint of your public key and the keys loaded in the agent. `ssh -G` prints the settings that will really apply to a host after every `Host` block in your config. The last prints the server\'s host key fingerprint: compare it with the one GitHub publishes in its documentation, which is exactly the check you skip when you answer "yes" to the first-connection prompt.')])),
    'py-net': ('glossary-and-next-steps', dict(
        title='See it for real: your socket code on the wire',
        intro='Run a few lines of the chapter\'s code and watch the packets they cause, to connect the Python to the network.',
        steps=[
            (None, 'In one tab, capture; in another, run the Python. Use your interface name from `route -n get default` in place of `en0`.',
             ['sudo tcpdump -i en0 -n "port 53 or host example.com"',
              'python3 -c "import socket; print(socket.gethostbyname(\'example.com\')); s = socket.create_connection((\'example.com\', 80)); s.sendall(b\'HEAD / HTTP/1.0\\r\\nHost: example.com\\r\\n\\r\\n\'); print(s.recv(200).decode())"'],
             'Stop the capture with [[Ctrl]]+[[C]]. You should see a DNS query and answer, a three-way handshake (`[S]`, `[S.]`, `[.]`) and one request and response: each Python call maps to a line in the capture.')])),
    'web-intro': ('mistakes', dict(
        title='See it for real: a page, request by request',
        intro='A page is many requests. See them for yourself, in the browser and on the command line.',
        steps=[
            ('In the browser', None, [],
             'Open any page, press [[Cmd]]+[[Option]]+[[I]] (Chrome, Edge and Firefox; in Safari enable **Develop** in Settings first), open the **Network** tab and reload. Each row is one request: the first is the HTML, and everything after is what that HTML asked for. Click a row to see its request and response headers, and right-click it for **Copy as cURL** to replay it in Terminal.'),
            ('Without a browser', None, ['curl -s https://example.com | head -20', 'curl -sIL http://github.com | grep -iE "^(HTTP|location)"'],
             'The first prints the HTML a browser receives. The second follows the redirect chain from plain HTTP to HTTPS and shows each `Location`.'),
            ('The source', 'In a browser, press [[Cmd]]+[[Option]]+[[U]] (Chrome) to see the HTML exactly as the server sent it, before any script changed it.', [], None)])),
    'devtools': ('mistakes', dict(
        title='See it for real: use it on a live site',
        intro='DevTools is a real-world tool, not a lab. Open it on a site you use and try these.',
        steps=[
            (None, None, [],
             'Network: reload, then right-click a request and choose **Copy as cURL** to replay it in Terminal, or right-click the list and **Save all as HAR** to keep a recording you can open again later. Application: **Cookies** and **Local Storage** list what the site stored. Console: type `document.cookie` to see the cookies scripts can read. Elements: right-click any text, **Inspect**, and edit it; the change lasts until you reload.')])),
}
