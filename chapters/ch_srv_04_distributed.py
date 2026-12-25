from more import *

blocks = [
    P('[Terraform and OpenTofu](#terraform) described the machines. Leslie Lamport once defined what happens when there is more than one of them: “A distributed system is one in which the failure of a computer you didn’t even know existed can render your own computer unusable.” As soon as a program runs on more than one machine, three things you have always relied on are gone. There is no common clock. A call can fail without telling you whether it was carried out. And half of the system can be dead while the other half continues happily. This chapter shows the ideas with which one nevertheless builds something dependable from undependable parts.'),
    H2('Idempotency: did it work?', 'doubt'),
    P('You send “transfer 100” to another machine. No answer comes. Was the message lost, or the machine, or only the answer? You cannot find out by waiting. If you do nothing, the transfer may be missing. If you send it again, it may happen twice.'),
    P('Nobody can solve this doubt, only make it harmless: the receiver must recognise a repetition. The sender gives each job a number of its own, and the receiver remembers the numbers it has dealt with. Then you may repeat as often as you like. This property is called **idempotency**. [HTTP and TLS](#http/methods) defines the word, and you have [practised the idempotency key on APIs](#apis/paging).'),
    RUN('''
    import random
    random.seed(4)

    class Bank:
        def __init__(self): self.balance, self.done = 0, {}
        def add(self, amount, job=None):
            if job is not None and job in self.done:
                return self.done[job]                              # the same answer as the first time
            self.balance += amount
            if job is not None:
                self.done[job] = self.balance
            return self.balance

    def call(f, *args):
        """A network that loses one message in four, on the way there or on the way back."""
        if random.random() < 0.25: raise TimeoutError
        result = f(*args)
        if random.random() < 0.25: raise TimeoutError
        return result

    for numbered in (False, True):
        bank = Bank()
        for n in range(100):
            while True:                                            # repeat until an answer comes
                try:
                    call(bank.add, 1, n if numbered else None)
                    break
                except TimeoutError:
                    pass
        print("with job numbers:   " if numbered else "without job numbers:", bank.balance, "instead of 100")
    '''),
    H2('Logical clocks: what came first?', 'order'),
    P('Two machines each write a time into their log. The clocks differ by a few milliseconds, and in that time a great deal happens. So the times do not tell you which was first. But do you need to know the time? Usually you want to know: **could** the one have influenced the other?'),
    P('For that a counter is enough. Every machine counts its events. It sends its count along with each message, and whoever receives a larger number jumps ahead.'),
    LAB('lamport', 'Send messages to and fro and watch the counters jump. Then find two events of which the smaller number did **not** come before the larger in any meaningful sense.'),
    P('If A influenced B, then A has the smaller number. The reverse does not hold. If you want to know that as well, give each machine a counter for **everybody**.'),
    LAB('vclock', 'Click on two events. Either one knew of the other, or they happened independently.'),
    EX('dist-ex-vclock', 'Compare two histories', 'py',
       'A vector clock is a dictionary from machine to count, and a missing entry means 0. Write `compare(a, b)`, which returns `"before"`, `"after"`, `"equal"` or `"concurrent"`. `a` is before `b` if no counter in `a` is larger and at least one is smaller. Then write `merge(a, b)`: the larger value for each machine.',
       '''
       def compare(a, b):
           names = a.keys() | b.keys()
           less = any(a.get(n, 0) < b.get(n, 0) for n in names)
           more = any(a.get(n, 0) > b.get(n, 0) for n in names)
           return {(False, False): "equal", (True, False): "before", (False, True): "after", (True, True): "concurrent"}[less, more]

       def merge(a, b):
           return {n: max(a.get(n, 0), b.get(n, 0)) for n in a.keys() | b.keys()}
       ''',
       hints=['Two questions decide everything: is anything smaller, is anything larger?'],
       starter='def compare(a, b):\n    return "before" if sum(a.values()) < sum(b.values()) else "after"\n\ndef merge(a, b):\n    return {**a, **b}',
       check='assert compare({"x": 1}, {"x": 2}) == "before" and compare({"x": 2, "y": 1}, {"x": 2}) == "after"\nassert compare({"x": 1, "y": 0}, {"x": 1}) == "equal"\nassert compare({"x": 2, "y": 1}, {"x": 1, "y": 5}) == "concurrent"\nassert merge({"x": 2, "y": 1}, {"x": 1, "y": 5, "z": 1}) == {"x": 2, "y": 5, "z": 1}\na, b = {"x": 3}, {"y": 1}\nassert compare(a, merge(a, b)) == "before" and compare(b, merge(a, b)) == "before"',
       why='“Concurrent” is the answer that a clock on the wall cannot give. Neither side knew of the other, so no order is right, and somebody has to decide what becomes of the two versions.'),
    P('“Concurrent” is the interesting case. Two people changed the same document without knowing of each other. A system that notices this can ask. One that simply keeps the later time silently throws one of the changes away.'),
    H3('Numbers for everybody'),
    LAB('snowflake', 'A thousand machines hand out numbers without asking each other. Never twice the same, and roughly sorted by time. Look at the four parts.'),
    P('Random UUIDs do not need machine numbers. Version 7 of the UUID standard puts the time in front, and that helps [database indexes](#db-engine), which like new entries to arrive at the end.'),
    H2('Replication, quorums and CAP: copies', 'copies'),
    P('One machine will die. So you keep copies. One is the **leader**: it accepts all changes, writes them into a log and sends the log to the others. When may it tell the customer “done”? If it waits for all, one slow copy stops everything. If it waits for none, a sudden death takes the last changes with it.'),
    LAB('replication', 'Let the leader crash immediately after a write, once with waiting and once without. Count what is missing afterwards.'),
    P('The middle way is a majority. Write to W of N copies and ask R of them when reading. If R + W is larger than N, the two groups overlap, and at least one of those you ask has the newest value.'),
    LAB('quorum', 'Set N to 5 and find all pairs of R and W that never return anything stale. Which would you take if there are a thousand reads for every write?'),
    RUN('''
    import random
    random.seed(2)

    def stale(n, w, r, tries=20000):
        """How often does a reader miss the newest value, if the other copies have not caught up yet?"""
        missed = 0
        for _ in range(tries):
            has_it = set(random.sample(range(n), w))
            asked = random.sample(range(n), r)
            missed += not has_it.intersection(asked)
        return missed / tries

    for w, r in [(1, 1), (2, 1), (2, 2), (3, 1), (1, 3)]:
        print(f"N=3 W={w} R={r}: R+W={r + w}  stale in {stale(3, w, r):5.1%}")
    '''),
    H3('CAP theorem: when the cable breaks', 'when-the-cable-breaks'),
    P('Now the connection between the two halves of your system breaks. Both halves are alive. A customer writes to the left one. What does the right one say if somebody asks?'),
    LAB('cap', 'Cut the network. Then choose: may both go on answering, although they contradict each other, or does one side refuse?'),
    P('This is the **CAP theorem**, and it is less dramatic than its reputation. It says nothing about normal operation. It says: during a break you have to decide between a possibly wrong answer and none. For the number of likes you take the first, for the last seat on the plane the second.'),
    H3('Consistency models: how right is right?', 'how-right-is-right'),
    P('Between “always exact” and “some time or other” there are well-defined intermediate stages. The strictest, **linearisable**, feels like a single computer: whoever asks after a write sees it.'),
    LAB('consistency', 'Pick a history and decide before the lab does: is there an order of events that explains all answers?'),
    TABLE(['Promise', 'Means', 'You feel its absence when'], [
        ['Linearisable', 'like one machine', 'two people get the last seat'],
        ['Read your own writes', 'you see at least your own change', 'your comment is gone after sending and reappears after a minute'],
        ['Causal', 'nobody sees an answer before the question', 'a reply appears without the message it refers to'],
        ['Eventual', 'some time or other all agree', 'the number of likes jumps back and forth'],
    ]),
    H2('Consensus and Raft: agreeing on a leader', 'consensus'),
    P('Who is the leader if the old one is silent? Is it dead, or only slow? If two consider themselves the leader, both write, and the data split. That is called **split brain**, and it has ruined many databases. The solution is an election with one simple rule: only whoever has a **majority** may lead. There cannot be two majorities.'),
    LAB('raft', 'Let one node run out of patience and stand for election. Then let three stand at the same time and see that nobody wins, and that this does no harm.'),
    P('The method is called **Raft**. Time is divided into terms, and each has at most one leader. Everybody votes once per term. The waiting times are random, so that they rarely stand at the same time.'),
    LAB('raftlog', 'The leader distributes entries. Watch when one becomes final: as soon as a majority has it. Then try the case that made the inventors add a rule.'),
    EX('dist-ex-commit', 'What is final?', 'py',
       'The leader knows for every node, itself included, up to which entry its log agrees with the leader’s: `match`, a list of numbers. `terms[i]` is the term in which entry number i+1 was written. Write `committed(match, terms, current)`: the highest entry number that is stored on a majority **and** was written in the current term. Return 0 if there is none. (Older entries become final together with it, not on their own.)',
       '''
       def committed(match, terms, current):
           majority = sorted(match, reverse=True)[len(match) // 2]
           for n in range(majority, 0, -1):
               if terms[n - 1] == current:
                   return n
           return 0
       ''',
       hints=['Sort the numbers from high to low. The one in the middle is reached by a majority.', 'With five nodes that is the third one.'],
       starter='def committed(match, terms, current):\n    return max(match)',
       check='assert committed([5, 5, 3, 2, 1], [1, 1, 2, 2, 2], 2) == 3\nassert committed([4, 4, 4], [1, 1, 1, 1], 1) == 4\nassert committed([4, 4, 1], [1, 1, 2, 2], 3) == 0, "an entry from an older term is not final by itself"\nassert committed([3, 1, 1], [1, 1, 1], 1) == 1\nassert committed([3, 0, 0], [1, 1, 1], 1) == 0\nassert committed([2, 3], [1, 1, 1], 1) == 2, "two nodes: both are needed"',
       why='The second condition looks superfluous, and it was found through a counterexample: an old entry on a majority can still be overwritten by a later leader. Only when an entry of the current term follows it, can nobody win an election without having both.'),
    P('Three nodes survive one failure, five survive two. Four are no better than three: a majority of four is three, so again only one may be missing. That is why such clusters always have an odd number. `etcd`, the memory of [Kubernetes](#containers), Consul and many databases are built on Raft.'),
    H2('Sharding: who has what?', 'sharding'),
    P('If the data do not fit on one machine, they are distributed. The obvious rule is `hash(key) % machines`. It works perfectly until a machine is added. Then the remainder changes for nearly every key, and nearly everything has to move.'),
    LAB('chash', 'Add a machine and look at how few keys move. Then remove one: only its neighbours get more to do.'),
    EX('dist-ex-ring', 'Build the ring', 'py',
       'Write a class `Ring(nodes, points=100)` with `owner(key)`. Every node stands at `points` places on a circle of numbers. The place is `h(f"{node}#{i}")`. A key belongs to the first place at or after `h(key)`, and after the last one it starts again at the beginning. `h` is given. Use `bisect`.',
       '''
       import bisect, hashlib

       def h(text):
           return int.from_bytes(hashlib.sha256(text.encode()).digest()[:8], "big")

       class Ring:
           def __init__(self, nodes, points=100):
               self.places = sorted((h(f"{node}#{i}"), node) for node in nodes for i in range(points))
               self.numbers = [p for p, _ in self.places]

           def owner(self, key):
               i = bisect.bisect_left(self.numbers, h(key)) % len(self.places)
               return self.places[i][1]
       ''',
       hints=['Sort the pairs of place and node.', '`% len(...)` takes care of the jump from the end to the beginning.'],
       starter='import bisect, hashlib\n\ndef h(text):\n    return int.from_bytes(hashlib.sha256(text.encode()).digest()[:8], "big")\n\nclass Ring:\n    def __init__(self, nodes, points=100):\n        self.nodes = list(nodes)\n\n    def owner(self, key):\n        return self.nodes[h(key) % len(self.nodes)]',
       check='from collections import Counter\nkeys = [f"user{i}" for i in range(4000)]\na, b = Ring(["n1", "n2", "n3", "n4"]), Ring(["n1", "n2", "n3", "n4", "n5"])\nmoved = [k for k in keys if a.owner(k) != b.owner(k)]\nassert all(b.owner(k) == "n5" for k in moved), "keys may only move to the new node"\nassert 0.1 < len(moved) / len(keys) < 0.3, len(moved)\nassert min(Counter(map(a.owner, keys)).values()) > 600, "too uneven: use many places per node"',
       why='If a node is added, it takes only the pieces directly in front of its own places. With `hash(key) % n` almost every key would move. The hundred places per node make sure that the shares become roughly equal.'),
    H2('Gossip and failure detection: news and deaths', 'gossip'),
    P('In a group of a thousand machines nobody can keep an eye on everybody. So they do what people do. Each tells a few others what it has just heard.'),
    LAB('gossip', 'Follow a piece of news from one node to all. Then double the number of nodes: it takes just one or two rounds longer.'),
    P('And how does one notice that somebody is missing, without declaring dead a machine whose cable merely wobbles? Ask others to look as well.'),
    LAB('swim', 'Cut only the direct connection. The node remains alive, because a neighbour vouches for it. Then cut all of them.'),
    H2('CRDTs: merging without agreement', 'crdt'),
    P('Agreeing takes time and needs a connection. Two people editing the same list on a plane have neither. There are data types built in such a way that the copies can always be merged, in any order and as often as you like, with the same result. They are called **CRDTs**.'),
    LAB('crdt', 'Count on both sides while they are separated, then merge. Compare with “the last one wins”.'),
    RUN('''
    def merge(a, b):
        """A counter with one number per device: take the larger of each."""
        return {d: max(a.get(d, 0), b.get(d, 0)) for d in a.keys() | b.keys()}

    phone, laptop = {"phone": 3}, {"laptop": 2}                    # counted offline
    print("merged:           ", sum(merge(phone, laptop).values()))
    print("other way round:  ", sum(merge(laptop, phone).values()))
    print("merged twice:     ", sum(merge(merge(phone, laptop), laptop).values()))
    '''),
    P('Shared documents and notes that synchronise without a central server work like this, for example with the library Automerge.'),
    H2('Sagas: undo a long transaction step by step', 'saga'),
    P('Booking a trip: flight at one company, hotel at another, payment at a third. No common database, no common transaction. So each step is a local transaction of its own, and for every step you write down its undoing in advance. If the hotel says no, the flight has to be cancelled. Had the money been taken first, it would have to be refunded. Such a chain of steps and their undoings is a **saga**.'),
    LAB('saga', 'Let the third step fail and watch the way back.'),
    P('In contrast to a [database transaction](#db-tx), others can see the intermediate states. For a while there is a flight without a hotel. That has to be acceptable, and the design has to say what a customer sees in that moment. For some steps there is no undo at all. An e-mail remains sent. So such steps come last.'),
    H2('The fallacies of distributed computing: eight mistakes in thinking', 'fallacies'),
    P('Engineers at Sun Microsystems collected them in the 1990s. Every beginner believes them, and every system that relies on one fails sooner or later.'),
    TABLE(['You think', 'In truth'], [
        ['The network is reliable', 'Every call needs a time-out and an answer to “and if not?”'],
        ['A call costs no time', 'A hundred calls one after the other of 2 ms each are 0.2 s'],
        ['There is plenty of bandwidth', 'Until somebody fetches all columns of all rows'],
        ['The network is secure', 'Encrypt inside as well'],
        ['The network never changes', 'Addresses, names and routes change during operation'],
        ['There is one administrator', 'The other side updates when it suits them'],
        ['Transport costs nothing', 'Look at the item “data transfer” on the bill'],
        ['The network is uniform', 'The satellite link and the data centre use the same program'],
    ]),
    P('And the most important advice of this chapter: **do not distribute as long as you do not have to.** One large server with a good backup beats three small ones with a consensus protocol in nearly every respect, for longer than most people believe.'),
    H2('Practice', 'practice'),
    CHECK('dist-check', 'Check your understanding',
          Q('A call ended with a time-out. What do you know?', [('Nothing about whether it was carried out', True), ('It was not carried out', False), ('It was carried out', False)], 'The request or the answer may have been lost.'),
          Q('How many nodes may fail in a Raft cluster of five?', [('2', True), ('1', False), ('3', False)], 'Three of five are a majority.'),
          Q('N = 3, W = 2, R = 1. Can a reader see an old value?', [('Yes, 1 + 2 is not larger than 3', True), ('No', False)], 'The one that is asked could be the one that has not heard yet.'),
          Q('Two edits have vector clocks {a: 2, b: 1} and {a: 1, b: 3}. What does that mean?', [('They were made independently of each other', True), ('The second is newer', False)], 'Each is ahead in one component.')),
    PROJECT('dist-project', 'Pull the plug', 'advanced', 90, ['consensus', 'etcd', 'Docker'],
            H3('Build'), P('The folder [labs/containers/etcd](https://github.com/JUPiTER-JVCK/CODEX_LMS/tree/main/labs/containers/etcd) in this book’s repository contains a Compose file with three nodes and a small program `pause.py`, which writes a number ten times a second and reports every gap. Start the nodes with `docker compose up -d`. Write a value with `docker exec etcd1 etcdctl put colour green` and read it from another node.'),
            H3('Break'), P('Find the leader. Run `python3 pause.py 20`, and kill the leader with `docker kill` meanwhile. How long is the gap? Is a number missing that was confirmed? Then stop a second node. What does the third one say to a write, and to a read? Try the read again with `--consistency=s`, which allows old answers.'),
            H3('Divide'), P('Start all again and separate one node with `docker network disconnect raft_default etcd1`. Try to write on both sides. Connect it again with `docker network connect` and ask it for the value.')),
    H2('See it for real: who is the leader?', 'real'),
    TERM('''
    $ docker exec etcd1 etcdctl --endpoints=etcd1:2379,etcd2:2379,etcd3:2379 endpoint status -w table
    |  ENDPOINT  |        ID        | VERSION | DB SIZE | IS LEADER | RAFT TERM | RAFT INDEX |
    | etcd1:2379 | ade526d28b1f92f7 |   3.6.6 |   20 kB |     false |         2 |          9 |
    | etcd2:2379 | d282ac2ce600c1ce |   3.6.6 |   20 kB |     false |         2 |          9 |
    | etcd3:2379 | bd388e7810915853 |   3.6.6 |   20 kB |      true |         2 |          9 |
    $ python3 pause.py 14 &
    $ docker kill etcd3
    no write for 2.2 s, then number 31 was accepted
    http://127.0.0.1:12379 has 113 numbers; missing although confirmed: none
    http://127.0.0.1:22379 has 113 numbers; missing although confirmed: none
    http://127.0.0.1:32379 does not answer: <urlopen error [Errno 111] Connection refused>
    '''),
    P('(A few columns of the table are left out.) Two seconds without a leader, one election, and nothing that was confirmed is lost. That is the whole promise of consensus in three lines.'),
    P('The [Raft page](https://raft.github.io/) has a simulation and the paper, which was written with the declared aim of being understandable. [Jepsen](https://jepsen.io/analyses) pulls the plug on well-known databases and reports what they promised and what they kept. The standard book is *Designing Data-Intensive Applications* by Martin Kleppmann and Chris Riccomini.'),
    H2('Key terms and what comes next', 'glossary-and-next-steps'),
    P('Next: [Reliability](#reliability), how to keep all of this running.'),
]

CHAPTER = chapter('distributed', 'Distributed Systems: Agreeing Without a Clock',
                  'Order, copies, majorities and gossip: dependable results from machines that fail.', 'terraform', 130,
                  ['Make repeated messages harmless', 'Order events without a common clock', 'Choose N, R and W and explain CAP', 'Explain how Raft elects a leader and commits an entry'],
                  blocks, [
                           ('Lamport clock', 'a counter that respects cause and effect between machines'),
                           ('vector clock', 'one counter per machine, which also shows when two events were independent'),
                           ('quorum', 'the number of nodes that have to agree'),
                           ('CAP theorem', 'during a network split you must choose between consistent answers and answers at all'),
                           ('consensus', 'several machines agreeing on one value or one order despite failures'),
                           ('split brain', 'two parts of a system that both consider themselves the leader'),
                           ('consistent hashing', 'distributing keys so that few of them move when a machine is added'),
                           ('CRDT', 'a data type whose copies can be merged without conflicts'),
    ('saga', 'a chain of local transactions, each with an action that undoes it'),],
                  part='srv', file='40a5-distributed.gm', level='advanced',
                  needs=['db-tx', 'containers', 'structures'],
                  summary=['A call that times out tells you nothing about whether it was carried out. Idempotency makes a repetition harmless: the receiver remembers the job number.',
                           'Wall clocks do not order events on different machines. A Lamport clock respects cause; a vector clock also shows when two events were independent.',
                           'Copies survive the death of one machine. A quorum with R + W larger than N overlaps, so a reader can find the newest value. During a split you choose between a possibly wrong answer and none.',
                           'Raft elects a leader by majority and commits an entry when a majority has it and it was written in the current term.',
                           'Do not distribute as long as you do not have to. One large server with a good backup beats three small ones with a consensus protocol for longer than most people believe.'])
