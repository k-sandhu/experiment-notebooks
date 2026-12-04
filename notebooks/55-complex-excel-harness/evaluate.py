"""Run the frozen paired workbook comparison. Answers stay in the runner process."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import time

import requests
from openpyxl import load_workbook
import edit_workbook as editor
import generate

ROOT = Path(__file__).resolve().parent
DATA = ROOT / 'data'
OUT = ROOT / 'outputs' / 'eval-balanced'
CALLS = DATA / 'calls'
MODELS = ('gpt-6-luna', 'claude-haiku-5-5')
SEED = 5520261205
MAX_TURNS = 6
HOST = os.environ.get('LANGFUSE_HOST', 'http://localhost:3300').rstrip('/')
AUTH = (os.environ.get('LANGFUSE_PUBLIC_KEY', ''), os.environ.get('LANGFUSE_SECRET_KEY', ''))


def langfuse_running():
    if not all(AUTH):
        return False
    try:
        return requests.get(HOST + '/api/public/health', timeout=2).ok
    except requests.RequestException:
        return False


LANGFUSE_ON = langfuse_running()


def trace_call(cache_key, name, model, request, response, start, end, usage=None, cost_usd=None, session_id=None, error=None):
    if not LANGFUSE_ON:
        return
    def attr(key, value):
        return {'key': key, 'value': {'stringValue': value if isinstance(value, str) else json.dumps(value, default=str)}}
    attrs = [attr('langfuse.observation.type', 'generation'), attr('langfuse.observation.model.name', model),
             attr('langfuse.observation.input', request), attr('langfuse.observation.output', response),
             attr('langfuse.trace.name', '55 ' + name), attr('langfuse.environment', 'notebook'),
             attr('langfuse.trace.metadata.notebook', '55-complex-excel-harness'),
             attr('langfuse.trace.metadata.cache_key', cache_key),
             {'key': 'langfuse.trace.tags', 'value': {'arrayValue': {'values': [{'stringValue': 'nb55'}]}}}]
    if usage:
        attrs.append(attr('langfuse.observation.usage_details', usage))
    if cost_usd is not None:
        attrs.append(attr('langfuse.observation.cost_details', {'total': cost_usd}))
    if session_id:
        attrs.append(attr('langfuse.session.id', '55-complex-excel-harness/' + session_id))
    if error:
        attrs += [attr('langfuse.observation.level', 'ERROR'), attr('langfuse.observation.status_message', str(error))]
    notebook = '55-complex-excel-harness'
    span = {'traceId': hashlib.sha256(f'{notebook}|{cache_key}'.encode()).hexdigest()[:32],
            'spanId': hashlib.sha256(f'{notebook}|{cache_key}|gen|0'.encode()).hexdigest()[:16],
            'name': name, 'kind': 1, 'attributes': attrs,
            'startTimeUnixNano': str(int(start.timestamp() * 1e9)), 'endTimeUnixNano': str(int(end.timestamp() * 1e9))}
    body = {'resourceSpans': [{'resource': {'attributes': [attr('service.name', 'experiment-notebooks')]},
                               'scopeSpans': [{'scope': {'name': notebook}, 'spans': [span]}]}]}
    try:
        requests.post(HOST + '/api/public/otel/v1/traces', json=body, auth=AUTH, timeout=10)
    except requests.RequestException:
        pass


def trace_usage(model, usage):
    if not usage:
        return None
    cached = usage.get('cached_input_tokens', 0) if model == 'gpt-6-luna' else usage.get('cache_read_input_tokens', 0)
    reasoning = usage.get('reasoning_output_tokens', 0) if model == 'gpt-6-luna' else 0
    total_input = usage.get('input_tokens', 0)
    return {'input': max(0, total_input - cached) if model == 'gpt-6-luna' else total_input,
            'output': max(0, usage.get('output_tokens', 0) - reasoning), 'input_cache_read': cached,
            'output_reasoning': reasoning}


def call(model, prompt, episode):
    if model == 'gpt-6-luna':
        args = ['codex', 'exec', '-m', model, '-c', 'model_reasoning_effort="low"', '-c', 'web_search="disabled"',
                '--ephemeral', '-s', 'read-only', '--ignore-user-config', '--disable', 'shell_tool',
                '--disable', 'unified_exec', '--disable', 'apps', '--disable', 'browser_use',
                '--disable', 'computer_use', '--disable', 'multi_agent', '--disable', 'plugins',
                '--disable', 'view_image', '--json', '-']
    else:
        args = ['claude', '-p', '--model', model, '--output-format', 'json', '--no-session-persistence', '--tools', '']
    settings = {'timeout_seconds': 180, 'effort': 'low' if model == 'gpt-6-luna' else 'default',
                'cli_version': '0.160.1' if model == 'gpt-6-luna' else '2.1.332', 'argv': args}
    request = {'model': model, 'prompt': prompt, 'settings': settings}
    key = hashlib.sha256(json.dumps(request, sort_keys=True, ensure_ascii=False, separators=(',', ':')).encode()).hexdigest()
    path = CALLS / (key + '.json')
    if path.exists():
        record = json.loads(path.read_text(encoding='utf-8'))
        if model == 'gpt-6-luna' and not record['response']['error']:
            events = [json.loads(line) for line in record['response']['stdout'].splitlines() if line.strip()]
            messages = [event['item']['text'] for event in events if event.get('type') == 'item.completed'
                        and event.get('item', {}).get('type') == 'agent_message']
            record['response']['text'] = messages[-1] if messages else ''
            try:
                record['response']['parsed_output'] = parse(record['response']['text'])
            except (ValueError, TypeError):
                record['response']['parsed_output'] = None
            path.write_text(json.dumps(record, ensure_ascii=False, indent=2), encoding='utf-8')
        return record
    args = args.copy()
    args[0] = shutil.which(args[0]) or args[0]
    start = datetime.now(timezone.utc)
    tic = time.monotonic()
    try:
        proc = subprocess.run(args, input=prompt, capture_output=True, text=True, encoding='utf-8', errors='replace',
                              cwd=OUT / 'model_workspace', timeout=180)
        stdout, stderr, rc = proc.stdout, proc.stderr, proc.returncode
        error = None if rc == 0 else f'CLI exit {rc}'
    except subprocess.TimeoutExpired as exc:
        stdout, stderr, rc, error = '', str(exc), None, 'timeout'
    end = datetime.now(timezone.utc)
    usage, cost, served, content = None, None, None, stdout
    if model == 'gpt-6-luna' and not error:
        try:
            events = [json.loads(line) for line in stdout.splitlines() if line.strip()]
            items = [event.get('item', {}) for event in events if event.get('type') == 'item.completed']
            event_items = [event.get('item', {}) for event in events if event.get('type') in ('item.started', 'item.completed')]
            if any(item.get('type') not in ('agent_message', 'reasoning') for item in event_items):
                raise ValueError('Unexpected tool event')
            messages = [item.get('text', '') for item in items if item.get('type') == 'agent_message']
            content = messages[-1] if messages else ''
            usage = next((event.get('usage') for event in events if event.get('type') == 'turn.completed'), None)
        except (ValueError, TypeError) as exc:
            error = str(exc)
    elif model != 'gpt-6-luna' and not error:
        try:
            wrapper = json.loads(stdout)
            content = wrapper.get('result', '')
            usage, cost = wrapper.get('usage'), wrapper.get('total_cost_usd')
            served = list(wrapper.get('modelUsage', {}))
            if wrapper.get('is_error'):
                error = 'CLI returned an error'
        except (ValueError, AttributeError):
            error = 'CLI wrapper did not parse'
    try:
        parsed_output = parse(content)
    except (ValueError, TypeError):
        parsed_output = None
    record = {'request': request, 'response': {'stdout': stdout, 'stderr': stderr, 'text': content, 'parsed_output': parsed_output,
              'returncode': rc, 'error': error, 'usage': usage, 'cost_usd': cost, 'served_models': served,
              'elapsed_seconds': time.monotonic() - tic}, 'cache_key': key}
    CALLS.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(record, ensure_ascii=False, indent=2), encoding='utf-8')
    trace_call(key, 'workbook edit', model, request, record['response'], start, end, trace_usage(model, usage), cost, episode, error)
    return record


def parse(text):
    text = text.strip()
    if text.startswith('```'):
        text = re.sub(r'^```(?:json)?\s*|\s*```$', '', text, flags=re.I)
    value = json.loads(text)
    if not isinstance(value, dict):
        raise ValueError('Reply must be a JSON object')
    return value


def snapshot(path):
    book = load_workbook(path)
    overview = editor.describe(path)
    previews = {}
    for sheet in book:
        cells = editor.describe(path, sheet.title, 'A1:J15')
        previews[sheet.title] = [c for c in cells if c['value'] is not None or c['formula'] is not None]
    return {'overview': overview, 'previews': previews}


def episode(model, arm, item):
    case = item['id']
    baseline = OUT / 'inputs' / (case + '.xlsx')
    dest = OUT / 'candidates' / model / arm / (case + '.xlsx')
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.unlink(missing_ok=True)
    instruction = item['instruction']
    plan_schema = '{"sheet":"...","address":"A1","kind":"number or formula","before":null,"after":0}'
    if arm == 'direct':
        prompt = ('Return only one JSON edit plan with exactly these fields: ' + plan_schema +
                  '. before must be the current literal or formula. Use a single cell and no tools.\nInstruction: ' + instruction +
                  '\nWorkbook overview and first 15 rows per sheet: ' + json.dumps(snapshot(baseline), ensure_ascii=False))
    else:
        prompt = ('Return only JSON. You can request {"action":"inspect","sheet":"...","range":"A1:J15"} '
                  '(at most 300 cells) or submit {"action":"apply","plan":' + plan_schema +
                  '}. You have six turns total. An apply is checked for precondition, recalculation errors, and preservation; '
                  'you may retry after a diagnostic. Do not use external tools.\nInstruction: ' + instruction +
                  '\nWorkbook overview: ' + json.dumps(editor.describe(baseline), ensure_ascii=False))
    history, calls, verdict, model_seconds = [], [], None, 0.0
    for turn in range(1 if arm == 'direct' else MAX_TURNS):
        request = prompt + ('\nPrior turns and feedback: ' + json.dumps(history, ensure_ascii=False) if history else '')
        row = call(model, request, f'{SEED}/{model}/{arm}/{case}')
        calls.append(row['cache_key'])
        model_seconds += row['response']['elapsed_seconds']
        try:
            if row['response']['error']:
                raise ValueError(row['response']['error'])
            answer = parse(row['response']['text'])
            if arm == 'structured' and answer.get('action') == 'inspect' and set(answer) == {'action', 'sheet', 'range'}:
                try:
                    result = editor.describe(baseline, answer['sheet'], answer['range'])
                except (ValueError, KeyError, TypeError) as exc:
                    result = {'error': str(exc)}
                history.append({'reply': answer, 'feedback': result})
                continue
            plan = answer if arm == 'direct' else answer.get('plan') if answer.get('action') == 'apply' else None
            if not isinstance(plan, dict) or set(plan) != {'sheet', 'address', 'kind', 'before', 'after'}:
                raise ValueError('Invalid plan schema')
            try:
                if arm == 'structured':
                    editor.apply_plan(baseline, dest, plan)
                else:
                    edit = {'sheet': plan['sheet'], 'address': plan['address'], 'value': plan['after'], 'formula': plan['kind'] == 'formula'}
                    if plan['kind'] not in ('number', 'formula') or not editor.ADDRESS.fullmatch(plan['address']):
                        raise ValueError('Invalid kind or address')
                    with __import__('tempfile').TemporaryDirectory(dir=OUT) as work:
                        generate.engine('apply', {'filename': str(baseline), 'edit': edit, 'output': str(dest)}, Path(work))
                verdict = generate.score(dest, baseline, item)
                history.append({'reply': answer, 'feedback': 'Applied. Independent scoring is withheld.'})
                break
            except (ValueError, KeyError, TypeError, OSError, subprocess.SubprocessError) as exc:
                history.append({'reply': answer, 'feedback': {'error': str(exc)}})
                if arm == 'direct':
                    verdict = {'case': case, 'result': 'wrong', 'failures': ['application rejection: ' + str(exc)]}
                    break
        except (ValueError, TypeError, json.JSONDecodeError) as exc:
            verdict = {'case': case, 'result': 'unreadable', 'failures': [str(exc)]}
            break
    if verdict is None:
        verdict = {'case': case, 'result': 'wrong', 'failures': ['step budget exhausted without valid apply']}
    return {'model': model, 'arm': arm, 'case': case, 'task': item['task'], 'level': item['level'],
            'domain': item['domain'], 'verdict': verdict, 'calls': calls, 'history': history,
            'model_seconds': model_seconds}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--smoke', action='store_true')
    parser.add_argument('--workers', type=int, default=3)
    args = parser.parse_args()
    verification = json.loads((OUT / 'verification.json').read_text(encoding='utf-8'))
    if len(verification) != 30 or not all(v['pass'] for v in verification):
        raise SystemExit('All 30 fixture pairs must pass before model calls')
    items = [generate.workbook_spec(i, level, source, SEED, 'deep') for i, (level, source) in
             enumerate(generate.pick_profiles(DATA / 'source_manifest.jsonl', 30, SEED, True), 1)]
    (OUT / 'model_workspace').mkdir(parents=True, exist_ok=True)
    if args.smoke:
        items = [items[i - 1] for i in (1, 7, 12, 4, 10)]
    jobs = [(model, arm, item) for model in MODELS for arm in ('direct', 'structured') for item in items]
    with ThreadPoolExecutor(max_workers=args.workers) as pool:
        rows = list(pool.map(lambda args: episode(*args), jobs))
    target = DATA / ('eval_smoke.json' if args.smoke else 'eval_runs.json')
    generate.put_json(target, rows)
    from collections import Counter
    print(Counter((r['model'], r['arm'], r['verdict']['result']) for r in rows))


if __name__ == '__main__':
    main()
