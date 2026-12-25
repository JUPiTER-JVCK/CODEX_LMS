from more import *

blocks = [
    P('[Trees and Forests](#ml-trees) ended by asking what to do when there are no labels at all. Nobody has labelled your customers, your log files or your holiday photos. There is no right answer to learn from. There is still structure: some things are alike, some directions matter more than others, some points belong to nothing. This chapter finds such structure in four different ways, and spends as much time on how each of them can fool you.'),
    H2('k-means: three centres looking for their points', 'kmeans'),
    P('[Data Mining](#datamining/groups) and [its starting points](#datamining/initial-centres) already ran **k-means** with two centres: give each point to the nearest centre, move each centre to the mean of its points, and measure **inertia**, the sum of squared distances to those centres. With three centres those steps look for three groups, which is still the first thing everybody tries, because it is fast and usually good enough.'),
    LAB('kmeans', 'Run it on round groups and count the rounds. Then switch to the rings. The method stops, satisfied, with a result that is plainly wrong.'),
    P('It has three habits to know about. It finds round groups of similar size, whether or not there are any. It needs to be told how many. And its result depends on where the centres start, so libraries run it several times and keep the best. For the number of groups, look at how fast the total squared distance, the inertia, falls as you add centres, and stop where adding another barely helps.'),
    RUN('''
    import random
    random.seed(2)
    points = [(random.gauss(cx, 0.6), random.gauss(cy, 0.6)) for cx, cy in [(0, 0), (5, 1), (2, 5)] for _ in range(60)]
    near = lambda p, centres: min(range(len(centres)), key=lambda i: (p[0]-centres[i][0])**2 + (p[1]-centres[i][1])**2)

    def kmeans(k):
        centres = random.sample(points, k)
        for _ in range(50):
            groups = [[] for _ in range(k)]
            for p in points:
                groups[near(p, centres)].append(p)
            centres = [(sum(x for x, _ in g) / len(g), sum(y for _, y in g) / len(g)) if g else c for g, c in zip(groups, centres)]
        return sum((p[0]-centres[near(p, centres)][0])**2 + (p[1]-centres[near(p, centres)][1])**2 for p in points)

    for k in range(1, 7):
        best = min(kmeans(k) for _ in range(8))
        print(k, "groups: total squared distance", f"{best:7.1f}", "#" * round(best / 40))
    '''),
    P('The bend is at three. In real data the bend is often a gentle curve, and then the honest answer is that there is no natural number of groups. Choose what is useful and say that you chose.'),
    H2('DBSCAN: crowded places and lonely points', 'dbscan'),
    P('Another definition of a group: a region where points are close together, separated from others by emptier space. **DBSCAN** starts at a point with enough neighbours, adds them, adds their neighbours, and floods outward until the crowd thins. It finds any shape, it decides the number of groups itself, and it calls leftover points **noise**.'),
    LAB('dbscan', 'Put the two methods on the same rings. Then make the radius too small, so that everything is noise, and too large, so that everything is one group.'),
    P('Having a word for “belongs to nothing” makes it a good tool for anomalies: unusual logins, strange sensor readings, the one machine that behaves unlike all others.'),
    H2('Gaussian mixtures: belonging a little to both', 'gmm'),
    P('Is a customer who buys books and garden tools a reader or a gardener? A **Gaussian mixture** answers with percentages. It describes every group as a hill, possibly stretched and tilted, and gives each point a share in each hill. Finding the hills works like k-means with soft edges: guess the shares, fit the hills, repeat. The name is **expectation maximisation**.'),
    LAB('gmm', 'Look at the points between two groups and read their shares. Then remove the floor on the width of a hill. One hill collapses onto a single point, becomes infinitely high, and the method is delighted.'),
    P('The collapse is worth remembering. A method optimises exactly what you wrote down, and what you wrote down is never quite what you meant.'),
    H2('PCA and SVD: fewer numbers, nearly the same picture', 'pca'),
    P('Measure a hundred people’s height in centimetres and in inches, and you have two columns and one fact. Real tables are full of this in subtler forms. **Principal component analysis** turns the axes until the first one points along the greatest spread, the second along the greatest remaining spread, and so on. Drop the last ones and you lose little.'),
    LAB('pca', 'Turn the axis by hand until the projected spread is largest. You have found the first component. The computer finds it with one matrix calculation.'),
    RUN('''
    import random
    random.seed(5)
    # shoe size and height move together; the third column is unrelated
    rows = []
    for _ in range(300):
        tall = random.gauss(0, 1)
        rows.append([170 + 9 * tall, 41 + 1.8 * tall + random.gauss(0, 0.5), random.gauss(50, 9)])
    n = len(rows)
    means = [sum(c) / n for c in zip(*rows)]
    sds = [(sum((v - m) ** 2 for v in c) / n) ** 0.5 for c, m in zip(zip(*rows), means)]
    z = [[(v - m) / s for v, m, s in zip(r, means, sds)] for r in rows]
    cov = [[sum(r[i] * r[j] for r in z) / n for j in range(3)] for i in range(3)]

    # power iteration: multiply again and again, and the vector turns towards the strongest direction
    def strongest(m):
        v = [1.0, 0.5, 0.2]
        for _ in range(200):
            v = [sum(a * b for a, b in zip(row, v)) for row in m]
            size = sum(a * a for a in v) ** 0.5
            v = [a / size for a in v]
        return size, v
    for k in range(3):
        size, v = strongest(cov)
        print(f"component {k + 1}: {size / 3:5.1%} of the spread, direction", [round(a, 2) for a in v])
        cov = [[cov[i][j] - size * v[i] * v[j] for j in range(3)] for i in range(3)]
    '''),
    P('The program stores `cov`, the **covariance matrix**: each entry says how two scaled columns move together, and each diagonal entry is the spread of one column with itself. Two numbers now carry 99% of three. The first component mixes height and shoe size in equal parts: “how large is this person?”, a quantity nobody measured. Scale the columns first, as the code does. Otherwise the column with the largest unit wins, for no reason except its unit.'),
    H3('A picture as a sum of simple pictures'),
    P('An image is a table of brightness values. The **singular value decomposition** writes any table as a sum of very simple ones, sorted by importance. Keep the first twenty and you may already recognise the face.'),
    LAB('svd', 'Start with one layer and add more. Compare the number of stored values with the number of pixels at the moment you would call it good enough.'),
    P('The same trick compresses the adjustments made when a large language model is fine-tuned. It is called LoRA, and you will meet it in [Training and Fine-Tuning](#ai-train).'),
    H2('PageRank: who is important?', 'pagerank'),
    P('Sometimes the structure is in the links. A page is important if important pages link to it. That sounds circular, and it is, and it can still be computed: let a visitor click links at random for a very long time and see where they spend it. The first version of Google’s ranking was this, and the same calculation finds key people in a mail archive and the machines that everything depends on.'),
    LAB('pagerank', 'Build a page that links only to itself and switch the random jumps off. The visitor walks in and never comes out. A little boredom repairs the whole model.'),
    EX('mlunsup-ex-pagerank', 'Rank a small web', 'py',
       'Write `pagerank(links, damping, rounds)`. `links` maps each page to the list of pages it links to. Start with equal rank. In every round each page gets `(1 − damping)/N`, plus `damping` times the rank passed on by the pages that link to it, where a page divides its rank equally among its links. A page without links gives its rank to all pages equally. Return a dictionary.',
       '''
       def pagerank(links, damping, rounds):
           n = len(links)
           rank = {p: 1 / n for p in links}
           for _ in range(rounds):
               lost = sum(rank[p] for p in links if not links[p])
               new = {p: (1 - damping) / n + damping * lost / n for p in links}
               for p, targets in links.items():
                   for t in targets:
                       new[t] += damping * rank[p] / len(targets)
               rank = new
           return rank
       ''',
       hints=['Compute the new ranks from the old ones. Do not change ranks while you read them.', 'The ranks always add up to 1. If yours do not, look at the pages without links.'],
       starter='def pagerank(links, damping, rounds):\n    return {p: 1 / len(links) for p in links}',
       check='''
       r = pagerank({"a": ["b"], "b": ["c"], "c": ["a"]}, 0.85, 50)
       assert all(abs(v - 1/3) < 1e-9 for v in r.values())
       r = pagerank({"hub": [], "x": ["hub"], "y": ["hub"], "z": ["hub", "x"]}, 0.85, 100)
       assert abs(sum(r.values()) - 1) < 1e-9, "ranks must add up to 1"
       assert r["hub"] > r["x"] > r["y"] and abs(r["y"] - r["z"]) < 1e-9
       assert abs(r["hub"] - 0.5044) < 0.001, r["hub"]
       ''',
       why='The rank is what a visitor would see who follows links at random for ever and sometimes starts anew. The pages without links need their own rule, or rank would leak away in each round and the sum would no longer be 1.'),
    H2('Doubt: how to test whether a cluster is real', 'doubt'),
    P('A clustering method always returns clusters. Give it pure noise and it will divide the noise. Before you name the groups and build a campaign on them, try to destroy them.'),
    TABLE(['Test', 'A real structure …'], [
        ['Run it again with other starting points', 'comes back'],
        ['Remove a random fifth of the data', 'hardly changes'],
        ['Shuffle each column on its own and run it again', 'looks clearly worse on the shuffled data'],
        ['Change the unit of one column', 'survives, if you scaled the columns'],
        ['Look at five members of each group', 'makes sense to somebody who knows the subject'],
    ]),
    EX('mlunsup-ex-agree', 'Do two clusterings agree?', 'py',
       'Group numbers are arbitrary: `[0,0,1]` and `[1,1,0]` are the same clustering. Compare pairs instead. Write `rand_index(a, b)`: the share of all pairs of items on which the two clusterings agree, meaning that both put the pair together or both put it apart.',
       '''
       from itertools import combinations

       def rand_index(a, b):
           pairs = list(combinations(range(len(a)), 2))
           return sum((a[i] == a[j]) == (b[i] == b[j]) for i, j in pairs) / len(pairs)
       ''',
       hints=['`itertools.combinations(range(n), 2)` gives every pair once.', '`a[i] == a[j]` says whether a puts the pair together.'],
       starter='def rand_index(a, b):\n    return sum(x == y for x, y in zip(a, b)) / len(a)',
       check='assert rand_index([0,0,1,1],[1,1,0,0]) == 1.0\nassert rand_index([0,0,1,1],[0,1,0,1]) == 2/6\nassert rand_index([0,0,0],[0,1,2]) == 0.0\nassert rand_index(["x","x","y"],[7,7,7]) == 1/3',
       why='Names of groups mean nothing, but “together or apart” does. Two random clusterings also agree on many pairs, so a value of 0.7 may be poor. The adjusted Rand index takes that chance out.'),
    H2('Practice', 'practice'),
    CHECK('mlunsup-check', 'Check your understanding',
          Q('Two groups form concentric rings. Which method separates them?', [('DBSCAN', True), ('k-means', False)], 'k-means divides space with straight borders between centres, and the rings share a centre.'),
          Q('You add a cluster and the total squared distance falls. Does that show that the extra cluster is real?', [('No, it always falls', True), ('Yes', False)], 'With one centre per point the squared distance is zero. Look for the bend, not for the minimum.'),
          Q('Why are columns usually scaled before PCA?', [('Otherwise the column with the largest numbers dominates', True), ('PCA works only with numbers below 1', False)], 'Spread depends on the unit: metres or millimetres.'),
          Q('What does DBSCAN do with a point that has no neighbours?', [('Calls it noise', True), ('Gives it to the nearest cluster', False)], 'This makes it useful for finding anomalies.')),
    H2('See it for real: digits without labels', 'real'),
    P('scikit-learn ships with 1,797 small pictures of handwritten digits. The script never looks at the labels until the last line, where it checks how well the ten clusters match the ten digits.'),
    FILE('digits_clusters.py', '''
    # python3 -m pip install scikit-learn
    from sklearn.cluster import KMeans
    from sklearn.datasets import load_digits
    from sklearn.decomposition import PCA
    from sklearn.metrics import adjusted_rand_score

    X, labels = load_digits(return_X_y=True)
    print("each picture is", X.shape[1], "numbers")
    pca = PCA(n_components=0.9).fit(X)
    small = pca.transform(X)
    print("90% of the spread fits into", small.shape[1])
    groups = KMeans(10, n_init=20, random_state=0).fit_predict(small)
    print(f"agreement with the true digits: {adjusted_rand_score(labels, groups):.2f} (0 is chance, 1 is perfect)")
    '''),
    TEXT('''
    each picture is 64 numbers
    90% of the spread fits into 21
    agreement with the true digits: 0.66 (0 is chance, 1 is perfect)
    '''),
    P('Two thirds of the way to the right answer without being told that digits exist. The mistakes are sensible: many 1s and 8s share a group, and the 9s attract some of the 8s and 5s. For pictures of high-dimensional data, look at [How to Use t-SNE Effectively](https://distill.pub/2016/misread-tsne/), which is mostly about what such pictures do not show.'),
    H2('Key terms and what comes next', 'glossary-and-next-steps'),
    P('This chapter looked for structure in points, tables and links. A picture has structure too: edges, shapes, regions. Next: [Computer Vision with OpenCV](#opencv) finds them with rules that you choose. After it, [Neural Networks](#ml-neural) learn their own features instead of being given them.'),
]

CHAPTER = chapter('ml-unsup', 'Clusters, Components and Links',
                  'Find structure in data without labels, and learn how to doubt what you find.', 'ml-trees', 75,
                  ['Choose between k-means, DBSCAN and a mixture', 'Reduce many columns to a few', 'Rank the nodes of a network', 'Test whether a cluster is real'],
                  blocks, [
                           ('DBSCAN', 'grouping by density, with a category for noise'),
                           ('expectation maximisation', 'alternating between soft assignments and refitting a model'),
                           ('principal component', 'a direction along which the data spread most'),
                           ('singular value decomposition', 'writing a table as a sum of simple tables in order of importance'),
                           ('PageRank', 'importance as the share of time a random visitor spends on a page'),
                           ('Rand index', 'the share of pairs on which two clusterings agree')],
                  part='data', file='28.063-unsup.gm',
                  needs=['datamining', 'ml', 'algorithms'],
                  summary=[
                      'k-means repeats two steps: give each point to the nearest centre, then move each centre to the mean of its points. Inertia is the total squared distance, and it always falls as you add centres.',
                      'DBSCAN grows crowded places and can call leftover points noise. A Gaussian mixture gives each point a share in each hill.',
                      'PCA turns the axes until the first points along the greatest spread. The covariance matrix records how the scaled columns move together. SVD writes a table as a sum of simple tables.',
                      'PageRank treats importance as the share of time a random visitor spends on a page.',
                      'A clustering method always returns clusters. Rerun it, drop a fifth of the data, and shuffle each column before you name the groups.',
                  ])
