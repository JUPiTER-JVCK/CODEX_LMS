from lib import *

blocks = [
    P("A log with a thousand readings can contain an unusual burst, recurring groups or combinations that tend to occur together. Data mining turns a defined question and prepared data into a pattern you can test on another sample. [Statistics](#stats) asked whether a difference was real; here the search itself can invent a pattern that is not there."),
    CALLOUT('note', 'Choose the features before the technique', 'Two features measured in different units can dominate a distance calculation. Check scaling and missing-value rules before interpreting clusters.'),
    TABLE(['Question', 'Technique', 'What to inspect'], [
        ['What stands out?', 'z-score, IQR or rolling baseline', 'Reference distribution and error rates'],
        ['Which points group?', 'k-means or DBSCAN', 'Scale and geometry of the features'],
        ['What occurs together?', 'Apriori rules', 'Support, confidence and lift'],
        ['Which documents are similar?', 'TF-IDF and cosine similarity', 'Vocabulary and token rules'],
    ]),
    H2('Prepare a representative input', 'prepare'),
    P('''CRISP-DM is a cycle: understand the question and the data, then prepare, model, evaluate and deploy. ETL extracts, transforms and loads a reproducible table. Scale continuous variables for distance, bin values only when the intervals have meaning, and one-hot encode unordered categories: give each category its own column of 0 or 1. A log transform can compress heavy positive tails; account explicitly for zero and negative values.'''),
    H3('How many metres is a minute worth?'),
    P('Three deliveries are described by distance and delay. A trip of 2 km taking 10 minutes is the query. One candidate covers 2 km in 14 minutes. Another covers 3 km in 10 minutes. Choose the more similar trip before doing any arithmetic.'),
    RUN('''
    from math import hypot

    query = (2, 10)
    trips = {"A": (2, 14), "B": (3, 10)}
    for scale in [1, 1000]:
        distances = {name: hypot((km - query[0]) * scale, mins - query[1])
                     for name, (km, mins) in trips.items()}
        print(distances, min(distances, key=distances.get))
    ''', "{'A': 4.0, 'B': 1.0} B\n{'A': 4.0, 'B': 1000.0} A"),
    P('Converting kilometres to metres flips the ranking. No trip moved. One remedy is to express each difference in units of a meaningful tolerance, such as 500 metres and two minutes. Another is to subtract the training mean and divide by the training standard deviation: the mean and the spread of the data you learn from. Handle constant features before dividing.'),
    ANAT('Build a squared distance', [
        ('x − centre', 'Preserve the sign to distinguish high from low.'),
        ('÷ spread', 'Measure the departure in typical units of variation.'),
        ('square', 'A negative difference contributes as much as a positive one.'),
        ('sum', 'Combine features. Two nearly identical columns can double the influence of one signal.'),
    ]),
    H2('What counts as one event?', 'event-construction'),
    P('A library wants to place books that are often borrowed together on the same display. The export gives a time, a checkout desk and a book title for every scan. The word “together” feels obvious until you try to write the first line of the analysis. Does it mean two books in the same transaction, two books taken home by one person in a week, or two books checked out at the same desk within five minutes?'),
    TABLE(['Time', 'Receipt', 'Title'], [
        ['10:01', '41', 'Birds'],
        ['10:02', '41', 'Trees'],
        ['10:03', '42', 'Calculus'],
        ['10:07', '43', 'Birds'],
        ['10:08', '43', 'Trees'],
    ]),
    P('A five-minute bucket beginning at ten puts Calculus beside Birds and Trees. Receipt numbers reveal that the maths book went home separately. In a busy library the bucket method will find many convincing associations simply because the queue moves quickly. In a quiet branch it will occasionally split a genuine pair across the boundary.'),
    H3('Turning scans into baskets'),
    P('For a display about books taken home together, collect a set of titles for each receipt. A set counts presence. If a teacher takes six copies of Birds on a single receipt, that is still one occasion on which an accompanying book could have been chosen. A stock planner interested in copies needs a different representation that preserves quantity.'),
    P('Write out the three sets. Two contain both nature titles. If we count individual scans as our denominator we might report two out of five. The opportunity to observe a pair was a checkout, so the relevant fraction is two out of three. This choice will flow into every association score we compute later.'),
    P('Inspect refunds, reversed scans and renewals before settling on a rule. A renewal can create a new record without any new visit to the display. Compare the leading pairs with and without renewals. A large change tells us the discovery depends on the definition of a visit. It may reveal a useful pattern in reading habits, but it answers a different question from the one the librarian asked.'),
    H2('Outliers and clusters: find unusual points and groups', 'groups'),
    P('''A z-score divides distance from the mean by the standard deviation. IQR fences use quartiles instead. A rolling baseline compares with the recent history rather than the whole sample. Choose a window that reflects real seasonal changes and leave future values out of past checks.'''),
    P('''K-means assigns points to the closest centroid and recomputes centroids as means. Inertia is the sum of squared distances to the assigned centroids. Adding clusters can lower inertia without improving interpretation. Plot it against k and inspect the elbow, test more than one seed and examine assignment stability. [DBSCAN](#ml-unsup/dbscan) instead groups dense neighbours and can leave isolated points unassigned.'''),
    WIDGET('dmkmeans'),
    H3('Check one iteration on paper'),
    P('Reset the points. For (2, 2), squared distances to (2, 4) and (8, 5) are 4 and 45. Repeat for (4, 2). The first three points choose the first centre. Its new x coordinate is `(2 + 3 + 4) / 3 = 3` and its y coordinate is `5 / 3`. Step once and compare.'),
    RUN('''
    from statistics import mean

    points = [(2, 2), (3, 1), (4, 2)]
    centre = (mean(x for x, y in points), mean(y for x, y in points))
    for a, b in [(2, 4), centre]:
        loss = sum((x-a)**2 + (y-b)**2 for x, y in points)
        print(round(loss, 3))
    ''', '22\n2.667'),
    P('That drop is for one group with its membership fixed. The next assignment can reduce the objective further. A stable result can still depend on the initial centres. Try adding a distant point before the first step. Which centre gets pulled and which original observations change groups?'),
    TABLE(['Geometry', 'What can go wrong?', 'Diagnostic'], [
        ['Two curved bands', 'A nearest-centre boundary can cut across a band', 'Inspect neighbourhood connectivity'],
        ['One dense and one sparse cloud', 'One density radius may split one cloud or join them', 'Compare several radii and noise counts'],
        ['Many duplicate records', 'Repeated rows give one location extra weight', 'Trace duplicates back to collection events'],
    ]),
    H2('K-means and its starting points: a cluster can move when no point changes', 'initial-centres'),
    P('Mark five towns along a straight road at kilometres 0, 1, 4, 5 and 9. We want two groups whose members are close to their respective centres. K-means alternates two decisions. Give each town to its nearest centre, then move each centre to the mean position of its assigned towns. Why repeat these decisions instead of doing each once?'),
    P('Start the centres at 0 and 5. Their boundary is halfway at 2.5. The left group gets 0 and 1. The right group gets 4, 5 and 9. The new means are 0.5 and 6. Their new boundary is 3.25. No town changes sides. We have reached a stable assignment.'),
    P('Now start at 4 and 9. The first boundary is 6.5. The first four towns go left and the final town stays alone. The means move to 2.5 and 9. The boundary shifts to 5.75. Once again no town changes sides. We have two stable answers to the same problem.'),
    RUN('''
    from statistics import mean

    for groups in [([0, 1], [4, 5, 9]), ([0, 1, 4, 5], [9])]:
        error = 0
        for group in groups:
            centre = mean(group)
            error += sum((x - centre) ** 2 for x in group)
        print(error)
    ''', '14.5\n17.0'),
    H3('Why use squared distances?'),
    P('The first grouping scores better under the quantity k-means tries to minimise. A town twice as far away contributes four times as much. This explains why a remote observation can pull a centre far from the majority. Multiple starting arrangements give the algorithm more chances to find a good solution. They cannot decide whether the score suits our purpose.'),
    P('If we were actually placing emergency vehicles, we might care most about the longest travel time. A river crossing could make two nearby towns distant by road. Choosing an objective and a distance measure is a decision about the problem long before it becomes a decision about software.'),
    H2('Association rules', 'rules'),
    P('''For X → Y, support is the fraction of baskets containing both. Confidence is the fraction of X baskets that contain Y. Lift divides confidence by Y’s overall frequency. A common Y can make confidence high even without association. Apriori prunes extensions of an itemset whose support is already below the threshold.'''),
    WIDGET('dmapriori'),
    H3('Turn the arrow around'),
    P('In the six baskets, four contain bread, three contain milk and two contain both. Bread → milk has confidence 2/4. Reverse it and confidence becomes 2/3. Lift is 1 in both directions because the joint frequency is exactly the product of the two marginal frequencies.'),
    TABLE(['Basket', 'Milk', 'No milk', 'Total'], [
        ['Bread', '2', '2', '4'], ['No bread', '1', '1', '2'], ['Total', '3', '3', '6'],
    ]),
    P('Raise minimum support to 34%. The pair disappears even though neither individual item falls below the threshold. Any basket containing bread, milk and tea must already contain bread and milk. That subset relationship is why Apriori can safely skip the larger combination.'),
    CALLOUT('tip', 'Make the claim earn a second sample', 'Freeze the basket definition and rule before testing another week. A promotion, a different store or a change from orders to customers can all change the baseline. Report the number of matching baskets alongside lift.'),
    H2('Compare text: TF-IDF and cosine similarity', 'text'),
    P('''Tokenisation chooses the units to count. Decide how to handle case, punctuation, stop words (common words such as “the” that rarely distinguish documents) and n-grams (runs of n neighbouring tokens). Term frequency counts occurrences in a document, and inverse document frequency downweights terms that appear in many documents. Cosine similarity compares the direction of two resulting vectors rather than raw document length.'''),
    WIDGET('dmcosine'),
    P('Move the new log to (4, 2). The square lies twice as far from the origin, but the cosine is one. Now use (0, 0). An empty message has no direction. Decide whether your search system should exclude it or give it a special score.'),
    H3('How a rare word earns its weight', 'word-weighting'),
    P('Search three repair notes for a similar fault. The first reads “device fan rattles”, the second “device fan stalls” and the third “device cable loose”. A raw count gives device exactly as much weight as rattles in the first note. Yet seeing device tells you almost nothing about which note you have opened.'),
    P('Begin with the number of documents containing each word. Device appears in three, fan in two and rattles in one. For a simple form of **inverse document frequency**, divide the number of documents by that count and take the natural logarithm. A word in every document gets log of one, or zero. A word in two of the three gets about 0.405. A word unique to one note gets about 1.099.'),
    RUN('''
    from math import log
    notes = ["device fan rattles", "device fan stalls", "device cable loose"]
    for word in notes[0].split():
        seen = sum(word in note.split() for note in notes)
        print(word, round(log(len(notes) / seen), 3))
    ''', 'device 0.0\nfan 0.405\nrattles 1.099'),
    P('Multiply a word’s count within one document by this weight to get a simple TF-IDF score. Implementations vary in how they scale counts, smooth the logarithm and normalise the finished vector. If your library produces different numbers, compare its formula with the one above before looking for an arithmetic mistake.'),
    P('Now give each repair ticket a unique serial number. The serial is as rare as the most informative fault description. It earns an excellent weight despite telling us little about mechanical similarity. A spelling error can have the same effect. Consider separating structured identifiers from the prose before comparing the notes.'),
    P('Finally add a thousand records from a library where the word device barely occurs. Our original three notes have not changed, but device now distinguishes them from most of the collection. Save the vocabulary and weights used to build an index so that later search queries are compared in the same coordinate system.'),
    H3('Which terms deserve a vote?'),
    P('The code below smooths the weight you have just computed: it adds one to both document counts before dividing and then one to the logarithm, so a word in every message scores `1 + log(1)`, which is one and not zero.'),
    P('A word seen in every log rarely distinguishes two incidents. In the code below, add `system` to all three messages. The smoothed inverse document frequency gives that word weight one. A word found in only one of three messages receives `1 + log(4/2)`. Replace “up” with “down” and check whether the first two vectors coincide.'),
    RUN('''
    import math, re
    from collections import Counter

    docs = ["switch port link up", "switch port link down", "storage disk ready"]
    words = [Counter(re.findall(r"[a-z]+", doc.lower())) for doc in docs]
    vocabulary = sorted(set().union(*words))
    idf = {term: 1 + math.log((1 + len(words)) /
                             (1 + sum(term in doc for doc in words)))
           for term in vocabulary}
    vectors = [[doc[term] * idf[term] for term in vocabulary] for doc in words]

    def cosine(left, right):
        norm = math.sqrt(sum(x*x for x in left) * sum(x*x for x in right))
        return sum(a*b for a, b in zip(left, right)) / norm if norm else 0

    print([round(cosine(vectors[0], other), 3) for other in vectors[1:]])
    '''),
    P('The phrases “disk ready” and “disk not ready” share most words. Their close directions can hide opposite meanings. A two-word feature such as `not ready` preserves more context. Compare the [scikit-learn discussion of cosine similarity](https://scikit-learn.org/stable/modules/metrics.html) with its [clustering examples](https://scikit-learn.org/stable/modules/clustering.html) and identify which methods need a distance, a similarity or an explicit feature matrix.'),
    H2('Multiple comparisons: a discovery that vanishes next month', 'multiple-comparisons'),
    P('A shop sells one hundred different items. How many unordered pairs could appear on a receipt? The first item has ninety-nine possible partners. Multiplying by a hundred counts every pair twice, once from each direction. There are 4,950 pairs to inspect. A search through thousands of small counts offers plenty of opportunities for a spectacular coincidence.'),
    P('Suppose a screening rule flags five per cent of unrelated pairs by chance under a carefully specified model. If all 4,950 pairs were unrelated under that model, the expected number of flags would be 247.5. We do not need independence to add these expectations. We would need more information about dependence to describe how strongly the total fluctuates. A flagged pair alone is weak evidence after such a search.'),
    H3('Give the discovery a second chance to fail'),
    P('Use the first month to generate ideas. Choose a small set of candidate pairs and write down what would count as a useful repeat, including a minimum number of baskets and an improvement over the ordinary purchase rate. Freeze that list before examining the next month. A fresh month now tests a specific prediction instead of supplying more material for the original search.'),
    P('Imagine the winning pair is candles and batteries. During the discovery month a storm warning sent people shopping for emergency supplies. The association disappears in calm weather. That may be a genuine pattern tied to a rare condition. Check promotion calendars, stock availability and events before deciding whether to recommend the pair every day.'),
    P('To separate popularity from pairing, try a paper simulation. Keep each receipt’s candle indicator fixed and shuffle the battery indicators between receipts. This preserves how often each item appears while breaking their original alignment. Count overlaps and repeat. If weekends have very different buying patterns, shuffle within comparable days. The way you shuffle states which features you regard as ordinary background variation.'),
    H2('Turn a pattern into an alert', 'baseline'),
    P('A switch typically records two or three short interruptions an hour. A count of nine stands out. Should that observation also influence the threshold used to judge it? Compare each new hour with the three completed hours immediately before it. Trace the window as the burst moves through it.'),
    STEP('Keep the current observation outside its own baseline',
         '''
         history = [2, 3, 1]
         for count in [9, 8, 3]:
             limit = 2 * sum(history) / 3
             if count > limit:
                 print("alert", count)
             history = history[1:] + [count]
         ''',
         '''
         let history = [2, 3, 1];
         for (const count of [9, 8, 3]) {
             const limit = 2 * history.reduce((a,b) => a+b, 0) / 3;
             if (count > limit) {
                 console.log("alert", count);
             }
             history = history.slice(1).concat(count);
         }
         ''',
         {3: 'Compute a threshold from the three previous hours.',
          4: 'Compare the new observation before updating the window.',
          6: 'Drop the oldest count. The new count can now influence the next decision.',
          'end': 'The first burst raised the threshold enough to hide the second burst.'}),
    P('A rising baseline can adapt to growth or hide a sustained incident. Compare it with the same hour a week earlier. Label a handful of periods by hand and count both missed bursts and false alarms. Multiplying by two is a rule of thumb. Measure how well it works on a separate week.'),
    H2('Practice', 'practice'),
    EX('datamining-ex-centre', 'Move a centroid exactly once', 'py',
       'Return the mean (x, y) of assigned points. If the group is empty, preserve the previous centre. Keep fractional coordinates.',
       '''
       def update(points, previous):
           if not points:
               return previous
           return tuple(sum(axis) / len(points) for axis in zip(*points))
       ''',
       starter='def update(points, previous):\n    return previous',
       check='assert update([(0,2),(1,4)],(1,1)) == (0.5,3)\nassert update([], (3,7)) == (3,7)\nassert update([(3,1)],(1,1)) == (3,1)',
       hints=['`zip(*points)` turns a list of pairs into one sequence of x and one of y.', 'Return the previous centre if there are no points. Otherwise you would divide by zero.'],
       why='The mean is the point with the smallest sum of squared distances, which is why this step never makes the result worse. An empty group really happens when a centre starts far away from all points.'),
    EX('datamining-ex-window', 'Find the first burst', 'py',
       'Starting at index three, find the first count strictly above twice the mean of the previous three. Return its zero-based index or None.',
       '''
       def burst(counts):
           for i in range(3, len(counts)):
               if 3 * counts[i] > 2 * sum(counts[i-3:i]):
                   return i
           return None
       ''',
       starter='def burst(counts):\n    return None',
       check='assert burst([2,3,1,9,8]) == 3\nassert burst([2,2,2,4,9]) == 4\nassert burst([1,2,3]) is None\nassert burst([2,2,2,4]) is None',
       hints=['The three previous counts are `counts[i-3:i]`. The slice stops before i.', 'Compare without dividing: `3 * counts[i] > 2 * sum(…)`.'],
       why='The current value must not be part of its own baseline, or a burst raises the bar it has to jump over. Avoiding the division keeps everything in whole numbers, and the case of zero needs no special treatment.'),
    EX('datamining-ex-rules', 'Measure a basket rule', 'py',
       'For two items, report support, confidence and lift. Return zero for a metric whose denominator is zero.',
       '''
       def metrics(baskets, x, y):
           n = len(baskets)
           nx = sum(x in basket for basket in baskets)
           ny = sum(y in basket for basket in baskets)
           both = sum(x in basket and y in basket for basket in baskets)
           support = both / n if n else 0
           confidence = both / nx if nx else 0
           lift = confidence * n / ny if ny else 0
           return support, confidence, lift

       print(metrics([{"a","b"}, {"a"}, {"b"}, {"c"}], "a", "b"))
       ''',
       starter='def metrics(baskets, x, y):\n    return 0, 0, 0',
       check='assert metrics([{"a","b"},{"a"},{"c"},{"c"}], "a", "b") == (0.25,0.5,2)\nassert metrics([], "a", "b") == (0,0,0)\nassert metrics([{"a"}], "a", "b") == (0,0,0)',
       hints=['Count four things: all baskets, those with x, those with y, those with both.', '`sum(x in basket for basket in baskets)` counts, because `True` is worth one.'],
       why='Confidence alone is flattering if y is in almost every basket anyway. Lift divides by exactly that and shows whether x tells you anything at all.'),
    CHECK('datamining-check', 'Check your understanding',
          Q('What does k-means use as a centroid?', [('The mean of assigned points', True), ('A point chosen at random on every update', False)], 'The mean minimises squared distance inside the assignment.'),
          Q('What is association-rule support?', [('The fraction containing both items', True), ('The fraction containing Y given X', False)], 'The latter is confidence.'),
          Q('What does lift near one suggest?', [('The co-occurrence is close to the frequency baseline', True), ('The rule proves causation', False)], 'Lift compares confidence to the overall frequency of the outcome.'),
          Q('What does TF-IDF downweight?', [('Terms present in many documents', True), ('All words of one letter', False)], 'Frequent corpus terms distinguish the documents less.'),
          Q('Why check feature units before clustering?', [('Distance can be dominated by the largest scale', True), ('k-means requires every feature to be text', False)], 'Scale determines how far apart points appear.')),
    PROJECT('datamining-project', 'Investigate patterns in synthetic event data', 'intermediate', 60, ['clustering', 'association', 'privacy'],
            H3('Define the question'), P('Make a synthetic log with different kinds of event. Document its features and why each feature was collected.'),
            H3('Check stability'), P('Try two scales and two starting centroids. Record inertia and what changes. Compare a basket rule to its baseline and test it on a reserved batch.'),
            H3('Share only what is needed'), P('Report group counts and uncertainty. Remove identifiers and check whether small group combinations could re-identify participants. See [Cookies and Privacy](#cookies).')),
    H2('See it for real: reduced features', 'real'),
    P('''Use a library implementation for large datasets and compare its parameters with this lab. PCA, principal component analysis, projects data onto orthogonal directions of greatest variance. [PCA](#ml-unsup/pca) is the home of that method. It can compress correlated numeric features, but a direction of high variance may have little value for your question. Fit transformation parameters on the training data only, the data you learn from.'''),
    FILE('cluster.py', '''
    from sklearn.cluster import KMeans
    from sklearn.preprocessing import StandardScaler

    points = [[1, 12], [2, 15], [8, 80], [9, 83]]
    scaled = StandardScaler().fit_transform(points)
    print(KMeans(n_clusters=2, n_init=10, random_state=7).fit_predict(scaled))
    '''),
    H2('Key terms and what comes next', 'glossary-and-next-steps'),
    P('Next: [Streams and Sketches](#data-stream) finds patterns in data that is too large to keep. Later, after the web and the servers, [Machine Learning](#ml) turns numeric features into predictions. Return to [Data Science](#datascience) for sampling.'),
]

CHAPTER = chapter('datamining', 'Data Mining and Pattern Discovery',
                  'Explore anomalies, clusters, co-occurrence and text similarity.', 'stats', 85,
                  ['Describe data preparation', 'Compare clusters and rules', 'Explain why a pattern needs independent validation'],
                  blocks, [('centroid', 'the coordinate-wise mean of the points in a group'),
                           ('support', 'the share of baskets containing the specified itemset'),
                           ('TF-IDF', 'a weight combining term frequency in a document with rarity across documents'),
                           ('inertia', 'sum of squared distances from points to their assigned centroid'),
                           ('lift', 'rule confidence divided by the overall occurrence rate of its consequent'),
                           ('cosine similarity', 'normalised dot product between two vectors'),
    ('k-means', 'grouping by repeatedly assigning points to the nearest centre and moving the centres'),],
                  part='data', file='28.04-datamining.gm',
                  needs=['datascience', 'stats', 'py-data'],
                  summary=[
                      'Prepare the features before you choose a technique. Distance follows the largest scale unless you bring the columns to comparable units.',
                      'Decide what counts as one event. A five-minute bucket and a receipt can tell different stories about the same scans.',
                      'K-means assigns each point to the nearest centre and moves the centres. A different start can give a different stable grouping.',
                      'Support, confidence and lift answer different questions. A common consequent can make confidence high without association.',
                      'A search through thousands of pairs will find coincidences. Freeze the claim and test it on another sample.',
                  ])
