from lib import *

blocks = [
    P("An average tells you one property of a sample. It does not tell you whether the values cluster tightly, whether the source missed an entire group, or whether one unusual record drives the result. Exploratory analysis starts by checking those conditions before making a claim."),
    CALLOUT('tip', 'Write down the question first', 'State the unit, population and period you mean to describe. Keep that definition beside the notebook and any charts.'),
    TABLE(['Stage', 'Evidence to keep'], [
        ['Question and acquire', 'Population, sampling frame, source and date'],
        ['Clean', 'Schema, missing-value rule and changed records'],
        ['Explore', 'Distribution, unusual observations and group sizes'],
        ['Communicate', 'Chart, data transformation, uncertainty and limitations'],
    ]),
    H2('Clean with an audit trail', 'clean'),
    P('''In tidy data each variable is a column, each observation a row and each type of observation a table. Check duplicates by keys and units before deleting anything. A repeated ID can be a genuine second visit. Count missing records by group; a sensor that fails in a storm is not a random omission. Preserve unusual values unless you have a defensible reason to exclude them and record how that decision changes the result.'''),
    H3('What counts as one observation?'),
    P('A phone sends a speed measurement every time its owner taps Retry. A dashboard labels the average “typical customer experience”. Someone with a poor connection may tap ten times. Someone with a good connection may leave after one try. Which person has more influence on this number?'),
    RUN('''
    from statistics import mean

    sessions = {"Ana": [20], "Bo": [80, 90, 100]}
    taps = [ms for attempts in sessions.values() for ms in attempts]
    customers = [mean(attempts) for attempts in sessions.values()]
    print("per tap", mean(taps))
    print("per person", mean(customers))
    ''', 'per tap 72.5\nper person 55'),
    P('Per tap, Bo supplies three quarters of the weight. Per person, each supplies half. Both calculations describe this sample. If you are sizing server capacity, requests matter. If you are comparing customers, you might instead take the first result from each and separately report the retry rate.'),
    ANAT('A claim someone else can reproduce', [
        ('Median latency', 'Name the statistic and the quantity measured.'),
        ('in milliseconds', 'Record the unit and where the timer starts and stops.'),
        ('for first attempts', 'Give each session one chance to enter the sample.'),
        ('during Monday’s shift', 'State the period, including the time zone in the actual report.'),
        ('among completed requests', 'Make excluded timeouts visible and give their count alongside the statistic.'),
    ]),
    H2('Read the shape of the data', 'distribution'),
    TABLE(['Statistic', 'What it measures'], [
        ['Mean and median', 'Arithmetic centre and middle ordered value'],
        ['Variance and standard deviation', 'Spread about the mean in squared units and in original units'],
        ['Quantiles and IQR', 'Cut points and the width of the middle half'],
        ['Skew', 'Asymmetry in the distribution and its tails'],
    ]),
    RUN('''
    import statistics as st

    readings = [12, 13, 14, 14, 15, 16, 55]
    q1, _, q3 = st.quantiles(readings, n=4, method="inclusive")
    print("mean", round(st.mean(readings), 2))
    print("median", st.median(readings))
    print("variance", round(st.variance(readings), 2))
    print("sample standard deviation", round(st.stdev(readings), 2))
    print("IQR", q3 - q1)
    '''),
    H3('Draw the distribution before describing it'),
    P('Sort the seven readings from the example above. The fourth value, 14, stays in the middle as the largest reading moves. The mean has to follow that reading. At 55 ms the gap between the two summaries is telling you something about the tail.'),
    ASCII('''
    latency (ms)     observed requests
    10 to <20        ● ● ● ● ● ●
    20 to <30
    30 to <40
    40 to <50
    50 to <60        ●
    '''),
    P('The empty bins matter. A category list that drops them would put the last dot next to the others. Change the final reading to 19 in the code and compare with the slider. Then select the four Anscombe samples. Describe the curve, the unusual point or the vertical stack before looking at any summaries.'),
    WIDGET('dsstats'),
    P('''Anscombe’s quartet has four datasets with nearly the same means, variances, Pearson correlations and fitted straight lines. Scatter plots show a curve, a high-leverage point or an outlier. Report the distribution and plot the pairs before interpreting a single correlation.'''),
    H2('Compare groups before interpreting a correlation', 'groups'),
    P('''Pearson r measures the strength and direction of linear association. A confounder such as site or time of day can affect both variables. Simpson’s paradox occurs when an aggregate comparison reverses or obscures a within-group comparison because group sizes differ. Show both the group counts and rates. A randomised A/B test reduces systematic assignment differences; interpret sampling uncertainty before acting on the measured difference.'''),
    P('''Use scatter plots for paired measurements, histograms or dot plots for distributions, and clearly labelled bars for comparable totals. Start bars at zero when their length encodes magnitude. If using a truncated line-chart axis, label its scale to make the size of change clear.'''),
    H3('When is a percentile a promise?'),
    P('The service owner says “95% of requests finish in 100 ms”. Start with 20 sorted observations. Under the nearest-rank rule the 95th percentile is observation 19. A single slow request can be almost invisible to this measure. Change the last value to 50,000 in both editors. Then change the second-to-last value to 200.'),
    TRY('Find the observation that sets the target',
        '''
        times = [30] * 18 + [80, 1200]
        times.sort()
        print(times[18])
        print(max(times))
        ''',
        '''
        const times = Array(18).fill(30).concat([80, 1200]);
        times.sort((a, b) => a - b);
        console.log(times[18]);
        console.log(Math.max(...times));
        '''),
    P('Nearest rank takes the ceiling of `p × n` and counts from one. Other packages interpolate between adjacent observations. Record which convention your graph uses. A monthly percentile also cannot in general be recovered by averaging daily percentiles. Keep the distribution or an appropriate mergeable summary.'),
    CALLOUT('tip', 'Read a plot with a partner', 'Give one person only the 95th percentile and the other only the slowest time. Ask each whether to investigate a complaint about one very slow request. Then reveal the count of observations and the fraction that timed out.'),
    H2('When every group improves and the average worsens', 'mix'),
    P('Two versions of a server handle small thumbnails and large photos. A takes 20 ms for thumbnails and 100 ms for photos. B saves 10 ms on either size. An engineer sees 28 ms on A and 82 ms on B. Did the arithmetic fail?'),
    WIDGET('dsmix'),
    P('B received mostly large files. The weighted mean is `(10 × 10 + 90 × 90) / 100 = 82`. A received mostly small files. Its mean is `(90 × 20 + 10 × 100) / 100 = 28`. This reversal is an example of Simpson’s paradox. Choose **Match workloads**. The difference returns to 10 ms.'),
    H3('Separate two useful questions'),
    TABLE(['Question', 'Weights', 'B’s mean'], [
        ['What did visitors to B experience?', '10% small and 90% large', '82 ms'],
        ['What would B average on A’s mix?', '90% small and 10% large', '18 ms'],
        ['What about equal traffic of both sizes?', '50% small and 50% large', '50 ms'],
    ]),
    P('A comparison on a common mix is called standardisation here. It still assumes the group means transfer. If B was tested on a quiet network and A in rush hour, matching sizes alone cannot isolate the software change. Random assignment within size groups would make a causal comparison more credible.'),
    H2('How uncertain is the centre?', 'resampling'),
    P('Use three values small enough to enumerate. Draw three requests with replacement from 10, 10 and 40. Each position can pick any of the three original records, including either of the two distinct tens. That gives 27 equally likely ordered draws.'),
    RUN('''
    from itertools import product
    from collections import Counter

    sample = [10, 10, 40]
    means = Counter(sum(draw) // 3 for draw in product(sample, repeat=3))
    for value, count in sorted(means.items()):
        print(value, "#" * count, count)
    ''', '10 ######## 8\n20 ############ 12\n30 ###### 6\n40 # 1'),
    P('Eight draws omit the slow request entirely. A bootstrap approximates sampling variation by resampling observed units this way. For a large dataset you would draw many random resamples instead of listing them all. A sample this small teaches the mechanism but gives little evidence about unobserved delays.'),
    CALLOUT('warn', 'Resample at the level of independence', 'If retries within a session resemble one another, draw whole sessions together. Resampling individual taps as independent can make uncertainty look smaller than it is. No amount of resampling recovers sessions your logger never captured.'),
    P('Compare the outlier examples in the [NIST handbook on location](https://www.itl.nist.gov/div898/handbook/eda/section3/eda351.htm) with F. J. Anscombe’s 1973 paper *Graphs in Statistical Analysis*. For each of the four plots, write one question you would ask the person who collected the measurements.'),
    H2('Practice', 'practice'),
    EX('datascience-ex-mix', 'Calculate a standardised mean', 'py',
       'Given matching dictionaries of group means and non-negative group sizes, weight each mean by its size. Return None when the total size is zero.',
       '''
       def pooled(means, sizes):
           total = sum(sizes.values())
           if total == 0:
               return None
           return sum(means[g] * n for g, n in sizes.items()) / total
       ''',
       starter='def pooled(means, sizes):\n    return None',
       check='assert pooled({"s":10,"l":90},{"l":10,"s":90}) == 18\nassert pooled({"s":10,"l":90},{"s":1,"l":9}) == 82\nassert pooled({"s":10},{"s":0}) is None'),
    EX('datascience-ex-rank', 'Pick a percentile without changing the sample', 'py',
       'Given a non-empty list of milliseconds and an integer percent from 1 to 100, return the nearest-rank percentile. Keep the original list in collection order.',
       '''
       from math import ceil

       def percentile(values, percent):
           rank = ceil(len(values) * percent / 100)
           return sorted(values)[rank - 1]
       ''',
       starter='def percentile(values, percent):\n    return values[-1]',
       check='sample = [7,1,4,3]\nassert percentile(sample,50) == 3\nassert percentile(sample,95) == 7\nassert percentile(sample,1) == 1\nassert sample == [7,1,4,3]'),
    EX('datascience-ex-iqr', 'Find readings outside IQR fences', 'py',
       'Use inclusive quartiles and flag values strictly beyond 1.5 IQR from the first or third quartile. Return flagged values in input order.',
       '''
       from statistics import quantiles

       def flagged(values):
           if len(values) < 2:
               return []
           q1, _, q3 = quantiles(values, n=4, method="inclusive")
           half = 1.5 * (q3 - q1)
           return [value for value in values if value < q1 - half or value > q3 + half]

       print(flagged([14, 12, 55, 13, 16, 14, 15]))
       ''',
       starter='def flagged(values):\n    return []',
       check='assert flagged([14,12,55,13,16,14,15]) == [55]\nassert flagged([2,2,2,2]) == []\nassert flagged([2]) == []'),
    CHECK('datascience-check', 'Check your understanding',
          Q('Which centre is less affected by one extreme value?', [('Mean', False), ('Median', True)], 'The median depends on order, while the mean uses magnitudes.'),
          Q('What does Pearson r measure?', [('Any causal effect', False), ('Linear association', True)], 'A nonlinear association can have a small Pearson coefficient.'),
          Q('Why show group sizes with rates?', [('The aggregate weights groups by their sizes', True), ('Counts remove measurement error', False)], 'A large group can dominate an aggregate comparison.'),
          Q('What makes a tidy observation?', [('One row per observation', True), ('One row per variable', False)], 'Variables are represented in columns.'),
          Q('What can random assignment reduce?', [('Systematic differences between treatment groups', True), ('All sample uncertainty', False)], 'Randomised assignment helps balance confounders in expectation.')),
    PROJECT('datascience-project', 'Explain a latency distribution', 'intermediate', 55, ['quantiles', 'grouping', 'reproducibility'],
            H3('Frame the result'), P('Define one observation as a request. Make a synthetic table with median, tail and missing-data differences between two sites.'),
            H3('Compare before and after cleaning'), P('Keep a cleaning log. Compute summaries for each site and for the whole sample. Draw a plot per site and record why the aggregate differs.'),
            H3('Review the claim'), P('Give a colleague the input, transformation and plot. Ask them to reproduce one number and identify one confounder.')),
    H2('See it for real: reproducible analysis', 'real'),
    FILE('summary.py', '''
    import pandas as pd

    data = pd.read_csv("readings.csv", dtype={"site": "string"})
    clean = data.dropna(subset=["milliseconds"])
    print(clean.groupby("site")["milliseconds"].agg(["count", "median", "std"]))
    '''),
    P('''Pandas and Polars provide column-oriented filtering and grouping. NumPy provides numeric arrays and vectorised operations. The browser runs the equivalent small calculation with statistics and ordinary rows. In Jupyter, run the notebook from a fresh kernel in order and pin the environment. Export a script for unattended processing.'''),
    H2('Glossary and next steps', 'glossary-and-next-steps'),
    P('Review [CSV](#csv) and [SQL](#sql) for data preparation. Continue to [data mining](#datamining) to look for patterns.'),
]

CHAPTER = chapter('datascience', 'Data Science and Exploratory Analysis',
                  'Measure distributions, detect bias and communicate the limits of a sample.', 'sql', 75,
                  ['Document a cleaning rule', 'Read distribution and group summaries', 'Separate association from a causal claim'],
                  blocks, [('sampling unit', 'the entity selected at one draw from a population'),
                           ('Simpson’s paradox', 'an association that reverses direction after combining groups'),
                           ('bootstrap', 'resampling observed units with replacement to approximate sampling variation'),
                           ('IQR', 'third quartile minus first quartile'),
                           ('confounder', 'a variable associated with both the exposure and the outcome'),
                           ('sampling frame', 'the source list or process from which the sample is drawn')],
                  part='data', file='28.03-datascience.gm')
