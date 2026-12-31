"""#0062 strategic review, EXPLORATORY (not a locked protocol). Logging regimes vs (structural complexity k_c, information).
R0: nothing logged. Rc: random partial value log. Rb: Rc + factual values of every statically choice-bearing latch
(alternatives differ for some parent values) logged at write time. Ra: Rc + the read choice itself (provenance) of every
choice-bearing latch. Information = fraction of cf latches identified (brute). Complexity = k_c (Theorem S')."""
import itertools, random, sys, os
from collections import Counter
H = os.path.dirname(os.path.abspath(__file__))
for d in ('async58', 'async59'): sys.path.insert(0, os.path.join(H, '..', d))
from dich58 import rand_circuit, FAM, ev
from hid58 import brute, intervene, run
from hid59 import sep2, is_choice
from dich58 import karr, bounds
def static_choice(alts):
    return is_choice(alts, [{0, 1}] * 64) if len(alts) > 1 else False
R = random.Random(sys.argv[1]); C_ = Counter()
for it in range(int(sys.argv[2])):
    fam = R.choice(['affine', 'monotone']); n = R.randint(4, 9)
    C = rand_circuit(R, n, FAM[fam], alts=(1, 3), dup=.3); Cp = intervene(R, C); inner = karr if fam == 'affine' else bounds
    ch = [R.randrange(len(a)) for a in C]; y = run(C, ch)
    base = {j: y[j] for j in range(n) if R.random() < .4}
    cb = [j for j in range(n) if static_choice(C[j])]
    regs = {'R0': ({}, C, Cp), 'Rc': (base, C, Cp), 'Rb': ({**base, **{j: y[j] for j in cb}}, C, Cp)}
    Ca = [[a[ch[j]]] if j in cb else a for j, a in enumerate(C)]; Cpa = [[a[ch[j]]] if j in cb else a for j, a in enumerate(Cp)]
    regs['Ra'] = (base, Ca, Cpa)                       # provenance: the chosen alternative is known
    for nm, (obs, CC, CCp) in regs.items():
        B, nw = brute(CC, CCp, obs); S, k, w = sep2(CC, CCp, obs, inner)
        C_[nm, 'nodes'] += n; C_[nm, 'identified'] += sum(len(b) == 1 for b in B); C_[nm, 'k_c'] += k
        C_[nm, 'k_c>0 inst'] += k > 0; C_[nm, 'wrong'] += sum(a != b for a, b in zip(S, B)); C_[nm, 'logged'] += len(obs) + (len(cb) if nm == 'Ra' else 0)
for nm in ('R0', 'Rc', 'Rb', 'Ra'):
    print(sys.argv[1], nm, {k[1]: v for k, v in C_.items() if k[0] == nm})
