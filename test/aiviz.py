"""Independent calculations and interactions for AI labs."""
import math

from v3viz import keyboard, output, run


def parity(page):
    result = page.evaluate("window.__aiviz.bpe('banana',[['a','n']],2)")
    assert result['tokens'] == ['b','an','an','a'] and len(result['history']) == 2
    result = page.evaluate("window.__aiviz.usage(2000,100,1000,{input:2,cached:0.2,output:6})")
    assert math.isclose(result, (1000*2 + 1000*.2 + 100*6) / 10**6)
    result = page.evaluate('window.__aiviz.gguf(7e9,4,32,4096,8,128,2)')
    assert result == dict(weights=7e9/2, kv=32*4096*8*128*2*2, total=7e9/2 + 32*4096*8*128*2*2)
    frames = 'event: content_block_delta\ndata: {"type":"content_block_delta","delta":{"text":"ready"}}\n\ndata: {"type":"message_stop"}\n\n'
    result = page.evaluate("text => window.__aiviz.sse(text,'messages')", frames)
    assert result['done'] and result['text'] == 'ready' and len(result['frames']) == 2
    providers = [
        dict(name='unapproved', approved=False, capacity=9, rate=1, latency=1, status=200),
        dict(name='economy', approved=True, capacity=9, rate=2, latency=6, status=429),
        dict(name='fast', approved=True, capacity=9, rate=3, latency=3, status=200)]
    result = page.evaluate('p => window.__aiviz.route(p,{tokens:8,maxLatency:7,prefer:"cost"})', providers)
    assert result['attempts'] == [['economy',429],['fast',200]] and result['provider'] == providers[-1]
    result = page.evaluate("window.__aiviz.compact([{name:'task',tokens:10},{name:'history',tokens:20},{name:'recent',tokens:12}],32)")
    assert result['used'] == sum([10,6,12]) and result['compacted'] == 1
    assert page.evaluate("window.__aiviz.hook('search',['count'],true)") == dict(pre='deny', post='none')
    result = page.evaluate("window.__aiviz.orchestrate([{duration:7,tokens:2},{duration:4,tokens:3}],'fan-out')")
    assert result['latency'] == max(7,4) and result['tokens'] == sum((2,3))
    result = page.evaluate("""window.__aiviz.evaluate([{tool:'count',expected:'allow'},{tool:'write',expected:'deny'}],['count'],1)""")
    assert result['stop'] == 'max-turns' and result['score'] == 1 and len(result['trace']) == 1


def tokens(lab, _):
    lab.get_by_label('Prompt text').fill('banana')
    keyboard(lab, 'Merge next pair')
    output(lab, 'a + n', '"an"', 'context tokens')


def gguf(lab, _):
    lab.get_by_label('Parameters, billions').select_option('13')
    lab.get_by_label('Bits per weight').select_option('16')
    output(lab, 'Exceeds the stated memory budget', '24.21 GiB')


def sse(lab, _):
    lab.get_by_label('Provider format').select_option('completions')
    keyboard(lab, 'Read next frame')
    output(lab, 'Ready now')
    keyboard(lab, 'Read next frame')
    keyboard(lab, 'Read next frame')
    output(lab, 'Stream complete', '[DONE]')


def gateway(lab, _):
    lab.get_by_label('Economy provider response').select_option('429')
    output(lab, 'Economy', '429', 'Selected Fast')
    lab.get_by_label('Cached input prefix').check()
    output(lab, '$0.00340')


def loop(lab, _):
    keyboard(lab, 'Advance loop')
    keyboard(lab, 'Advance loop')
    output(lab, 'three records', 'Compacted 1 frames')


def hooks(lab, _):
    lab.get_by_label('JSON-RPC method').select_option('tools/call')
    output(lab, 'PreToolUse', 'redact', '[redacted]')
    lab.get_by_label('Tool proposal').select_option('write')
    output(lab, 'deny', 'No operation dispatched')


def orchestrate(lab, _):
    output(lab, '720 ms makespan')
    lab.get_by_label('Schedule').select_option('fan-out')
    output(lab, '310 ms makespan', '695 tokens')


def harness(lab, _):
    output(lab, 'deny', 'Expected decisions 2/2')
    lab.get_by_label('Fixture').select_option('Long task')
    lab.get_by_label('Maximum turns').select_option('2')
    output(lab, 'max-turns', 'Expected decisions 2/2')


if __name__ == '__main__':
    run([('ai-foundations','aitokens',tokens), ('ai-foundations','aigguf',gguf),
         ('ai-apis','aissee',sse), ('ai-apis','aigateway',gateway),
         ('ai-agents','ailoop',loop), ('ai-agents','aihookmcp',hooks),
         ('ai-systems','aiorch',orchestrate), ('ai-systems','aiharness',harness)], parity)
