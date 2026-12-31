from more import *

blocks = [
    P('A VPN carries your packets to another network. Those packets still have to find a way. Your packet to a server in Japan passes through perhaps fifteen routers of five companies. None of them knows the way. Each knows only its neighbours and has a list: “addresses that start like this, over there”. How do these lists come about, on a million machines, without anybody in charge? How do they repair themselves when an excavator cuts a cable? And what happens when somebody lies? This chapter follows the packet inwards, from the switch in the cupboard to the agreement that holds the internet together.'),
    H2('Spanning tree, VLANs and multicast: one building, no loops', 'lan'),
    P('Switches learn where each device is by watching where its frames come from, as you saw in [How Networks Work](#networks). What they do not know yet, they send everywhere. Now connect three switches in a triangle, for safety. A frame sent everywhere comes round again, and again, and is multiplied at every step. Within a second the network is dead.'),
    LAB('stptree', 'Switch the protocol off and send one broadcast. Then switch it on, find the port that is blocked, and cut a cable to see it wake up.'),
    P('The **Spanning Tree Protocol** keeps the redundant cables plugged in and unused. The root of the tree is the switch with the lowest number. If you do not choose one, the lowest hardware address decides, and that is often the oldest switch in the building.'),
    H3('Several networks on one cable'),
    P('Guests, cameras and accounting should not see each other, and nobody wants to buy three sets of switches. A **VLAN** is a number that a switch attaches to a frame. Only ports with the same number receive it. An **access port** belongs to one VLAN and sends frames untagged to the device. A **trunk** carries several VLANs on one cable and tags each frame. The **native VLAN** is the one VLAN a trunk may send untagged.'),
    LAB('vlan', 'Follow a frame through an access port and a trunk. Then try the trick with two tags, and stop it by changing the native VLAN.'),
    H3('One sender, many listeners'),
    LAB('multicast', 'Let two of six devices join the group. Then switch snooping off and see who else has to listen.'),
    P('Your devices use this all the time to find printers and speakers (see [DNS](#dns) on mDNS). On the open internet multicast hardly exists. Television over the internet sends each viewer a copy of their own. [Why that matters](#streaming/scale).'),
    H3('Two exits'),
    P('Two routers can share one exit address. **VRRP**, the Virtual Router Redundancy Protocol, lets the second take that address when the first fails.'),
    LAB('vrrp', 'Switch the first router off. The devices notice nothing, because the address of the exit has moved.'),
    H2('Forwarding: the decision in a router', 'forwarding'),
    P('A router looks at the destination and searches its table for **all** entries that fit. The most precise one wins, that is, the one with the longest prefix. You have done it by hand in [Addressing](#addressing). A large router does it many times a second.'),
    LAB('lpm', 'Enter an address that several entries match. Watch the walk through the tree and predict the exit.'),
    EX('rout-ex-lpm', 'Look up a route', 'py',
       'Write a class `Table` with `add(prefix, via)` and `lookup(address)`. Store the prefixes in a binary tree: every node is a dictionary with the keys `0`, `1` and `"via"`. Walk along the bits of the address from the top and remember the last `via` you passed. Return `None` if nothing fits. Use `ipaddress` to read the text.',
       '''
       import ipaddress

       class Table:
           def __init__(self):
               self.root = {}

           def add(self, prefix, via):
               net = ipaddress.ip_network(prefix)
               node, number = self.root, int(net.network_address)
               for i in range(net.prefixlen):
                   node = node.setdefault(number >> (31 - i) & 1, {})
               node["via"] = via

           def lookup(self, address):
               node, number = self.root, int(ipaddress.ip_address(address))
               best = node.get("via")
               for i in range(32):
                   node = node.get(number >> (31 - i) & 1)
                   if node is None:
                       break
                   best = node.get("via", best)
               return best
       ''',
       hints=['Bit number i from the top of a 32-bit number is `number >> (31 - i) & 1`.', 'The default route `0.0.0.0/0` has no bits. It belongs to the root.'],
       starter='import ipaddress\n\nclass Table:\n    def __init__(self):\n        self.routes = []\n\n    def add(self, prefix, via):\n        self.routes.append((ipaddress.ip_network(prefix), via))\n\n    def lookup(self, address):\n        # takes the first that fits, not the most precise\n        for net, via in self.routes:\n            if ipaddress.ip_address(address) in net:\n                return via',
       check='''
       t = Table()
       assert t.lookup("10.0.0.1") is None
       for prefix, via in [("0.0.0.0/0", "provider"), ("10.0.0.0/8", "office"), ("10.20.0.0/16", "lab"), ("10.20.30.40/32", "printer"), ("192.168.1.0/24", "home")]:
           t.add(prefix, via)
       want = {"8.8.8.8": "provider", "10.1.1.1": "office", "10.20.1.1": "lab", "10.20.30.40": "printer", "10.20.30.41": "lab", "192.168.1.77": "home", "192.168.2.1": "provider"}
       for a, v in want.items():
           assert t.lookup(a) == v, (a, t.lookup(a))
       ''',
       why='The deepest entry on the path is the most specific one, so the longest match comes by itself. Real routers do the same in special memory, many times a second.'),
    P('When several routes are equally good, **ECMP**, equal-cost multi-path, uses them all and keeps each conversation on one path.'),
    LAB('ecmp', 'If several ways are equally good, use them all, but keep each conversation on one. Count how evenly the hash distributes. Then see what happens when two routers in a row use the same hash.'),
    H2('OSPF and distance vector: how routers learn the way', 'learning'),
    P('Within one organisation there are two schools. The first is **distance vector**, which believes in **rumour**. Every router tells its neighbours how far it is from everything. The neighbours add one and pass it on.'),
    LAB('distvec', 'Let the news spread. Then cut a cable and watch two routers send each other in circles while the distance counts up.'),
    P('The trouble is that nobody knows where a rumour comes from. “I know a way of length 2” may be a way that leads through yourself. The second school is **OSPF**, Open Shortest Path First, which distributes **facts**. Every router reports only its own cables, to everybody. Then each has the complete map and computes the shortest way itself.'),
    LAB('ospf', 'Change the cost of one line and see who takes another route. Choose a different router as the start: same map, different tree.'),
    RUN('''
    import heapq
    LINKS = {("home", "east"): 1, ("home", "west"): 4, ("east", "west"): 1, ("east", "south"): 5, ("west", "south"): 1, ("south", "sea"): 2}
    MAP = {}
    for (a, b), cost in LINKS.items():
        MAP.setdefault(a, {})[b] = cost
        MAP.setdefault(b, {})[a] = cost

    def table(start):
        """Shortest ways from one router. For each destination: distance and first hop."""
        done, heap = {}, [(0, start, None)]
        while heap:
            distance, at, first = heapq.heappop(heap)
            if at in done:
                continue
            done[at] = (distance, first)
            for nxt, cost in MAP[at].items():
                if nxt not in done:
                    heapq.heappush(heap, (distance + cost, nxt, first or nxt))
        return done

    for to, (distance, first) in table("home").items():
        print(f"{to:6} distance {distance}  via {first}")
    '''),
    P('That is [Dijkstra’s method](#algorithms/graphs) from 1959, which you already used on graphs. It is the same method that finds the way in a map application. A router runs the same search on the map of its own organisation. The router keeps only the last column. Which way the packet takes after the next router is the next router’s business.'),
    H2('Between organisations: BGP', 'bgp'),
    P('The internet consists of around 80,000 **autonomous systems**: providers, universities, cloud companies, each with a number. Among them, nobody wants to publish a map, and “short” is not what counts, but “who pays whom”. So they use another protocol, **BGP**. A network announces: “I can reach these addresses, and this is the chain of networks it goes through.”'),
    LAB('bgp', 'Step down the ladder of rules. Then raise the local preference of a bad route and see it win before its length is even looked at.'),
    P('The chain has a second purpose. Whoever finds their own number in it discards the route. That makes loops impossible.'),
    H3('The liar'),
    P('BGP comes from a time when all participants knew each other. Whoever says “these addresses are mine” is believed. In 2008 Pakistan wanted to block YouTube within the country, announced a piece of YouTube’s addresses, and by mistake told the whole world. For about two hours the world’s videos ended in Pakistan. Others have done such things on purpose, to steal cryptocurrency for example.'),
    LAB('bgphijack', 'Announce the same prefix and see who falls for it: only those who are closer to the liar. Then announce a more precise one. Now it is everybody, because of the rule from the beginning of this chapter.'),
    P('The counter-measure is called **RPKI**. The owner of addresses signs a note saying which network may announce them, and how finely divided. Routers check it and throw away what contradicts it.'),
    LAB('rpki', 'Try all four announcements with checking on. Then think about which lie still gets through.'),
    EX('rout-ex-rpki', 'Check an announcement', 'py',
       'A signed note is `(prefix, longest, origin)`: the network `origin` may announce `prefix` and parts of it up to the length `longest`. Write `check(notes, prefix, origin)`. If no note covers the announced prefix, return `"not found"`. If at least one covering note has the right origin and allows the length, return `"valid"`, otherwise `"invalid"`.',
       '''
       import ipaddress

       def check(notes, prefix, origin):
           announced = ipaddress.ip_network(prefix)
           covering = [(longest, who) for net, longest, who in notes if announced.subnet_of(ipaddress.ip_network(net))]
           if not covering:
               return "not found"
           if any(who == origin and announced.prefixlen <= longest for longest, who in covering):
               return "valid"
           return "invalid"
       ''',
       hints=['`a.subnet_of(b)` is true if a lies within b or equals it.', 'One good note is enough, whatever the others say.'],
       starter='import ipaddress\n\ndef check(notes, prefix, origin):\n    for net, longest, who in notes:\n        if net == prefix:\n            return "valid" if who == origin else "invalid"\n    return "not found"',
       check='N = [("203.0.112.0/22", 23, 64500), ("203.0.112.0/22", 22, 64501), ("198.51.100.0/24", 24, 64502)]\nassert check(N, "203.0.112.0/22", 64500) == "valid"\nassert check(N, "203.0.112.0/22", 64501) == "valid"\nassert check(N, "203.0.113.0/24", 64500) == "invalid", "too precise"\nassert check(N, "203.0.112.0/23", 64501) == "invalid"\nassert check(N, "203.0.112.0/22", 64666) == "invalid"\nassert check(N, "192.0.2.0/24", 64500) == "not found"',
       why='“Not found” is not “invalid”. Most networks refuse only what contradicts a signed note, because otherwise everybody without a note would disappear from the internet. The `longest` field prevents an attacker from announcing a smaller piece, which would win as the longer match.'),
    P('More than half of all routes now carry such a note, and the largest networks refuse what is invalid. What remains is a liar who puts the right number at the end of an invented chain. For that a second kind of note is being introduced, called **ASPA**: a network signs the list of its providers, and a chain that contradicts the list is refused. The registries accept such notes since the end of 2025, and so far few networks have written one.'),
    H2('Anycast: one address in a hundred places', 'anycast'),
    P('If two networks announce the same address, everybody takes the nearer one. That can be a hijack, or a very good idea. The address 1.1.1.1 stands in over three hundred cities.'),
    LAB('anycast', 'Switch one location off. Its visitors arrive elsewhere, without a change of address.'),
    P('That works beautifully for single questions, as in DNS. It also spreads an attack from the whole world over all locations. With long connections care is needed: if the route changes in the middle, the packets reach a machine that has never heard of the conversation.'),
    H2('MPLS and VXLAN: networks on top of networks', 'overlays'),
    P('Providers often do not want to look at addresses at every step. **MPLS**, Multiprotocol Label Switching, attaches a short label at the entrance, and inside only the label is read.'),
    LAB('mpls', 'Push, swap, pop. Follow the label from hop to hop.'),
    P('Data centres have the opposite problem. Ten thousand customers each want their private network, with the same addresses, on the same cables. **VXLAN** wraps the customer’s Ethernet frame in a UDP packet, with the customer number on the envelope.'),
    LAB('vxlan', 'Send a frame from one customer’s machine to another across the building. Compare the outer and the inner addresses.'),
    P('The private network you click together in a [cloud](#cloud) is made of such envelopes. Remember that each costs 50 bytes, which is why large packets sometimes get lost there. See the [MTU problem](#vpn/mtu).'),
    H2('NTP: what time is it?', 'time'),
    P('Routers, logs, certificates and one-time codes all need the right time. **NTP**, the Network Time Protocol, supplies that time, and the question is trickier than it looks: the answer “it is 12:00:00” is already out of date when it arrives, and you do not know by how much.'),
    LAB('ntp', 'Move the delays of both directions. As long as they are equal, the error is zero, however large they are. Make them different and see what remains.'),
    RUN('''
    def ntp(t1, t2, t3, t4):
        """t1 sent and t4 received by our clock, t2 received and t3 sent by the server's clock."""
        return ((t2 - t1) + (t3 - t4)) / 2, (t4 - t1) - (t3 - t2)

    ours_is_behind_by = 5.000
    for there, back in [(0.020, 0.020), (0.200, 0.200), (0.080, 0.020)]:
        t1 = 100.0
        t2 = t1 + there + ours_is_behind_by
        t3 = t2 + 0.001
        t4 = t3 - ours_is_behind_by + back
        offset, delay = ntp(t1, t2, t3, t4)
        print(f"there {there:.3f} back {back:.3f}: offset {offset:.3f}, error {offset - ours_is_behind_by:+.3f}, round trip {delay:.3f}")
    '''),
    H2('Practice', 'practice'),
    CHECK('rout-check', 'Check your understanding',
          Q('A table contains 10.0.0.0/8 and 10.20.0.0/16. Where does a packet to 10.20.3.4 go?', [('To the exit of the /16', True), ('To the exit of the /8', False), ('To both', False)], 'The longest matching prefix wins.'),
          Q('Three switches are connected in a triangle without spanning tree. Somebody sends one broadcast. What happens?', [('It circles and multiplies until the network stands still', True), ('It is delivered three times', False)], 'Ethernet frames have no counter that would stop them.'),
          Q('Why does a hijack with a more precise prefix catch everybody?', [('Routers prefer the longest prefix, regardless of distance', True), ('It is encrypted', False)], 'The length of the chain is compared only between equal prefixes.'),
          Q('What does RPKI check?', [('Whether the network at the end of the chain may announce these addresses', True), ('Whether every step of the chain is genuine', False)], 'It checks the origin and the length, not the way.')),
    P('To run the Linux tools for this project, see [the Linux options for a Mac](#os-internals/practice).'),
    PROJECT('rout-project', 'A network in a box', 'advanced', 120, ['routing', 'containers', 'OSPF', 'BGP'],
            H3('Build it'), P('Install [containerlab](https://containerlab.dev/) on a Linux machine or in a virtual machine. A container is a Linux process kept apart from the rest of the machine; [Containers](#containers) explains them later. Describe four routers with FRRouting, a routing suite, in a small file: two in network 65001, two in 65002, connected in a ring.'),
            H3('Let them learn'), P('Switch on OSPF inside each network and BGP between them. Look at the tables with `vtysh -c "show ip route"`. `vtysh` is the FRRouting shell. Follow a packet with `traceroute`.'),
            H3('Break it'), P('Cut one line while a `ping` is running and count the lost packets. Then let 65002 announce a more precise piece of an address range that belongs to 65001. Write down what you see, and which filter would have prevented it.')),
    H2('See it for real: the internet’s own map', 'real'),
    SH('''
    netstat -rn -f inet | head -12                               # your own table
    traceroute -a -q1 -w1 www.u-tokyo.ac.jp                      # -a adds the number of the network at each step
    curl -s 'https://stat.ripe.net/data/routing-status/data.json?resource=1.1.1.0/24' | jq '.data | {origins, visibility}'
    '''),
    P('[RIPEstat](https://stat.ripe.net/) shows for any address who announces it, since when, and what it looked like in the past. [bgp.tools](https://bgp.tools/) does the same more compactly. At [isbgpsafeyet.com](https://isbgpsafeyet.com/) you can test whether your provider throws away invalid routes. The story of the Pakistan incident, minute by minute, is told by [RIPE](https://www.ripe.net/publications/news/youtube-hijacking-a-ripe-ncc-ris-case-study/).'),
    H2('Key terms and what comes next', 'glossary-and-next-steps'),
    P('A packet can get stuck in a loop, take a lying route, or vanish because an envelope made it too large. Next: [Troubleshooting a Network](#troubleshoot) finds the layer that failed.'),
]

CHAPTER = chapter('routing', 'Switching and Routing: How Packets Find the Way',
                  'From spanning tree in the cupboard to BGP between continents, with everything that breaks in between.', 'vpn', 115,
                  ['Explain why loops kill a network and how VLANs separate it', 'Look up a route by longest prefix', 'Compare OSPF and BGP', 'Explain a route hijack and how RPKI limits it'],
                  blocks, [('spanning tree', 'the loop-free selection of links that switches agree on'),
                           ('VLAN', 'a separate network on shared switches, marked by a number in the frame'),
                           ('OSPF', 'a routing protocol in which every router knows the whole map of its organisation'),
                           ('autonomous system', 'a network under one management with a number of its own'),
                           ('BGP', 'the protocol with which networks tell each other which addresses they can reach'),
                           ('RPKI', 'signed statements about which network may announce which addresses'),
                           ('anycast', 'one address announced from many places'),
                           ('VXLAN', 'Ethernet frames wrapped in UDP, to run private networks over a shared one')],
                  part='net', file='18b-routing.gm',
                  needs=['addressing', 'networks', 'algorithms'],
                  summary=[
                      'Spanning tree keeps spare cables unused so a broadcast cannot circle. A VLAN is a number on a frame, and only ports with that number receive it.',
                      'A router searches every matching route and keeps the longest prefix. The same rule is why a more precise hijack wins.',
                      'Inside one organisation, distance vector spreads rumours of distance, and OSPF floods a map and runs Dijkstra’s method.',
                      'Between organisations, BGP announces address ranges and the chain of networks. RPKI checks who may announce a range, not every step of the path.',
                      'Anycast puts one address in many places. MPLS forwards on a label, and VXLAN wraps a customer frame. NTP sets a clock from four timestamps.',
                  ])
