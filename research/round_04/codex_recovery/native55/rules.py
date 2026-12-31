"""Intent writes (ReplicaSet.spec.replicas) that change the value. Why do 0.1% disagree, and what does each precedent rule do, in time order?
Prior writes by the same controller on any object of ANOTHER family count as precedent. #0054 rule: one conflict on any input disqualifies the mechanism."""
import json, re, sys
from collections import defaultdict, Counter
R = [json.loads(l) for l in open(sys.argv[1])]; J = json.dumps; fam = lambda n: re.sub(r'^t-', '', re.sub(r'-\d{3}.*$', '', n))
for m, lab in (('dPr', 'ReplicaSet.spec.replicas'), ('dSd', 'Deployment.status'), ('rSr', 'ReplicaSet.status')):
    W = [r for r in R if r['m'] == m and r['y'] != r['y0']]; key = lambda r: J([r['own'], r['dep'], r['depst'] if m != 'dSd' else 0, r['sib']])
    G = defaultdict(Counter); H = defaultdict(set); past = defaultdict(set)
    for r in W: G[key(r)][J(r['y'])] += 1
    if m == 'dPr':
        prev = {}; why = Counter(); hist = defaultdict(list)
        for r in R:
            h = hist[r['uid']]
            if not h or h[-1] != r['dep'][0]: h.append(r['dep'][0])
            if r['m'] == m and r['y'] != r['y0'] and J(r['y']) != G[key(r)].most_common(1)[0][0]: why['equals an EARLIER desired replica count' if r['y'][0] in h[:-1] else 'equals the current desired count' if r['y'][0] == r['dep'][0] else 'other'] += 1
        eq = sum(r['y'][0] == r['dep'][0] for r in W); print('minority intent writes:', dict(why), f"| formula y = desired replicas: right {eq}/{len(W)}")
    torn = None; S = Counter(); seen = defaultdict(lambda: defaultdict(Counter))
    for i, r in enumerate(W):
        k, y, f = key(r), J(r['y']), fam(r['name']); c = sum((h for g, h in seen[k].items() if g != f), Counter()); n = sum(c.values())
        rules = dict(strict_mechanism=n and torn is None and len(c) == 1, unanimous_input=n and len(c) == 1, unanimous_5=n >= 5 and len(c) == 1, majority_95pct_n20=n >= 20 and max(c.values())/n >= .95)
        for a, b in rules.items(): S[a] += bool(b); S[a, 'bad'] += bool(b) and c.most_common(1)[0][0] != y
        if torn is None and sum(seen[k].values(), Counter()) and y not in sum(seen[k].values(), Counter()): torn = i
        seen[k][f][y] += 1
    print(lab, 'changing writes', len(W), 'first conflict at write', torn); [print(f"   {a:20} usable {S[a]} ({100*S[a]/len(W):.1f}%), wrong {S[a,'bad']} ({100*S[a,'bad']/max(S[a],1):.2f}%)") for a in rules]
