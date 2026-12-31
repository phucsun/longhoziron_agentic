import sys, random, itertools
sys.path.insert(0, '.')
from dich58 import rand_circuit, FAM, karr, bounds
from hid58 import brute, sep, intervene, run, cbrute
R = random.Random(sys.argv[1]); bad = n = 0; ex = 0
for it in range(4000):
    fam = R.choice(['affine', 'monotone', 'nand']); C = rand_circuit(R, R.randint(2, 9), FAM[fam], alts=(1, 4), fanin=3, dup=.6, const=.15)
    Cp = intervene(R, C, .5); y = run(C, [R.randrange(len(a)) for a in C])
    obs = {j: y[j] for j in range(len(C)) if R.random() < .5}
    if R.random() < .2 and obs: j = R.choice(list(obs)); obs[j] ^= 1   # possibly inconsistent log
    B, nw = brute(C, Cp, obs); S, k, w = sep(C, Cp, obs, cbrute)
    n += len(C); bad += sum(a != b for a, b in zip(S, B)); ex += (nw == 0) != (w == 0)
print(sys.argv[1], 'nodes', n, 'set mismatch', bad, 'emptiness mismatch', ex)
