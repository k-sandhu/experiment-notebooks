"""Summarize saved evaluation episodes without making model calls."""
from collections import Counter, defaultdict
from math import comb
from pathlib import Path
import csv
import json

ROOT = Path(__file__).resolve().parent
DATA = ROOT / 'data'


def save_csv(path, rows):
    with path.open('w', encoding='utf-8', newline='') as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def failure_category(row, expected):
    if row['verdict']['result'] == 'pass':
        return 'pass'
    if row['verdict']['result'] == 'unreadable':
        return 'unreadable'
    message = ' '.join(row['verdict']['failures']).lower()
    if 'step budget' in message:
        return 'step budget exhausted'
    if 'application rejection' in message or 'precondition' in message:
        return 'application rejection'
    reply = row['history'][-1]['reply'] if row['history'] else {}
    plan = reply.get('plan', reply)
    if isinstance(plan, dict) and (plan.get('sheet'), plan.get('address')) != (expected['sheet'], expected['address']):
        return 'wrong target sheet or cell'
    if 'override' in message or 'must remain a formula' in message:
        return 'changed-input probe or formula failure'
    if 'feature' in message or 'out-of-scope' in message or 'changed' in message:
        return 'preservation failure'
    return 'wrong value or formula'


def main():
    rows = json.loads((DATA / 'eval_runs.json').read_text(encoding='utf-8'))
    groups = defaultdict(list)
    for row in rows:
        groups[row['model'], row['arm']].append(row)
    assert len(rows) == 120 and len(groups) == 4
    assert all(len(group) == 30 and len({r['case'] for r in group}) == 30 for group in groups.values())
    summary = []
    for (model, arm), group in sorted(groups.items()):
        counts = Counter(r['verdict']['result'] for r in group)
        readable = len(group) - counts['unreadable']
        summary.append({'model': model, 'arm': arm, 'n': len(group), 'pass': counts['pass'],
                        'wrong': counts['wrong'], 'unreadable': counts['unreadable'],
                        'pass_rate': counts['pass'] / len(group),
                        'readable_pass_rate': counts['pass'] / readable if readable else None,
                        'calls': sum(len(r['calls']) for r in group),
                        'mean_model_seconds': sum(r['model_seconds'] for r in group) / len(group)})
    paired = []
    for model in sorted({r['model'] for r in rows}):
        direct = {r['case']: r for r in groups[model, 'direct']}
        structured = {r['case']: r for r in groups[model, 'structured']}
        assert direct.keys() == structured.keys()
        both = only_structured = only_direct = neither = 0
        for case in direct:
            a = direct[case]['verdict']['result'] == 'pass'
            b = structured[case]['verdict']['result'] == 'pass'
            both += a and b
            only_structured += b and not a
            only_direct += a and not b
            neither += not a and not b
        discordant = only_structured + only_direct
        p = min(1, 2 * sum(comb(discordant, i) for i in range(min(only_structured, only_direct) + 1)) / 2**discordant) if discordant else 1
        paired.append({'model': model, 'n': len(direct), 'both_pass': both, 'structured_only': only_structured,
                       'direct_only': only_direct, 'neither': neither,
                       'difference_percentage_points': 100 * (only_structured - only_direct) / len(direct),
                       'exact_mcnemar_p': p})
    save_csv(DATA / 'eval_summary.csv', summary)
    save_csv(DATA / 'eval_paired.csv', paired)
    breakdown = []
    for field in ('task', 'level'):
        for model, arm in sorted(groups):
            for value in sorted({r[field] for r in groups[model, arm]}):
                group = [r for r in groups[model, arm] if r[field] == value]
                counts = Counter(r['verdict']['result'] for r in group)
                breakdown.append({'group': field, 'value': value, 'model': model, 'arm': arm,
                                  'n': len(group), 'pass': counts['pass'], 'wrong': counts['wrong'],
                                  'unreadable': counts['unreadable']})
    save_csv(DATA / 'eval_breakdown.csv', breakdown)
    verification = {r['id']: r for r in json.loads((DATA / 'eval_verification.json').read_text(encoding='utf-8'))}
    categories = Counter((r['model'], r['arm'], failure_category(r, verification[r['case']]['edit'])) for r in rows)
    save_csv(DATA / 'eval_failure_categories.csv', [
        {'model': model, 'arm': arm, 'category': category, 'count': count}
        for (model, arm, category), count in sorted(categories.items())])
    tasks = {r['id']: r for r in json.loads((DATA / 'eval_tasks.json').read_text(encoding='utf-8'))}
    examples = []
    # Keep every case available for a traceable selection in the narrative.
    for case in sorted(tasks):
        examples.append({'case': case, 'task': tasks[case], 'expected_edit': verification[case]['edit'],
                         'expected_outputs': verification[case]['answer_outputs'],
                         'episodes': [r for r in rows if r['case'] == case]})
    (DATA / 'eval_worked_examples.json').write_text(json.dumps(examples, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(json.dumps({'summary': summary, 'paired': paired}, indent=2))


if __name__ == '__main__':
    main()
