#!/usr/bin/env python3
"""Summary of a bot run: mode by strategy, with wins, endings, errors and movement.

  python analyze_battery.py res.json [res2.json ...] [--metric appr]

Fields expected from the bot: cfg.grp, cfg.strat, end.t, res.score, res.won, errs, pageerrs, nanAt,
log (list of turns; --metric is the log field to measure), agN (number of decisions).
"""
import argparse, collections, json, statistics as st

ap = argparse.ArgumentParser()
ap.add_argument('files', nargs='+')
ap.add_argument('--metric', default='appr', help='log field to measure (approval, a resource)')
a = ap.parse_args()
R = [r for f in a.files for r in json.load(open(f, encoding='utf-8'))]


def mean(v):
    return round(st.mean(v), 1) if v else '-'


bad = [r for r in R if r.get('errs') or r.get('pageerrs')]
print(f"Matches: {len(R)} | with errors: {len(bad)} | NaN: {sum(1 for r in R if r.get('nanAt'))}")
for r in bad[:10]:
    print('  ERROR', r['cfg'], (r.get('errs') or [])[:1], (r.get('pageerrs') or [])[:1])

for grp in sorted({r['cfg'].get('grp', 'all') for r in R}):
    g = [r for r in R if r['cfg'].get('grp', 'all') == grp]
    print(f'\n===== {grp} ({len(g)})')
    for s in sorted({r['cfg'].get('strat', '-') for r in g}):
        h = [r for r in g if r['cfg'].get('strat', '-') == s]
        won = [bool((r.get('res') or {}).get('won')) for r in h if r.get('res')]
        sc = [(r.get('res') or {}).get('score') for r in h]
        sc = [x for x in sc if isinstance(x, (int, float))]
        rng, sw, dec = [], [], []
        for r in h:
            v = [row[a.metric] for row in r.get('log') or [] if isinstance(row.get(a.metric), (int, float))]
            if len(v) > 1:
                rng.append(max(v) - min(v))
                sw.append(st.mean(abs(v[i] - v[i - 1]) for i in range(1, len(v))))
            if r.get('log'):
                dec.append(r.get('agN', 0) / len(r['log']))
        ends = collections.Counter((r.get('end') or {}).get('t', '(not finished)') for r in h)
        print(f"  {s:9} n={len(h):3} wins={sum(won)}/{len(won)} median score={int(st.median(sc)) if sc else '-'} "
              f"decisions/turn={mean(dec)} range {a.metric}={mean(rng)} swing/turn={mean(sw)}")
        print('            endings:', dict(ends.most_common(6)))
