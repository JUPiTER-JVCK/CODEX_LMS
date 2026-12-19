"""Independent data transforms and interactions for the data labs."""
import csv
import io
import math
import sqlite3
import statistics

from v3viz import keyboard, output, run


def parity(page):
    source = 'site,notes\r\n"East, Hall","first\r\nsecond"\r\n'
    assert page.evaluate('s => window.__dataviz.csv(s)', source) == list(csv.reader(io.StringIO(source, newline='')))
    left, right = [[1,'A'],[2,'B'],[None,'C']], [[1,'X'],[1,'Y'],[None,'Z']]
    result = page.evaluate('([l,r]) => window.__dataviz.join(l,r,"FULL")', [left,right])
    assert result == [['A','X'],['A','Y'],['B',None],['C',None],[None,'Z']]
    source = 'SELECT kind, COUNT(*) FROM devices WHERE site_id = 3 GROUP BY kind'
    expected = []
    with sqlite3.connect(':memory:') as db:
        db.execute('CREATE TABLE devices(id, site_id, kind)')
        db.executemany('INSERT INTO devices VALUES (?,?,?)', [(3,3,'radio'), (8,3,'switch'), (11,3,'router')])
        expected = sorted(list(row) for row in db.execute(source))
    for indexed in (False, True):
        result = page.evaluate('([s,i]) => window.__dataviz.sql(s,i)', [source,indexed])
        assert sorted(result['rows']) == expected
        if indexed:
            assert result['checked'] < 12
    values = [1, 4, 8, 11, 100]
    result = page.evaluate('v => window.__dataviz.stats(v)', values)
    q1, _, q3 = statistics.quantiles(values, method='inclusive')
    assert result == dict(mean=statistics.mean(values), median=statistics.median(values),
                          iqr=q3-q1, deviation=statistics.stdev(values))
    points, centres = [[0,0],[2,2],[8,8],[10,10]], [[0,0],[10,10]]
    result = page.evaluate('([p,c]) => window.__dataviz.kmeans(p,c)', [points, centres])
    assignments = [min(range(len(centres)), key=lambda i: math.dist(point, centres[i])) for point in points]
    assert result['membership'] == assignments and result['centres'] == [[1,1],[9,9]]
    assert result['inertia'] == sum(math.dist(point, result['centres'][index])**2 for point,index in zip(points,assignments)) or math.isclose(result['inertia'],8)
    result = page.evaluate("""window.__dataviz.association([['a','b'],['a'],['c'],['c']],'a','b')""")
    assert result == dict(joint=1, support=1/4, confidence=1/2, lift=(1/2)/(1/4))
    image = [[1,2,3],[4,5,6],[7,8,9]]
    weights = [-1,0,1,-2,0,2,-1,0,1]
    result = page.evaluate('([a,b]) => window.__dataviz.kernel(a,b)', [image,weights])
    assert result[1][1] == sum(value * weight for value,weight in zip(sum(image,[]),weights))
    points = [(0,1),(1,3),(2,5)]
    result = page.evaluate('points => window.__dataviz.gradient(points,0,0,0.1)', points)
    assert math.isclose(result[0], 0.2 * statistics.mean(x*y for x,y in points))
    assert math.isclose(result[1], 0.2 * statistics.mean(y for _,y in points))
    result = page.evaluate("""window.__dataviz.confusion([[.9,1],[.7,0],[.4,1],[.2,0]],.5)""")
    assert result == dict(tp=1, fp=1, tn=1, fn=1, precision=.5, recall=.5, f1=.5, falsePositiveRate=.5)


def csv_lab(lab, _):
    lab.get_by_label('Delimiter').select_option(';')
    lab.get_by_label('CSV source').fill('name;count\n"Hall; East";12')
    output(lab, '1 data rows', 'Hall; East', '12')


def joins(lab, _):
    lab.get_by_label('Join type').select_option('FULL')
    output(lab, '6 result rows', 'NULL', 'Repeater')


def sql(lab, _):
    output(lab, 'Full scan · 12 steps')
    lab.get_by_label('Use site_id index').check()
    output(lab, 'Index seek', '3 results')


def stats(lab, _):
    lab.get_by_label('Outlier, milliseconds').fill('60')
    output(lab, 'Mean 20.57', 'Median 14.00')
    lab.get_by_label('Dataset').select_option('3')
    output(lab, '12.5')


def kmeans(lab, _):
    keyboard(lab, 'Add point')
    keyboard(lab, 'Step assign and update')
    output(lab, 'Iteration 1', '7 points')


def apriori(lab, _):
    lab.get_by_label('Minimum support, percent').fill('70')
    output(lab, '2 of 6', 'Prune pair')


def kernel(lab, _):
    lab.get_by_label('Kernel preset').select_option('Sobel X')
    lab.get_by_label('Output mode').select_option('Threshold edges')
    output(lab, 'weighted sum 736.0', 'displayed 255')


def gradient(lab, _):
    keyboard(lab, 'Take gradient step')
    output(lab, 'Step 1', 'Slope 1.700', 'Held-out MSE')


def confusion(lab, _):
    lab.get_by_label('Score threshold, percent').fill('90')
    output(lab, 'Precision 1.00', 'Recall 0.25', 'F1 0.40')


def csvtrace(lab, _):
    output(lab, 'Inside quotes', 'A,')
    lab.get_by_label('Units read').fill('8')
    output(lab, 'Inside quotes', r'A,B\n')
    keyboard(lab, 'Read next unit')
    output(lab, 'literal quote')
    lab.get_by_label('Units read').fill('15')
    output(lab, r'["07","A,B\n\"C\"","0"]')


def frame(lab, _):
    output(lab, '5 + 2 = 7')
    lab.get_by_label('Start of frame').select_option('UNBOUNDED PRECEDING')
    output(lab, '3 + 5 + 2 = 10')
    lab.get_by_role('slider', name='Current row').fill('4')
    output(lab, 'Row 4 → 7 = 7')


def mix(lab, _):
    output(lab, '82.0 ms', 'higher than')
    keyboard(lab, 'Match workloads')
    output(lab, '18.0 ms', 'lower than')


def cosine(lab, _):
    lab.get_by_label('Disk mentions').fill('4')
    lab.get_by_label('Slow mentions').fill('2')
    output(lab, '≈ 1.000')
    for label in ['Disk mentions', 'Slow mentions']:
        lab.get_by_label(label).fill('0')
    output(lab, 'Undefined cosine')


def mask(lab, _):
    output(lab, 'Dilate · 0 px')
    lab.get_by_label('Include pinhole').uncheck()
    output(lab, 'Erode · 9 px', 'Dilate · 25 px')
    lab.get_by_label('Include pinhole').check()
    lab.get_by_label('Operation').select_option('Closing')
    output(lab, 'centre is filled', 'Erode · 26 px')


def neighbours(lab, _):
    output(lab, '1/1 votes for fault → Fault')
    lab.get_by_label('Neighbours').select_option('3')
    output(lab, '1/3 votes for fault → Normal')
    lab.get_by_label('Probe temperature, °C').fill('40')
    output(lab, '2/3 votes for fault → Fault')


if __name__ == '__main__':
    run([('csv','csvtrace',csvtrace), ('sql','sqlframe',frame), ('datascience','dsmix',mix),
         ('datamining','dmcosine',cosine), ('opencv','cvmask',mask), ('ml','mlneighbours',neighbours),
         ('csv','csvparse',csv_lab), ('sql','sqljoin',joins), ('sql','sqlbench',sql),
         ('datascience','dsstats',stats), ('datamining','dmkmeans',kmeans), ('datamining','dmapriori',apriori),
         ('opencv','cvkernel',kernel), ('ml','mlgrad',gradient), ('ml','mlconf',confusion)], parity)
