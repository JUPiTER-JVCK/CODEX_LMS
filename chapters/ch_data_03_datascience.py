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
    WIDGET('dsstats'),
    P('''Anscombe’s quartet has four datasets with nearly the same means, variances, Pearson correlations and fitted straight lines. Scatter plots show a curve, a high-leverage point or an outlier. Report the distribution and plot the pairs before interpreting a single correlation.'''),
    H2('Compare groups before interpreting a correlation', 'groups'),
    P('''Pearson r measures the strength and direction of linear association. A confounder such as site or time of day can affect both variables. Simpson’s paradox occurs when an aggregate comparison reverses or obscures a within-group comparison because group sizes differ. Show both the group counts and rates. A randomised A/B test reduces systematic assignment differences; interpret sampling uncertainty before acting on the measured difference.'''),
    P('''Use scatter plots for paired measurements, histograms or dot plots for distributions, and clearly labelled bars for comparable totals. Start bars at zero when their length encodes magnitude. If using a truncated line-chart axis, label its scale to make the size of change clear.'''),
    H2('Practice', 'practice'),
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
                  blocks, [('IQR', 'third quartile minus first quartile'),
                           ('confounder', 'a variable associated with both the exposure and the outcome'),
                           ('sampling frame', 'the source list or process from which the sample is drawn')],
                  part='data', file='28.03-datascience.gm')
