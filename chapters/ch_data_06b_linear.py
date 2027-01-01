from more import *

blocks = [
    P('[Machine Learning Fundamentals](#ml) asked what counts as a new example and how to price a mistake. A machine that sorts coffee beans has two sensors, colour and weight, and one decision: good or burnt. In 1958 Rosenblatt published the perceptron, which learned such decisions from examples. Its rule was a sum: multiply each measurement by a weight, add everything up, and compare with a limit. This chapter follows that one idea through seventy years. It is still the last layer of every image classifier and every language model.'),
    P('You will train three learners from nothing, in plain Python, and see where a straight line ends.'),
    H2('The perceptron: a sum and a threshold', 'perceptron'),
    P('Write the measurements as a list x, the weights as a list w, and the limit as a number b. The score is `w[0]*x[0] + w[1]*x[1] + b`. Positive means yes. Seen on paper, the points with score zero form a straight line, and the learner’s job is to find a line with the good beans on one side.'),
    P('The learning rule fits in one sentence: whenever you are wrong about a point, move the weights a little towards the right answer for that point.'),
    LAB('perceptron', 'Step through the updates on two separate groups. It stops as soon as no point is wrong. Then switch to the checkerboard, where it never stops.'),
    RUN('''
    beans = [((0.2, 0.9), 1), ((0.3, 0.8), 1), ((0.1, 0.7), 1), ((0.8, 0.3), 0), ((0.7, 0.2), 0), ((0.9, 0.4), 0)]
    w, b = [0.0, 0.0], 0.0
    for round_ in range(1, 20):
        mistakes = 0
        for (colour, weight), good in beans:
            guess = 1 if w[0] * colour + w[1] * weight + b > 0 else 0
            step = 0.5 * (good - guess)                # +0.5, 0 or -0.5
            if step:
                mistakes += 1
                w = [w[0] + step * colour, w[1] + step * weight]
                b += step
        print("round", round_, "mistakes", mistakes, "w", [round(v, 2) for v in w], "b", b)
        if not mistakes:
            break
    '''),
    P('Frank Rosenblatt proved that this always succeeds in a finite number of steps **if** some straight line separates the two groups. If none does, the weights wander for ever. Real data are rarely that tidy: a few burnt beans look fine. We need a rule that can live with doubt.'),
    H2('Logistic regression: from yes or no to how likely', 'logistic'),
    P('Instead of cutting at zero, bend the score into a probability. The **sigmoid** function maps any number to a value between 0 and 1: large scores go to nearly 1, very negative ones to nearly 0, and zero becomes one half. The model can now say 0.93 for a clear case and 0.55 for a difficult one.'),
    RUN('''
    from math import exp
    sigmoid = lambda z: 1 / (1 + exp(-z))
    for z in [-6, -2, -0.5, 0, 0.5, 2, 6]:
        p = sigmoid(z)
        print(f"score {z:5}  probability {p:.3f}  " + "#" * round(p * 40))
    '''),
    P('To train it we need a measure of badness that respects probabilities. **Cross-entropy** punishes a prediction by the logarithm of the probability it gave to what really happened. Saying 0.9 and being right costs 0.1. Saying 0.9 and being wrong costs 2.3. Saying 0.999 and being wrong costs 6.9. Confidence is expensive when it is misplaced.'),
    LAB('logisticregression', 'Train on two groups and watch the border settle. On the checkerboard the loss stops falling while half the answers stay wrong. Add the extra feature and see the same method draw a curve.'),
    P('The gradient of this loss turns out to be beautifully simple: for each weight it is the error, prediction minus truth, times the input that the weight belongs to. So the update looks almost like the perceptron’s. Only now every point pulls a little, all the time, in proportion to how wrong it is.'),
    RUN('''
    import random
    from math import exp, log
    random.seed(3)
    # two overlapping groups: no line gets all of them right
    data = [([random.gauss(0.35, 0.15), random.gauss(0.65, 0.15)], 1) for _ in range(100)]
    data += [([random.gauss(0.65, 0.15), random.gauss(0.40, 0.15)], 0) for _ in range(100)]
    random.shuffle(data)
    train, test = data[:140], data[140:]
    w, b = [0.0, 0.0], 0.0
    predict = lambda x: 1 / (1 + exp(-(w[0] * x[0] + w[1] * x[1] + b)))

    for step in range(2001):
        errors = [(predict(x) - y, x) for x, y in train]
        w = [w[j] - 1.0 * sum(e * x[j] for e, x in errors) / len(train) for j in (0, 1)]
        b -= 1.0 * sum(e for e, _ in errors) / len(train)
        if step in (0, 10, 100, 2000):
            loss = -sum(log(predict(x) if y else 1 - predict(x)) for x, y in test) / len(test)
            right = sum((predict(x) > 0.5) == y for x, y in test) / len(test)
            print(f"step {step:4}  loss {loss:.3f}  right {right:.0%}  weights {w[0]:6.2f} {w[1]:6.2f}")
    '''),
    P('Read the weights. The first is negative, so more colour value speaks against a good bean. The second is positive. This is the charm of linear models: you can look at them and argue with them. A bank that must explain a refusal, or a doctor who must trust a score, often prefers one for that reason even if something larger is slightly better.'),
    H3('Softmax: more than two answers', 'more-than-two-answers'),
    P('For ten digits, use ten scores, one per digit. **Softmax** turns them into ten probabilities that add up to one: raise e to each score and divide by the sum. A **token** is a piece of text the model treats as one unit. A language model does exactly this over a vocabulary of a hundred thousand tokens, once for every token it writes. [AI Foundations](#ai-foundations) returns to that vocabulary.'),
    EX('mllin-ex-softmax', 'Softmax without an overflow', 'py',
       'Write `softmax(scores)`. The obvious version fails for a score of 1000, because e to the 1000 is too large for a float. Subtract the largest score from all of them first. The result is the same, because the common factor cancels.',
       '''
       from math import exp

       def softmax(scores):
           top = max(scores)
           parts = [exp(s - top) for s in scores]
           total = sum(parts)
           return [p / total for p in parts]
       ''',
       hints=['After subtracting, the largest exponent is 0, and e to the 0 is 1.'],
       starter='from math import exp\n\ndef softmax(scores):\n    return [exp(s) for s in scores]',
       check='p = softmax([1.0, 2.0, 3.0])\nassert abs(sum(p) - 1) < 1e-9 and p[0] < p[1] < p[2]\nassert abs(p[2] - 0.66524) < 1e-4\nassert softmax([1000, 1000]) == [0.5, 0.5]\nassert softmax([0, -2000])[0] == 1.0',
       why='Subtracting the same number from all scores divides every power by the same factor, and that cancels when you divide by the sum. Every serious library calculates it like this. The largest exponent is then 0 and nothing can overflow.'),
    H2('Gradient descent: walking downhill', 'descent'),
    P('[Machine Learning Fundamentals](#ml/fit) already took steps of **gradient descent**: compute which direction is uphill for the loss, take a small step the other way, repeat. The size of the step is the learning rate. Too small and you wait for ever, too large and you jump across the valley and up the other side. That chapter [follows one such step on a model with two numbers](#ml/gradient-intuition).'),
    P('When you also know how the slope itself changes, you can do better. That rate of change of the slope is the **second derivative**. Newton’s method follows the tangent of a function to where it crosses zero and roughly doubles the number of correct digits at every step. To train a model, the function whose zero you want is the slope of the loss: the place where the loss stops falling. The lab below finds a root of a curve, which is the same step. It is wonderful for a few variables. With a billion weights the table of second derivatives would have a billion squared entries, so large models stay with small steps.'),
    LAB('newton', 'Start near a root and count the steps to machine precision. Then start on a flat part of the curve and see where the tangent throws you.'),
    H3('Put the inputs on the same scale'),
    P('If one input is a temperature around 300 and another a fraction below 1, the valley is a long, narrow gorge. Steps that are safe across it are far too short along it. Subtract the mean and divide by the standard deviation, computed on the training data only, and the valley becomes round.'),
    RUN('''
    def steps_needed(scale):
        # minimise (x*scale - 3)^2 + (y - 1)^2; use a step that is safely below the stability limit: rate = 0.9 / max(scale ** 2, 1)
        x = y = 0.0
        rate = 0.9 / max(scale ** 2, 1)
        for step in range(1, 1_000_000):
            x -= rate * 2 * scale * (x * scale - 3) / 2
            y -= rate * 2 * (y - 1) / 2
            if (x * scale - 3) ** 2 + (y - 1) ** 2 < 1e-6:
                return step
    for scale in [1, 10, 100]:
        print(f"one input {scale:3} times larger than the other: {steps_needed(scale):,} steps")
    '''),
    H2('Support vector machines: which line, if there are many?', 'svm'),
    P('Two well separated groups can be divided by countless lines. Logistic regression picks one that suits all points. A **support vector machine** picks the one with the widest empty street on either side. Only the points at the kerb matter. Move any other point and nothing changes.'),
    LAB('svm', 'Drag a point deep inside its group: the line stays. Drag one of the ringed points and the whole street turns.'),
    P('With a so-called kernel the same method draws curves, by measuring similarity in a space with more dimensions, without ever going there. Before 2012 this was the method to beat for many problems. It is still a good choice for small data sets with clear features.'),
    H2('Regularisation: keep the weights small', 'regularisation'),
    P('Give a linear model as many inputs as it has examples, and it will explain every accident in the training data. **Regularisation** adds a price for large weights to the loss. An L2 price shrinks all of them. An L1 price pushes many to exactly zero, which also tells you which inputs you can stop measuring.'),
    RUN('''
    import random
    random.seed(8)
    # 12 inputs, only the first two matter
    rows = [[random.gauss(0, 1) for _ in range(12)] for _ in range(60)]
    target = [2 * r[0] - 1 * r[1] + random.gauss(0, 1) for r in rows]

    def fit(l1, steps=3000, rate=0.05):
        w = [0.0] * 12
        for _ in range(steps):
            err = [sum(a * b for a, b in zip(w, r)) - t for r, t in zip(rows, target)]
            for j in range(12):
                w[j] -= rate * sum(e * r[j] for e, r in zip(err, rows)) / len(rows)
                w[j] = max(0, abs(w[j]) - rate * l1) * (1 if w[j] > 0 else -1)      # the L1 price
        return w

    for l1 in [0, 0.1, 0.4]:
        w = fit(l1)
        print(f"price {l1}: kept {sum(v != 0 for v in w):2} of 12   ", " ".join(f"{v:5.2f}" for v in w[:5]), "…")
    '''),
    H2('Limits: where the straight line ends', 'limits'),
    P('Put all this to the test on shapes. The lab below is a real network, for now with no hidden layer, which makes it a logistic regression on two inputs. Train it on **Two groups**, then on **Ring**.'),
    WIDGET('nnplay', title='A model with no hidden layer', data='blobs', layers=0, neurons=1, rate=0.3),
    P('On the ring it gives up: whatever line it draws, half of the outer points are on the wrong side. You have two ways out. Invent a better input, such as the distance from the centre, and one weight is enough. Or let the model invent it. That is what hidden layers do, and the chapter on [Neural Networks](#ml-neural) starts there. The next chapter tries something else entirely: asking questions.'),
    H2('Practice', 'practice'),
    EX('mllin-ex-sigmoid', 'Score to probability', 'py',
       'Write `sigmoid(z)`: return the **sigmoid** from the logistic section, bending a score into a probability between 0 and 1.',
       '''
       from math import exp

       def sigmoid(z):
           return 1 / (1 + exp(-z))
       ''',
       hints=['The curve should approach 0 and 1 at the extremes without ever reaching them.', 'At a score of zero the probability is one half.'],
       starter='def sigmoid(z):\n    return z',
       check='from math import isclose\nassert isclose(sigmoid(0), 0.5)\nassert sigmoid(6) > 0.99 and sigmoid(-6) < 0.01\nassert isclose(sigmoid(1), 1 / (1 + 2.718281828459045 ** -1), rel_tol=1e-9)',
       why='Logistic regression bends the weighted sum into a probability instead of cutting hard at zero.'),
    EX('mllin-ex-step', 'One perceptron correction', 'py',
       'With weights `[w0, w1]`, bias `b`, features `[x0, x1]`, label `y` in {0, 1} and learning rate `rate`, write `update(w, b, x, y, rate)`: apply one perceptron correction from this chapter when the current guess is wrong, and return the new `(w, b)`.',
       '''
       def update(w, b, x, y, rate):
           guess = 1 if w[0] * x[0] + w[1] * x[1] + b > 0 else 0
           step = rate * (y - guess)
           if step:
               w = [w[0] + step * x[0], w[1] + step * x[1]]
               b += step
           return w, b
       ''',
       hints=['`step` is zero when the guess is already right.', 'Move weights in the direction of the example when you are wrong.'],
       starter='def update(w, b, x, y, rate):\n    return w, b',
       check='w, b = update([0.0, 0.0], 0.0, [0.8, 0.2], 1, 0.5)\nassert b == 0.5 and w == [0.4, 0.1]\nw, b = update([1.0, 0.0], 0.0, [0.2, 0.1], 0, 0.5)\nassert w == [0.9, -0.05] and b == -0.5\nw, b = update([1.0, 1.0], 0.0, [1.0, 1.0], 1, 0.5)\nassert w == [1.0, 1.0] and b == 0.0',
       why='This is the learning rule from the perceptron section: nudge every weight towards the answer you should have given.'),
    EX('mllin-ex-loss', 'Cost of one prediction', 'py',
       'For binary label `y` (0 or 1) and predicted probability `p` strictly between 0 and 1, write `cross_entropy(p, y)`: return the single-example **cross-entropy** cost from this chapter for what actually happened.',
       '''
       from math import log

       def cross_entropy(p, y):
           return -log(p) if y else -log(1 - p)
       ''',
       hints=['Confident and right is cheap; confident and wrong is expensive.', 'Use the natural logarithm from `math.log`.'],
       starter='def cross_entropy(p, y):\n    return abs(p - y)',
       check='from math import isclose, log\nassert isclose(cross_entropy(0.9, 1), -log(0.9))\nassert isclose(cross_entropy(0.9, 0), -log(0.1))\nassert cross_entropy(0.5, 1) > cross_entropy(0.9, 1)',
       why='Cross-entropy charges the logarithm of the probability you gave the event that happened. Misplaced confidence hurts.'),
    EX('mllin-ex-predict', 'Classify with a weighted sum', 'py',
       'Given weights, bias and features as in the perceptron section, write `predict(w, b, x)`: return the class the model would choose before any learning step.',
       '''
       def predict(w, b, x):
           return 1 if w[0] * x[0] + w[1] * x[1] + b > 0 else 0
       ''',
       hints=['Reuse the score the chapter compares with a limit.', 'On the decision boundary itself the answer is 0, not 1.'],
       starter='def predict(w, b, x):\n    return 0',
       check='assert predict([1, -1], 0, [2, 3]) == 0\nassert predict([1, 1], -0.5, [1, 1]) == 1\nassert predict([0.5, 0], 0, [0, 10]) == 0',
       why='This is the perceptron decision before learning: a weighted sum compared with zero.'),
    CHECK('mllin-check', 'Check your understanding',
          Q('What shape is the border of a model that computes a weighted sum and compares it with a limit?', [('A straight line (or a flat plane)', True), ('Any shape, with enough training', False)], 'Training moves and turns the line. It cannot bend it.'),
          Q('A model says 0.99 and is wrong. Compared with 0.6 and wrong, its cross-entropy is …', [('much larger', True), ('about the same', False)], '−log(0.01) is 4.6 and −log(0.4) is 0.9.'),
          Q('Training makes the loss jump up and down and grow. What do you try first?', [('A smaller learning rate', True), ('More steps', False), ('More inputs', False)], 'The steps overshoot the valley. Check the scale of the inputs as well.'),
          Q('Which regularisation removes inputs completely?', [('L1', True), ('L2', False)], 'L1 pushes small weights to exactly zero.')),
    PROJECT('mllin-pr-compare-linear-models', 'Compare regularisation with a confusion matrix', 'core', 25,
            ['logistic-regression', 'regularisation', 'evaluation'],
            P('Reuse `load_breast_cancer()` from the next section (included with `scikit-learn`). Compare the default regularisation (`alpha=1.0`, equivalent to `C=1.0` in scikit-learn before 1.10) with stronger regularisation (`alpha=20.0`, equivalent to `C=0.05`) on the same fixed train/test split (`random_state=0`). Note: `scikit-learn 1.10` deprecated `C` in favour of `alpha = 1 / C`; pass `alpha` on 1.10+ (or `C=1/alpha` on older releases).'),
            OL(
                'Split the data once with `train_test_split(data.data, data.target, random_state=0)` and print `list(data.target_names)` (`0` is `malignant`, `1` is `benign`).',
                'Fit `make_pipeline(StandardScaler(), LogisticRegression(alpha=a, max_iter=5000))` on the training split only for `a in (1.0, 20.0)` (on scikit-learn < 1.10, use `C=1.0 / a`), so scaling never leaks test statistics.',
                'Assert that `len(preds) == len(y_test)` and that the entries of `confusion_matrix(y_test, preds)` sum to `len(y_test)`.',
                'Compare the recorded results (verified on `scikit-learn 1.10.0`): both settings score **0.958** accuracy (137 / 143), yet `alpha=1.0` (`C=1.0`) produces `[[50, 3], [3, 87]]` while `alpha=20.0` (`C=0.05`) produces `[[48, 5], [1, 89]]`. Answer: since both models have the same accuracy, which error type rises from 3 to 5 under stronger regularisation, and why does that matter for a cancer screen?',
                'Name one limitation of this comparison (for example, evaluating on a single 143-case test split where two patients shift accuracy by over a percentage point, choosing regularisation strength on the test set itself instead of a validation split, or assuming a linear decision boundary).'
            )),
    H2('See it for real: scikit-learn', 'real'),
    P('The library version of this chapter is short. The pipeline makes sure that the scaling is learned from the training part only.'),
    FILE('beans.py', '''
    # python3 -m pip install scikit-learn
    from sklearn.datasets import load_breast_cancer
    from sklearn.linear_model import LogisticRegression
    from sklearn.model_selection import train_test_split
    from sklearn.pipeline import make_pipeline
    from sklearn.preprocessing import StandardScaler

    data = load_breast_cancer()                      # 569 tumours, 30 measurements, included in the library
    X_train, X_test, y_train, y_test = train_test_split(data.data, data.target, random_state=0)
    model = make_pipeline(StandardScaler(), LogisticRegression())
    model.fit(X_train, y_train)
    print(f"right on unseen patients: {model.score(X_test, y_test):.1%}")
    weights = sorted(zip(model[-1].coef_[0], data.feature_names), key=lambda t: -abs(t[0]))
    for w, name in weights[:4]:
        print(f"{w:6.2f}  {name}")
    '''),
    TEXT('''
    right on unseen patients: 95.8%
     -1.38  radius error
      1.00  compactness error
     -0.99  worst concave points
     -0.96  perimeter error
    '''),
    P('Negative weights speak for a malignant tumour here, because the data set codes benign as 1. Always check which way round the labels are. And be careful with the second line: many of the thirty measurements overlap, so their weights share the work and partly cancel. One weight on its own means little when its neighbours say nearly the same thing. The scikit-learn guide to [linear models](https://scikit-learn.org/stable/modules/linear_model.html) covers the many variants.'),
    H2('Key terms and what comes next', 'glossary-and-next-steps'),
    P('Next: [Trees and Forests](#ml-trees), which asks questions instead of weighing and adding.'),
]

CHAPTER = chapter('ml-linear', 'Linear Models from Scratch',
                  'One idea, a weighted sum, from the first artificial neuron to the last layer of a language model.', 'ml', 110,
                  ['Train a perceptron and a logistic regression in plain Python', 'Explain cross-entropy, softmax and the learning rate', 'Read the weights of a model', 'Recognise a problem that no straight line can solve'],
                  blocks, [('perceptron', 'a weighted sum followed by a threshold, trained by correcting mistakes'),
                           ('sigmoid', 'the function that bends any score into a value between 0 and 1'),
                           ('softmax', 'the function that turns a list of scores into probabilities that add up to one'),
                           ('cross-entropy', 'a loss that charges the logarithm of the probability given to what happened'),
                           ('gradient descent', 'repeatedly stepping against the slope of the loss'),
                           ('support vector', 'a training point on the edge of the margin that fixes the border'),
                           ('L1 / L2 penalty', 'a price on the size of the weights that limits overfitting')],
                  part='data', file='28.061-linear.gm',
                  needs=['ml', 'ml-maths', 'stats'],
                  summary=[
                      'A perceptron multiplies each measurement by a weight, adds the results and compares with a limit. It finds a separating line only when one exists.',
                      'Logistic regression bends the score with a sigmoid into a probability and trains with cross-entropy. Softmax turns several scores into probabilities that add up to one.',
                      'Gradient descent steps against the slope of the loss. Put inputs on the same scale, or a safe step across the narrow valley is far too short along it.',
                      'A support vector machine picks the line with the widest empty street. Regularisation adds a price for large weights; L1 can push a weight to zero.',
                      'A weighted sum can only draw a straight line. Invent a better input, or let a later model invent it.',
                  ])
