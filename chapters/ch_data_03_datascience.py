from lib import *

blocks = [
    P("An average tells you one property of a sample. It does not tell you whether the values cluster tightly, whether the source missed an entire group, or whether one unusual record drives the result. Exploratory analysis starts by checking those conditions before making a claim. [Transactions](#db-tx) left the tables safe and fast; this chapter asks what the numbers in them can honestly say."),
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
        ('among completed requests', 'Make excluded time-outs visible and give their count alongside the statistic.'),
    ]),
    H2('Selection bias: who never made it into the sample?', 'selection'),
    P('A city places a survey link on the last screen of a journey planner. Of 200 respondents, 180 say they found the route they needed. The headline “90 per cent of travellers found a route” sounds precise. Follow one traveller who entered a destination, watched the search time out and closed the app. At which point could that person have answered the survey?'),
    P('Draw three circles on paper. The outer one represents everyone who tried the planner. Inside it are the people who reached the final screen. Inside that group are the people who chose to answer. The fraction 180 divided by 200 describes the innermost circle. Moving the conclusion outwards requires an argument about how the other people differ.'),
    P('Suppose exactly 500 people started, with one attempt each. We know the answers for 200. If every missing person failed, the proportion succeeding is 180 out of 500, or 36 per cent. If all 300 missing people succeeded, it is 480 out of 500, or 96 per cent. These are limits on what those responses alone establish, assuming truthful reporting. They are deliberately wide.'),
    H3('Why another thousand replies might not help'),
    P('Collecting replies for ten more weeks could make the observed fraction among respondents very stable. People who leave before the invitation still have zero chance of selection. The estimate can settle down around the wrong quantity. More data collected by the same mechanism chiefly helps with random variation within the reachable population.'),
    P('Try a different sampling design. Randomly select a small share of sessions at the start. Record whether the search returned a route for each selected session, including those that ended early. This measures a technical outcome. A route that appears on screen might still be unsuitable for a wheelchair user, so keep a separate question about usefulness. Report who answered that question and how they were invited. Improving measurement sometimes means replacing one striking percentage with two narrower claims.'),
    H2('Read the shape of the data', 'distribution'),
    P('The straight line in the opening picture is fitted by choosing the slope and intercept that make the sum of the squared vertical gaps from the points as small as possible.'),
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
    P('''Anscombe’s quartet has four datasets with nearly the same means, variances, Pearson correlations and fitted straight lines. Pearson’s r, explained with the group comparisons below, measures linear association. Scatter plots show a curve, a high-leverage point that pulls a fitted line because it sits far from the others on the horizontal axis, or an outlier. Report the distribution and plot the pairs before interpreting a single correlation.'''),
    H2('Measurement error: how a measurement changes the story', 'measurement-error'),
    P('A speed sensor reports a journey as taking exactly ten minutes. The timetable promises a journey of ten minutes or less. Is that a success? A stopwatch rounded to the nearest minute could have measured ten minutes and twenty seconds. A display that always rounds upwards would have shown eleven for the same journey. Before judging performance we need to know how the number was created.'),
    P('Consider four trips lasting 599, 600, 601 and 620 seconds. Two meet the six-hundred-second promise. Rounding each duration to the nearest minute first gives ten minutes for all four. The resulting dashboard doubles the apparent success rate. Try moving the threshold away from a round number and watch where the disagreement moves.'),
    RUN('''
    seconds = [599, 600, 601, 620]
    print(sum(s <= 600 for s in seconds))
    print([round(s / 60) for s in seconds])
    print(sum(round(s / 60) <= 10 for s in seconds))
    ''', '2\n[10, 10, 10, 10]\n4'),
    H3('Separating noise from a persistent offset'),
    P('Take a clock that runs five seconds fast. If the same clock records both departure and arrival and the offset stays fixed, the extra five seconds cancel in the subtraction. If the arrival clock alone runs fast, every journey appears five seconds longer. Averaging more trips will preserve that offset.'),
    P('A second kind of error comes from a person pressing Stop slightly early or late. Repeated independent measurements can reduce the effect of these fluctuations on an average if they are centred on zero. They may still move individual trips across a deadline. Measure a few known intervals with both devices and plot the differences against duration. A constant gap suggests an offset. A gap that grows with the interval suggests that the clocks run at different rates.'),
    P('For the published report keep seconds through the calculation, state whether exactly 600 counts as on time and round only the displayed percentage. If the source has already discarded the seconds, report how many records lie in the ambiguous minute instead of inventing precision.'),
    H2('Compare groups before interpreting a correlation', 'groups'),
    P('''Pearson r measures the strength and direction of linear association: +1 is a perfect rising line, 0 is no linear pattern, −1 is a perfect falling line. A confounder such as site or time of day can affect both variables. Simpson’s paradox, which [the next section](#datascience/mix) works through, occurs when an aggregate comparison reverses or obscures a within-group comparison because group sizes differ. Show both the group counts and rates. A randomised A/B test reduces systematic assignment differences; interpret sampling uncertainty before acting on the measured difference.'''),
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
    H2('Simpson’s paradox: every group improves and the average worsens', 'mix'),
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
    H2('The bootstrap: how uncertain is the centre?', 'resampling'),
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
    H2('How much does the unit of resampling matter?', 'resampling-units'),
    P('Ten passengers each record their journey time on twenty weekday mornings. You now have two hundred numbers. A bootstrap program samples two hundred rows with replacement, averages them and repeats the process many times. The resulting averages occupy a reassuringly narrow band. How many genuinely different commutes did the original survey observe?'),
    P('One person may live next to the first stop and another at the end of a slow connecting route. Twenty readings from the first person tell us a great deal about that person’s mornings. They provide limited evidence about the spread of home locations across the city. Sampling individual rows treats those repeated journeys as if each had brought a fresh passenger into the study.'),
    P('Consider an extreme case with only two passengers. Lee always takes ten minutes and Mo always takes fifty. Each records a hundred journeys. Sampling two hundred individual journeys will usually produce roughly equal numbers of tens and fifties, giving an average near thirty. Instead draw two passenger names with replacement and carry all their journeys with them.'),
    TABLE(['Names drawn', 'Mean duration'], [
        ['Lee and Lee', '10 min'],
        ['Lee and Mo', '30 min'],
        ['Mo and Lee', '30 min'],
        ['Mo and Mo', '50 min'],
    ]),
    P('The second procedure exposes how strongly the answer depends on which passengers joined the survey. With only two people it cannot produce a dependable interval for the whole city. The small example makes the difference between the two procedures visible without requiring a simulation.'),
    P('For a larger study decide first whether you want a typical passenger or a typical journey. A frequent traveller may deserve more weight in the second question. If the uncertainty you want to capture comes from sampling passengers, draw passengers and keep their measurements together. If delays affect everyone on the same day, a shared day can create another source of dependence. Describe both sources before choosing how to resample.'),
    H2('Cause and effect: did the new route actually help?', 'causal-comparison'),
    P('A bus operator changes a route on Monday. Average journey time falls from 32 minutes the week before to 26 minutes the week after. The operator claims a six-minute saving. Think of a second event that could have happened on Monday. School holidays began. Even the old route might have been faster on quieter streets.'),
    P('The missing quantity is the journey time the same passengers would have experienced that week if the operator had kept the old route. We cannot observe both histories for the same trip. We can look for another route exposed to similar changes in traffic whose timetable stayed fixed.'),
    TABLE(['Route', 'Before', 'After', 'Change'], [
        ['Red, redesigned', '32 min', '26 min', '−6 min'],
        ['Blue, unchanged', '28 min', '24 min', '−4 min'],
    ]),
    P('If Red would also have improved by four minutes without the redesign, its estimated time under the old route is 28. It actually took 26. Under that assumption the estimated saving attributable to the redesign is two minutes. Subtracting one change from another gives this method its name, **difference in differences**.'),
    H3('How could this comparison mislead us?'),
    P('Blue might pass three schools while Red serves a business park. Holidays could affect them differently. Or Red’s faster service could draw passengers away from Blue, reducing boarding times on the very route we were using for comparison. Inspect a longer history of both routes and mark other timetable changes, roadworks and holidays. Similar past trends help judge the assumption, although they cannot prove what would have happened this week.'),
    P('Now repeat the calculation assuming Red would have improved by only two minutes on quieter streets. The estimated benefit grows to four. Assume it would have improved by seven and the redesign looks a minute worse. Showing the reader what has to be true for the conclusion to reverse is often more helpful than adding another decimal place to the original average.'),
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
       check='assert pooled({"s":10,"l":90},{"l":10,"s":90}) == 18\nassert pooled({"s":10,"l":90},{"s":1,"l":9}) == 82\nassert pooled({"s":10},{"s":0}) is None',
       hints=['Multiply each mean by its group size and add up. Divide by the sum of all sizes.', 'Check the total before you divide.'],
       why='The mean of the means would give a group of three as much weight as a group of three thousand. With the sizes of a **different** group as weights, the same function gives the standardised mean from the text above.'),
    EX('datascience-ex-rank', 'Pick a percentile without changing the sample', 'py',
       'Given a non-empty list of milliseconds and an integer percent from 1 to 100, return the nearest-rank percentile. Keep the original list in collection order.',
       '''
       from math import ceil

       def percentile(values, percent):
           rank = ceil(len(values) * percent / 100)
           return sorted(values)[rank - 1]
       ''',
       starter='def percentile(values, percent):\n    return values[-1]',
       check='sample = [7,1,4,3]\nassert percentile(sample,50) == 3\nassert percentile(sample,95) == 7\nassert percentile(sample,1) == 1\nassert sample == [7,1,4,3]',
       hints=['`ceil(len(values) * percent / 100)` is the rank, counted from one.', '`sorted(values)` returns a new list. `values.sort()` would rearrange the caller’s.'],
       why='The nearest-rank percentile is always a value that really occurred. Other rules calculate a value in between, which nobody ever measured. Both are in use, so say which one you take.'),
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
       check='assert flagged([14,12,55,13,16,14,15]) == [55]\nassert flagged([2,2,2,2]) == []\nassert flagged([2]) == []',
       hints=['`quantiles(values, n=4, method="inclusive")` returns the three quartiles.', 'It needs at least two values. Go through the original list at the end, so that the order stays.'],
       why='The quartiles hardly move when a single reading goes wild, whereas mean and standard deviation follow it and so hide it. A flag is a reason to look and not a reason to delete.'),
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
    P('''Pandas and Polars provide column-oriented filtering and grouping. NumPy provides numeric arrays and vectorised operations. The browser runs the equivalent small calculation with statistics and ordinary rows. A notebook is a document of text and runnable cells; its kernel is the Python process that holds the variables. In Jupyter, run the notebook from a fresh kernel in order and pin the environment. Export a script for unattended processing.'''),
    H2('Key terms and what comes next', 'glossary-and-next-steps'),
    P('Next: [Probability and Statistics](#stats) shows how far you can trust a number that comes from a sample. Then [Data Mining](#datamining) looks for patterns. Review [CSV](#csv) and [SQL](#sql) for data preparation.'),
]

CHAPTER = chapter('datascience', 'Data Science and Exploratory Analysis',
                  'Measure distributions, detect bias and communicate the limits of a sample.', 'db-tx', 75,
                  ['Document a cleaning rule', 'Read distribution and group summaries', 'Separate association from a causal claim'],
                  blocks, [('sampling unit', 'the entity selected at one draw from a population'),
                           ('Simpson’s paradox', 'an association that reverses direction after combining groups'),
                           ('bootstrap', 'resampling observed units with replacement to approximate sampling variation'),
                           ('IQR', 'third quartile minus first quartile'),
                           ('confounder', 'a variable associated with both the exposure and the outcome'),
                           ('sampling frame', 'the source list or process from which the sample is drawn')],
                  part='data', file='28.03-datascience.gm',
                  needs=['csv', 'sql', 'py-modules'],
                  summary=[
                      'Write down the question, the unit and the population before you clean. Keep a log of every row you change or drop.',
                      'A survey that only reaches people who finished the journey describes those people, not everyone who started.',
                      'Draw the distribution before you quote a mean. The median stays put when one reading runs away; the mean follows it.',
                      'Simpson’s paradox is a change of weights: every group can improve while the average worsens.',
                      'A bootstrap resamples observed units. Draw at the level that is independent, and do not treat an association as a cause without a comparison.',
                  ])
