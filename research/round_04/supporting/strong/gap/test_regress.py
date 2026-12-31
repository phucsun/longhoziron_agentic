"""Kiểm hồi quy phép nối: ca của Codex (L68) + ca từ lỗi thật + so chéo hai bản cài đặt. Chạy: python3 gap/test_regress.py"""
import sys,random;sys.path[:0]=['gap'];import ref_codex as X,join2 as Y
for n,p,r,a,e in X.CASES:
    for f in(X.join,Y.join):
        try:o=f(p,r,a)
        except(ValueError,OverflowError) as x:assert e.get('raises') is type(x),n;continue
        for k,v in e.items():assert o[k]==v,(f.__module__,n,k,o[k])
P=[dict(refs=[],text='where is the home of the juicy lucy'),dict(refs=[1],text='x')];T=[(1,'Jucy Lucy','Minneapolis',0),(2,'Minneapolis','Mississippi River',0)]
for f in(X.join,Y.join):
    assert f(P,T)['cut']==1 and f(P,T,[('Jucy Lucy','juicy lucy')])['answers']=={'mississippi river'}          # chính tả
    assert f([dict(refs=[],text='place of birth of Don Werner'),dict(refs=[1],text='y')],[(1,'Don Werner','NONE (Don Werner is not mentioned)',0),(1,'Don Werner','Appleton, Wisconsin',1)])['cut']==2   # NONE kèm giải thích
    assert f([dict(refs=[],text='What is Leeds Minster named after?')],[(1,"Sant'Eustachio",'Saint Eustace',0),(1,'Leeds Minster','Saint Peter',3)])['answers']=={'saint peter'}   # hằng chặng đầu
R=random.Random(5);N=['Germany','East Germany','Appleton','Appleton, Wisconsin','the Peter','St. Peter','NONE (x)','Hind','Paris (city)',''];d=0
for _ in range(5000):   # không alias: hai bản phải trùng tuyệt đối. Khi alias đi cùng quy tắc dấu phẩy, đặc tả còn mơ hồ (41/20000 lệch)
    k=R.randint(1,4);p=[dict(refs=[] if i==0 else [R.randint(1,i)],text=R.choice(['about Germany','in Appleton Wisconsin','Peter'])) for i in range(k)];t=[(R.randint(1,k),R.choice(N),R.choice(N),0) for _ in range(R.randint(1,9))];assert X.join(p,t)==Y.join(p,t)==Y.join(p,t[::-1])
print('ĐẠT',len(X.CASES),'ca Codex, 3 ca lỗi thật × 2 bản, 5000 ca ngẫu nhiên')
import re,gap_oracle as O;d=n=0   # 14 bảng thật × 8 can thiệp; câu 5, 13 quá lớn cho bản vét cạn
for er in(0,1):
  for rn in(0,1):
    for ex in(0,1):
      for c in O.C:
        if c['n'] in(5,13):continue
        p=[dict(refs=[int(x) for x in re.findall(r'#(\d+)',q)],text=q) for q in c['plan']];r=O.rows(c,er,rn,ex);a=O.AL.get(c['n'],[]) if er else [];d+=X.join(p,r,a)!=Y.join(p,r,a);n+=1
assert d==0;print('ĐẠT',n,'bảng thật')
