"""Exploratory: effect of ONE extra log entry on k_c. value-log(h): observe factual value of hidden h.
prov-log(h): reveal the read choice of h (fix its alternative in both runs). Claim: prov never increases k_c; value can."""
import random, sys, os
from collections import Counter
H = os.path.dirname(os.path.abspath(__file__))
for d in ('async58', 'async59'): sys.path.insert(0, os.path.join(H, '..', d))
from dich58 import rand_circuit, FAM, karr, bounds
from hid58 import intervene, run, brute
from hid59 import sep2
R = random.Random(sys.argv[1]); C_ = Counter()
for it in range(int(sys.argv[2])):
    fam = R.choice(['affine', 'monotone']); n = R.randint(4, 10); inner = karr if fam == 'affine' else bounds
    C = rand_circuit(R, n, FAM[fam], alts=(1, 3), dup=.3); Cp = intervene(R, C); ch = [R.randrange(len(a)) for a in C]; y = run(C, ch)
    obs = {j: y[j] for j in range(n) if R.random() < .35}
    k0 = sep2(C, Cp, obs, inner)[1]
    hid = [j for j in range(n) if j not in obs]
    if not hid: continue
    h = R.choice(hid)
    kv = sep2(C, Cp, {**obs, h: y[h]}, inner)[1]
    Cq = [[a[ch[j]]] if j == h else a for j, a in enumerate(C)]; Cpq = [[a[ch[j]]] if j == h else a for j, a in enumerate(Cp)]
    kp = sep2(Cq, Cpq, obs, inner)[1]
    B0 = sum(len(b) == 1 for b in brute(C, Cp, obs)[0]); Bv = sum(len(b) == 1 for b in brute(C, Cp, {**obs, h: y[h]})[0]); Bp = sum(len(b) == 1 for b in brute(Cq, Cpq, obs)[0])
    C_['trials'] += 1
    C_['value: k_c up'] += kv > k0; C_['value: k_c down'] += kv < k0
    C_['prov: k_c up'] += kp > k0; C_['prov: k_c down'] += kp < k0
    C_['value: identified down'] += Bv < B0; C_['prov: identified down'] += Bp < B0
    C_['value: k_c up & identified up'] += kv > k0 and Bv > B0
print(sys.argv[1], dict(C_))
