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
    H2('Rebuild the world as it looked at noon', 'point-in-time'),
    P('At noon a maintenance engineer must choose which machines to inspect before the evening shift. You receive a spreadsheet exported a month later. Each row contains a machine ID, vibration, temperature, repair code and a flag saying whether a failure occurred by six. One of the most predictive columns is the repair code. Why might a model that uses it be impossible to deploy?'),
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
    H2('Follow a mistake back to a weight', 'gradient-intuition'),
    P('A tiny model predicts minutes of downtime from a vibration reading. Its rule is `prediction = weight × reading + offset`. Begin with weight 2 and offset 1. A reading of 3 produces a prediction of 7. The measured downtime was 10. We need the next prediction to be larger. Which number should move, and by how much?'),
    P('Raise the offset by one tenth. The prediction rises by one tenth. Restore it and raise the weight by one tenth. The prediction rises by three tenths because the reading multiplies the weight. This is the first half of a gradient calculation. We are measuring how sensitive the prediction is to each adjustable number.'),
    P('Now measure mistakes with half the squared difference between prediction and target. Around 7, increasing the prediction a little decreases the loss at a rate of about three units of loss per unit of prediction. Multiply by the sensitivity to each parameter. The slope for the offset is −3 and the slope for the weight is −9. A negative slope means an increase here leads downhill.'),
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
    P('With several machines the updates can disagree. A step that brings one prediction closer may push another away. Averaging gradients across a batch follows the local slope of the average loss. A perfect fit to one example tells us very little about performance on the next machine.'),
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
    H2('When a score of 0.8 should mean eight in ten', 'calibration'),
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
    H2('What a hidden layer adds to a straight line', 'hidden-layers'),
    P('A small machine operates safely between two and eight degrees. A sensor value below two should trigger an alert. A value above eight should also trigger one. A technician plots readings of zero, five and ten on a line. The desired answers are alert, quiet, alert. Can a single weighted sum followed by one threshold draw that pattern?'),
    P('If the weight is positive the score rises with temperature. Once the score passes the threshold it stays above it. A negative weight reverses the direction. A zero weight ignores temperature entirely. None can switch on at both ends and off in the middle. Training longer cannot give a straight line another bend.'),
    P('Build two small detectors instead. One reports how far the reading falls below two, with a floor of zero. The other reports how far it rises above eight, also with a floor of zero. Each applies a linear expression followed by a rectified linear unit, or ReLU. Add the results and inspect the score.'),
    RUN('''
    def relu(x):
        return max(0, x)

    for t in [0, 2, 5, 8, 10]:
        cold = relu(2 - t)
        hot = relu(t - 8)
        print(t, cold, hot, cold + hot)
    ''', '0 2 0 2\n2 0 0 0\n5 0 0 0\n8 0 0 0\n10 0 2 2'),
    P('The two intermediate values form a tiny hidden layer. The output is positive precisely outside the safe interval. Remove the two ReLU operations on paper. Adding `2 - t` to `t - 8` gives minus six for every input. The nonlinear step let the network express something that stacking more straight-line transformations alone could never achieve.'),
    P('Here we supplied the weights and offsets because the operating limits were already known. A direct rule would be easy to maintain for this machine. Learning becomes useful when examples reveal complicated boundaries that we cannot state in advance. Even then, whether a network can express a useful rule and whether its training data actually teach that rule are separate questions.'),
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
    P('A pipeline keeps preprocessing with the estimator so each cross-validation fold fits only its own training portion. This example uses a local scikit-learn installation. The browser labs and exercises use only bundled code.'),
    P('Read the feature selection example in [scikit-learn’s common pitfalls](https://scikit-learn.org/stable/common_pitfalls.html). Find the first line that sees held-out examples. Then read [Tuning a decision threshold](https://scikit-learn.org/stable/modules/classification_threshold.html) and distinguish the data that fit the model from the data that set the operating point.'),
    H2('Glossary and next steps', 'glossary-and-next-steps'),
    P('Next: four chapters build the models themselves, beginning with [Linear Models from Scratch](#ml-linear). Use [Data Mining](#datamining) for unlabeled patterns and [AI Foundations](#ai-foundations) for models trained on sequences.'),
]

CHAPTER = chapter('ml', 'Machine Learning Fundamentals',
                  'Train a small model and evaluate it on data it did not see.', 'opencv', 115,
                  ['Prevent split and preprocessing leakage', 'Compare models and learning rates', 'Explain classification metrics and generalisation'],
                  blocks, [('baseline', 'a simple reference prediction used to judge whether a model adds value'),
                           ('decision threshold', 'the score boundary at which a prediction changes class'),
                           ('ReLU', 'an activation returning the larger of zero and its input'),
                           ('data leakage', 'letting training or feature creation use information unavailable at prediction time'),
                           ('learning rate', 'the size of each optimisation step'),
                           ('regularisation', 'a constraint or penalty that discourages an overly flexible fit')],
                  part='data', file='28.06-ml.gm')
