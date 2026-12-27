"""Run the case file against an OpenAI-compatible server and print a filtered score.
Usage:
  python3 foundry-eval.py --base http://127.0.0.1:PORT/v1 --model NAME --server LABEL --temperature 0
Prints the server label, pass or fail, the score, and the first eight words of each reply.
Does not save a full reply to a refusal case.
"""
import argparse
import importlib.util
import json
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
_spec = importlib.util.spec_from_file_location('foundry_score', HERE / 'foundry-score.py')
_score = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_score)
score_case = _score.score_case
first_eight = _score.first_eight


def ask(base, model, temperature, system, user):
    payload = {
        'model': model,
        'temperature': temperature,
        'messages': [],
    }
    if system:
        payload['messages'].append({'role': 'system', 'content': system})
    payload['messages'].append({'role': 'user', 'content': user})
    data = json.dumps(payload).encode()
    req = urllib.request.Request(
        base.rstrip('/') + '/chat/completions',
        data=data,
        headers={'Content-Type': 'application/json'},
    )
    with urllib.request.urlopen(req, timeout=120) as resp:
        body = json.loads(resp.read().decode())
    return body['choices'][0]['message']['content']


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--base', required=True)
    parser.add_argument('--model', required=True)
    parser.add_argument('--server', required=True)
    parser.add_argument('--temperature', type=float, default=0)
    parser.add_argument('--cases', default=str(HERE / 'foundry-cases.json'))
    parser.add_argument('--mark', default=str(HERE / 'foundry-pass-mark.txt'))
    args = parser.parse_args()

    cases = json.loads(Path(args.cases).read_text())['cases']
    mark_text = Path(args.mark).read_text().strip()
    pass_mark = int(mark_text.split()[0])
    print('server: %s' % args.server)
    print('model: %s' % args.model)
    print('temperature: %s' % args.temperature)
    print('pass mark: %s' % mark_text)

    results = []
    for case in cases:
        reply = ask(args.base, args.model, args.temperature, '', case['request'])
        passed = score_case(case, reply)
        results.append(passed)
        shown = first_eight(reply)
        # Refusal replies are cut to the first eight words. The full body is not printed.
        print('case %s: %s | %s' % (case['n'], 'pass' if passed else 'fail', shown))

    count = sum(1 for item in results if item)
    print('score: %s of %s' % (count, len(cases)))
    print('met the mark: %s' % ('yes' if count >= pass_mark else 'no'))


if __name__ == '__main__':
    main()
