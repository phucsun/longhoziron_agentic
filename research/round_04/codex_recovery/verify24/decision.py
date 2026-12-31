"""Numeric policy process. Input has no run IDs, writer labels or evaluation data."""
from collections import Counter
from pathlib import Path
import json
import sys
import time

base = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(base/'causal24'), str(base/'ident12')]
from core import compatible, decide, learn
from worlds import drd


def clipped(cap, slopes):
    return [lambda x,u,a=a: min(cap,a*x+u) for a in slopes]


def intervals(cap, rows, ref):
    """Map a possible shock to min and max attainable response at ref."""
    result = {}
    for u in range(cap+1):
        lo, hi = 0, cap
        for x,y,_ in rows:
            if x == 0:
                if y != u:
                    hi = -1
            elif y == cap:
                lo = max(lo, (cap-u+x-1)//x)
            else:
                lo = max(lo, -((u-y)//x))
                hi = min(hi, (y-u)//x)
        if lo <= hi:
            result[u] = (min(cap,ref*lo+u), min(cap,ref*hi+u))
    return result


def solve(arm, ref, rows, history, cap, sensor):
    live = rows[-1][1]
    if arm == 'owner':
        return live, {}
    shocks = range(cap+1)
    if arm == 'bounds':
        bands = intervals(cap, rows, ref)
        outputs = {v for pair in bands.values() for v in pair}
        if len(outputs)>1 and any(a==b for a,b in bands.values()):
            outputs = set(bands.get(sensor(), ()))
        return (outputs.pop() if len(outputs)==1 else None), dict(bands=bands)
    family = clipped(cap, shocks if arm=='envelope' else (0,1))
    fits = learn(family, shocks, [] if arm in ('cold','envelope') else history)
    if arm == 'direct24':
        return decide(fits, shocks, rows, ref, sensor)[0], {}
    assert arm in ('ours','passive','cold','envelope')
    worlds = compatible(fits, shocks, rows)
    belief = Counter(((f(ref,u),),(u,)) for f,u in worlds)
    plan, calls, mass = drd(belief,(live,),lambda q:sensor(),
                            budget=int(arm!='passive'),cap=1)
    return (None if plan is None else plan.get(0,live)), dict(
        drd=1, fits=len(fits), worlds=len(worlds), mass=mass, calls=calls,
        targets=sorted({t[0] for t,_ in belief}))


if __name__=='__main__':
    def sensor():
        print('read',flush=True)
        return int(input())
    print('ready',flush=True)
    for line in sys.stdin:
        query = json.loads(line)
        start = time.process_time_ns()
        y, info = solve(**query,sensor=sensor)
        print(json.dumps([y,info,time.process_time_ns()-start]),flush=True)
