"""Score E1/E2 against PROTOCOL61 criteria (written after lock, before reading results; criteria unchanged)."""
import json, glob, statistics as st, sys
from math import comb
def sign_p(w, l):
    n = w + l
    if n == 0: return None
    k = min(w, l); return min(1.0, 2 * sum(comb(n, i) for i in range(k + 1)) / 2 ** n)
def q(xs):
    xs = sorted(xs); m = len(xs)
    return (round(xs[m // 4], 4), round(st.median(xs), 4), round(xs[(3 * m) // 4], 4)) if xs else None
R = [json.loads(l) for f in sorted(glob.glob('conf/e1.*.jsonl') + glob.glob('conf/e1n40.*.jsonl')) for l in open(f)]
print('E1 instances', len(R), 'max method time', round(max(max(r['ihs_t'], r['enum_t'], r['greedy_t']) for r in R), 1))
for n in (20, 40):
    X = [r for r in R if r['n'] == n]; both = [r for r in X if r['ihs_done'] and r['enum_done']]
    print(f'n={n} N={len(X)} seeds={sorted(set(r["seed"] for r in X))}')
    print('  P1 both done', len(both), 'mismatch', sum(r['ihs'] != r['enum'] for r in both))
    print('  P2 done rate ihs', sum(r['ihs_done'] for r in X), 'enum', sum(r['enum_done'] for r in X), 'greedy', sum(r['greedy_done'] for r in X))
    dec = [r for r in X if r['ihs_done']]
    print('  undecidable', sum(r['ihs'] == -1 for r in dec), '/', len(dec), ' |S*| dist', {k: sum(r['ihs'] == k for r in dec) for k in sorted(set(r['ihs'] for r in dec))})
    g = [r for r in dec if r['ihs'] >= 0 and r['greedy_done'] and r['greedy'] is not None and r['greedy'] >= 0]
    print('  greedy > opt', sum(r['greedy'] > r['ihs'] for r in g), '/', len(g))
    B = [r for r in both if r['ihs'] >= 2]
    if B:
        w = sum(r['ihs_t'] < r['enum_t'] for r in B); l = sum(r['ihs_t'] > r['enum_t'] for r in B)
        print('  P3 |S*|>=2 both done', len(B), 'IQR ihs', q([r['ihs_t'] for r in B]), 'enum', q([r['enum_t'] for r in B]), 'ihs faster', w, 'slower', l, 'sign p', sign_p(w, l))
    T = [r for r in X if r['ihs_done'] and not r['enum_done']]
    if T: print('  ihs done & enum timeout', len(T), 'their |S*|', sorted(r['ihs'] for r in T))
E2 = [json.loads(l) for f in sorted(glob.glob('conf/e2.*.jsonl')) for l in open(f)]
if E2:
    print('E2 instances', len(E2))
    for n in (30, 60):
        X = [r for r in E2 if r['n'] == n]; both = [r for r in X if r['sat_done'] and r['scr_done']]
        w = sum(r['scr_t'] < r['sat_t'] for r in both); l = sum(r['scr_t'] > r['sat_t'] for r in both)
        print(f'n={n} N={len(X)} Q1 agree', sum(r['agree'] for r in both), '/', len(both), 'timeouts sat', sum(not r['sat_done'] for r in X), 'scr', sum(not r['scr_done'] for r in X))
        print('  Q2 IQR scr', q([r['scr_t'] for r in both]), 'sat', q([r['sat_t'] for r in both]), 'scr faster', w, 'slower', l, 'sign p', sign_p(w, l), 'identified mean', round(st.mean(r['identified'] for r in X if r['identified'] is not None), 1))
