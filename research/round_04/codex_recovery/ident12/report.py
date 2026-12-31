import sys,json
D=list(map(json.loads,open(sys.argv[1])))
for mode in dict.fromkeys(x['mode'] for x in D):
 A=[x for x in D if x['mode']==mode]
 print(mode,len(A),sum(x['done'] for x in A),'wait exact',sum(x['target']==x['live'] for x in A))
 for m in A[0]['out']:
    B=[x['out'][m] for x in A]
    print(m,sum(z['cert'] for z in B),sum(z['cert'] and z['loss']>0 for z in B),sum(not z['loss'] for z in B),sum(z['loss'] for z in B),sum(z['edits'] for z in B),sum(len(z['q']) for z in B))
