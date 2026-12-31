"""Câu 4: mức chứng thực trong nhật ký D của từng NHÁNH luật thật mà phản thực R(0) dùng (ORACLE chẩn đoán, không gọi model). python3 ghep/hotro.py
Nhánh = tập thành phần có tác dụng (đổi đầu ra) ở một lần gọi. Với mỗi bản sai: hàm nào sai, và nhánh ít được chứng thực nhất mà R(0) dùng ở hàm đó có mấy lần trong D."""
import sys,os,json,collections
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import it_ct as I,cham as C,that,phanra as F,may
fl,H=C.fl,C.H
def nhanh(t,w,s,e):
    """các nhánh của mọi đơn vị trong một lần gọi (đơn vị không ghi gì vì giá không đổi vẫn tính nhánh)"""
    o=[]
    if w=='shop':
        i=e['input'];it=s['item'][i['item']];q=i['qty'];S=t['S']
        if 'inactive' in S and not it['active']:return ['từ chối: inactive']
        if 'limit' in S and q>=t['M']:return ['từ chối: limit']
        if 'het' in S and it['stock']<q:return ['từ chối: hết hàng']
        x=it['price']*q;n=['bán']
        if q>=t['T']:x=x*(100-t['pc'])//100;n=['bán+giảm']
        if 'phi' in S and x<t['FT']:n[0]+='+phí'
        return n
    for k,x in s['item'].items():
        if not x['active']:o.append(w+': bỏ qua inactive');continue
        c=s['cat'][x['cat']]
        if w=='repricer':
            p=x['cost']*(100+c['margin'])//100;n='giá'
            if 'xa' in t['R'] and x['stock']>t['CL']:p=p*(100-t['cp'])//100;n+='+xả'
            if 'san' in t['R'] and p<x['cost']+t['K']:n+='+sàn'
            o.append(n)
        elif x['stock']<c['reorder_point']:
            q=2*c['reorder_point']-x['stock']
            if t['O']=='dat':o.append('nhập' if x['cost']<=t['cx'] else 'nhập: chặn vì đắt')
            else:o.append('nhập'+('+tối thiểu' if t['O']=='lo' and q<t['lo'] else '+trần' if t['O']=='tran' and q>t['cap'] else ''))
    return o
def dem(t,s0,E,P,skip,ghi):
    s=C.J(s0);n=collections.defaultdict(collections.Counter)
    for e in E:
        w=e['writer']
        if w=='agent' and skip:continue
        if w in('shop','repricer','reorder'):n[w].update(nhanh(t,w,s,e))
        may.put(s,e['writes'] if ghi else P[w](s,e))
    return n
if __name__=='__main__':
    Z=[json.loads(l) for l in open(I.F)]
    for cd in('ca','sau'):
        B=collections.Counter();Bo=collections.Counter();ct=[]
        for s in range(1300,1312):
            w=I.ca(s,cd);P=C.M.rules(s)[0];t=that.ts(s);D=dem(t,w['s0'],w['E'],P,0,1);R=dem(t,w['s0'],w['E'],P,1,0);rt=fl(C.J(w['rt']));T=F.tach(that.code(s))
            for z in Z:
                if z['cd']!=cd or z['seed']!=s or not z['khop']:continue
                e0=H(fl(z['r']),rt)
                if not e0:continue
                for f in('shop','repricer','reorder'):
                    r=C.cts([dict(code=C.M.Y.code(z)+'\n'+T[f],s0=w['s0'],E=w['E'])])[0]
                    g=e0-H(fl(r['r']),rt) if r['r'] else 0
                    if g<=0:continue
                    m=min(((D[f][b],b) for b in R[f]),default=(-1,'-'));q='chưa từng thấy' if m[0]==0 else '1 lần' if m[0]==1 else '2-3 lần' if m[0]<4 else '>=4 lần';B[q]+=1;Bo[q]+=g;ct.append((s,z['k'],f,g,m[1],m[0]))
        print(cd,'| hàm sai theo số lần nhánh ít chứng thực nhất xuất hiện trong D:',dict(B),'| số ô:',dict(Bo));print('   ',sorted({(a[0],a[2],a[4],a[5]) for a in ct}))
        # nền: các ca mà mọi bản đúng
        ok=[];sa={a[0] for a in ct}
        for s in range(1300,1312):
            if s in sa:continue
            w=I.ca(s,cd);P=C.M.rules(s)[0];t=that.ts(s);D=dem(t,w['s0'],w['E'],P,0,1);R=dem(t,w['s0'],w['E'],P,1,0);ok.append((s,min(((D[f][b],b) for f in R for b in R[f]))))
        print('    ca mọi bản đúng, nhánh ít chứng thực nhất:',ok)
    # Câu 3: độ dài công bằng văn phong: hàm sai của LLM so với hàm LLM đúng cho cùng cơ chế (từ mẫu có lịch sử)
    kho=collections.defaultdict(list)
    for f in('noi_ct_dev.jsonl','ct_dev.jsonl'):
        for z in map(json.loads,open(C.HERE+'/'+f)):
            c=z['code'] if 'code' in z else C.M.Y.code(z)
            if c not in kho[z['seed']]:kho[z['seed']].append(c)
    for cd in('ca','sau'):
        K=collections.defaultdict(list);thieu=0
        for z in Z:
            if z['cd']!=cd or not z['khop']:continue
            s=z['seed'];w=I.ca(s,cd);rt=fl(C.J(w['rt']))
            if not H(fl(z['r']),rt):continue
            dg=[c for c,r in zip(kho[s],C.cts([dict(code=c,s0=w['s0'],E=w['E']) for c in kho[s]])) if r['bad']==0 and r['r'] and H(fl(r['r']),rt)==0]
            if not dg:thieu+=1;continue
            for n,L in F.MS.items():K[n].append(L(C.M.Y.code(z))-sorted(L(c) for c in dg)[len(dg)//2])
        print('độ dài, bản sai trừ trung vị bản LLM đúng |',cd,'| thiếu bản đúng để so:',thieu,'|',{n:f'dài hơn {sum(x>0 for x in v)}/{len(v)}' for n,v in K.items()})
