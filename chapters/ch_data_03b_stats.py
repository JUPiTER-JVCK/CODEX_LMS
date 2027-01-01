from more import *

blocks = [
    P('Version B of a page converted 5.2% of visitors yesterday and version A 4.9%. Is B better? You asked a hundred customers and 63 were satisfied. How many of all your customers are? A sensor says 21.4 degrees and the one next to it 20.9. Which is right? Three different questions with one answer in common: it depends on how much the number would have changed if you had done it all again.'),
    P('This chapter gives you a feeling for that wobble, first by simulation and then with a handful of formulas. [Data Science](#datascience) already used the mean, the median, quartiles and the standard deviation; here those numbers become a statement of how far a sample can be trusted. No earlier course in statistics is needed.'),
    H2('Samples and the standard error: one roll of the dice', 'sampling'),
    P('You want the average waiting time of all customers. You measure ten of them. Another ten would have given another average. The lab takes sample after sample from a population you can see, which is a luxury you never have in real life.'),
    WIDGET('statsim', mode='clt', pop='skew', n=10),
    P('Three things to notice. The averages gather round the true value. They spread much less than single customers do. And their histogram is a bell, although the population is nothing like a bell. The last fact is the **central limit theorem**, and it is the reason so much of statistics works with one curve.'),
    P('The spread of the averages has a name, the **standard error**, and a formula: the standard deviation of the population, the typical distance of a value from the mean, divided by the square root of the sample size. [Data Science](#datascience/distribution) computed that spread. The square root is bad news. To halve the uncertainty you need four times the data.'),
    RUN('''
    import random, statistics as st
    random.seed(4)
    wait = lambda: random.expovariate(1 / 20)          # average 20 minutes, very uneven

    for n in [10, 40, 160, 640]:
        means = [st.fmean(wait() for _ in range(n)) for _ in range(2000)]
        print(f"samples of {n:3}: averages spread by {st.stdev(means):5.2f}   formula {20 / n ** 0.5:5.2f}")
    '''),
    LAB('montecarlo', 'The same square root at work somewhere else: throw darts to measure a circle. Multiply the number of darts by four and see how much closer the answers get.'),
    H2('Confidence intervals: say how sure you are', 'intervals'),
    P('An estimate without a range is half an answer. A 95% **confidence interval** is a recipe that, used again and again on new samples, catches the true value 95 times out of 100. For an average the recipe is: the average, plus and minus 1.96 standard errors.'),
    WIDGET('statsim', mode='ci', pop='bell', n=30),
    P('Run fifty studies. Two or three intervals miss, and nothing about them looks suspicious. Then switch to **One in twenty** with a sample size of 10. Far more than 5% miss now. The recipe assumes that averages follow a bell, and ten draws from a rare event do not.'),
    H3('Percentages need a better recipe'),
    P('Success rates of tests, conversion rates and accuracies are proportions. The simple formula fails close to 0% and 100%, exactly where good systems live. A model that passes 20 of 20 tests has a simple interval of 100% to 100%, which is absurd. The **Wilson interval** behaves.'),
    RUN('''
    from math import sqrt

    def wilson(passed, n, z=1.96):
        p = passed / n
        middle = (p + z*z / (2*n)) / (1 + z*z / n)
        half = z * sqrt(p*(1-p)/n + z*z / (4*n*n)) / (1 + z*z / n)
        return middle - half, middle + half

    for passed, n in [(20, 20), (63, 100), (630, 1000), (1, 40)]:
        low, high = wilson(passed, n)
        print(f"{passed:3} of {n:4}: {passed/n:6.1%}   somewhere between {low:.1%} and {high:.1%}")
    '''),
    P('Twenty out of twenty means “at least 84%, probably”. Keep that sentence in mind when somebody shows you a perfect score on a small test.'),
    H2('Significance and power: is the difference real?', 'tests'),
    P('Back to version A and version B. Suppose they are in truth equally good. How often would chance alone produce a difference at least as large as the one you saw? That probability is the **p-value**. If it is small, chance is a poor explanation. By habit “small” means below 0.05.'),
    WIDGET('statsim', mode='ab', base=0.7, lift=0, n=100),
    P('With no real difference, one comparison in twenty is called significant. That is not a flaw. It is what the 0.05 means. Now tick the box that looks at the data ten times and stops at the first good moment. The false alarms multiply, although every single look used the same honest formula.'),
    P('Then give B a real advantage of 5 points and keep 100 trials. Most experiments miss it (about 12.4% power). The share that finds it is the **power** of the test. Raise **Trials each** (the sample size of A and of B): with A at 70%, 1,000 trials each gives about 70.7% power, 80% needs about 1,251 trials (set 1,260 on the slider), 2,000 trials each gives about 94.3%, and at 5,000 trials each the test finds the 5-point difference nearly every time. Remember the lesson: small differences need thousands of trials, not hundreds.'),
    H3('A test you can understand completely'),
    P('You do not need a formula for this. If A and B are the same, the labels mean nothing, so shuffle them. Count how often a random labelling gives a difference as large as the real one.'),
    RUN('''
    import random
    random.seed(1)
    a = [12.1, 11.4, 13.0, 12.7, 11.9, 12.4, 13.3, 12.0]        # seconds, old version
    b = [11.2, 11.9, 11.0, 12.2, 11.5, 10.8, 11.7, 11.6]        # seconds, new version
    mean = lambda x: sum(x) / len(x)
    seen = mean(a) - mean(b)

    both, hits = a + b, 0
    for _ in range(10_000):
        random.shuffle(both)
        hits += abs(mean(both[:8]) - mean(both[8:])) >= seen
    print(f"difference {seen:.2f} s, as large by chance in {hits / 10_000:.2%} of shuffles")
    '''),
    P('This is a **permutation test**. It works for medians, for the largest value, for anything you can compute. Its cousin, the bootstrap, resamples the data to get an interval and is explained in [Data Science](#datascience).'),
    TABLE(['A small p-value does not say', 'Because'], [
        ['the difference is large', 'With a million visitors, 0.01 points can be “significant” and worthless.'],
        ['the result is true with 95% probability', 'It says how odd the data are if there is no effect. How likely an effect was in the first place is another matter.'],
        ['the change caused it', 'Only random assignment supports that. Comparing this week with last week does not.'],
        ['the other nineteen ideas failed honestly', 'Test twenty useless ideas and one will look good. Report how many you tried.'],
    ]),
    H2('Bayes’ rule: how new evidence should move you', 'bayes'),
    P('A scanner flags malware. It catches 99% of bad files and wrongly flags 1% of good ones. It has just flagged a file. How worried should you be? Most people say 99%. Work it out with counts instead of percentages.'),
    RUN('''
    files, bad_share = 100_000, 0.001                  # one file in a thousand is bad
    bad = files * bad_share
    good = files - bad
    true_alarms = bad * 0.99
    false_alarms = good * 0.01
    print(f"{true_alarms:.0f} true alarms, {false_alarms:.0f} false alarms")
    print(f"a flagged file is bad with probability {true_alarms / (true_alarms + false_alarms):.0%}")
    '''),
    P('Nine percent. The rare event is swamped by the mistakes made on the common one. **Bayes’ rule** is this table in one line: what you believed before, weighted by how well each explanation predicts what you saw. It explains why security alarms drown analysts, why a positive test for a rare disease is repeated, and why a second, independent scanner is worth so much more than a slightly better first one.'),
    EX('stats-ex-bayes', 'What does an alarm mean?', 'py',
       'Write `posterior(prior, hit, false_alarm)`: the probability that something is bad after an alarm, given the share of bad cases before, the chance of an alarm for a bad case and the chance of an alarm for a good one. Then write `after(prior, alarms)`, where `alarms` is a list of `(hit, false_alarm)` pairs of independent scanners that all raised an alarm.',
       '''
       def posterior(prior, hit, false_alarm):
           bad = prior * hit
           good = (1 - prior) * false_alarm
           return bad / (bad + good)

       def after(prior, alarms):
           for hit, false_alarm in alarms:
               prior = posterior(prior, hit, false_alarm)
           return prior
       ''',
       hints=['Of all alarms, which share comes from bad cases?', 'The answer after the first scanner is the starting point for the second.'],
       starter='def posterior(prior, hit, false_alarm):\n    return hit\n\ndef after(prior, alarms):\n    return prior',
       check='assert abs(posterior(0.001, 0.99, 0.01) - 0.0902) < 0.0005\nassert abs(posterior(0.5, 0.9, 0.1) - 0.9) < 1e-9\nassert after(0.2, []) == 0.2\nassert abs(after(0.001, [(0.99, 0.01), (0.99, 0.01)]) - 0.9075) < 0.001',
       why='The result of the first alarm is the starting point for the second. That is allowed only if the scanners are independent. Two that use the same list of signatures make the same mistake, and the second alarm then says almost nothing new.'),
    H2('Outliers: when the data contain rubbish', 'robust'),
    P('A least-squares line is the straight line that makes the sum of the squared vertical gaps to the points as small as possible. It tries to please every point. One sensor with a loose cable can drag it anywhere. The median is the middle value of the ordered sample; quartiles cut the ordered sample into four. Two strategies help: use numbers that ignore extremes, such as the median, or search for the largest group of points that agree with each other.'),
    LAB('ransac', 'Raise the share of outliers and compare the two lines. Then plant the decoy and see what “the largest group that agrees” can be fooled by.'),
    TABLE(['Fragile', 'Sturdy', 'Costs you'], [
        ['mean', 'median, trimmed mean', 'a little precision when the data are clean'],
        ['standard deviation', 'median distance from the median, quartiles', 'less familiar to readers'],
        ['least-squares line', 'RANSAC, least absolute error', 'more computing, a threshold to choose'],
    ]),
    H2('The Kalman filter: two unsure sources are better than one', 'fusion'),
    P('Your position is known in two ways. Two unsure sources are better than one. You can calculate it from the last one and your speed, or you can measure it with a noisy receiver. Average them, and give more weight to the one with less uncertainty. Repeat this every tenth of a second and you have a **Kalman filter**, which flies aircraft, steadies the dot on your map and tracks the drift of a clock.'),
    LAB('kalman', 'Tell the filter that the sensor is terrible, then that it is perfect. Between the two lies a setting that follows the truth more closely than either source alone.'),
    RUN('''
    def combine(a, var_a, b, var_b):
        weight = var_b / (var_a + var_b)                # trust the less uncertain one more
        return weight * a + (1 - weight) * b, var_a * var_b / (var_a + var_b)

    place, var = combine(20.9, 0.4 ** 2, 21.4, 0.2 ** 2)
    print(f"best estimate {place:.2f} degrees, uncertainty {var ** 0.5:.2f}")
    '''),
    P('That settles the two thermometers from the first paragraph. The combined uncertainty, 0.18, is smaller than that of the better instrument. Bad data, honestly described, still help.'),
    H2('Practice', 'practice'),
    EX('stats-ex-permutation', 'Shuffle the labels', 'py',
       'Write `p_value(a, b, stat, rounds, rng)`. `stat` is a function such as `statistics.median`. Return the **permutation p-value** from the significance section: how often shuffling the pooled values into two groups of the original sizes produces a gap at least as large as the one you actually saw.',
       '''
       def p_value(a, b, stat, rounds, rng):
           seen = abs(stat(a) - stat(b))
           both, hits = list(a) + list(b), 0
           for _ in range(rounds):
               rng.shuffle(both)
               hits += abs(stat(both[:len(a)]) - stat(both[len(a):])) >= seen
           return hits / rounds
       ''',
       hints=['Do not shuffle the caller’s lists. Make one new list.', 'True counts as 1 when you add it.'],
       starter='def p_value(a, b, stat, rounds, rng):\n    return 0.05',
       check='import random, statistics as st\nr = random.Random(2)\nassert p_value([1,2,3],[1,2,3], st.median, 200, r) == 1.0\nassert p_value(range(10), range(100,110), st.mean, 500, r) < 0.01\nx = [5,6,7,8]; p_value(x, [1,2], st.mean, 5, r); assert x == [5,6,7,8]\nassert 0.2 < p_value([1,5,9,4],[2,6,8,5,4], st.mean, 2000, r) <= 1',
       why='If the labels meant nothing, any other distribution of them would be just as good. So you count how often chance alone does as well as reality did. No assumption about a bell curve is needed, and it works for the median too.'),
    EX('stats-ex-wilson', 'Interval for a proportion', 'py',
       'Write `wilson(passed, n, z=1.96)`: return `(low, high)` for the Wilson score interval of a success rate, using the recipe from the proportions section of this chapter.',
       '''
       from math import sqrt

       def wilson(passed, n, z=1.96):
           p = passed / n
           middle = (p + z*z / (2*n)) / (1 + z*z / n)
           half = z * sqrt(p*(1-p)/n + z*z / (4*n*n)) / (1 + z*z / n)
           return middle - half, middle + half
       ''',
       hints=['The percentages section introduces Wilson intervals for small samples and extreme proportions.', 'Before you split into low and high, the same adjustment applies to centre and width.'],
       starter='def wilson(passed, n, z=1.96):\n    p = passed / n\n    return p, p',
       check='from math import isclose\nlow, high = wilson(20, 20)\nassert low > 0.838 and isclose(high, 1.0)\nl, h = wilson(1, 40)\nassert l < 0.05 and h > 0.1\nassert wilson(0, 10)[0] < 0.001\nl, h = wilson(63, 100)\nassert isclose(l, 0.5322034757513312) and isclose(h, 0.7181778743049083)\nl, h = wilson(630, 1000)\nassert isclose(l, 0.5996311529703994) and isclose(h, 0.659373853397139)',
       why='The naive interval says 100% when every trial passes, which is absurd for a small test. Wilson widens the ends so that rare events do not look certain.'),
    EX('stats-ex-sem', 'Standard error', 'py',
       'Write `standard_error(population_stdev, n)`: return the **standard error** from the sampling section. It measures how far sample averages typically spread from the true mean, given the population spread and sample size `n`.',
       '''
       from math import sqrt

       def standard_error(population_stdev, n):
           return population_stdev / sqrt(n)
       ''',
       hints=['The chapter links spread of averages to sample size through a square-root law.', 'Take the population spread figure from that formula block, not a sample-corrected variant.'],
       starter='def standard_error(population_stdev, n):\n    return population_stdev / n',
       check='from math import isclose\nassert isclose(standard_error(20, 10), 20 / 10 ** 0.5)\nassert isclose(standard_error(20, 40), 20 / 40 ** 0.5)\nassert standard_error(5, 1) == 5',
       why='Averages of samples spread with the square root law: four times the data halves the uncertainty, not quarters it.'),
    EX('stats-ex-combine', 'Fuse two uncertain measurements', 'py',
       'Two readings `a` and `b` have known variances `var_a` and `var_b`. Write `combine(a, var_a, b, var_b)`: return `(estimate, variance)` for the best weighted average and its combined variance, as in the Kalman section.',
       '''
       def combine(a, var_a, b, var_b):
           weight = var_b / (var_a + var_b)
           return weight * a + (1 - weight) * b, var_a * var_b / (var_a + var_b)
       ''',
       hints=['The sharper reading, the one with smaller variance, should pull the average more.', 'After fusion, the uncertainty should be smaller than either variance on its own.'],
       starter='def combine(a, var_a, b, var_b):\n    return (a + b) / 2, var_a + var_b',
       check='from math import isclose\nest, var = combine(20.9, 0.16, 21.4, 0.04)\nassert isclose(est, 21.3, abs_tol=0.05)\nassert isclose(var, 0.032)\nassert isclose(combine(5, 1, 5, 3)[0], 5)',
       why='More weight goes to the sharper instrument. The result is better than either source alone.'),
    CHECK('stats-check', 'Check your understanding',
          Q('You want an interval half as wide. How much more data do you need?', [('Four times as much', True), ('Twice as much', False)], 'Uncertainty shrinks with the square root of the sample size.'),
          Q('A test passed 20 out of 20. What can you say?', [('The true rate is probably above about 84%', True), ('The true rate is 100%', False), ('Nothing at all', False)], 'The Wilson interval for 20 of 20 starts near 84%.'),
          Q('You look at an experiment every morning and stop as soon as p < 0.05. What happens to false alarms?', [('There are more than 5%', True), ('They stay at 5%', False)], 'Every look is another chance for noise to cross the line. Fix the sample size in advance or use a method made for repeated looks.'),
          Q('A detector with 99% accuracy flags something very rare. What do most alarms turn out to be?', [('False', True), ('True', False)], 'The many good cases produce more mistakes than the few bad cases produce hits.')),
    H2('See it for real: SciPy', 'real'),
    P('In your own scripts let a tested library do the arithmetic. This is the comparison from above, twice.'),
    FILE('compare.py', '''
    # python3 -m pip install scipy
    import numpy as np
    from scipy import stats

    a = np.array([12.1, 11.4, 13.0, 12.7, 11.9, 12.4, 13.3, 12.0])
    b = np.array([11.2, 11.9, 11.0, 12.2, 11.5, 10.8, 11.7, 11.6])

    print(stats.ttest_ind(a, b, equal_var=False).pvalue)           # Welch's t-test
    test = stats.permutation_test((a, b), lambda x, y: x.mean() - y.mean(), n_resamples=20_000, rng=1)
    print(test.pvalue)
    print(stats.binomtest(63, 100).proportion_ci(method="wilson"))
    '''),
    P('For planning, `statsmodels.stats.power` tells you how many trials you need before you start. [Seeing Theory](https://seeing-theory.brown.edu/) has more pictures of the ideas in this chapter.'),
    H2('Key terms and what comes next', 'glossary-and-next-steps'),
    P('Next: [Data Mining](#datamining) looks for patterns nobody asked about, which is where false alarms are most dangerous. The comparison of two versions returns in [Evaluating AI](#ai-evals).'),
]

CHAPTER = chapter('stats', 'Probability and Statistics You Can Watch',
                  'How sure can you be? Samples, intervals, tests and evidence, by simulation.', 'datascience', 110,
                  ['Explain why averages of samples form a bell', 'Give a success rate with an honest interval', 'Compare two versions without fooling yourself', 'Update a belief with Bayes’ rule'],
                  blocks, [('standard error', 'the typical distance between an estimate and the truth across repeated samples'),
                           ('confidence interval', 'a range from a recipe that catches the true value in a stated share of repetitions'),
                           ('p-value', 'the probability of data at least this extreme if there is no effect'),
                           ('power', 'the probability that a test notices a real effect of a given size'),
                           ('permutation test', 'a test that shuffles labels to see what chance alone produces'),
                           ('prior', 'the probability assigned before seeing the new evidence'),
                           ('outlier', 'a value that does not follow the pattern of the rest')],
                  part='data', file='28.031-stats.gm',
                  needs=['datascience', 'py-flow', 'py-modules'],
                  summary=[
                      'One sample is one roll of the dice. Averages of samples gather round the true value and form a bell, even when the population does not.',
                      'The standard error shrinks with the square root of the sample size. A 95% interval is a recipe that catches the truth in 95 studies out of 100.',
                      'A p-value is the chance of data at least this extreme if there is no effect. Power is the chance that a real effect of a given size is noticed.',
                      'A small p-value does not say the difference is large, true, or caused by the change. Looking at the data again and again multiplies false alarms.',
                      'Bayes’ rule starts from how rare the event is. A detector that is 99% accurate can still raise mostly false alarms.',
                  ])
