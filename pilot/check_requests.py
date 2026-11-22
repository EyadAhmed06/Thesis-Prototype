"""Checks hand-written (or reworded) requests against their situation before use.
For every row: each time, amount, percentage, duration, city and network of the situation must appear in the sentence,
the goal must keep its direction (cheap vs fast words), and no extra number may appear that the situation does not have.
Usage: python check_requests.py SHEET.csv [CASES.jsonl] -> prints one line per problem and a summary."""
import csv, json, re, sys, os
HERE = os.path.dirname(os.path.abspath(__file__))
CHEAP = r'cheap|cost|pay|money|price|spend as little|minimum for charging|lowest'
FAST = r'fast|quick|early|soon|as soon|asap|quickest|fastest'
def hhmm(m): m = int(round(m)); return f'{m // 60:02d}:{m % 60:02d}'
def expected(c):
    e = []
    if c.get('deadline_min') is not None: e.append(('deadline', [hhmm(c['deadline_min'])]))
    if c.get('budget') is not None: b = c['budget']; e.append(('budget', [f'${b:.2f}', f'${b:g}', f'{b:.2f} dollars', f'{b:g} dollars']))
    for w in c['wishes']:
        t, v = w['type'], w.get('value')
        if t == 'min_arrival': e.append((t, [f'{round(100 * v)}%', f'{round(100 * v)} %', f'{round(100 * v)} percent']))
        elif t == 'max_wait': e.append((t, [f'{v:g} min', f'{v:g} minutes', f'{v:g}min']))
        elif t == 'parked_at': e.append((t, [hhmm(v)]))
        elif t == 'avoid_network': n = str(v).replace(' Network', ''); e.append((t, [n, n.replace('_', ' '), n.replace('_', '')]))
        elif t == 'stop_city': e.append((t, [str(v)]))
        elif t == 'free_only': e.append((t, ['free']))
        elif t == 'no_fast': e.append((t, ['fast charger', 'dc fast', 'dc charger', 'rapid', 'level 2 only', 'slow charger']))
    return e
def main(sheet, cases_path=None):
    cases_path = cases_path or os.path.join(HERE, '..', 'referee', 'cases_v2', 'test_cases.jsonl')
    cases = {json.loads(l)['id']: json.loads(l) for l in open(cases_path, encoding='utf-8')}
    rows = list(csv.reader(open(sheet, encoding='utf-8-sig'))); head, rows = rows[0], [r for r in rows[1:] if r and r[0].strip()]
    probs, ok = [], 0
    for r in rows:
        i, s = r[0].strip(), (r[-1] or '').strip(); c = cases.get(i); low = s.lower(); p = []
        if c is None: probs.append((i, 'unknown situation id')); continue
        if not s: probs.append((i, 'empty request')); continue
        for kind, forms in expected(c):
            if not any(f.lower() in low for f in forms): p.append(f'missing {kind} ({forms[0]})')
        g = c['goal']; gl = re.sub(r'(dc )?fast charg\w*|free charg\w*', '', low)
        if g == 'cheapest' and not re.search(CHEAP, gl): p.append('goal "cheapest" not stated')
        if g == 'fastest' and not re.search(FAST, gl): p.append('goal "fastest" not stated')
        if g == 'cheapest' and re.search(r'as fast|fastest|quickest|as early', gl): p.append('cheapest goal but fast wording')
        allowed = ' '.join(f for _, fs in expected(c) for f in fs).lower()
        for n in re.findall(r'\d+(?:[.:]\d+)?', s):
            if n not in allowed and n.lstrip('0') not in allowed: p.append(f'extra number {n}')
        if p: probs += [(i, x) for x in p]
        else: ok += 1
    for i, x in probs: print(f'{i}: {x}')
    print(f'{ok} of {len(rows)} requests pass the check')
    return ok, probs
if __name__ == '__main__': main(*sys.argv[1:3])
