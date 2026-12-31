# state = (loc, opened frozenset, mug) ; mug: 'unk' or container name (seen) or 'dirty'/'clean' (held); hidden location is per-instance
BOX=['cupboard','drawer','fridge']; LOC=BOX+['sink','table']
START=('table',frozenset(),'unk')
def acts(s):
    loc,op,m=s; A=[('go',l) for l in LOC if l!=loc]
    if loc in BOX and loc not in op: A.append(('open',loc))
    if m==loc: A.append(('take',loc))
    if m in('dirty','clean') and loc=='sink': A.append(('wash','sink'))
    if m in('dirty','clean') and loc=='table': A.append(('place','table'))
    return A
def step(s,a,hid):           # -> (next state or None, reward)
    loc,op,m=s; k,x=a
    if k=='go': return (x,op,m),0
    if k=='open': return (loc,op|{loc},loc if hid==loc else m),0
    if k=='take': return (loc,op,'dirty'),0
    if k=='wash': return (loc,op,'clean'),0
    if k=='place': return None,(1 if m=='clean' else 0)
def reach(hid):
    seen={START}; st=[START]
    while st:
        s=st.pop()
        for a in acts(s):
            n,_=step(s,a,hid)
            if n is not None and n not in seen: seen.add(n); st.append(n)
    return seen
def text(s):
    loc,op,m=s; e=[b for b in BOX if b in op and b!=m]
    if m in('dirty','clean'): e=[b for b in BOX if b in op]
    o=f'You are at the {loc}.'
    o+=' Opened containers without a mug inside: '+(', '.join(e) or 'none')+'.'
    o+=' Unopened containers: '+(', '.join(b for b in BOX if b not in op) or 'none')+'.'
    o+={'unk':' You have not found the mug yet.','dirty':' You are holding the mug you took; it has not been washed.','clean':' You are holding the mug; it has been washed.'}.get(m,f' You saw the mug in the {m}.')
    return o
def atext(a): return {'go':'go to the '+a[1],'open':'open the '+a[1],'take':'take the mug','wash':'wash the mug','place':'put the mug on the table'}[a[0]]
