"""POST HOC (after lock, asked by Codex round 2): fixed-delay baseline with every delay 0..delta on the confirmation cases; best delay chosen with hindsight."""
import sys, random, json
from collections import defaultdict
from exp56 import *
c, seed = sys.argv[1], sys.argv[2]; R = random.Random(f'{seed}/{c}'); T = defaultdict(lambda: [0, 0, 0, 0]); d = C[c].get('delta', 3)
for _ in range(40):
    I, t = generate(R, **C[c]); Y = {l['var']: l['y'] for l in I['latches']}
    for m in list(range(d+1))+['ours']:
        a = assume(I, m) if m != 'ours' else S.certify(I)[0]; q = T[m]
        q[0] += sum(a[v] is not None for v in Y); q[1] += sum(a[v] is not None and a[v] != t['cf'][v] for v in Y); q[2] += sum(a[v] == t['cf'][v] != Y[v] for v in Y); q[3] += sum(t['cf'][v] != Y[v] for v in Y)
print(json.dumps([c, seed, {str(k): v for k, v in T.items()}]))
