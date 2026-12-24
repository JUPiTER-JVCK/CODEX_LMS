from more import *

blocks = [
    P('The network underneath makes no promises. Packets get lost, arrive twice, overtake each other, or wait in a queue somewhere until they are useless. And yet a file of a billion bytes arrives without one wrong byte, at close to the speed of the line, while a hundred other people share it. The program responsible is **TCP**, and most of it is a set of very good answers to simple questions. Did it arrive? How long do I wait? How much may I send? This chapter takes the questions one at a time.'),
    P('You should know what a port and a handshake are, from [How Networks Work](#networks) and [Ports and Sockets](#ports). Everything here can be seen in a capture: [Packet Capture with tcpdump](#capture) records it and [Wireshark](#wireshark) draws it.'),
    H2('Sequence numbers: numbering the bytes', 'numbers'),
    P('TCP numbers every single byte of a conversation. Both sides choose a random starting number, tell each other in the handshake, and from then on every packet says “these are bytes 4,000 to 5,459”, and every answer says “I have everything before byte 5,460, send that next”. This one idea solves loss, duplicates and disorder at the same time.'),
    LAB('tcphand', 'Set the two starting numbers yourself and step through opening and closing. Notice that SYN and FIN each count as one byte. Then see which side ends up in TIME-WAIT.'),
    P('Closing takes four steps because each direction ends separately. The side that closes first remembers the connection for a while. [Ports and Sockets](#ports/states) says why, and what a long list of `TIME_WAIT` lines means.'),
    H2('Retransmission and SACK: did it arrive?', 'loss'),
    P('The simplest rule would be: if a packet is missing, send it again **and everything after it**. That is easy for the receiver, which can throw away whatever comes out of order. It is a waste if only one packet of a hundred is missing.'),
    LAB('arq', 'Drop the same packet in both columns and count how many packets each method sends again.'),
    P('Real TCP keeps what arrives early and tells the sender about the holes. This is a **selective acknowledgement**, called **SACK**, and every system you use supports it.'),
    LAB('sack', 'Drop two packets that are not neighbours. Read the SACK blocks and work out, before the lab tells you, what the sender will repeat.'),
    EX('tcp-ex-sack', 'Report what you have', 'py',
       'The receiver has a list of segments `(start, end)`, which means bytes from `start` up to but not including `end`. They may overlap and be in any order. Everything before `first` has been delivered. Write `report(first, segments)`, which returns `(ack, blocks)`: `ack` is the number of the first missing byte, and `blocks` is the sorted list of merged pieces beyond it.',
       '''
       def report(first, segments):
           ack, blocks = first, []
           for start, end in sorted(segments):
               if start <= ack:
                   ack = max(ack, end)
               elif blocks and start <= blocks[-1][1]:
                   blocks[-1] = (blocks[-1][0], max(blocks[-1][1], end))
               else:
                   blocks.append((start, end))
           return ack, blocks
       ''',
       hints=['Sort the segments by their start first.', 'A segment that starts at or before `ack` moves `ack` forward. Any other extends the last block or opens a new one.'],
       starter='def report(first, segments):\n    ack = first\n    for start, end in segments:\n        if start == ack:\n            ack = end\n    return ack, []',
       check='assert report(0, [(0, 100), (100, 200)]) == (200, [])\nassert report(0, [(0, 100), (200, 300)]) == (100, [(200, 300)])\nassert report(0, [(300, 400), (200, 300), (0, 100), (600, 700)]) == (100, [(200, 400), (600, 700)])\nassert report(100, [(0, 50), (50, 150), (140, 160)]) == (160, [])\nassert report(7, []) == (7, [])',
       why='The sender learns from this exactly which pieces are missing and sends only those. Without the blocks it would know only the first gap and would repeat data that arrived long ago.'),
    H2('The retransmission timeout: how long do I wait?', 'timeout'),
    P('If no answer comes, when is it time to send again? Too early, and you repeat packets that are merely slow, making a traffic jam worse. Too late, and everybody waits. The answer depends on the path: a millisecond within a building, 150 to Australia. So TCP measures. It keeps a smoothed average of the round trip and, just as important, of how much it **varies**.'),
    LAB('rto', 'Send a few steady packets, then a slow one, and see the timeout stretch. Then lose one and watch the waiting time double.'),
    RUN('''
    def timeouts(samples, floor=200):
        """RFC 6298. All times in milliseconds."""
        smooth, spread, out = None, None, []
        for r in samples:
            if smooth is None:
                smooth, spread = r, r / 2
            else:
                spread = 0.75 * spread + 0.25 * abs(smooth - r)
                smooth = 0.875 * smooth + 0.125 * r
            out.append((r, round(smooth), round(spread), max(floor, round(smooth + 4 * spread))))
        return out

    print("sample  smooth  spread  timeout")
    for row in timeouts([100, 102, 98, 101, 100, 400, 105, 100, 99]):
        print("".join(f"{x:6}  " for x in row))
    '''),
    P('One slow answer more than doubles the timeout, and it takes a while to calm down. That is intended. A path that surprised you once will probably do it again.'),
    P('Waiting for the timeout is the emergency plan. Usually the sender learns of a loss much sooner, because the packets behind the lost one arrive and each triggers an answer that still asks for the missing byte. Three such duplicates and it is sent again at once. **Fast retransmit**, says Wireshark.'),
    H2('Flow control: how much may I send?', 'flow'),
    P('A fast server can fill the memory of a slow phone in no time. So the receiver says in every answer how much space it has left: its **window**. When the window is zero, the sender stops and asks from time to time.'),
    LAB('flow', 'Let the receiver read slowly and watch the window shrink to zero. Then let it read again.'),
    P('The window also limits the speed. If only 64 KB may be on the way at once and the answer takes 100 ms, no more than 640 KB per second can ever get through, on the fastest line in the world. What fits into the pipe is bandwidth times round trip: the **bandwidth–delay product**.'),
    LAB('bdp', 'Set a gigabit line and 150 ms, as to another continent. How large must the window be to fill it?'),
    EX('tcp-ex-bdp', 'Find the real limit', 'py',
       'Write `speed(bandwidth, rtt, window)` with bandwidth in bits per second, the round trip in milliseconds and the window in bytes. Return the highest possible speed in bits per second: either the line or the window sets the limit. Then write `needed(bandwidth, rtt)`, the window in bytes that fills the line.',
       '''
       def speed(bandwidth, rtt, window):
           return min(bandwidth, window * 8 * 1000 / rtt)

       def needed(bandwidth, rtt):
           return bandwidth * rtt / 1000 / 8
       ''',
       hints=['One window per round trip can be under way.', 'Bytes to bits: times 8. Milliseconds to seconds: divided by 1000.'],
       starter='def speed(bandwidth, rtt, window):\n    return bandwidth\n\ndef needed(bandwidth, rtt):\n    return 65535',
       check='assert speed(1e9, 100, 65536) == 65536 * 80\nassert speed(1e6, 10, 65536) == 1e6\nassert needed(1e9, 150) == 18_750_000\nassert abs(speed(1e9, 150, needed(1e9, 150)) - 1e9) < 1',
       why='Only one window of data can be under way per round trip. On long lines the window is therefore often the brake and not the line: 64 KB at 100 ms are at most 5.2 megabits per second, however expensive the connection is.'),
    P('The window field in the header has only 16 bits, hence 65,535. A factor agreed during the handshake, **window scaling**, makes up to a gigabyte possible. If a firewall in between removes that option, transfers over long distances become mysteriously slow. The handshake in a capture tells you.'),
    H2('Congestion control: how much can the network take?', 'congestion'),
    P('The receiver’s window protects the receiver. Nobody protects the network. In October 1986 the speed between two sites in Berkeley, a short walk apart, fell from 32,000 to 40 bits per second. All computers were busily repeating packets that were stuck in queues, which filled the queues further. The remedy, written by Van Jacobson, has kept the internet alive since: every sender **slows down when it sees a loss**.'),
    LAB('congestion', 'Follow the saw teeth. Doubling at the start, then one step per round trip, then a loss and back. Where does the average settle?'),
    P('No central office distributes the bandwidth. Everybody gropes upwards, bumps into the ceiling, retreats and tries again. The strange thing is that this leads to a roughly fair share.'),
    RUN('''
    # two senders on one line with room for 100 packets: both add one per round, both halve when it overflows
    a, b = 80, 10
    for round in range(1, 401):
        a, b = a + 1, b + 1
        if a + b > 100:
            a, b = a / 2, b / 2
        if round in (1, 20, 60, 120, 400):
            print(f"round {round:3}: {a:5.1f} {b:5.1f}  difference {a - b:5.2f}")
    '''),
    P('Adding the same amount keeps the difference. Halving halves the difference too. After a few rounds nothing is left of the head start. That is the reason for “add slowly, halve quickly”, and not the other way round.'),
    H3('When queues are too patient'),
    P('Loss is a late signal. If the router in your cellar has a huge buffer, nothing is lost for a long time. The packets just wait, for a second or more. An upload ruins every video call in the house, although the line is “fast”. This is called **bufferbloat**.'),
    LAB('bufferbloat', 'Enlarge the buffer and watch the delay instead of the speed. Then switch on active queue management.'),
    LAB('bbr', 'BBR, which Google developed, does not wait for losses. It estimates bandwidth and round trip and sends just as much as fits. Compare the fill level of the queue.'),
    P('Measure your own line: [`networkQuality`](#net-reach/nq) on a Mac, which [Reachability, Latency & Path](#net-reach/nq) introduced, reports not only the speed but also the **responsiveness** under load. A router with *fq_codel* or *CAKE* (often under the name *Smart Queue*) fixes the problem for a few percent of bandwidth.'),
    H2('Nagle and delayed ACK: two good ideas that wait for each other', 'nagle'),
    P('John Nagle did not want one-letter packets with forty bytes of header on the wire. So: do not send a small packet as long as an earlier one is unanswered. This rule is **Nagle\'s algorithm**. Somebody else did not want to send an answer for every packet. So: wait up to 40 ms, in case another one comes. That wait is a **delayed ACK**. Together, the sender waits for the answer and the receiver waits for more data.'),
    LAB('nagle', 'Find the red band. It appears only when both are switched on and the program writes twice before it reads.'),
    P('If a service answers in 41 ms and nobody can explain why, this is often the reason. The fix is to write the whole request at once, or to set `TCP_NODELAY`. Most HTTP libraries do it already.'),
    H2('Happy Eyeballs: IPv6 or IPv4?', 'happy'),
    P('Many names have two addresses. If the IPv6 path is broken, nobody wants to wait 75 seconds for a time-out. So clients start with IPv6 and after a quarter of a second try IPv4 as well. Whoever answers first wins. This race is called **Happy Eyeballs**.'),
    LAB('happyeyeballs', 'Break IPv6 and see how small the delay remains. Then make it only slightly slower than IPv4.'),
    P('The price of this comfort: a broken IPv6 network can go unnoticed for years. `curl -6` tests it on its own.'),
    H2('What this looks like in a program', 'code'),
    P('None of it needs your help. `connect`, `send` and `recv` are enough. Four things are worth knowing anyway.'),
    TABLE(['Situation', 'What to do'], [
        ['`recv` returns less than you expected', 'Normal. TCP delivers a stream, not messages. Read until you have it all. See [Python for Networking](#py-net/framing).'],
        ['The other side has vanished without a word', 'Nothing happens, for hours. Set a timeout for every read.'],
        ['Many short requests', 'Keep the connection open and reuse it. That saves a round trip, and with TLS two, each time.'],
        ['`Connection reset by peer`', 'The other side refused or crashed, or a firewall answered in its name.'],
    ]),
    H2('Practice', 'practice'),
    CHECK('tcp-check', 'Check your understanding',
          Q('An acknowledgement says 5,460. What does it mean?', [('Everything before byte 5,460 has arrived', True), ('Packet number 5,460 has arrived', False), ('5,460 packets have arrived', False)], 'TCP counts bytes and names the next one it expects.'),
          Q('A gigabit line to Sydney carries only 3.5 Mbit/s per connection. The window is 64 KB and the round trip 150 ms. What helps?', [('A larger window', True), ('A faster line', False), ('Smaller packets', False)], '65,536 × 8 bits every 0.15 s are 3.5 million bits per second.'),
          Q('Your video call stutters whenever a photo backup runs. Speed tests are excellent. What is the likely cause?', [('A bloated buffer in the router', True), ('Too little bandwidth', False), ('DNS', False)], 'Look at the delay under load.'),
          Q('Why does TCP halve its speed after a loss, but increase it only slowly?', [('Because this combination leads to a fair share and lets queues drain', True), ('Because increasing takes computing time', False)], 'You saw the difference between two senders melt away.')),
    PROJECT('tcp-project', 'Read a real transfer', 'intermediate', 60, ['TCP', 'Wireshark', 'measurement'],
            P('Come back to this after [Wireshark](#wireshark). This project uses that program, which comes after packet capture.'),
            H3('Record'), P('Start a capture with the filter `tcp port 443`, download a file of about 50 MB with `curl -o /dev/null`, and stop.'),
            H3('Look at the shape'), P('In Wireshark choose Statistics, TCP Stream Graphs, Time Sequence (tcptrace). The slope is the speed. Find the start with its doubling, and any step or gap.'),
            H3('Explain it'), P('Read round trip, window scale and maximum segment size from the handshake. Calculate the bandwidth–delay product. Was the transfer limited by the window, by losses or by the line? Write three sentences and support each with a packet number.')),
    H2('See it for real: watch the kernel at work', 'real'),
    SH('''
    networkQuality -v                                    # speed and responsiveness under load
    netstat -s -p tcp | grep -iE 'retransmit|duplicate ack|sack recovery'
    sysctl net.inet.tcp | grep -E 'sack|win_scale|rfc1323|delayed_ack'
    '''),
    P('On Linux `ss -ti` shows the values from this chapter for every open connection: `rto`, `rtt`, `cwnd`, `retrans`, and the name of the method, usually `cubic` or `bbr`. CUBIC is the usual method on Linux: like the loss-based control above, it slows down when it sees a loss.'),
    TEXT('''
    $ ss -ti dst 203.0.113.5
    ESTAB 0 0 192.168.1.20:51112 203.0.113.5:443
         cubic wscale:9,7 rto:236 rtt:35.4/1.2 mss:1448 cwnd:42 ssthresh:38 retrans:0/3 delivery_rate 13.7Mbps
    '''),
    P('Read it: 42 packets may be under way, the round trip is 35 ms with little variation, and three packets had to be repeated so far. 42 × 1,448 bytes per 35.4 ms are 13.7 Mbit/s, exactly the delivery rate at the end. The complete standard is [RFC 9293](https://www.rfc-editor.org/rfc/rfc9293). Van Jacobson’s paper [Congestion Avoidance and Control](https://ee.lbl.gov/papers/congavoid.pdf) from 1988 is still a pleasure to read.'),
    H2('Key terms and what comes next', 'glossary-and-next-steps'),
    P('A connection starts with an address, and people know only names. Next: [DNS](#dns) finds the address behind a name. Later, [HTTP/2, QUIC and HTTP/3](#webproto) shows why a new protocol replaced TCP for the web.'),
]

CHAPTER = chapter('tcp', 'TCP: Reliable on an Unreliable Network',
                  'Sequence numbers, timeouts, windows and queues: how a billion bytes arrive intact and share the line.', 'ports', 95,
                  ['Explain how TCP finds and repairs losses', 'Calculate what limits the speed of a connection', 'Recognise bufferbloat and the Nagle stall', 'Read cwnd, rtt and rto on a live system'],
                  blocks, [('sequence number', 'the number TCP gives to each byte of a conversation'),
                           ('selective acknowledgement', 'an answer that lists what arrived beyond a gap'),
                           ('RTO', 'the time after which a sender repeats an unanswered packet'),
                           ('receive window', 'how many more bytes the receiver is ready to take'),
                           ('bandwidth–delay product', 'the amount of data that fits into a path: speed times round trip'),
                           ('congestion window', 'how much the sender allows itself, according to what the network seems to bear'),
                           ('bufferbloat', 'long delays caused by queues that are too large'),
                           ('Happy Eyeballs', 'trying IPv6 and shortly after IPv4, and using whichever answers first')],
                  part='net', file='16a-tcp.gm',
                  needs=['networks', 'ports', 'py-flow'],
                  summary=[
                      'TCP numbers every byte. An acknowledgement names the next byte the receiver still needs, so loss, duplicates and disorder can be repaired.',
                      'A missing packet is sent again. SACK tells the sender which later bytes already arrived, so it need not repeat them.',
                      'The retransmission timeout follows the measured round trip. Waiting too little repeats packets that are only late.',
                      'The receive window and the congestion window both limit how much may be in flight. Bufferbloat is delay from queues that are too large.',
                      'Nagle and a delayed ACK can wait for each other. Happy Eyeballs tries IPv6 and, a moment later, IPv4, and keeps the first answer.',
                  ])
