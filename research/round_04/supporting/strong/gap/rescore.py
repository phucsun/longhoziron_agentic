"""Sau L69. (1) Một luật chấm cho mọi phương pháp, trên câu trả lời ĐẦY ĐỦ. (2) Can thiệp tách theo việc có thêm thông tin hay không."""
import sys,json,re;sys.path[:0]=['gap'];import gap_oracle as O,ref_codex as Q;from join2 import canon,join
J=json.load(open('jr1b_claude.json'));CA=[json.loads(l) for l in open('jr1_claude.jsonl')]
# luật: đúng = câu trả lời chứa trọn một đáp án vàng, hoặc thuộc danh sách tương đương duyệt tay dưới đây; "một phần" không tính đúng. Germany không phải East Germany.
EQ={3:['1952'],7:['improved graphics and sound'],12:['rio di palazzo'],15:['southwards','southward'],10:['april 2012']};PART={10:['2012']}
def full(a):
    c=[z['text'] for z in CA if z['text'].strip().split('\n')[0]==a and '\n' in z['text'].strip()];return c[0] if len(set(c))==1 else a
def sc(a,c):
    if re.search('cannot be determined',a,re.I):return 0
    b=re.findall(r'\*\*(.+?)\*\*',a,re.S);t=f" {canon(b[-1] if b and len(a)>120 else re.sub('[()]',' ',a))} ";n=c['n']
    if any(f' {x} ' in t for x in EQ.get(n,[])):return 1
    if n==10:return .5 if '2012' in t else 0
    if n==16 and 'east germany' not in t and 'gdr' not in t:return 0
    return int(any(f' {canon(g)} ' in t for g in c['answers'] if len(canon(g))>2 or canon(g).isdigit()))
A=['FULL','SEQ','OPEN','OPENL','FWD','TWO'];S={a:[] for a in A}
for c,z in zip(O.C,J):
    for a in A:S[a].append(sc(full(z[a]['a']),c))
print('câu   ',*range(1,17),sep='\t')
sup=[not set(O.E[c['n']])&set('IW') for c in O.C]
for a in A:print(a,*S[a],sep='\t');print('   đúng',sum(x==1 for x in S[a]),'một phần',sum(x==.5 for x in S[a]),'| đủ căn cứ',sum(x==1 for x,s in zip(S[a],sup) if s),'+',sum(x==.5 for x,s in zip(S[a],sup) if s),'| không đủ',sum(x==1 for x,s in zip(S[a],sup) if not s))
print('OPENL câu 16:',full(J[15]['OPENL']['a'])[:400]);print('OPENL câu 12:',full(J[11]['OPENL']['a'])[:100])
# can thiệp tách
SL={k:[r for r in v if r[3] is None and k!=8 and k!=9] for k,v in O.RN.items()};SEM={k:v for k,v in O.RN.items() if k in(8,9)};INJ={11:[O.RN[11][0]]};REC={12:O.RN[12]}
def rows(c,lv):
    T=[tuple(t) for t in c['table']];n=c['n'];R=[]
    if lv>=2:R+=SL.get(n,[])+REC.get(n,[])      # chuyển ô, không thêm giá trị mới (câu 12 lấy giá trị nằm trong ngoặc của chính ô đó)
    if lv>=3:R+=SEM.get(n,[])                   # đồng nhất cần hiểu nghĩa
    if lv>=4:R+=INJ.get(n,[])                   # thay giá trị
    T=[next(((h,u2,v2 or v,z) for hh,u1,u2,v2 in R if hh==h and canon(u1)==canon(u)),(h,u,v,z)) for h,u,v,z in T];k=len(c['plan'])
    for i in range(1,k+1):
        if O.E[n][i-1] in 'IW' and (lv>=5 if i<k else lv>=6):T.append((i,c['gold'][i-2],c['gold'][i-1],-1))
    return T
for lv,nm in enumerate(['gốc','+tên (bí danh)','+chuyển đúng ô, không thêm giá trị','+đồng nhất theo nghĩa','+sửa giá trị (câu 11)','+cạnh giữa bị thiếu','+cạnh cuối, tức bơm đáp án']):
    r={};wr=0
    for c in O.C:
        P=[dict(refs=[int(x) for x in re.findall(r'#(\d+)',p)],text=p) for p in c['plan']];o=join(P,rows(c,lv),O.AL.get(c['n'],[]) if lv else []);s=[sc(a,c) for a in o['answers']];r[c['n']]=s and all(x==1 for x in s) and 1 or (.5 if s and all(x>0 for x in s) else 0);wr+=bool(s) and 0 in s
    print(nm,'| đúng',[k for k,v in r.items() if v==1],'=',sum(v==1 for v in r.values()),'| một phần',[k for k,v in r.items() if v==.5],'| có đáp án sai',wr)
