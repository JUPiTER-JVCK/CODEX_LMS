from lib import *

blocks = [
    P("A log with a thousand readings can contain an unusual burst, recurring groups or combinations that tend to occur together. Data mining turns a defined question and prepared data into a pattern you can test on another sample."),
    CALLOUT('note', 'Choose the features before the technique', 'Two features measured in different units can dominate a distance calculation. Check scaling and missing-value rules before interpreting clusters.'),
    TABLE(['Question', 'Technique', 'What to inspect'], [
        ['What stands out?', 'z-score, IQR or rolling baseline', 'Reference distribution and error rates'],
        ['Which points group?', 'k-means or DBSCAN', 'Scale and geometry of the features'],
        ['What occurs together?', 'Apriori rules', 'Support, confidence and lift'],
        ['Which documents are similar?', 'TF-IDF and cosine similarity', 'Vocabulary and token rules'],
    ]),
    H2('Prepare a representative input', 'prepare'),
    P('''CRISP-DM starts with understanding the question and data, then preparation, modelling, evaluation and deployment. ETL extracts, transforms and loads a reproducible table. Scale continuous variables for distance, bin values only when the intervals have meaning, and one-hot encode unordered categories. A log transform can compress heavy positive tails; account explicitly for zero and negative values.'''),
    H2('Find unusual points and groups', 'groups'),
    P('''A z-score divides distance from the mean by the standard deviation. IQR fences use quartiles instead. A rolling baseline compares with the recent history rather than the whole sample. Choose a window that reflects real seasonal changes and leave future values out of past checks.'''),
    P('''K-means assigns points to the closest centroid and recomputes centroids as means. Inertia is the sum of squared distances to the assigned centroids. Adding clusters can lower inertia without improving interpretation. Plot it against k and inspect the elbow, test more than one seed and examine assignment stability. DBSCAN instead groups dense neighbours and can leave isolated points unassigned.'''),
    WIDGET('dmkmeans'),
    H2('Association rules', 'rules'),
    P('''For X → Y, support is the fraction of baskets containing both. Confidence is the fraction of X baskets that contain Y. Lift divides confidence by Y’s overall frequency. A common Y can make confidence high even without association. Apriori prunes extensions of an itemset whose support is already below the threshold.'''),
    WIDGET('dmapriori'),
    H2('Compare text', 'text'),
    P('''Tokenisation chooses the units to count. Decide how to handle case, punctuation, stop words and n-grams. Term frequency counts occurrences in a document, and inverse document frequency downweights terms that appear in many documents. Cosine similarity compares the direction of two resulting vectors rather than raw document length.'''),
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
    H2('Practice', 'practice'),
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
       check='assert metrics([{"a","b"},{"a"},{"c"},{"c"}], "a", "b") == (0.25,0.5,2)\nassert metrics([], "a", "b") == (0,0,0)\nassert metrics([{"a"}], "a", "b") == (0,0,0)'),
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
    P('''Use a library implementation for large datasets and compare its parameters with this lab. PCA projects data onto orthogonal directions of greatest variance. It can compress correlated numeric features, but a direction of high variance may have little value for your question. Fit transformation parameters on the training data only.'''),
    FILE('cluster.py', '''
    from sklearn.cluster import KMeans
    from sklearn.preprocessing import StandardScaler

    points = [[1, 12], [2, 15], [8, 80], [9, 83]]
    scaled = StandardScaler().fit_transform(points)
    print(KMeans(n_clusters=2, n_init=10, random_state=7).fit_predict(scaled))
    '''),
    H2('Glossary and next steps', 'glossary-and-next-steps'),
    P('Return to [Data Science](#datascience) for sampling. Continue to [OpenCV](#opencv) and [Machine Learning](#ml) to apply numeric features.'),
]

CHAPTER = chapter('datamining', 'Data Mining and Pattern Discovery',
                  'Explore anomalies, clusters, co-occurrence and text similarity.', 'datascience', 85,
                  ['Describe data preparation', 'Compare clusters and rules', 'Explain why a pattern needs independent validation'],
                  blocks, [('inertia', 'sum of squared distances from points to their assigned centroid'),
                           ('lift', 'rule confidence divided by the overall occurrence rate of its consequent'),
                           ('cosine similarity', 'normalised dot product between two vectors')],
                  part='data', file='28.04-datamining.gm')
