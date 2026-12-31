import math
# GRIM-type: which episode totals N allow all reported means (rounded) to be integer/N
def ok(v,N,d): 
    k=round(v*N); return any(abs(round((k+j)/N,d)-v)<1e-9 for j in(-1,0,1))
sets={'airline25F':([.575,.550,.600],3),'airline3F':([.668,.670,.701],3),'airlineNano':([.435,.440,.455],3),
'retail25F':([.629,.621,.635],3),'retail3F':([.761,.742,.778],3),'retailNano':([.643,.623,.645],3),
'TB25F':([.264,.261,.296],3),'TB3F':([.512,.528,.535],3),'TBNano':([.256,.248,.273],3),'TB_tab3':([.5117,.4930,.5352],4)}
for n,(v,d) in sets.items():
    print(n,[N for N in range(20,460) if all(ok(x,N,d) for x in v)][:14], 'N=100' ,all(ok(x,100,d) for x in v),'N=200',all(ok(x,200,d) for x in v))
print('TB tab3 per-value at 213,355,445:',[[ok(x,N,4) for x in(.5117,.4930,.5352)] for N in(213,355,445)])
T={'2.5F-Air':(.575,.480,.600,.567),'2.5F-Ret':(.629,.455,.635,.482),'2.5F-TB':(.264,.413,.296,.524),'3F-Air':(.668,.552,.701,.683),'3F-Ret':(.761,.599,.778,.701),'3F-TB':(.512,.670,.535,.791),'Nano-Air':(.435,.389,.455,.443),'Nano-Ret':(.643,.443,.645,.519),'Nano-TB':(.256,.450,.273,.525)}
for k,(a,r,b,s) in T.items(): print(k,'P1 %+.3f P5 %.3f->%.3f %+.3f gap red %.1f%%'%(b-a,a*r,b*s,b*s-a*r,100*(1-(1-s)/(1-r))))
# Table 4 CI: min SD of per-task AUC given frac q at 1 (Pass5) and mean .513
for q in(.369,.42,.456):
    m=.513; lo=(m-q)/(1-q); sd=math.sqrt(q*(1-m)**2+(1-q)*(lo-m)**2)
    print('q',q,'min SD %.3f half-width n=60 %.3f; n needed for .0445: %.0f'%(sd,1.96*sd/60**.5,(1.96*sd/.0445)**2))
p,b=15/21,17/21; se=math.sqrt((p*(1-p)+b*(1-b))/21); print('escalate diff %.3f se %.3f z %.2f'%(p-b,se,(p-b)/se))
print('Tab2',sum([21,98,42,8,7,105,5]),sum([29,153,45,24,8,163,9]),286/431)
