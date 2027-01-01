"""Independent rules and browser interactions for the development labs."""
from v3viz import keyboard, output, run


def parity(page):
    config = dict(draft=False, conflict=False, requireCheck=True, status='passed',
                  reviews=2, required=2, strategy='rebase', commits=3)
    result = page.evaluate('p => window.__dev.mergeDecision(p)', config)
    assert result == dict(eligible=True, reasons=[], added=len(range(3)))
    assert page.evaluate("window.__dev.workflow('pull_request','main',{test:[],build:['test']})") == [['test'], ['build']]
    assert page.evaluate("window.__dev.workflow('push','topic',{test:[]})") == []
    union, covered = ['ready', 'failed', 'retrying'], ['ready', 'failed']
    result = page.evaluate('([m,h]) => window.__dev.narrow(m,h,{state:"ready"})', [union, covered])
    assert result['remaining'] == [value for value in union if value not in covered]
    assert result['field'] == 'devices'
    parsed = page.evaluate("""window.__dev.parseJSX('<main><Item ready="yes">{value}</Item></main>',{value:4})""")
    assert parsed['children'] == [{'tag':'Item','props':{'ready':'yes'},'children':[4]}]
    assert page.evaluate("""window.__dev.renderTree([{id:"b",name:"B"}],[{id:"b",name:"B"}],true)""")[0]['status'] == 'Reused'
    assert page.evaluate("""window.__dev.stages({app:['network'],policy:[],network:[]})""") == [sorted(['policy','network']),['app']]
    assert page.evaluate("""window.__dev.plan({a:{name:'x'}},{a:{name:'y'},b:{}},['name'],false)""") == [['a','-/+'],['b','+']]


def github(lab, _):
    output(lab, 'Draft')
    lab.get_by_label('Draft').uncheck()
    lab.get_by_label('Merge strategy').select_option('squash')
    output(lab, 'Eligible', '1 commits')
    lab.get_by_label('CI result').select_option('failed')
    output(lab, 'Required check failed')


def actions(lab, _):
    output(lab, '0 of 1', 'check / Node 24 waiting', 'check / Node 26 waiting')
    keyboard(lab, 'Run next batch')
    output(lab, '1 of 1', 'check / Node 24 ✓', 'check / Node 26 ✓')
    lab.get_by_label('Target branch').select_option('topic')
    output(lab, 'filter did not match')


def narrowing(lab, _):
    output(lab, 'still receive retrying')
    lab.get_by_label('Handle retrying').check()
    lab.get_by_label('Result state').select_option('retrying')
    output(lab, 'Default is never', 'attempt')


def jsx(lab, _):
    lab.get_by_label('JSX source').fill('<p>{name}</p>')
    output(lab, 'createElement', 'Gateway')
    lab.get_by_label('JSX source').fill('<p></main>')
    output(lab, 'does not match')


def react(lab, _):
    lab.get_by_label('Memoise unchanged row props').check()
    keyboard(lab, 'Rename router')
    output(lab, 'Gateway', 'Reused', 'Rendered')
    keyboard(lab, 'Reverse rows')
    assert lab.locator('.v3-table tbody tr').first.inner_text().startswith('switch')


def terraform(lab, _):
    output(lab, 'Apply batch 3')
    lab.get_by_label('Network waits for service').check()
    output(lab, 'Dependency cycle')


def plan(lab, _):
    lab.get_by_label('Desired change').select_option('Replace name')
    output(lab, '-/+', 'Destroy then create')
    lab.get_by_label('Create before destroy').check()
    output(lab, '+/-', 'Create then destroy')


def diff(lab, _):
    output(lab, 'B → D', 'Only the title')
    lab.get_by_label('Comparison').select_option('main..topic')
    output(lab, 'C → D', '- colour: blue')
    lab.get_by_label('Merge main into topic').check()
    output(lab, 'C → M', 'Only the title')


def boundary(lab, _):
    output(lab, 'online = false')
    source = lab.get_by_label('Incoming JSON')
    source.fill('{"id":"r1","online":"false"}')
    output(lab, 'Rejected')
    source.fill('{"id":"r1"}')
    output(lab, 'online = unknown')
    source.fill('null')
    output(lab, 'Skipped')
    source.fill('{')
    output(lab, 'Invalid JSON')


def queue(lab, _):
    for label in ['Queue n → n + 1', 'Queue n → n + 1', 'Set count + 1', 'Queue n → n + 1']:
        keyboard(lab, label)
    output(lab, 'Next render 2')
    keyboard(lab, 'Undo')
    output(lab, 'Next render 1')
    keyboard(lab, 'Clear queue')
    output(lab, 'Next render 0')


def keys(lab, _):
    output(lab, '3 existing addresses')
    lab.get_by_label('Instance identity').select_option('for_each')
    output(lab, '0 existing addresses', 'New')
    lab.get_by_label('List edit').select_option('Reverse')
    output(lab, '0 existing addresses')
    assert lab.get_by_role('cell', name='Same').count() == 3


if __name__ == '__main__':
    run([('github','ghdiff',diff), ('typescript','tsboundary',boundary),
         ('react','reactqueue',queue), ('terraform','tfkeys',keys),
         ('github','ghflow',github), ('github','ghactions',actions), ('typescript','tsnarrow',narrowing),
         ('react','jsxcompile',jsx), ('react','reacttree',react),
         ('terraform','tfdag',terraform), ('terraform','tfplan',plan)], parity)
