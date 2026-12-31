"""Embed Theorem H into the asynchronous semantics of SPEC_ORACLE (single writer per variable, latch value 0 before its
slot, delta=1), and check with Codex's independent oracle (oracle59c.py, turn 3). Only change to the oracle: apply_fixed
extended with n-ary or/and/xor (done here by monkeypatching; the enumeration code is untouched).
G-M: F={copy,OR,AND} (monotone). G-L: F={copy,NOT,XOR} (affine). Claim: oracle(e) == {1} iff formula UNSAT."""
import itertools, random, sys, importlib.util, os
spec = importlib.util.spec_from_file_location('o', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'oracle59c.py'))
O = importlib.util.module_from_spec(spec); spec.loader.exec_module(O)
def apply_fixed(op, args):
    a = [int(x) for x in args]
    if op == 'copy': assert len(a) == 1; return a[0]
    if op == 'not': assert len(a) == 1; return 1 - a[0]
    if op == 'or': return int(any(a))
    if op == 'and': return int(all(a))
    if op == 'xor': return sum(a) % 2
    raise ValueError(op)
O.apply_fixed = apply_fixed
class B:
    def __init__(s): s.ev = []; s.obs = {}; s.slot = 0; s.n = 0
    def write(s, var, val, who='ext'): s.slot += 1; s.ev.append(dict(type='write', slot=s.slot, var=var, value=val, who=who))
    def latch(s, op, reads, obs=None):
        s.slot += 1; s.n += 1; lid = f'l{s.n}'
        s.ev.append(dict(type='latch', slot=s.slot, id=lid, target=lid, op=op, reads=list(reads)))
        if obs is not None: s.obs[lid] = obs
        return lid
    def pad(s, k=2):
        for _ in range(k): s.np = getattr(s, 'np', 0) + 1; s.write(f'pad{s.np}', 0)   # fresh spacer var per write (single writer, single write)
    def free_bit(s, i):                               # ext write flips s_i at slot t; latch at t+1 reads in [t-1,t] -> {0,1}
        s.write(f's{i}', 1); x = s.latch('copy', [f's{i}']); s.pad(); return x
    def inst(s): return dict(delta=1, initial={}, events=s.ev, observed=s.obs)
def gm(cls, nv):
    b = B(); x = [b.free_bit(i) for i in range(nv)]; e = b.free_bit('e')
    for sg, vs in cls:
        if sg: b.latch('or', [x[v] for v in vs] + [e], 1)
        else: b.latch('and', [x[v] for v in vs], 0)
        b.pad()
    return b.inst(), e
def gl(cls, nv):
    b = B(); x = [b.free_bit(i) for i in range(nv)]; e = b.free_bit('e')
    nx = []
    for xi in x: nx.append(b.latch('not', [xi])); b.pad()
    for sg, vs in cls:                                # positive clause on x, negative clause = positive clause on NOT x
        lits = [x[v] if sg else nx[v] for v in vs] + [e]; z = None
        for l in lits:
            u = b.latch('copy', [l]); b.pad(1) if False else None   # u written at slot p (deterministic copy)
            z = b.latch('xor', [u] if z is None else [z, u])          # reads u at p-1 (0) or p (l): ambiguous; z settled
            b.pad()
        b.obs[z] = 1
    return b.inst(), e
def sat(nv, cls): return any(all(any(a[v] == s for v in vs) for s, vs in cls) for a in itertools.product((0, 1), repeat=nv))
if __name__ == '__main__':
    R = random.Random(sys.argv[1]); C = {}
    for it in range(int(sys.argv[2])):
        nv = R.randint(2, 4); cls = [(R.randint(0, 1), tuple(R.choice(range(nv)) for _ in range(R.randint(1, 3))) if R.random() < .3 else tuple(R.sample(range(nv), R.randint(1, min(3, nv))))) for _ in range(R.randint(2, 5))]   # 30% clauses may repeat literals
        st = sat(nv, cls)
        for nm, g in (('G-M', gm), ('G-L', gl)):
            I, e = g(cls, nv); out = O.oracle(I, e)
            for k, v in (('inst', 1), ('unsat', not st), ('no world', not out), ('wrong', (out == {1}) != (not st))): C[nm, k] = C.get((nm, k), 0) + v
    print(sys.argv[1], C)
