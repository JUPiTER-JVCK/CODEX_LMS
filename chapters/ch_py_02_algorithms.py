from more import *

blocks = [
    P('The last chapter showed that the shape of the data decides how quickly a program can look something up. Many remaining questions are not about one container. They are about a method: in which order, along which route, which selection. The parcel van has fourteen stops. A build system must compile forty modules, each after the ones it needs. A chess program has a minute to think. Behind these lie the same few ideas, found between 1926 and 1980 and used billions of times a day since. This chapter shows eight of them. The important thing is not to learn them by heart. It is to **recognise** them, when one of them turns up in your own work in disguise.'),
    H2('Half of all problems are graphs', 'graphs'),
    P('A **graph** is things and connections between them. Towns and roads. Modules and imports. People and friendships. Accounts and transfers. Pages and links. As soon as you can say what the dots are and what the lines are, somebody has already solved your problem. This section covers four classic graph problems: [topological order](#algorithms/first-things-first-topological-order), [shortest paths](#algorithms/the-shortest-way-with-a-sense-of-direction), [spanning trees](#algorithms/connect-everything-cheaply) and [maximum flow](#algorithms/how-much-gets-through).'),
    H3('First things first: topological order', 'first-things-first-topological-order'),
    P('Put on your socks before your shoes. If some tasks require others, in which order can they be done? An order in which everything comes after what it needs is a **topological order**. Take any task that waits for nothing, do it, cross it out everywhere, and repeat. If nothing is free and something is left, there is a circle, and no order exists.'),
    LAB('toposort', 'Step through the order. Then add the dependency that closes a circle and see how it gets stuck.'),
    RUN('''
    from graphlib import CycleError, TopologicalSorter

    needs = {"deploy": {"test", "build"}, "test": {"build"}, "build": {"compile", "assets"}, "compile": {"fetch"}, "assets": {"fetch"}}
    order = TopologicalSorter(needs)
    order.prepare()
    while order.is_active():
        ready = sorted(order.get_ready())            # these may run at the same time
        print("now:", ", ".join(ready))
        order.done(*ready)

    needs["fetch"] = {"deploy"}
    try:
        list(TopologicalSorter(needs).static_order())
    except CycleError as circle:
        print("circle:", " -> ".join(circle.args[1]))
    '''),
    P('`make`, `npm`, [Terraform](#terraform) and every CI system work like this. The module `graphlib` has been in Python since 3.9.'),
    H3('The shortest way, with a sense of direction', 'the-shortest-way-with-a-sense-of-direction'),
    P('Breadth-first search (BFS) spreads like water, in all directions equally: it visits every place one step away, then every place two steps away. Dijkstra’s method does the same with roads of different length. Its rule: always continue from the place with the smallest total distance so far among those you have not dealt with yet, which a heap hands you, and note for each neighbour any shorter way through that place. You will meet it again [among routers](#routing/learning). Both methods also look behind them, although the destination lies ahead. **A*** adds an estimate of the remaining distance and tries first what looks good in total.'),
    LAB('astar', 'Paint a wall and compare how many squares each method touches. Then build a dead end that lures A* in.'),
    EX('algo-ex-astar', 'Find the way', 'py',
       'Write `path(grid, start, goal)`. `grid` is a list of strings, `#` is a wall. Moves go up, down, left and right and cost 1. Positions are `(row, column)`. Return the list of positions from start to goal, or `None`. Use a heap with entries `(cost so far + estimate, cost so far, position)`. The estimate is the difference in rows plus the difference in columns.',
       '''
       import heapq

       def path(grid, start, goal):
           guess = lambda p: abs(p[0] - goal[0]) + abs(p[1] - goal[1])
           came, cost, heap = {start: None}, {start: 0}, [(guess(start), 0, start)]
           while heap:
               _, so_far, here = heapq.heappop(heap)
               if here == goal:
                   way = []
                   while here is not None:
                       way.append(here)
                       here = came[here]
                   return way[::-1]
               if so_far > cost[here]:
                   continue
               r, c = here
               for nxt in ((r - 1, c), (r + 1, c), (r, c - 1), (r, c + 1)):
                   if 0 <= nxt[0] < len(grid) and 0 <= nxt[1] < len(grid[0]) and grid[nxt[0]][nxt[1]] != "#":
                       if so_far + 1 < cost.get(nxt, float("inf")):
                           cost[nxt], came[nxt] = so_far + 1, here
                           heapq.heappush(heap, (so_far + 1 + guess(nxt), so_far + 1, nxt))
           return None
       ''',
       hints=['Remember for each position where you came from. At the end follow the chain back and reverse it.', 'If you reach a known position more cheaply, enter it again.'],
       starter='def path(grid, start, goal):\n    # walks straight at the goal and ignores walls\n    r, c = start\n    way = [start]\n    while r != goal[0]:\n        r += 1 if goal[0] > r else -1\n        way.append((r, c))\n    while c != goal[1]:\n        c += 1 if goal[1] > c else -1\n        way.append((r, c))\n    return way',
       check='''
       from collections import deque
       def shortest(grid, s, g):
           seen, q = {s: 0}, deque([s])
           while q:
               r, c = q.popleft()
               for n in ((r-1,c),(r+1,c),(r,c-1),(r,c+1)):
                   if 0 <= n[0] < len(grid) and 0 <= n[1] < len(grid[0]) and grid[n[0]][n[1]] != "#" and n not in seen:
                       seen[n] = seen[(r, c)] + 1; q.append(n)
           return seen.get(g)
       import random
       R = random.Random(4)
       for _ in range(60):
           G = ["".join("#" if R.random() < .3 else "." for _ in range(9)) for _ in range(7)]
           G[0] = "." + G[0][1:]; G[6] = G[6][:8] + "."
           want, got = shortest(G, (0, 0), (6, 8)), path(G, (0, 0), (6, 8))
           if want is None:
               assert got is None; continue
           assert got and got[0] == (0, 0) and got[-1] == (6, 8) and len(got) == want + 1, (G, got)
           assert all(G[r][c] != "#" for r, c in got) and all(abs(a[0]-b[0]) + abs(a[1]-b[1]) == 1 for a, b in zip(got, got[1:]))
       ''',
       why='The estimate never exceeds the true distance, because walls only make a way longer. That is why the first time the goal comes out of the heap, its path is the shortest. With an estimate of 0 the same program is Dijkstra’s.'),
    P('The estimate must never be too high, otherwise A* may miss the shortest way. With an estimate of zero it is Dijkstra again.'),
    LAB('floyd', 'Sometimes you want all distances at once. Three nested loops: is it shorter via k?'),
    H3('Connect everything cheaply', 'connect-everything-cheaply'),
    P('Fourteen houses need electricity. Which cables do you lay so that all are connected and the total length is as small as possible? The rule is so simple that one does not believe it: always take the shortest cable that does not close a circle.'),
    LAB('mst', 'Compare the two methods. Different order, same total.'),
    P('How do you know whether a cable closes a circle? You ask whether its ends are already connected. That is [union-find](#structures/unionfind).'),
    H3('How much gets through?', 'how-much-gets-through'),
    LAB('maxflow', 'Push water through the network until nothing more fits. The saturated edges at the end are the bottleneck. Widening any other pipe is useless.'),
    P('Disguises of this problem: assigning people to shifts, students to courses, or finding the few roads whose closure cuts a city in two.'),
    H2('Greedy choices and dynamic programming', 'greedy'),
    P('“Always take the best thing right now” is called **greedy**. For the cables it gives the optimum. For the following problem it does not. You have a rucksack for 10 kg and may take what is worth most.'),
    LAB('knapsack', 'Build a case in which the greedy choice loses. A single, very dense item that spoils the rest is enough.'),
    P('What helps is **dynamic programming**, a grand name for “do not calculate anything twice”. Ask the question for all smaller rucksacks first, write the answers into a table, and build the next answer from them.'),
    RUN('''
    from functools import cache

    ITEMS = [("laptop", 6, 30), ("camera", 5, 20), ("tent", 5, 20), ("stove", 2, 3), ("book", 1, 1)]     # name, kg, value
    calls = 0

    @cache                                                 # remembers every answer it has given
    def best(i, room):
        """The best value from items i, i+1, ... with this much room left."""
        global calls
        calls += 1
        if i == len(ITEMS):
            return 0
        _, weight, value = ITEMS[i]
        leave = best(i + 1, room)
        return max(leave, value + best(i + 1, room - weight)) if weight <= room else leave

    print("best value for 10 kg:", best(0, 10), "in", calls, "calls")

    greedy, room = 0, 10
    for name, weight, value in sorted(ITEMS, key=lambda x: -x[2] / x[1]):
        if weight <= room:
            greedy, room = greedy + value, room - weight
    print("greedy by value per kg:", greedy)
    '''),
    P('Without `@cache` the number of calls doubles with every item. With it, it grows only with items times kilograms. You recognise such problems by two features: the best solution contains best solutions of smaller problems, and the same small problems keep returning.'),
    H3('How similar are two words?'),
    P('The most frequent use of this idea. How many keystrokes turn one text into another?'),
    LAB('editdist', 'Fill the table and follow the way back. It shows not only how many changes are needed but which.'),
    EX('algo-ex-edit', 'Did you mean …?', 'py',
       'Write `distance(a, b)`: the least number of insertions, deletions and replacements that turn `a` into `b`. Keep only the previous row of the table. Then write `suggest(word, known)`: the known word with the smallest distance, the first in the list if several are equal, or `None` if the smallest distance is more than a third of the length of the word.',
       '''
       def distance(a, b):
           row = list(range(len(b) + 1))
           for i, x in enumerate(a, 1):
               last, row = row, [i]
               for j, y in enumerate(b, 1):
                   row.append(min(last[j] + 1, row[j - 1] + 1, last[j - 1] + (x != y)))
           return row[-1]

       def suggest(word, known):
           best = min(known, key=lambda k: distance(word, k), default=None)
           return best if best is not None and distance(word, best) * 3 <= len(word) else None
       ''',
       hints=['Three ways lead into each field: from above (delete), from the left (insert), diagonally (replace, free if the letters are equal).', '`min` returns the first of several equal ones.'],
       starter='def distance(a, b):\n    return sum(x != y for x, y in zip(a, b)) + abs(len(a) - len(b))\n\ndef suggest(word, known):\n    return min(known, key=lambda k: distance(word, k), default=None)',
       check='assert distance("kitten", "sitting") == 3 and distance("", "abc") == 3 and distance("abc", "abc") == 0\nassert distance("netstat", "etstat") == 1, "one letter missing at the front is one change"\nassert distance("flaw", "lawn") == 2\nK = ["status", "commit", "checkout", "branch", "stash"]\nassert suggest("comit", K) == "commit" and suggest("statsu", K) == "status" and suggest("chekout", K) == "checkout"\nassert suggest("zzzzzz", K) is None and suggest("x", []) is None',
       why='Each cell depends only on three neighbours: left, above and diagonal. So one row is enough memory, even for long texts. The limit of a third keeps the program from suggesting something for every bit of nonsense.'),
    P('`git` does exactly that when you mistype a command. The comparison of two files with `diff`, the comparison of genes, and the “word error rate” of speech recognition are the same table.'),
    H2('Game search: playing against somebody', 'games'),
    P('In a game your opponent also wants to win. So you do not look for the best way but for the way that is still good when the other plays best. Think it through to the end: I choose the largest, they choose the smallest, in turn. That is **minimax**. The number of positions explodes, though: in chess there are about 35 moves to choose from at every step.'),
    LAB('alphabeta', 'Switch pruning on and off: same result, far fewer positions. Hover over a cut branch and explain to yourself why it need not be looked at.'),
    P('The idea in one sentence: if you already have a move that gains 5, and you discover in another one a reply that pushes you down to 3, you need not look for even worse replies.'),
    RUN('''
    def lines(b):
        return [b[0:3], b[3:6], b[6:9], b[0::3], b[1::3], b[2::3], b[0::4], b[2:7:2]]

    seen = 0
    def value(board, player, low=-2, high=2, prune=True):
        """+1 if X wins with best play, 0 for a draw, -1 if O wins."""
        global seen
        seen += 1
        if "XXX" in lines(board): return 1
        if "OOO" in lines(board): return -1
        if "." not in board: return 0
        best = -2 if player == "X" else 2
        for i in range(9):
            if board[i] == ".":
                v = value(board[:i] + player + board[i + 1:], "O" if player == "X" else "X", low, high, prune)
                if player == "X": best = max(best, v); low = max(low, best)
                else:             best = min(best, v); high = min(high, best)
                if prune and low >= high:
                    break
        return best

    for prune in (False, True):
        seen = 0
        print("value of an empty board:", value("." * 9, "X", prune=prune), " positions looked at:", f"{seen:,}", "with pruning" if prune else "")
    '''),
    P('Noughts and crosses always ends in a draw between good players. Now it is proved, not merely believed. Chess programs today combine this search with a small neural network that values the positions at the edge.'),
    H2('NP-hard problems: when nobody knows a good method', 'hard'),
    P('For some problems no quick method is known, and most people believe there is none. The shortest round trip through many towns is the most famous. If yours is one of these, called **NP-hard**, you do not have to give up, only to change the question.'),
    UL('Is it small? Up to about twenty things, trying everything cleverly is enough.',
       'Is good enough good enough? Start with any solution and improve it in small steps.',
       'Has somebody written a solver? The free OR-Tools plans timetables and routes that you could not manage by hand.'),
    RUN('''
    import math, random
    random.seed(7)
    towns = [(random.random(), random.random()) for _ in range(40)]

    def length(tour):
        return sum(math.dist(towns[a], towns[b]) for a, b in zip(tour, tour[1:] + tour[:1]))

    tour = list(range(40))
    print(f"in the order of the list: {length(tour):.2f}")

    left, tour = set(range(1, 40)), [0]                              # always on to the nearest town
    while left:
        nearest = min(left, key=lambda t: math.dist(towns[tour[-1]], towns[t]))
        tour.append(nearest); left.remove(nearest)
    print(f"always to the nearest:    {length(tour):.2f}")

    better = True                                                    # uncross: reverse a stretch if that makes it shorter
    while better:
        better = False
        for i in range(1, 39):
            for j in range(i + 1, 40):
                new = tour[:i] + tour[i:j + 1][::-1] + tour[j + 1:]
                if length(new) < length(tour) - 1e-12:
                    tour, better = new, True
    print(f"after uncrossing:         {length(tour):.2f}")
    '''),
    P('Always driving to the nearest town brings the tour down to a third. Taking out the crossings saves another tenth. Whether the result is the shortest possible nobody can say without a great deal more work, and for the van it does not matter.'),
    H2('Recognise it', 'recognise'),
    TABLE(['It sounds like', 'It is', 'Tool'], [
        ['“in which order?”', 'topological sorting', '`graphlib`'],
        ['“shortest, cheapest, fewest steps”', 'shortest path', 'BFS, Dijkstra, A*'],
        ['“connect all of them”', 'minimum spanning tree', 'sort + union-find'],
        ['“how much fits through, who gets what?”', 'maximum flow, matching', '`networkx`, `scipy`'],
        ['“the best selection within a limit”', 'knapsack', 'dynamic programming, OR-Tools'],
        ['“how similar?”', 'edit distance', '`difflib`, `rapidfuzz`'],
        ['“and the other one reacts”', 'game search', 'minimax, alpha–beta'],
    ]),
    H2('Practice', 'practice'),
    CHECK('algo-check', 'Check your understanding',
          Q('A package manager reports “circular dependency”. What did it try to do?', [('Find a topological order', True), ('Find the shortest path', False)], 'In a circle nothing is ever free to start.'),
          Q('When does A* reliably find the shortest way?', [('If the estimate is never too high', True), ('Always', False), ('If the estimate is as high as possible', False)], 'Too much pessimism makes it ignore good ways.'),
          Q('A recursive function computes the same small cases again and again. What helps in one line?', [('`@functools.cache`', True), ('A faster loop', False)], 'That is dynamic programming in its most comfortable form.'),
          Q('You have to plan a tour through 300 places by tomorrow. What do you do?', [('Take a good solution and improve it step by step', True), ('Compute all orders', False)], 'There are more orders than atoms in the universe.')),
    PROJECT('algo-project', 'Plan a real tour', 'intermediate', 90, ['graphs', 'optimisation', 'maps'],
            H3('Get the places'), P('Take ten places you know. Look up their coordinates in OpenStreetMap and store them in a CSV file.'),
            H3('Compute'), P('Use the distance on the globe (the haversine formula) and the three stages from this chapter. For ten places also try all orders: 362,880 of them. How far from the best is your quick solution?'),
            H3('Show'), P('Write the tour into an SVG picture (a drawing stored as XML) or a GeoJSON file (places and lines written as JSON) and look at it on geojson.io. Does it cross itself? Then it can be shortened.')),
    H2('See it for real: networkx', 'real'),
    FILE('imports.py', '''
    # python3 -m pip install networkx
    import ast, pathlib, sys
    import networkx as nx

    g = nx.DiGraph()
    for file in pathlib.Path(sys.argv[1]).rglob("*.py"):
        for node in ast.walk(ast.parse(file.read_text())):
            for name in [a.name for a in node.names] if isinstance(node, ast.Import) else [node.module] if isinstance(node, ast.ImportFrom) and node.module else []:
                g.add_edge(file.stem, name.split(".")[0])
    print("modules:", len(g), " most imported:", sorted(g.in_degree, key=lambda x: -x[1])[:5])
    print("circles:", list(nx.simple_cycles(g))[:5])
    '''),
    P('Point it at a Python project of yours: it finds circular imports. The [tutorial of networkx](https://networkx.org/documentation/stable/tutorial.html) shows the rest. For practice in small bites, [Advent of Code](https://adventofcode.com/) publishes a set of puzzles every December, and nearly every one is something from this chapter in disguise. Red Blob Games explains [A*](https://www.redblobgames.com/pathfinding/a-star/introduction.html) better than any textbook.'),
    H2('Key terms and what comes next', 'glossary-and-next-steps'),
    P('You can now choose how data is arranged while a program runs. When the program ends, only a file remains, and somebody else has to make sense of its bytes. Next: [File Formats](#formats) shows how a program knows what they mean.'),
]

CHAPTER = chapter('algorithms', 'Algorithms: Eight Ideas That Keep Coming Back',
                  'Orders, routes, rucksacks and games: recognise the problem behind the problem.', 'structures', 90,
                  ['Turn a practical question into a graph', 'Find routes with BFS, Dijkstra and A*', 'Recognise when greedy fails and use dynamic programming', 'Improve a solution when no exact method is fast enough'],
                  blocks, [('graph', 'things and the connections between them'),
                           ('topological order', 'an order in which everything comes after what it needs'),
                           ('A*', 'a search for the shortest way that is guided by an estimate of what remains'),
                           ('greedy (algorithm)', 'always taking what is best at the moment'),
                           ('dynamic programming', 'solving each small problem once and building the answer from the results'),
                           ('edit distance', 'the least number of changes that turn one text into another'),
                           ('minimax', 'choosing the move that is best if the opponent also plays best'),
                           ('NP-hard', 'belonging to a large family of problems for which nobody knows a fast exact method')],
                  part='code', file='27b-algorithms.gm',
                  needs=['structures', 'thinking', 'py-flow'],
                  summary=['A graph is things and the connections between them. Once you can name the dots and the lines, a known method often already solves the question.',
                           'A topological order does every task after the ones it needs. Breadth-first search finds a shortest way when every step costs the same; Dijkstra’s method always continues from the place with the smallest total distance so far, which a heap hands you.',
                           'A greedy choice takes what looks best now. When that fails, dynamic programming solves each small problem once and builds the answer from the results.',
                           'Minimax chooses the move that is still good when the opponent plays best. For an NP-hard problem, take a good solution and improve it.'])
