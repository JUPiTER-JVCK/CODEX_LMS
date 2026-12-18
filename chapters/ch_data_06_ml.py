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
    H2('Fit a line and a classifier', 'fit'),
    P('''Linear regression describes a numeric target with a weighted sum of features plus an intercept. Mean squared error averages squared residuals. Gradient descent takes steps opposite the gradient of a loss. A very small learning rate converges slowly; a very large one may overshoot or diverge. Logistic regression applies a sigmoid to a score and typically trains using binary cross-entropy.'''),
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
    H2('Generalisation, regularisation and networks', 'generalisation'),
    P('''Bias reflects errors caused by model assumptions that are too restrictive; variance describes how sensitive the fitted model is to the sample. Overfitting keeps training loss low while validation performance deteriorates. L1 penalises absolute weights and can make coefficients zero. L2 penalises squared weights and tends to shrink them. In k-fold cross-validation, each fold is held out once while fitting all preprocessing on the remaining folds.'''),
    P('''A perceptron combines features and thresholds the resulting score. A neural layer combines many weighted values followed by activation functions. Stacking nonlinear layers lets the model represent more complex patterns. Backpropagation applies the chain rule to find how loss changes with each weight. Continue to [AI Foundations](#ai-foundations) for language models and model sizes.'''),
    H2('Practice', 'practice'),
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
    H2('Glossary and next steps', 'glossary-and-next-steps'),
    P('Use [Data Mining](#datamining) for unlabeled patterns and [AI Foundations](#ai-foundations) for models trained on sequences.'),
]

CHAPTER = chapter('ml', 'Machine Learning Fundamentals',
                  'Train a small model and evaluate it on data it did not see.', 'opencv', 95,
                  ['Prevent split and preprocessing leakage', 'Compare models and learning rates', 'Explain classification metrics and generalisation'],
                  blocks, [('data leakage', 'letting training or feature creation use information unavailable at prediction time'),
                           ('learning rate', 'the size of each optimisation step'),
                           ('regularisation', 'a constraint or penalty that discourages an overly flexible fit')],
                  part='data', file='28.06-ml.gm')
