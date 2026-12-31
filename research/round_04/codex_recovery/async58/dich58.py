"""Choice-circuit constancy (CCC): node j picks one alternative; an alternative is (f, args), args are constants 0/1 or earlier nodes (repeats allowed).
Question: is node t constant over all choices? By L1 (#0057), a complete-log instance with known theta is exactly a CCC instance.
  karr   : F affine over GF(2): exact affine hull of reachable node vectors (Karr; Mueller-Olm & Seidl precision for affine programs with nondeterminism)
  bounds : F monotone: two passes lo/hi (T4)
  setprop: value-set propagation (sound, local)
  brute  : all choice vectors (independent oracle)"""
import itertools, random, sys, time
from collections import Counter
def ev(f, x):
    k, *p = f
    if k == 'xor': return (p[0] + sum(x)) % 2               # ('xor', c): c xor all args
    if k == 'and': return int(all(x))
    if k == 'or': return int(any(x))
    if k == 'maj': return int(sum(x) * 2 > len(x))
    if k == 'nand': return 1 - int(all(x))
    if k == 'tab': return p[0][tuple(x)]
    raise KeyError(k)
def val(a, y): return a if isinstance(a, int) else y[a[1]]  # arg: 0/1 or ('n', j)
def brute(C):
    out = [set() for _ in C]
    for ch in itertools.product(*[range(len(alts)) for alts in C]):
        y = []
        for j, alts in enumerate(C):
            f, args = alts[ch[j]]; y.append(ev(f, [val(a, y) for a in args]))
        for j in range(len(C)): out[j].add(y[j])
    return out
def setprop(C):
    S = []
    for alts in C:
        s = set()
        for f, args in alts:
            for x in itertools.product(*[[a] if isinstance(a, int) else sorted(S[a[1]]) for a in args]): s.add(ev(f, list(x)))
        S.append(s)
    return S
def bounds(C):
    lo, hi = [], []
    for alts in C:
        lo.append(min(ev(f, [a if isinstance(a, int) else lo[a[1]] for a in args]) for f, args in alts))
        hi.append(max(ev(f, [a if isinstance(a, int) else hi[a[1]] for a in args]) for f, args in alts))
    return [{l} if l == h else {0, 1} for l, h in zip(lo, hi)]
def karr(C):
    """Affine space {b + span(V)} over GF(2) of reachable vectors, vectors as int bitmasks (bit j = node j)."""
    b, V = 0, []                                          # V: reduced basis, dict pivot->vector
    piv = {}
    def add(v):
        for p in sorted(piv, reverse=True):
            if v >> p & 1: v ^= piv[p]
        if v: piv[v.bit_length()-1] = v
    def lin(f, args, v):                                  # linear part of the alternative applied to a direction v
        return sum((v >> a[1]) & 1 for a in args if not isinstance(a, int)) % 2
    def aff(f, args, pt):
        return ev(f, [a if isinstance(a, int) else (pt >> a[1]) & 1 for a in args])
    for j, alts in enumerate(C):
        g0 = aff(*alts[0], b); old = list(piv.values()); piv.clear()
        for v in old:
            for f, args in alts: add(v | (lin(f, args, v) << j))
        for f, args in alts[1:]:
            if aff(f, args, b) != g0: add(1 << j)
        b |= g0 << j
    vec = list(piv.values())
    return [{(b >> j) & 1} if not any((v >> j) & 1 for v in vec) else {0, 1} for j in range(len(C))]
def rand_circuit(R, n, fams, alts=(1, 3), fanin=2, dup=.3, const=.3):
    C = []
    for j in range(n):
        A = []
        for _ in range(R.randint(*alts)):
            f = R.choice(fams); k = R.randint(1, fanin) if f[0] in ('xor', 'and', 'or') else (3 if f[0] == 'maj' else 2)
            args = []
            for _ in range(k):
                if j == 0 or R.random() < const: args.append(R.randint(0, 1))
                elif args and R.random() < dup and not isinstance(args[-1], int): args.append(args[-1])
                else: args.append(('n', R.randrange(max(0, j-4), j)))
            A.append((f, args))
        C.append(A)
    return C
FAM = dict(affine=[('xor', 0), ('xor', 1)], monotone=[('and',), ('or',), ('maj',)], andor_xor=[('and',), ('xor', 0)], maj_xor=[('maj',), ('xor', 0)], nand=[('nand',)])
if __name__ == '__main__':
    R = random.Random(sys.argv[1]); T = float(sys.argv[2]); C_ = Counter(); t0 = time.time()
    while time.time()-t0 < T:
        fam = R.choice(list(FAM)); C = rand_circuit(R, R.randint(3, 11), FAM[fam]); B = brute(C); S = setprop(C)
        C_[fam, 'nodes'] += len(C); C_[fam, 'setprop uniqueness wrong'] += sum((len(a) == 1) != (len(b) == 1) for a, b in zip(S, B))
        if fam == 'affine': K = karr(C); C_[fam, 'karr wrong'] += sum(a != b for a, b in zip(K, B))
        if fam == 'monotone': M = bounds(C); C_[fam, 'bounds wrong'] += sum((len(a) == 1) != (len(b) == 1) for a, b in zip(M, B))
        if fam in ('andor_xor', 'maj_xor', 'nand'): K = karr(C) if fam != 'nand' else None; M = bounds(C)
    print(sys.argv[1], {f'{k[0]}: {k[1]}': v for k, v in sorted(C_.items())})
