from more import *

blocks = [
    P('[Linear Models from Scratch](#ml-linear) weighed measurements and added them. A helpdesk veteran diagnoses a dead connection with a few questions. Is the light on? Do other devices work? Did it work yesterday? The answers lead down a path to a verdict. Nobody weighs and adds anything. A **decision tree** learns such a list of questions from examples, and crowds of trees are, for tables of numbers and categories, still among the best models there are.'),
    H2('Decision trees: which question first?', 'split'),
    P('A good first question separates the cases well. Measure how mixed a group is, ask the question, and measure how mixed the two resulting groups are. A common measure is the **Gini impurity**: draw two cases at random and ask how likely they are to have different labels. A pure group scores 0, a half-and-half group 0.5.'),
    RUN('''
    # (light on, others work, worked yesterday) -> cause
    cases = [((1,1,1),"device"), ((1,1,0),"device"), ((1,1,1),"device"), ((1,0,1),"provider"), ((1,0,0),"provider"),
             ((0,0,1),"cable"), ((0,1,1),"cable"), ((0,0,0),"cable"), ((1,0,1),"provider"), ((1,1,0),"device")]
    questions = ["light on?", "others work?", "worked yesterday?"]

    def gini(group):
        labels = [c for _, c in group]
        return 1 - sum((labels.count(c) / len(labels)) ** 2 for c in set(labels)) if labels else 0

    print(f"before any question: {gini(cases):.3f}")
    for i, q in enumerate(questions):
        yes = [c for c in cases if c[0][i]]
        no = [c for c in cases if not c[0][i]]
        after = (len(yes) * gini(yes) + len(no) * gini(no)) / len(cases)
        print(f"{q:18} yes {len(yes)}, no {len(no)}   impurity afterwards {after:.3f}")
    '''),
    P('“Worked yesterday?” leaves the mixture almost as it was. The first two questions are far better. The tree takes the best one and repeats the search inside each half, until the groups are pure or too small. For numbers, such as a temperature, it tries every threshold between two neighbouring values.'),
    STEP('Follow one case down a finished tree',
         '''
         light, others = 1, 0
         if light == 0:
             verdict = "cable"
         elif others == 1:
             verdict = "device"
         else:
             verdict = "provider"
         print(verdict)
         ''',
         '''
         let light = 1, others = 0, verdict;
         if (light === 0) {
             verdict = "cable";
         } else if (others === 1) {
             verdict = "device";
         } else {
             verdict = "provider";
         }
         console.log(verdict);
         ''',
         {1: 'The light is on and other devices fail too.', 2: 'First question. The light is on, so this is not the cable.', 4: 'Second question. Other devices do not work either.', 7: 'What is left points to the provider.', 'end': 'Two questions were enough. A trained tree is nothing more than code like this, written by an algorithm.'}),
    H2('Overfitting: a tree that knows too much', 'overfit'),
    P('Let the tree grow until every group is pure, and it will be right about every training example. It will also contain questions like “is the temperature between 21.35 and 21.41?”, invented for a single odd case. On new data it stumbles.'),
    LAB('decisiontree', 'Slide the depth up slowly. The training curve climbs to 100%. Watch where the test curve turns round, and look at the slivers that appear in the picture from then on.'),
    P('The remedies are blunt: stop at a certain depth, demand a minimum number of cases in every leaf, or grow the tree and prune back branches that do not help on held-out data. A small tree has one great advantage over everything else in this part of the book. You can print it, hang it on the wall, and discuss it.'),
    H2('Random forests: ask a crowd', 'forest'),
    P('A single tree is unstable. Remove five cases and the first question may change, and with it everything below. That sounds like a weakness and can be turned into a strength. Train hundreds of trees, each on a slightly different sample of the data and each allowed to look at only some of the columns at every split. Then let them vote.'),
    LAB('randomforest', 'Add trees one by one. Each is still jagged and wrong in its own places. The vote becomes smooth.'),
    P('Averaging helps only if the mistakes differ. If all trees made the same mistake, a thousand of them would make it with great conviction. That is why the forest goes to such lengths to make its trees disagree.'),
    RUN('''
    from math import comb
    def crowd(n, p):
        """Chance that the majority of n independent voters is right, if each is right with probability p."""
        return sum(comb(n, k) * p**k * (1-p)**(n-k) for k in range(n // 2 + 1, n + 1))

    for n in [1, 5, 25, 101]:
        print(f"{n:3} voters, each right 60% of the time: majority right {crowd(n, 0.6):.1%}     each right 45%: {crowd(n, 0.45):.1%}")
    '''),
    P('The second column is the warning. A crowd of voters who are slightly worse than chance gets worse as it grows.'),
    CALLOUT('tip', 'A test set for free', 'Each tree is trained on a random sample drawn with replacement, which leaves out about a third of the rows. Those rows can test that tree. Averaged over the forest this is the **out-of-bag** score, an honest estimate without setting data aside.'),
    H2('Gradient boosting: learn from what is still wrong', 'boosting'),
    P('A forest grows its trees side by side. **Gradient boosting** grows them one after the other. The first guess is simply the average. The first small tree is trained on what that guess got wrong. The second is trained on what the first two together still get wrong, and so on. Each tree is weak, and each is added with a small weight so that no single one can spoil the result.'),
    LAB('gradientboosting', 'Move the number of rounds from 0 upwards and watch the remaining errors, not the prediction. They shrink, and at some point what is left is only noise.'),
    RUN('''
    # boosting with the smallest possible trees: one question each
    hours = [0, 2, 4, 6, 8, 10, 12, 14, 16, 18, 20, 22]
    load  = [2, 1, 1, 3, 9, 12, 13, 12, 11, 7, 5, 3]
    mean = lambda v: sum(v) / len(v)

    def stump(x, y):
        best = None
        for cut in x[1:]:
            left = [b for a, b in zip(x, y) if a < cut]
            right = [b for a, b in zip(x, y) if a >= cut]
            error = sum((b - mean(left))**2 for b in left) + sum((b - mean(right))**2 for b in right)
            if best is None or error < best[0]:
                best = (error, cut, mean(left), mean(right))
        return best[1:]

    guess = [mean(load)] * len(load)
    for round_ in range(1, 61):
        rest = [y - g for y, g in zip(load, guess)]
        cut, low, high = stump(hours, rest)
        guess = [g + 0.3 * (low if x < cut else high) for x, g in zip(hours, guess)]
        if round_ in (1, 2, 5, 20, 60):
            error = mean([(y - g)**2 for y, g in zip(load, guess)])
            print(f"round {round_:2}: asked “before or after {cut:2}:00?”, mean squared error {error:.2f}")
    '''),
    P('Libraries such as XGBoost, LightGBM and CatBoost do this with care and great speed. If you have a table with a few thousand rows or a few million, start there. Neural networks win on pictures, sound and text. On ordinary tables boosted trees are still hard to beat.'),
    H2('Permutation importance: which column mattered?', 'importance'),
    P('A forest of five hundred trees cannot be hung on a wall. You can still ask it questions. Shuffle one column of the test data, so that it no longer means anything, and measure how much worse the model gets. A column whose loss does not hurt was not used.'),
    EX('mltree-ex-importance', 'Permutation importance', 'py',
       'Write `importance(model, rows, labels, column, rng)`. `model(row)` returns a label and `rows` is a list of lists. Return the accuracy on the original rows minus the accuracy after shuffling the values of that one column among the rows. Do not change the caller’s data.',
       '''
       def importance(model, rows, labels, column, rng):
           def accuracy(data):
               return sum(model(r) == y for r, y in zip(data, labels)) / len(labels)
           values = [r[column] for r in rows]
           rng.shuffle(values)
           mixed = [r[:column] + [v] + r[column + 1:] for r, v in zip(rows, values)]
           return accuracy(rows) - accuracy(mixed)
       ''',
       hints=['Take the column out, shuffle it, and build new rows with it.', '`r[:c] + [v] + r[c+1:]` makes a new list.'],
       starter='def importance(model, rows, labels, column, rng):\n    return 0.0',
       check='import random\nrows = [[i % 2, i] for i in range(400)]\nlabels = [r[0] for r in rows]\nm = lambda r: r[0]\nr = random.Random(1)\nassert 0.4 < importance(m, rows, labels, 0, r) < 0.6\nassert importance(m, rows, labels, 1, r) == 0\nassert rows[3] == [1, 3]',
       why='The model stays as it is and only loses the information of one column. If it gets no worse, it did not use that column, or another column told it the same. So two columns that say the same thing can both look unimportant.'),
    P('Two cautions remain. The exercise solution already showed the first: two columns that say the same thing can both look unimportant. The second is that importance is not cause. Umbrellas are an excellent predictor of rain.'),
    H2('Model choice: choosing between the models so far', 'choose'),
    TABLE(['', 'Linear model', 'One small tree', 'Forest', 'Boosting'], [
        ['Needs scaled inputs', 'yes', 'no', 'no', 'no'],
        ['Finds curves and combinations', 'only if you add them', 'yes, in steps', 'yes', 'yes'],
        ['Can be explained to a customer', 'yes', 'best of all', 'only in summary', 'only in summary'],
        ['Work to tune', 'little', 'little', 'little', 'some: rounds, rate, depth'],
        ['Predicts beyond the range of its data', 'yes, for better or worse', 'no', 'no', 'no'],
    ]),
    P('The last row surprises people. A tree can only return averages of what it has seen. Trained on prices up to 100, it will never predict 120, however clear the trend.'),
    H2('Practice', 'practice'),
    EX('mltree-ex-split', 'Find the best threshold', 'py',
       'Write `best_split(values, labels)` for one numeric column and labels 0 or 1. Try every threshold halfway between two different neighbouring sorted values. Return `(threshold, impurity)` with the lowest weighted Gini impurity after the split, and the smaller threshold if two are equally good.',
       '''
       def gini(labels):
           p = sum(labels) / len(labels)
           return 2 * p * (1 - p)

       def best_split(values, labels):
           points = sorted(set(values))
           best = None
           for a, b in zip(points, points[1:]):
               cut = (a + b) / 2
               left = [y for v, y in zip(values, labels) if v < cut]
               right = [y for v, y in zip(values, labels) if v >= cut]
               score = (len(left) * gini(left) + len(right) * gini(right)) / len(labels)
               if best is None or score < best[1]:
                   best = (cut, score)
           return best
       ''',
       hints=['For two labels the Gini impurity is 2·p·(1−p).', 'Weight each side by its number of cases.'],
       starter='def best_split(values, labels):\n    return (values[0], 0.5)',
       check='assert best_split([1,2,8,9],[0,0,1,1]) == (5.0, 0.0)\nc, s = best_split([1,2,3,4,5,6],[0,1,0,1,1,1])\nassert c == 3.5 and abs(s - 2/9) < 1e-9, (c, s)\nassert best_split([5,1,5,1],[1,0,1,0]) == (3.0, 0.0)',
       why='Only places between two different values can change the groups, so a few candidates are enough. A tree does nothing but this, for every column and again in each half. It never looks ahead, which is why the first split may be good now and unlucky later.'),
    CHECK('mltree-check', 'Check your understanding',
          Q('A tree is 100% right on the training data and 74% on new data. What happened?', [('It memorised noise', True), ('The test data are broken', False)], 'Limit its depth or the size of its leaves, or use many trees.'),
          Q('Why does a random forest hide some columns from each split?', [('So that the trees make different mistakes', True), ('To save memory', False)], 'Averaging removes only errors that are not shared.'),
          Q('What is the second tree in gradient boosting trained on?', [('What the model so far still gets wrong', True), ('The same labels as the first', False)], 'Each round fits the remaining error.'),
          Q('Prices in your data go up to 100. What is the most a forest will ever predict?', [('100', True), ('Whatever the trend suggests', False)], 'Leaves hold averages of training values.')),
    H2('See it for real: three models on the same table', 'real'),
    FILE('compare_trees.py', '''
    # python3 -m pip install scikit-learn
    from sklearn.datasets import load_breast_cancer
    from sklearn.ensemble import HistGradientBoostingClassifier, RandomForestClassifier
    from sklearn.linear_model import LogisticRegression
    from sklearn.model_selection import cross_val_score
    from sklearn.pipeline import make_pipeline
    from sklearn.preprocessing import StandardScaler
    from sklearn.tree import DecisionTreeClassifier

    X, y = load_breast_cancer(return_X_y=True)
    models = {
        "linear": make_pipeline(StandardScaler(), LogisticRegression()),
        "one tree": DecisionTreeClassifier(random_state=0),
        "forest": RandomForestClassifier(500, random_state=0),
        "boosting": HistGradientBoostingClassifier(random_state=0),
    }
    for name, model in models.items():
        scores = cross_val_score(model, X, y, cv=10)
        print(f"{name:9} {scores.mean():.1%}  (from {scores.min():.1%} to {scores.max():.1%} across ten parts)")
    '''),
    TEXT('''
    linear    98.1%  (from 94.7% to 100.0% across ten parts)
    one tree  91.7%  (from 84.2% to 96.5% across ten parts)
    forest    96.7%  (from 91.2% to 100.0% across ten parts)
    boosting  96.8%  (from 91.2% to 98.2% across ten parts)
    '''),
    P('On this table the plain linear model wins. Always include the simple one in the comparison. The spread across the ten parts is larger than the differences between the better models, so a single split would have told you a story about luck. The [user guide on ensembles](https://scikit-learn.org/stable/modules/ensemble.html) explains every setting.'),
    H2('Key terms and what comes next', 'glossary-and-next-steps'),
    P('Next: [Clusters and Components](#ml-unsup). What if there are no labels at all?'),
]

CHAPTER = chapter('ml-trees', 'Trees, Forests and Boosting',
                  'Learn a list of questions from examples, then let hundreds of such lists vote.', 'ml-linear', 65,
                  ['Choose a split by impurity', 'Recognise and stop overfitting', 'Explain why averaging different trees helps', 'Compare models fairly on one table'],
                  blocks, [('decision tree', 'a model that reaches its answer through a sequence of questions'),
                           ('Gini impurity', 'the chance that two cases drawn from a group have different labels'),
                           ('bagging', 'training each model on a random sample drawn with replacement and averaging'),
                           ('random forest', 'bagged trees that see only some columns at every split'),
                           ('gradient boosting', 'adding small trees one after another, each fitted to the remaining error'),
                           ('out-of-bag score', 'a test of each tree on the rows its sample left out'),
                           ('permutation importance', 'the loss in accuracy after shuffling one column')],
                  part='data', file='28.062-trees.gm',
                  needs=['ml', 'ml-linear', 'py-flow'],
                  summary=[
                      'A decision tree asks the question that most reduces impurity, then repeats the search in each half.',
                      'A tree grown until every leaf is pure memorises noise. Limit the depth, demand enough cases in a leaf, or prune on held-out data.',
                      'A random forest averages trees trained on different samples and different columns, so their mistakes can cancel.',
                      'Gradient boosting adds small trees one after another, each fitted to what the model so far still gets wrong.',
                      'Permutation importance shuffles one column and measures the drop. Compare models on the same table, and include a simple baseline. A tree never predicts beyond the range of its training values.',
                  ])
