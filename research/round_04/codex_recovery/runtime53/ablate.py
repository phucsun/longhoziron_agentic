"""Offline component ablation on development seeds, and once on the locked offline seed 5305302. Same decision core as the runtime."""
import sys, json
from collections import defaultdict
from functools import partial
from bridge import *
from env53 import *
def history_off(ev, s=None): return three_way(ev)
def forced(ev, s=None):
    try: return unified(ev, s)
    except Unknown: return owner(ev)
U = lambda **k: partial(unified, **k)
ARMS = dict(METHODS, **{'-history/provenance(=3way)': history_off, '-predicate conflict': U(predicates=False),
    '-recomputation(=semantic)': U(recompute=False), '-identifiability(first world)': U(consensus=False),
    '-query': U(query=False), '-action projection': U(project=False), '-ambiguous attribution': U(attribute=False),
    '-abstention(fallback owner)': forced})
def main(seed, n):
    C = generate(seed, n); T = {}
    for name, rule in list(ARMS.items())+[('-version guard', unified)]:
        rows = [simulate(c, rule, guard=name != '-version guard') for c in C]
        t = T[name] = defaultdict(lambda: [0, 0, 0, 0, 0])
        for r in rows:
            for g in (r['group'], 'LOCKED8' if r['group'] in LOCKED else 'SECONDARY2'):
                for j, v in enumerate((r['success'], r['harm'], not r['abstain'] and not r['exact'], r['abstain'], r['reads'])): t[g][j] += v
    json.dump(T, open(f'ablation_dev{seed}.json', 'w'), indent=1)
    cols = ['LOCKED8', 'endogenous', 'controller', 'missing_provenance', 'race', 'predicate', 'composed']
    print(f'dev seed {seed}, n={n}/stratum; cells success|harm|wrong commit|abstain|reads'); print('arm'.ljust(30), *(c[:13].ljust(21) for c in cols))
    for k, t in T.items(): print(k.ljust(30), *('|'.join(map(str, t[c])).ljust(21) for c in cols))
    ch = sum(simulate(c, unified)['changed_response'] for c in C if c['group'] == 'endogenous'); print('endogenous cases whose response must change:', ch, '/', n)
if __name__ == '__main__': main(int(sys.argv[1]), int(sys.argv[2]))
