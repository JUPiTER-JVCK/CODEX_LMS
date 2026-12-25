import json

from buildkit import *

STATIONS = json.loads(read('climate', 'years.json'))

blocks = [
    P('Is it getting warmer where you live? Not on average over the globe, but here, outside your window? Somebody has gone to a thermometer every morning for a hundred and fifty years, and the numbers are public. In this project you fetch them, throw away what is wrong, compute one number, and say honestly how certain you are. In the end there is a picture that needs no words.'),
    WIDGET('stripes', stations=STATIONS),
    TABLE(['Try', 'And ask yourself'], [
        ['New York, the last 50 years', 'How wide is the range of what would still be plausible?'],
        ['“Fool me”', 'Whoever shows you only these fifteen years tells no lie. What do you ask them?'],
        ['Uppsala', 'What happened to the years between 1866 and 1960? How would you handle that?'],
        ['Adelaide', 'The year 1914 is one of the warmest. Would you believe it? Read on.'],
    ]),
    TABLE(['You need', 'Details'], [
        ['Time', 'an evening for the number, a second one for the page'],
        ['Chapters', '[SQL for Analysis](#sql-analytics), [Data Science and Exploratory Analysis](#datascience), [Probability and Statistics](#stats)'],
        ['Tools', '`python3 -m pip install duckdb`; about 60 MB of data'],
        ['You practise', 'cleaning real data, trends with honest uncertainty, drawing with SVG'],
    ]),
    KIT('climate', 'The complete program and its tests. It downloads the readings itself.', 'Climate'),
    H2('First the question, then the data', 'question'),
    P('“Is it getting warmer?” is not yet a question that a computer can answer. Pin it down before you see a single number. Otherwise you will choose, without noticing, whatever gives the nicest result.'),
    TABLE(['Vague', 'Pinned down'], [
        ['where', 'one weather station with a long record'],
        ['warmer', 'the mean temperature of a calendar year'],
        ['getting', 'the slope of a straight line through the last 50 years, in degrees per decade'],
        ['certain', 'the range that contains 95% of the results if chance had gone differently'],
    ]),
    P('Write this down with the date, before downloading. Researchers call it **preregistration**. It is the cheapest protection against fooling yourself.'),
    H2('Fetch it', 'fetch'),
    P('The American weather authority NOAA collects daily readings from over a hundred thousand stations. Everything is in the public domain. Look for a station near you:'),
    TERM('''
    $ python3 climate.py find 59.86 17.63
    SWE00139148  since 1840     0 km  UPPSALA_AUT
    SWM00002485  since 1882    61 km  STOCKHOLM
    SWE00139028  since 1882    64 km  VASTERAS-HASSLO
    SW000010537  since 1900   139 km  FALUN
    '''),
    P('The distance on a globe is not computed with Pythagoras. The program uses the haversine formula. It measures the arc and not the straight line through the earth.'),
    H2('Cleaning: distrust the numbers', 'clean'),
    P('Now comes the part that takes most of the time in reality and is mentioned least. The file contains lines like these:'),
    TEXT('''
    ID,DATE,ELEMENT,DATA_VALUE,M_FLAG,Q_FLAG,S_FLAG,OBS_TIME
    USW00094728,18700131,TMAX,17,,I,Z,
    USW00094728,19340209,TMIN,-261,,,0,
    '''),
    UL('The values are in **tenths** of a degree. −261 is −26.1 °C, the coldest day ever measured in Central Park. If you overlook that, you report a catastrophe.',
       'A letter in the column `Q_FLAG` means that the value failed a plausibility check: the `I` in the first line stands for “inconsistent with its neighbours”. Out with it.',
       'Days are missing. If January is missing from a year, that year looks warm. So a month counts only with at least 25 days, and a year only with all twelve months.'),
    SRC('climate', 'climate.py', 'DAYS = """', 'HAVING count(*) = 12;'),
    P('Note the order: first the mean of each month, then the mean of the twelve months. If you averaged all days directly, a month with many gaps would count less than the others.'),
    EX('prclim-ex-year', 'Which years count?', 'py',
       'Write `years(days)`. `days` is a list of `(date, high, low, flag)` with temperatures in **tenths** of a degree; missing values are `None`. Skip days with a flag or a missing value. The mean of a day is the middle between high and low. A month needs at least 25 days, a year all twelve months. Return a dictionary from year to the mean in degrees, rounded to two places.',
       '''
       from collections import defaultdict

       def years(days):
           months = defaultdict(list)
           for day, high, low, flag in days:
               if not flag and high is not None and low is not None:
                   months[day.year, day.month].append((high + low) / 20)
           per_year = defaultdict(list)
           for (year, _), values in months.items():
               if len(values) >= 25:
                   per_year[year].append(sum(values) / len(values))
           return {year: round(sum(m) / 12, 2) for year, m in per_year.items() if len(m) == 12}
       ''',
       hints=['Tenths of a degree and the middle of two numbers: divide by 20.', 'Use a dictionary with the key `(year, month)`, then a second one with the year.'],
       starter='from collections import defaultdict\n\ndef years(days):\n    values = defaultdict(list)\n    for day, high, low, flag in days:\n        if high is not None and low is not None:\n            values[day.year].append((high + low) / 2)\n    return {year: round(sum(v) / len(v), 2) for year, v in values.items()}',
       check='''
       from datetime import date, timedelta
       def make(year, skip=lambda d: False, t=lambda d: d.month * 10):
           d, out = date(year, 1, 1), []
           while d.year == year:
               if not skip(d): out.append((d, t(d) + 30, t(d) - 30, ""))
               d += timedelta(1)
           return out
       assert years(make(2001)) == {2001: 6.5}
       assert years(make(2001, skip=lambda d: d.month == 1)) == {}, "a year without January does not count"
       assert years(make(2001, skip=lambda d: d.month == 7 and d.day > 26)) == {2001: 6.5}, "months must weigh the same"
       assert years(make(2001, skip=lambda d: d.month == 7 and d.day > 20)) == {}
       bad = make(2001); bad[10] = (bad[10][0], 9000, 0, "X"); bad[11] = (bad[11][0], None, 5, "")
       assert years(bad) == {2001: 6.5}
       ''',
       why='A month with three days would count as much as a complete one, and a year without its winter would be a warm year. Most of the work with real data consists of such conditions, and they should stand in the code and not in somebody’s memory.'),
    H2('What the numbers do not say', 'moved'),
    P('Even perfectly clean numbers can lie. In Adelaide the early readings come from a different kind of stand, which showed higher values on sunny days, and the station was moved away and decades later back again. In New York the city grew round the park. In Uppsala nobody was at fault: the readings between 1866 and 1960 are simply not in **this** collection, although they exist elsewhere.'),
    P('Weather services correct such breaks by comparing neighbouring stations. Those versions are called *homogenised*. For your question that means: write next to the result which data you used and what you know about the station. And look at a second one nearby. If both say the same, that is worth more than any formula.'),
    H2('One number, and how certain it is', 'trend'),
    P('The slope of the line is quickly computed. The important part is the question behind it. If the weather had rolled its dice differently, how different could the slope have been? We take the deviations from the line, shuffle them anew two thousand times, compute the slope each time, and look at where the middle 95% lie. You know this from [Data Science](#datascience/resampling).'),
    P('With one refinement. A warm year is often followed by another. If we shuffled the years one by one, we would destroy that connection and pretend to be more certain than we are. So we shuffle **blocks** of five years.'),
    SRC('climate', 'climate.py', 'def trend(points', 'return s * 10'),
    TERM('''
    $ python3 climate.py report USW00094728
    Ny City Cntrl Park: 156 complete years between 1870 and 2025.
    Normal (1961 to 1990) is 12.6 °C. The last ten complete years were +1.1 °C from that.
    Over the last 50 years: +0.24 °C per decade; the middle 95% of the resampled slopes lie between +0.15 and +0.33.
    Of the ten warmest years, 6 were after 1999. The warmest was 2024 with 14.4 °C.
    Fastest change: winter +0.40, autumn +0.28, summer +0.13, spring +0.13 °C per decade.
    '''),
    P('Read the third line aloud. It contains the answer, its uncertainty and its limits. “It is getting warmer” would have been shorter, and nobody could check it.'),
    H2('One picture', 'stripes'),
    P('The climate scientist Ed Hawkins had an idea in 2018 that has since been knitted, printed on ties and painted on trams: one stripe per year, blue for cold, red for warm, without axis or number. In SVG it is a single line of code per stripe. [XML and Friends](#xml/svg) shows SVG as a picture made of text. The colours run from blue through a pale tone to red. The pale one stands for normal, so the eye sees at once on which side a year lies.'),
    SRC('climate', 'climate.py', 'def colour(x)', "    return f'<svg"),
    P('Each stripe has a `<title>`. If you point at it, the year and the temperature appear, and a screen reader has something to read.'),
    H2('Build it', 'build'),
    PROJECT('prclim-project', 'The weather outside your window', 'intermediate', 150, ['DuckDB', 'statistics', 'SVG', 'open data'],
            H3('Write down the question'), P('In four lines, with the date, before you download anything.'),
            H3('Find and load'), P('Choose a station with at least 60 years. Open the file in DuckDB and count: how many days, from when to when, how many with a flag, how many missing?'),
            H3('Clean', 'step-clean'), P('Build the three tables. Then look at the five hottest and five coldest days. Are they plausible? Search for the date in a newspaper archive.'),
            H3('Compute'), P('Slope and range. Repeat it with the last 30 and the last 80 years. Does your answer change?'),
            H3('Draw'), P('Create the page with the stripes. Add one thing that interests **you**: the first frost, the longest heat wave, white Christmases.'),
            H3('Check yourself'), P('Take a second station nearby. Then give your four lines and the result to a sceptical person and answer their questions.')),
    H2('Make it yours', 'yours'),
    UL('**Another question** with the same tools: noise at airports, delays of trains, prices of houses, pollen. The pattern remains: question, data, distrust, number, uncertainty, picture.',
       '**Every month by itself**: put a small GitHub Action behind it that fetches the new data on the first of the month and publishes the page. See [Ship It](#pr-ship).',
       '**On paper**: print the stripes on a long strip and hang it in the hallway, one centimetre per year, with the birth years of the family.'),
    H2('Practice', 'practice'),
    CHECK('prclim-check', 'Check your understanding',
          Q('The range of the trend goes from −0.1 to +0.4. What do you write?', [('The data are compatible with no change and with a clear warming', True), ('It got warmer by 0.15 degrees', False), ('It did not get warmer', False)], '“Not proven” is not the same as “proven that not”.'),
          Q('Why does a year without January not count?', [('It would look warmer than it was', True), ('Because the file would be too small', False)], 'In the northern hemisphere. In Adelaide it would look colder.'),
          Q('Somebody shows a graph from 1998 to 2012 and says that warming has stopped. What do you ask first?', [('What it looks like with other years at the ends', True), ('Which program drew it', False)], '1998 was an exceptionally warm year, a favourite starting point.')),
    H2('Key terms and what comes next', 'glossary-and-next-steps'),
    P('The data are described in the [documentation of GHCN-Daily](https://www.ncei.noaa.gov/products/land-based-station/global-historical-climatology-network-daily). The idea of the stripes is at [showyourstripes.info](https://showyourstripes.info/), with every country in the world. Next project: [A Database That Survives the Plug](#pr-kv).'),
]

CHAPTER = chapter('pr-climate', 'B05: One Question, Real Data',
                  'Two hundred years of thermometer readings, one honest number, and a picture that needs no words.', 'pr-search', 150,
                  ['Turn a vague question into a computable one', 'Clean real measurements in SQL', 'State a trend together with its uncertainty', 'Recognise a carefully chosen time window'],
                  blocks, [('preregistration', 'fixing the question and the method before seeing the data'),
                           ('anomaly (climate)', 'the difference from a normal value, such as the average of 1961 to 1990'),
                           ('homogenised', 'corrected for changes of place or instrument'),
                           ('block bootstrap', 're-drawing whole stretches of data so that neighbouring values stay together'),
                           ('cherry-picking', 'showing only the part of the data that suits the claim')],
                  part='proj', file='43p-1-05-climate.gm', section=SECTION,
                  needs=['sql-analytics', 'datascience', 'stats'],
                  summary=[
                      'Pin the question down before you see a single number: one station, the mean of a calendar year, the slope over the last 50 years, and the range of that slope.',
                      'Cleaning takes most of the time. Values are in tenths of a degree, a quality flag throws a day out, and a year counts only with all twelve months.',
                      'Even clean numbers can lie when a station moved or a stretch of years is missing. Write which data you used, and look at a second station nearby.',
                      'The bootstrap shuffles the deviations from the line. Whole blocks of five years stay together, because a warm year is often followed by another.',
                      'One stripe per year, blue for cold and red for warm, is a picture that needs no words.',
                  ])
