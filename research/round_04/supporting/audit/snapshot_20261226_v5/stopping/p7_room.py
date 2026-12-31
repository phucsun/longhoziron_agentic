"""Kiểm DƯ ĐỊA trước khi diễn giải belief vị trí (yêu cầu mục 9). python3 p7_room.py ../belief/obs_p7_.json (hoặc obs_0_140.json để thử). Nhãn vàng, chỉ chẩn đoán."""
import json,sys,re
from collections import defaultdict,Counter
D=json.load(open(sys.argv[1]));V=defaultdict(list);Gd=defaultdict(list)
for x in D['CH']:V[x['id'],x['t']].append(x)
for x in D['G']:Gd[x['id'],x['g']].append(x)
SW=set('the a an of in on for and or to is was were who what when where which did do does by with from as at his her their film movie'.split());tk=lambda q:{w for w in re.findall(r"\w+",q.lower()) if w not in SW}
jac=lambda a,b:len(a&b)/max(1,len(a|b));pc=lambda a,b:f'{a}/{b} ({100*a/max(1,b):.0f}%)'
def rank(v,y):   # hạng của chunk tốt nhất chứa đích; hoà tính trung bình
    b=max(x['loc'] for x in v if x[y]);n=[x for x in v if x['loc']==b];return sum(x['loc']>b for x in v)+(len(n)+1)/(sum(x[y] for x in n)+1)
ids={i for i,_ in V};nc=[len(v) for v in V.values()];print(f'{len(ids)} câu, {len(V)} vòng, chunk/câu {min(nc)}–{max(nc)}')
H={q:v for q,v in V.items() if any(x['det'] for x in v)};L={q:v for q,v in H.items() if q[1]>0};lc={i for i,_ in L}
for n,S in(('mọi vòng trúng được',H),('vòng ≥2 trúng được',L)):
    if S:r=[rank(v,'det') for v in S.values()];print(f'1–2. {n}: {len(r)}; số chunk phải mở theo BM25 TB {sum(r)/len(r):.2f} (tối thiểu 1); hạng chunk trúng đầu tiên',{k:sum(a<=x<b for x in r) for k,a,b in(('1',0,1.51),('2–3',1.51,3.51),('4–8',3.51,8.51),('>8',8.51,1e9))})
hard=[q for q,v in H.items() if rank(v,'det')>2];print('3. Quyết định tra cứu thật sự khó (chunk trúng ngoài top 2):',pc(len(hard),len(H)),f'thuộc {len({i for i,_ in hard})} câu')
T=[(i,t) for i,t in V if t>0];rp=[(i,t) for i,t in T if max(jac(tk(V[i,s][0]['q']),tk(V[i,t][0]['q'])) for s in range(t))>=.6];print('4. Nhu cầu lặp lại (truy vấn giống một truy vấn cũ ≥0,6):',pc(len(rp),len(T)))
sam=help_=0;hc=set()
for i,t in T:
    v=V[i,t];prev={x['c']:x for x in V[i,t-1]};mt=[x for x in v if x['y']]
    if not mt:continue
    top=lambda X:max((x for x in X if x['y']),key=lambda x:x['loc'])['c']
    if any(x['y'] for x in prev.values()) and top(v)==top(prev.values()):sam+=1   # nhu cầu xấp xỉ = chunk còn thiếu có điểm cao nhất theo truy vấn hiện tại
    b=max(x['loc'] for x in mt);W=[x for x in v if not x['y'] and x['loc']>b and x['sil']>0]   # chunk sai, từng im lặng, đang xếp trên chunk đúng: nơi duy nhất bằng chứng âm có thể đổi thứ tự có lợi
    if W:help_+=1;hc.add(i)
mv=sum(any(x['y'] for x in V[q]) for q in T);print('5a. Vòng ≥2 còn thiếu bằng chứng, chunk còn thiếu hợp truy vấn nhất vẫn như vòng trước:',pc(sam,mv));print('5b. Vòng mà lịch sử im lặng CÓ THỂ đẩy chunk đúng lên:',pc(help_,mv),f'thuộc {len(hc)} câu')
r0=[rank(v,'det') for v in L.values()];base=sum(r0)/max(1,len(r0))
print('PHÁN QUYẾT DƯ ĐỊA (quy tắc đã khoá trong belief/CRITERIA.md):','HOLD: thiếu vòng (<20 vòng hoặc <10 câu)' if len(L)<20 or len(lc)<10 else 'CHẠM TRẦN: không phán quyết về belief' if base<=1.1 else 'CÒN DƯ ĐỊA: xét tiếp belief')
