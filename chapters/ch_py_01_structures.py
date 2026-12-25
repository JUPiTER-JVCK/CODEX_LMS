from more import *

blocks = [
    P('[Python Data Structures](#py-data) treated a list, a dictionary and a set as tools you already know how to call. A program looks up a million addresses in a list and runs for three hours. Somebody changes two characters, and it takes a second. The two characters are `{}` instead of `[]`. This chapter is about such changes. It shows what really happens inside the containers you have been using, why each is quick at some things and hopeless at others, and how to choose. You will build the most important ones yourself, once, so that afterwards you can use the ready-made ones with a clear conscience.'),
    P('Two sentences from [Thinking Like a Programmer](#thinking/complexity-how-cost-grows) are enough as preparation. **O(n)** means: twice the data, twice the work. **O(log n)** means: twice the data, one step more.'),
    H2('The dictionary: where would it be if it were here?', 'hash'),
    P('Looking for a name in a list, you ask every entry. A **hash table** turns the question round. It computes from the name a number, takes the remainder, and that is the shelf on which the thing must lie. One step, whether there are ten entries or ten million.'),
    LAB('hashtable', 'Insert keys until two want the same shelf. Compare the two ways of dealing with it: a chain on the shelf, or the next free place.'),
    P('The more shelves are taken, the more often two collide. So the table grows when it is about two thirds full: twice as many shelves, and everything is put away again. That one insertion takes long. Spread over all insertions, each still costs a constant amount. That average, with a few expensive operations paid for by many cheap ones, is the **amortised cost**.'),
    EX('struct-ex-hash', 'Build a dictionary', 'py',
       'Write a class `Map` with `set(key, value)`, `get(key, default=None)` and `len()`. Use a list of 8 shelves at the start, each a list of `[key, value]` pairs. Choose the shelf with `hash(key) % len(self.shelves)`. Setting an existing key replaces its value. When there are more entries than two thirds of the shelves, double their number and put everything away again.',
       '''
       class Map:
           def __init__(self):
               self.shelves, self.count = [[] for _ in range(8)], 0

           def _shelf(self, key):
               return self.shelves[hash(key) % len(self.shelves)]

           def __len__(self):
               return self.count

           def get(self, key, default=None):
               for k, v in self._shelf(key):
                   if k == key:
                       return v
               return default

           def set(self, key, value):
               for pair in self._shelf(key):
                   if pair[0] == key:
                       pair[1] = value
                       return
               self._shelf(key).append([key, value])
               self.count += 1
               if self.count * 3 > len(self.shelves) * 2:
                   old, self.shelves = self.shelves, [[] for _ in range(len(self.shelves) * 2)]
                   for shelf in old:
                       for pair in shelf:
                           self._shelf(pair[0]).append(pair)
       ''',
       hints=['Look for the key on its shelf first. Only if it is not there, append.', 'After doubling, the remainder of every key is different. That is why everything has to be put away again.'],
       starter='class Map:\n    def __init__(self):\n        self.shelves, self.count = [[]], 0        # one shelf: works, and is as slow as a list\n\n    def __len__(self):\n        return self.count\n\n    def get(self, key, default=None):\n        for k, v in self.shelves[0]:\n            if k == key:\n                return v\n        return default\n\n    def set(self, key, value):\n        self.shelves[0].append([key, value])\n        self.count += 1',
       check='m = Map()\nfor i in range(1000):\n    m.set(f"host{i}", i)\nassert len(m) == 1000 and m.get("host777") == 777 and m.get("nobody") is None and m.get("nobody", 0) == 0\nm.set("host5", "new")\nassert m.get("host5") == "new" and len(m) == 1000\nassert max(len(s) for s in m.shelves) < 15, "shelves too full: did you double them?"\nassert len(m.shelves) >= 1500',
       why='The number of the shelf comes from the key itself, so nobody has to search. Growing early keeps the shelves short. A single growth is expensive, but it happens so rarely that each entry pays only a constant share of it.'),
    TABLE(['Consequence', 'In Python'], [
        ['The hash of a key must not change', 'Lists cannot be keys, tuples can'],
        ['There is no order by value', '“All names between K and M” means looking at everything'],
        ['An attacker who can choose the keys could put them all on one shelf', 'Python mixes in a random number at every start, see [The Browser’s Defences](#sec-web/complexity)'],
        ['`x in some_list` in a loop is a trap', 'Make it a `set` first'],
    ]),
    H2('In order: trees', 'trees'),
    P('For questions about ranges the data must stay sorted. A sorted list finds quickly, but inserting means moving everything behind it. A **search tree** can do both: smaller to the left, larger to the right. As long as it is bushy, a million entries are twenty steps away.'),
    P('It is not bushy by itself. Insert numbers that are already sorted, and each hangs below the one before. The tree has become a list with extra effort. So balanced trees turn a branch whenever one side gets too long.'),
    LAB('avl', 'Insert 1 to 7 in order and watch the rotations. Seven sorted numbers, three levels.'),
    P('Python has no such tree in its standard library. For moderate amounts `bisect` on a sorted list is enough, because moving memory is very fast. Databases use a flat and very wide relative of it, the [B-tree](#db-engine).'),
    H3('Trees that spell'),
    P('If the keys are words or addresses, the path itself can be the key. That is a **trie**. All words with the same beginning share the start of the way.'),
    LAB('trie', 'Type two letters and see everything that begins with them. Later, routers use the same structure for [routes](#routing/forwarding).'),
    H2('Who is next? The heap', 'heap'),
    P('Often you do not need complete order. You only want the smallest, again and again: the next alarm, the nearest place, the most urgent job. A **heap** promises just one thing, that every parent is smaller than its children. That is cheap to maintain, and the smallest is always at the top.'),
    LAB('heap', 'Push a few numbers and take the smallest away. Look at the flat list next to the tree: the children of place i are at 2i+1 and 2i+2.'),
    RUN('''
    import heapq

    jobs = []
    for urgency, order, what in [(3, 1, "write report"), (1, 2, "server on fire"), (2, 3, "call back"), (1, 4, "door open")]:
        heapq.heappush(jobs, (urgency, order, what))
    while jobs:
        print(heapq.heappop(jobs))

    print("the 3 largest of a million:", heapq.nlargest(3, (i * 7919 % 1_000_003 for i in range(1_000_000))))
    '''),
    P('The second number, a running one, decides between equal urgencies, so that nobody waits for ever. The last line keeps only three numbers in memory, not a million.'),
    H2('Union-find: same group or not?', 'unionfind'),
    P('Two computers are connected if there is some path between them. Cables are added one at a time. Are A and Q connected now? The structure for this question is astonishingly short. Everybody points to somebody, and following the pointers leads to a representative. Two elements belong together if they have the same one.'),
    LAB('unionfind', 'Join pairs and watch the trees grow flat. Then ask about two elements far apart.'),
    RUN('''
    parent = {}

    def find(x):
        parent.setdefault(x, x)
        while parent[x] != x:
            parent[x] = parent[parent[x]]        # point one generation further up on the way
            x = parent[x]
        return x

    def join(a, b):
        parent[find(a)] = find(b)

    for a, b in [("nas", "switch1"), ("mac", "switch1"), ("tv", "switch2"), ("router", "switch2")]:
        join(a, b)
    print("mac and tv connected?", find("mac") == find("tv"))
    join("switch1", "router")
    print("after one more cable:  ", find("mac") == find("tv"))
    '''),
    H2('Sorting', 'sorting'),
    P('Sorting has been studied so thoroughly because so much becomes easy afterwards: finding, counting, merging, removing duplicates. Simple methods compare nearly every pair. Good ones divide the work.'),
    LAB('sorting', 'Run all five on the same numbers. Then on numbers that are already sorted, and look at quicksort: it picks one number, the pivot, and puts every smaller number on one side and every larger one on the other, then sorts each side the same way.'),
    P('No method that only compares can do better than about n · log₂ n steps. For a million numbers that is 20 million instead of 500 billion. What Python uses goes further. Real data are rarely mixed completely: they have stretches that are already in order.'),
    LAB('timsort', 'Give it sorted, reversed and random data, and compare the number of steps.'),
    P('It is also **stable**: equal elements keep their order. That allows a nice trick. To sort by town and within a town by name, sort by name first and then by town.'),
    RUN('''
    people = [("Noor", "Tromsø"), ("Ari", "Bergen"), ("Dana", "Tromsø"), ("Leo", "Bergen"), ("Kim", "Oslo")]
    people.sort(key=lambda p: p[0])
    people.sort(key=lambda p: p[1])
    print(people)

    class Counted:
        """A number that counts how often it is compared."""
        steps = 0
        def __init__(self, v): self.v = v
        def __lt__(self, other):
            Counted.steps += 1
            return self.v < other.v

    import random
    random.seed(1)
    n = 10_000
    for name, data in {"random": random.sample(range(n), n), "sorted": range(n), "sorted, 10 new at the end": [*range(n), *random.sample(range(n), 10)]}.items():
        Counted.steps = 0
        sorted(map(Counted, data))
        print(f"{name:26} {Counted.steps:>8,} comparisons")
    '''),
    H2('Finding text in text', 'search'),
    P('Looking for a word in a book, the simple way starts again at every letter. If the text and the word consist of many repetitions, it reads the same letters over and over. The Knuth–Morris–Pratt method, **KMP** for short, remembers what the word looks like and never goes back in the text.'),
    LAB('kmp', 'Search for `ababac` in a text full of `ab`. Watch the pattern slide, while the position in the text moves only forwards.'),
    P('That matters when the text is a stream and cannot be read again. Your `in` and `grep` use relatives that even skip letters, by comparing the word from its end.'),
    H2('Shuffling properly', 'shuffle'),
    P('A last structure without any order at all, and it is easy to get wrong. “Go through the cards and swap each with a random one” sounds fair and is not. With three cards there are 27 equally likely ways through the program and six orders. 27 cannot be divided by six.'),
    LAB('shuffle', 'Run both a few thousand times and look for the pattern in the picture.'),
    EX('struct-ex-shuffle', 'Shuffle fairly', 'py',
       'Write `shuffle(items, rand)`, which mixes the list in place. `rand(n)` returns a random whole number from 0 to n−1. Go from the last place to the second. Swap each place with a random one that is **not further along**, itself included.',
       '''
       def shuffle(items, rand):
           for i in range(len(items) - 1, 0, -1):
               j = rand(i + 1)
               items[i], items[j] = items[j], items[i]
       ''',
       hints=['For place i there are i+1 candidates: 0 to i.'],
       starter='def shuffle(items, rand):\n    for i in range(len(items)):\n        j = rand(len(items))\n        items[i], items[j] = items[j], items[i]',
       check='''
       import itertools
       from collections import Counter
       # follow every possible sequence of random numbers and count the results exactly
       results = Counter()
       def explore(prefix):
           calls = []
           class Need(Exception): pass
           def rand(n):
               if len(calls) < len(prefix):
                   calls.append(n); return prefix[len(calls) - 1]
               raise Need(n)
           items = [1, 2, 3]
           try:
               shuffle(items, rand)
           except Need as need:
               for v in range(need.args[0]):
                   explore(prefix + [v])
           else:
               weight = 1
               for n in calls: weight /= n
               results[tuple(items)] += weight
       explore([])
       assert len(results) == 6 and all(abs(p - 1 / 6) < 1e-9 for p in results.values()), dict(results)
       ''',
       why='There are n · (n−1) · … · 1 equally likely runs, and each leads to a different order. If every place were swapped with **any** place, there would be nⁿ runs, which cannot be divided evenly among n! orders, so some orders would come more often.'),
    P('In real programs use `random.shuffle`, and for anything that has to do with money or keys the module `secrets`.'),
    H2('Which one do I take?', 'choose'),
    TABLE(['You want to', 'Take', 'Cost per operation'], [
        ['go through in order, add at the end', '`list`', 'O(1)'],
        ['find by key, avoid duplicates', '`dict`, `set`', 'O(1)'],
        ['add and remove at both ends', '`collections.deque`', 'O(1)'],
        ['always get the smallest', '`heapq`', 'O(log n)'],
        ['ranges and neighbours', 'sorted list with `bisect`, or a database', 'O(log n) to find'],
        ['find by beginning', 'a trie, or `bisect` on sorted words', 'length of the beginning'],
        ['ask whether two things are connected', 'union-find', 'practically O(1)'],
    ]),
    H2('Practice', 'practice'),
    CHECK('struct-check', 'Check your understanding',
          Q('`if ip in blocked` runs for each of a million lines and `blocked` is a list of 50,000 addresses. What helps most?', [('Making `blocked` a set', True), ('Sorting the lines', False), ('A faster computer', False)], '50,000 comparisons per line become one.'),
          Q('Why can a list not be a key in a dictionary?', [('It could change, and would then lie on the wrong shelf', True), ('It takes too much memory', False)], 'The shelf is computed from the content.'),
          Q('You want the ten largest files of three million. What is the best way?', [('A heap that holds only ten', True), ('Sort all three million', False)], '`heapq.nlargest(10, …)` does exactly this.'),
          Q('What does “stable” mean for a sorting method?', [('Equal elements keep their order', True), ('It never crashes', False)], 'So you can sort by several criteria one after the other.')),
    PROJECT('struct-project', 'A completion for your shell history', 'intermediate', 60, ['trie', 'heap', 'files'],
            H3('Collect'), P('Read `~/.zsh_history`, take the commands without time stamps, and count how often each occurs. Skip lines that contain a password or token.'),
            H3('Build'), P('Put them into a trie. Every node knows how often the commands below it were used.'),
            H3('Ask'), P('Write a program that takes the beginning of a command and prints the five most frequent continuations. Use a heap. Measure the time for 100,000 commands, and compare it with a simple loop.')),
    H2('See it for real: measure it', 'real'),
    SH('''
    python3 -m timeit -s 'd = list(range(100_000))' '99_999 in d'
    python3 -m timeit -s 'd = set(range(100_000))' '99_999 in d'
    '''),
    P('On a current Mac the first takes several hundred microseconds and the second about fifteen nanoseconds. The [table of costs](https://wiki.python.org/moin/TimeComplexity) in the Python wiki lists every operation. If you want to know exactly how Python’s dictionary keeps its order and saves memory, the comments in its [source code](https://github.com/python/cpython/blob/main/Objects/dictobject.c) are a small book. The site [VisuAlgo](https://visualgo.net/) animates many more structures.'),
    H2('Key terms and what comes next', 'glossary-and-next-steps'),
    P('Next: [Algorithms](#algorithms), what these structures are good for.'),
]

CHAPTER = chapter('structures', 'Data Structures: Shape Decides Speed',
                  'Build a dictionary, a heap and a tree, and see why two characters can save three hours.', 'py-oop', 85,
                  ['Explain why a dictionary finds in one step', 'Choose the right container for a task', 'Use a heap, a trie and union-find', 'Say what stable and adaptive sorting mean'],
                  blocks, [('hash table', "a structure that computes from the key where the value lies; Python's dict and set are built on it"),
                           ('collision (hash table)', 'two keys whose hash leads to the same place'),
                           ('balanced tree', 'a search tree that rearranges itself so that no branch gets too long'),
                           ('trie', 'a tree in which the path spells the key'),
                           ('heap', 'a structure that always gives the smallest element quickly'),
                           ('union-find', 'a structure that joins groups and answers whether two elements belong together'),
                           ('amortised cost', 'the average cost per operation when a few expensive ones are spread over many cheap ones')],
                  part='code', file='27a-structures.gm',
                  needs=['thinking', 'py-data', 'py-oop'],
                  summary=['A hash table computes from the key where the value lies, so a lookup does not scan the whole collection. When the table is about two thirds full it grows, and the amortised cost of an insertion stays constant.',
                           'A search tree keeps keys in order, so questions about ranges stay cheap. A balanced tree rearranges itself so that no branch becomes a list.',
                           'A heap always gives the smallest item quickly. Union-find joins groups and answers whether two elements belong together.',
                           'A stable sort keeps equal elements in their old order, so you can sort by several keys one after another. No comparison sort beats about n log n steps.',
                           'Choose the container by the operation you need: a dictionary or a set for lookup by key, a heap for the smallest, a trie for lookup by beginning.'])
