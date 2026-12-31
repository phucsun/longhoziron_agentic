"""Corrected #0052 table. Reads the locked #0052 files, writes nothing there. No policy is re-tuned:
- decisions of the eight arms are the recorded ones;
- `owner` is recomputed with the #0023/#0050 last-writer definition (the recorded arm is kept as owner_recorded);
  the same correction is applied to the ownership step of `owner_dependency`;
- success requires execution; the old count is kept as state_correct_incl_abstain."""
import json, math
from pathlib import Path
B = Path(__file__).resolve().parents[1]/'unified52_final'; R = lambda n: [json.loads(l) for l in (B/n).read_text().splitlines()]
I, T, D = R('inputs.jsonl'), {o['case']: o for o in R('oracle.jsonl')}, {(d['case'], d['method']): d for d in R('decisions.jsonl')}
def owner(o):
    later = set()
    for e in o['events']: later |= set(e.get('write', {})) | set(e.get('observed_delta', {})) | ({e['output']} if 'output' in e else set())
    return {k: v for k, v in o['base'].items() if o['agent_post'][k] != v and k not in later and o['current'][k] != v}
def dep(o):   # corrected ownership, same cascade as recorded
    p = owner(o)
    if any(e['kind'] in ('endogenous', 'controller', 'unknown', 'conditional_literal') for e in o['events']) and o['current']['y'] != o['base']['y']: p['y'] = o['base']['y']
    return p
def judge(o, p):
    t = T[o['case']]; f = dict(o['current'], **(p or {}))
    if p is not None and o['reconcile_after_patch']: f['y'] = min(4, t['slope']*f['x']+t['shock'])
    ok = f == t['target']; return dict(state=ok, success=p is not None and ok, wrong=p is not None and not ok, abstain=p is None,
        harm_fields=sum(o['current'][k] == t['target'][k] != f[k] for k in f), harm_cases=any(o['current'][k] == t['target'][k] != f[k] for k in f))
M = ['original', 'checked', 'three_way', 'owner', 'owner_dependency', 'direct24', 'semantic51', 'unified']; out = {}; per = {}
for m in M+['owner_recorded', 'owner_dependency_recorded']:
    q = [judge(o, owner(o) if m == 'owner' else dep(o) if m == 'owner_dependency' else D[o['case'], m.replace('_recorded', '')]['patch']) for o in I]
    per[m] = q; out[m] = {k: sum(x[k] for x in q) for k in q[0]}; out[m]['coverage'] = 80-out[m]['abstain']
    out[m]['by'] = {g: sum(x['success'] for x, o in zip(q, I) if T[o['case']]['group'] == g) for g in dict.fromkeys(T[o['case']]['group'] for o in I)}
print('arm success wrong abstain coverage harm_cases harm_fields | old exact');
for m, v in out.items(): print(m, v['success'], v['wrong'], v['abstain'], v['coverage'], v['harm_cases'], v['harm_fields'], '|', v['state'], v['by'])
for b in ('semantic51', 'owner'):
    w = [T[o['case']]['group'] for o, x, y in zip(I, per['unified'], per[b]) if x['success'] and not y['success']]; l = [T[o['case']]['group'] for o, x, y in zip(I, per['unified'], per[b]) if y['success'] and not x['success']]
    print('unified vs', b, 'wins', {g: w.count(g) for g in set(w)}, 'losses', {g: l.count(g) for g in set(l)})
Path(__file__).with_name('rescore52.json').write_text(json.dumps(out, indent=1))
