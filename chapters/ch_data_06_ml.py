from lib import *

blocks = [
    P("A model predicts a value from examples. It can fit past measurements very closely and still fail on a new day. Decide first what counts as a new example and keep an independent test set before training or choosing settings."),
    CALLOUT('warn', 'Split before fitting transformations', 'Learning medians, scales or encoding rules from the whole dataset leaks information from the test set. Fit those transformations on training data and apply them unchanged elsewhere.'),
    TABLE(['Learning setup', 'Feedback'], [
        ['Supervised', 'A label or numeric target for each training example'],
        ['Unsupervised', 'An unlabelled sample from which to find structure'],
        ['Reinforcement', 'Rewards from actions taken in an environment'],
    ]),
    H2('Models, features and splits', 'splits'),
    P('''Features are measured inputs and labels or targets are the outcomes. Parameters are learned values such as regression coefficients. Hyperparameters shape training, such as the neighbour count or learning rate. Use training data to fit, validation data to choose settings and a held-out test set to estimate performance. Split by time or by device when future data or another device is the real generalisation test.'''),
    H3('Draw the prediction deadline'),
    P('At noon a technician wants a list of machines likely to fail by 18:00. You have a year of maintenance logs. Draw a vertical line at noon before choosing columns. A repair invoice is a wonderful clue to yesterday’s failure and a terrible input for tomorrow’s prediction.'),
    ASCII('''
    08:00          11:55    12:00              18:00
    temperature    noise      │   fault?          │
    └──── features ──────────→│←── label window ──┘
                              ↑
                        issue forecast
    '''),
    TABLE(['Column', 'Available at noon?', 'Why investigate it?'], [
        ['Hourly temperature through 11:00', 'Yes, if already delivered', 'Check the timestamp of ingestion'],
        ['Mean temperature for the full day', 'No', 'It uses the afternoon'],
        ['Serial number', 'Yes', 'May let a model memorise machines that occur in both sets'],
        ['Repair code', 'Usually later', 'Often assigned only after the outcome'],
    ]),
    P('Hold out later days to test the next shift. To test a new fleet, hold out entire machines. Remove training windows whose labels reach into the evaluation period. The right split depends on what will be new when the model is used.'),
    H3('Fit a baseline you can beat'),
    RUN('''
    from statistics import mean

    train = [2, 4, 6]
    test = [7, 9]
    prediction = mean(train)
    errors = [actual - prediction for actual in test]
    print("constant", prediction)
    print("MAE", mean(abs(e) for e in errors))
    print("MSE", mean(e**2 for e in errors))
    ''', 'constant 4\nMAE 4\nMSE 17'),
    P('The training mean minimises squared error among constant predictors on the training rows. Mean absolute error stays in the target’s units. Squaring gives extra influence to large errors. Try predicting the last training value instead. It wins on this small test set because the series trends upward. To use this discovery to choose a method, treat these rows as validation and reserve another final test.'),
    H2('Fit a line and a classifier', 'fit'),
    P('''Linear regression describes a numeric target with a weighted sum of features plus an intercept. Mean squared error averages squared residuals. Gradient descent takes steps opposite the gradient of a loss. A very small learning rate converges slowly; a very large one may overshoot or diverge. Logistic regression applies a sigmoid to a score and typically trains using binary cross-entropy.'''),
    ANAT('One update for a line', [
        ('ŷ = wx + b', 'Use the current slope w and intercept b to predict a number.'),
        ('e = ŷ − y', 'A negative error here means the prediction was too small.'),
        ('2ex', 'Derivative of the squared error with respect to w for this point.'),
        ('w ← w − η·2ex', 'Move against the gradient using step size η. For a batch, average the gradients first.'),
    ]),
    P('Try one point, `x = 2` and `y = 5`, with the intercept fixed at 1 and slope at 0. The error is −4. The slope gradient is −16. A step size of 0.1 increases the slope to 1.6. Predict the error after one larger step before running this.'),
    RUN('''
    for rate in [0.01, 0.1, 0.5]:
        w = 0
        error = 2*w + 1 - 5
        w -= rate * 2 * error * 2
        print(rate, round(w, 2), round((2*w + 1 - 5)**2, 2))
    ''', '0.01 0.16 13.54\n0.1 1.6 0.64\n0.5 8.0 144.0'),
    P('The last update steps past the minimum and has nine times the original loss. The lab uses several training points and also adjusts the intercept. Watch both loss readouts as the line moves.'),
    WIDGET('mlgrad'),
    RUN('''
    points = [(0, 1), (1, 3), (2, 5), (3, 7)]
    slope, intercept = 0.0, 0.0
    for _ in range(250):
        residuals = [(x, slope*x + intercept - y) for x, y in points]
        slope -= 0.1 * sum(2*x*r for x, r in residuals) / len(points)
        intercept -= 0.1 * sum(2*r for _, r in residuals) / len(points)
    print(round(slope, 2), round(intercept, 2))
    '''),
    P('''Nearest neighbours compares an input with nearby training examples. Decision trees split observations into groups by feature rules. Random forests average many trees built with resampling and feature variation. Gradient boosting builds successive models to correct errors from earlier ones. Compare these models against a simple baseline on the same split.'''),
    H3('A classifier that remembers its examples'),
    P('Nearest neighbours keeps past measurements and votes at prediction time. In this training strip a single fault at 30 °C lies between normal readings. Place the probe there. Compare one neighbour with three and explain the reversed decision using the distances in the table.'),
    WIDGET('mlneighbours'),
    P('At one neighbour the point votes for itself. At three, the normal readings at 33 and 26 outvote it. This is why evaluating on stored training examples can flatter a memorising method. Try 40 °C with three voters. Identify the closest normal point and both fault points.'),
    H2('Choose useful evaluation metrics', 'evaluate'),
    TABLE(['Measure', 'Question'], [
        ['Confusion matrix', 'What are the true positives, false positives, true negatives and false negatives?'],
        ['Precision', 'Of the positive predictions, how many are correct?'],
        ['Recall', 'Of the actual positives, how many were found?'],
        ['F1', 'What is the harmonic mean of precision and recall?'],
        ['ROC / AUC', 'How does the true-positive rate trade against the false-positive rate over thresholds?'],
    ]),
    P('''A model that always predicts the common label can score 99% accuracy when only 1% of examples are positive. Check precision and recall at an operating threshold and inspect the class prevalence. AUC measures ranking across thresholds and does not by itself say which threshold is appropriate.'''),
    WIDGET('mlconf'),
    H3('Price the two kinds of mistake'),
    P('In the threshold lab select 60%. Count three true positives, one false positive and one missed fault. A false alarm costs a two-minute inspection. A miss costs 30 minutes of downtime. Lower the threshold to 49%. The inspection list grows. Was it worth it?'),
    RUN('''
    cases = [(0.94,1),(0.83,0),(0.77,1),(0.68,1),(0.55,0),
             (0.49,1),(0.22,0),(0.18,0),(0.09,0)]
    for threshold in [0.60, 0.49]:
        alarms = sum(score >= threshold and y == 0 for score, y in cases)
        misses = sum(score < threshold and y == 1 for score, y in cases)
        print(threshold, alarms, misses, 2 * alarms + 30 * misses)
    ''', '0.6 1 1 32\n0.49 2 0 4'),
    P('In this cost model the extra false alarm buys back 28 minutes. Change the downtime cost to one. Choose the threshold using validation data, then report the frozen rule on the test set. A score of 0.60 can be useful for ranking even when it has never been calibrated as a 60% chance of failure.'),
    H2('Generalisation, regularisation and networks', 'generalisation'),
    P('''Bias reflects errors caused by model assumptions that are too restrictive; variance describes how sensitive the fitted model is to the sample. Overfitting keeps training loss low while validation performance deteriorates. L1 penalises absolute weights and can make coefficients zero. L2 penalises squared weights and tends to shrink them. In k-fold cross-validation, each fold is held out once while fitting all preprocessing on the remaining folds.'''),
    P('''A perceptron combines features and thresholds the resulting score. A neural layer combines many weighted values followed by activation functions. Stacking nonlinear layers lets the model represent more complex patterns. Backpropagation applies the chain rule to find how loss changes with each weight. Continue to [AI Foundations](#ai-foundations) for language models and model sizes.'''),
    H3('Wire a network that can separate opposites'),
    P('Two door sensors should agree. Raise an alarm when exactly one is active. Plot the four possible inputs as corners of a square. The two alarms occupy opposite corners. Try drawing a single straight line with both alarms on one side and both quiet points on the other.'),
    ASCII('''
    second
      1    alarm     quiet
      0    quiet     alarm
           0         1      first
    '''),
    P('One linear threshold cannot do this. Build two hidden features instead. The first asks whether the first input exceeds the second. The other asks the reverse. A rectified linear unit, `ReLU(x) = max(0, x)`, keeps only positive evidence.'),
    STEP('Two hidden units implement exclusive OR',
         '''
         for a in [0, 1]:
             for b in [0, 1]:
                 left = max(0, a - b)
                 right = max(0, b - a)
                 alarm = left + right
                 print(a, b, alarm)
         ''',
         '''
         for (const a of [0, 1]) {
             for (const b of [0, 1]) {
                 const left = Math.max(0, a - b);
                 const right = Math.max(0, b - a);
                 const alarm = left + right;
                 console.log(a, b, alarm);
             }
         }
         ''',
         {3: 'The first unit uses weights +1 and −1.',
          4: 'The second flips those weights.',
          5: 'The output uses weights +1 and +1 on the two hidden values.',
          'end': 'For both matching pairs the two hidden units are silent.'}),
    P('Without the two max operations, adding the differences always gives zero. The nonlinearity changes what the network can represent. We chose the weights by hand. A training algorithm would start with different weights and use labelled examples to reduce a loss.'),
    H2('Practice', 'practice'),
    EX('ml-ex-cost', 'Compare thresholds in minutes', 'py',
       'Given (score, actual) pairs with labels 0 and 1, predict positive at or above the cutoff. Charge fp minutes for an unnecessary alarm and fn minutes for a missed positive. Return total cost.',
       '''
       def cost(rows, cutoff, fp, fn):
           total = 0
           for score, actual in rows:
               if score >= cutoff and not actual:
                   total += fp
               if score < cutoff and actual:
                   total += fn
           return total
       ''',
       starter='def cost(rows, cutoff, fp, fn):\n    return 0',
       check='assert cost([(0.5,0),(0.1,1),(0.5,1)],0.5,2,30) == 32\nassert cost([],0.1,2,1) == 0\nassert cost([(0.4,0),(0.6,1)],0.5,3,4) == 0'),
    EX('ml-ex-split', 'Keep a device out of every training fold', 'py',
       'Split a list of (device, measurement) rows into (train, test) lists. Every row from a held-out device belongs in test. Keep the original order within each list.',
       '''
       def split(rows, held):
           train, test = [], []
           for row in rows:
               if row[0] in held:
                   test.append(row)
               else:
                   train.append(row)
           return train, test
       ''',
       starter='def split(rows, held):\n    return rows, []',
       check='rows = [("a",1),("b",3),("a",4)]\nassert split(rows,{"a"}) == ([("b",3)],[("a",1),("a",4)])\nassert split(rows,set()) == (rows,[])\nassert split([],{"b"}) == ([],[])'),
    EX('ml-ex-neighbours', 'Predict by nearest neighbours', 'py',
       'Return the majority label of the k nearest one-dimensional samples. Use distance then original row order to rank rows and break votes by alphabetical label.',
       '''
       from collections import Counter

       def predict(samples, query, k):
           near = sorted(enumerate(samples), key=lambda row: (abs(row[1][0] - query), row[0]))[:k]
           counts = Counter(row[1][1] for row in near)
           return min(counts, key=lambda label: (-counts[label], label))

       print(predict([(1,"a"), (3,"a"), (7,"b"), (8,"b")], 6, 3))
       ''',
       starter='def predict(samples, query, k):\n    return "a"',
       check='assert predict([(1,"a"),(3,"a"),(7,"b"),(8,"b")], 6, 3) == "b"\nassert predict([(0,"b"),(2,"a")], 1, 1) == "b"\nassert predict([(0,"b"),(2,"a")], 1, 2) == "a"'),
    CHECK('ml-check', 'Check your understanding',
          Q('Where should a scale transformation be fitted?', [('Training data', True), ('The entire dataset', False)], 'The learned scale cannot use the test data.'),
          Q('What can happen with a very large learning rate?', [('The optimisation can diverge', True), ('The slope is always fitted exactly', False)], 'Large steps can overshoot the useful part of the loss surface.'),
          Q('Which measure counts positives found out of actual positives?', [('Recall', True), ('Precision', False)], 'Precision divides by predicted positives.'),
          Q('What does an increasing validation error with falling training error suggest?', [('Overfitting', True), ('The model has no parameters', False)], 'The fit is getting better on seen data without generalising.'),
          Q('What does backpropagation compute?', [('Gradients through the layers', True), ('A labelled dataset', False)], 'The chain rule connects the loss to the model weights.')),
    PROJECT('ml-project', 'Evaluate a small fault classifier', 'intermediate', 70, ['splits', 'thresholds', 'evaluation'],
            H3('Hold out the future'), P('Make synthetic readings with rare faults. Split in chronological order and record the prevalence in each set.'),
            H3('Choose and evaluate a threshold'), P('Use validation to choose a threshold. Report the held-out confusion matrix alongside the majority baseline. Describe the cost of a missed fault and of a false alarm.'),
            H3('Check leakage'), P('Inspect every feature to see whether it is available at prediction time. Document the final training and validation procedure so the result can be reproduced.')),
    H2('See it for real: a scikit-learn pipeline', 'real'),
    FILE('evaluate.py', '''
    from sklearn.linear_model import LogisticRegression
    from sklearn.metrics import confusion_matrix
    from sklearn.pipeline import make_pipeline
    from sklearn.preprocessing import StandardScaler

    train = [[10, 0], [11, 0], [14, 1], [17, 1]]
    labels = [0, 0, 1, 1]
    validation = [[12, 0], [19, 1]]
    pipeline = make_pipeline(StandardScaler(), LogisticRegression())
    pipeline.fit(train, labels)
    print(confusion_matrix([0, 1], pipeline.predict(validation)))
    '''),
    P('A pipeline keeps preprocessing with the estimator so each cross-validation fold fits only its own training portion. This example uses a local scikit-learn installation. The browser labs and exercises use only bundled code.'),
    P('Read the feature selection example in [scikit-learn’s common pitfalls](https://scikit-learn.org/stable/common_pitfalls.html). Find the first line that sees held-out examples. Then read [Tuning a decision threshold](https://scikit-learn.org/stable/modules/classification_threshold.html) and distinguish the data that fit the model from the data that set the operating point.'),
    H2('Glossary and next steps', 'glossary-and-next-steps'),
    P('Use [Data Mining](#datamining) for unlabeled patterns and [AI Foundations](#ai-foundations) for models trained on sequences.'),
]

CHAPTER = chapter('ml', 'Machine Learning Fundamentals',
                  'Train a small model and evaluate it on data it did not see.', 'opencv', 95,
                  ['Prevent split and preprocessing leakage', 'Compare models and learning rates', 'Explain classification metrics and generalisation'],
                  blocks, [('baseline', 'a simple reference prediction used to judge whether a model adds value'),
                           ('decision threshold', 'the score boundary at which a prediction changes class'),
                           ('ReLU', 'an activation returning the larger of zero and its input'),
                           ('data leakage', 'letting training or feature creation use information unavailable at prediction time'),
                           ('learning rate', 'the size of each optimisation step'),
                           ('regularisation', 'a constraint or penalty that discourages an overly flexible fit')],
                  part='data', file='28.06-ml.gm')
