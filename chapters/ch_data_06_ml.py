from lib import *

blocks = [
    P("[Reliability](#reliability) left you choosing every limit and every alarm yourself. A service still produces measurements all day, and now somebody wants a forecast from them. A model predicts a value from examples. It can fit past measurements very closely and still fail on a new day. Decide first what counts as a new example and keep an independent test set before training or choosing settings."),
    CALLOUT('warn', 'Split before fitting transformations', 'Learning medians, scales or encoding rules from the whole dataset leaks information from the test set. Fit those transformations on training data and apply them unchanged elsewhere.'),
    TABLE(['Learning setup', 'Feedback'], [
        ['Supervised', 'A label or numeric target for each training example'],
        ['Unsupervised', 'An unlabelled sample from which to find structure'],
        ['Reinforcement', 'Rewards from actions taken in an environment'],
    ]),
    H2('Splits: models, features and what counts as new', 'splits'),
    P('Features are measured inputs. Labels or targets are the outcomes the model should predict. Parameters are learned values such as regression coefficients. Hyperparameters shape training, such as the neighbour count or the learning rate.'),
    P('Use training data to fit the model, validation data to choose settings, and a held-out test set to estimate performance. The test set stays unused until that last estimate.'),
    P('The right split depends on what will be new when the model is used. For future data, such as the next shift, hold out later days. For another device or a new fleet, hold out entire machines.'),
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
    H2('Data leakage: rebuild the world as it looked at noon', 'point-in-time'),
    P('At noon a maintenance engineer must choose which machines to inspect before the evening shift: which are likely to fail by 18:00? You receive a year of maintenance logs as a spreadsheet, exported a month later. Each row contains a machine ID, vibration, temperature, repair code and a flag saying whether a failure occurred by six on the day of the row. One of the most predictive columns is the repair code. Why might a model that uses it be impossible to deploy?'),
    H3('Draw the prediction deadline'),
    P('Draw a vertical line at noon before choosing columns. A repair invoice is a wonderful clue to yesterday’s failure and a terrible input for tomorrow’s prediction.'),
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
    P('The hours from that line to 18:00 are the label window. Whichever days you hold out for evaluation, remove training windows whose labels reach into that period.'),
    P('Write two times above every measurement. The first is when the event happened. The second is when its value became available to the person making a decision. A sensor recorded at 11:58 might sit in a buffer until 12:03. A repair code may be entered at 17:00 and attached retrospectively to the morning record. A historical export often places all these values on the same line.'),
    TABLE(['Field', 'Recorded event', 'Available to predictor', 'Use at noon?'], [
        ['Vibration', '11:50', '11:51', 'Yes'],
        ['Temperature', '11:58', '12:03', 'No'],
        ['Repair code', '15:20', '17:00', 'No'],
        ['Failure by six', 'Outcome window ends at 18:00', 'After observation', 'Training target only'],
    ]),
    H3('Leakage through a seemingly innocent average'),
    P('Suppose we remove the repair code and replace a noisy reading with the machine’s daily average. If that average includes the afternoon, we still have a view into the future. A failure at three may push the average up sharply. The learner appears to recognise a warning sign that no technician could ever have seen at noon.'),
    P('Reconstruct features by starting with the decision time and looking backwards through observations available then. Use a fixed trailing interval and record how many readings contributed. A mean of four from one measurement conveys a different level of evidence from a mean of four from sixty measurements.'),
    P('Finally examine the last day of the export. If recording stopped at two, a machine with no observed failure has four hours of unknown outcome. Labelling it healthy until six would invent a result. Exclude incomplete observation windows for this simple classifier and track how many were lost. A model built for partially observed lifetimes needs a different treatment.'),
    H2('Gradients: follow a mistake back to a weight', 'gradient-intuition'),
    P('A tiny model predicts minutes of downtime from a vibration reading. Its rule is `prediction = weight × reading + offset`. The offset is also called the intercept. Begin with weight 2 and offset 1. A reading of 3 produces a prediction of 7. The measured downtime was 10. We need the next prediction to be larger. Which number should move, and by how much?'),
    P('Raise the offset by one tenth. The prediction rises by one tenth. Restore it and raise the weight by one tenth. The prediction rises by three tenths because the reading multiplies the weight. This is the first half of the calculation. We are measuring how sensitive the prediction is to each adjustable number.'),
    P('Now measure mistakes with a **loss**, here half the squared difference between prediction and target. Around 7, increasing the prediction a little decreases the loss at a rate of about three units of loss per unit of prediction. Multiply by the sensitivity to each parameter. The slope for the offset is −3 and the slope for the weight is −9. Together these slopes are the **gradient**. A negative slope means an increase here leads downhill.'),
    RUN('''
    w, b, x, target = 2, 1, 3, 10
    error = w*x + b - target
    for rate in [0.01, 0.1, 0.3]:
        new_w = w - rate * error * x
        new_b = b - rate * error
        y = new_w*x + new_b
        print(rate, round(y, 2), round((y-target)**2 / 2, 3))
    ''', '0.01 7.3 3.645\n0.1 10.0 0.0\n0.3 16.0 18.0'),
    P('The initial loss was 4.5. The largest step moved in the right direction and still ended much worse. The slope told us about the ground near our starting point. It did not say how far to walk. Try a reading of 30. Changing the scale of an input changes how strongly a weight update affects the prediction.'),
    P('With several machines the updates can disagree. A step that brings one prediction closer may push another away. Averaging gradients across a batch, a group of examples used for one step, follows the local slope of the average loss. A perfect fit to one example tells us very little about performance on the next machine.'),
    H2('Fitting: a line and a classifier', 'fit'),
    P('The previous section followed one mistake back to a weight. Linear regression describes a numeric target with a weighted sum of features plus an intercept. A **residual** is the difference between a prediction and the value that was measured. Mean squared error averages squared residuals, this time without the half used above, so each slope carries a factor of 2.'),
    P('Gradient descent takes step after step, each opposite the gradient of the loss. A very small learning rate converges slowly; a very large one may overshoot or diverge. Logistic regression applies a **sigmoid**, a curve that bends any score into a value between 0 and 1, and typically trains using **binary cross-entropy**, a loss that charges the logarithm of the probability given to the class that happened. [Linear Models from Scratch](#ml-linear/logistic) explains both in full.'),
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
    P('The lab also offers a Flexible curve. On these points it can match the training squares as closely as the line. The held-out rings sit between those squares, and there the same bend misses them by more. That gap is overfitting: a closer fit to the examples the model saw, and a worse fit to new ones.'),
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
    H2('Evaluation metrics: precision, recall and cost', 'evaluate'),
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
    H2('Calibration: when a score of 0.8 should mean eight in ten', 'calibration'),
    P('Two systems order the same machines from most to least concerning. The first assigns the front three scores of 0.9, 0.8 and 0.7. The second assigns 0.45, 0.4 and 0.35. A technician with time to inspect only three machines gets the same list. A manager estimating the cost of tomorrow’s breakdowns gets very different numbers.'),
    P('A probability forecast is **calibrated** when events occur at roughly the stated frequency among comparable forecasts over many cases. Gather predictions made before outcomes were known. Set aside the ones near 0.8. If 100 such cases produced 52 failures, the observed frequency in this group is 0.52. Look at more than one group to find out whether the difference appears throughout the range.'),
    TABLE(['Average forecast', 'Cases', 'Failures', 'Observed share'], [
        ['0.10', '200', '20', '0.10'],
        ['0.40', '100', '30', '0.30'],
        ['0.80', '100', '52', '0.52'],
    ]),
    P('The ordering carries useful information. The high group fails more often than the low group. Taking the scores literally would still lead to buying too many spare parts for the high group. For the table above, multiplying each forecast by its case count gives 140 expected failures, while 102 occurred.'),
    H3('A decision with a price attached'),
    P('Suppose an inspection costs 20 units and completely prevents a failure costing 100. Ignoring other costs, a risk of 0.2 makes the two choices equal in expected cost. If an inspection prevents only half the failures, the break-even probability rises to 0.4. Write the calculation as probability times preventable loss and compare it with the inspection cost.'),
    P('Once inspections begin, observed outcomes change. A high-risk machine that was repaired in time may appear as a successful shift in the next report. Keep track of interventions. Otherwise a well-targeted maintenance programme can make its own warning system look unreliable.'),
    H2('Generalisation and regularisation', 'generalisation'),
    P('Bias reflects errors caused by model assumptions that are too restrictive. Variance describes how sensitive the fitted model is to the sample. Overfitting keeps training loss low while validation performance deteriorates.'),
    P('L1 penalises absolute weights and can make coefficients zero. L2 penalises squared weights and tends to shrink them. [Linear Models from Scratch](#ml-linear/regularisation) returns to both prices. In k-fold cross-validation, each fold is held out once while fitting all preprocessing on the remaining folds.'),
    P('A neural network stacks layers of weighted sums with a nonlinear step between them, so it can [draw boundaries that no straight line can](#ml-neural/hidden-layers). Backpropagation applies the chain rule to find the gradient in such a network: how the loss changes with each weight in every layer.'),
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
       check='assert cost([(0.5,0),(0.1,1),(0.5,1)],0.5,2,30) == 32\nassert cost([],0.1,2,1) == 0\nassert cost([(0.4,0),(0.6,1)],0.5,3,4) == 0',
       hints=['Go through the pairs once. An unnecessary alarm is `score >= cutoff and not actual`.', 'A missed case is `score < cutoff and actual`. Everything else costs nothing in this model.'],
       why='Two thresholds can have the same accuracy and very different costs. As soon as you write down what each mistake costs, the best threshold is a calculation and no longer a matter of taste.'),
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
       check='rows = [("a",1),("b",3),("a",4)]\nassert split(rows,{"a"}) == ([("b",3)],[("a",1),("a",4)])\nassert split(rows,set()) == (rows,[])\nassert split([],{"b"}) == ([],[])',
       hints=['`row[0]` is the device. `held` may contain several.', 'Append to one of two lists in a single pass, and the order stays by itself.'],
       why='Rows of one device resemble each other. If some of them are in the training set and others in the test, the model is examined with questions whose answers it has seen, and the result looks better than it is.'),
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
       check='assert predict([(1,"a"),(3,"a"),(7,"b"),(8,"b")], 6, 3) == "b"\nassert predict([(0,"b"),(2,"a")], 1, 1) == "b"\nassert predict([(0,"b"),(2,"a")], 1, 2) == "a"',
       hints=['Sort by a pair: the distance first, the original position second. `enumerate` gives the position.', 'For the vote sort the labels by `(-count, label)` or use `min` with that key.'],
       why='The rules for ties look like pedantry, but without them the answer could change with the order of the rows. A prediction that cannot be repeated cannot be examined either.'),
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
    P('A pipeline keeps preprocessing with the estimator so each cross-validation fold fits only its own training portion. Install the library with `python3 -m pip install scikit-learn`. This example uses that local installation. The browser labs and exercises use only bundled code.'),
    P('Read the feature selection example in [scikit-learn’s common pitfalls](https://scikit-learn.org/stable/common_pitfalls.html). Find the first line that sees held-out examples. Then read [Tuning a decision threshold](https://scikit-learn.org/stable/modules/classification_threshold.html) and distinguish the data that fit the model from the data that set the operating point.'),
    H2('Key terms and what comes next', 'glossary-and-next-steps'),
    P('Next: [Maths for Machine Learning](#ml-maths), then the models themselves, beginning with [Linear Models from Scratch](#ml-linear). Six chapters follow in this part. The first is the maths those models use. The next four build models. [Computer Vision with OpenCV](#opencv) works on pictures without learning a model.'),
]

CHAPTER = chapter('ml', 'Machine Learning Fundamentals',
                  'Train a small model and evaluate it on data it did not see.', 'reliability', 80,
                  ['Prevent split and preprocessing leakage', 'Compare models and learning rates', 'Explain classification metrics and generalisation'],
                  blocks, [('baseline (model)', 'a simple reference prediction used to judge whether a model adds value'),
                           ('decision threshold', 'the score boundary at which a prediction changes class'),
                           ('data leakage', 'letting training or feature creation use information unavailable at prediction time'),
                           ('learning rate', 'the size of each optimisation step'),
                           ('regularisation', 'a constraint or penalty that discourages an overly flexible fit'),
                           ('overfitting', 'learning the training examples themselves instead of the rule behind them')],
                  part='data', file='28.06-ml.gm',
                  needs=['py-data', 'stats', 'datascience'],
                  summary=[
                      'Decide what counts as a new example, then keep a held-out test set. Fit scales and encodings on training data only.',
                      'A feature may be used at noon only if its value was already available then. Rebuild each average from a trailing window that ends at the decision.',
                      'A residual is the difference between a prediction and the measured value. The gradient says how the loss changes with each weight.',
                      'When positives are rare, read precision and recall, and price a false alarm against a miss. A score of 0.8 is calibrated only when about eight in ten such cases happen.',
                      'Overfitting keeps training loss low while new examples get worse. L1 and L2 discourage an overly flexible fit; k-fold cross-validation holds each fold out once.',
                  ])
