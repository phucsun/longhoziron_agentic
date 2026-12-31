"""Chấm EXEC-27 phát triển. Luật thật chỉ để chấm. python3 ghep/chamdoi.py"""
import sys,os,json,collections
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import it_ct as I,cham as C,doi,quyetdinh as QD
fl,H,J=C.fl,C.H,C.J;N='∅';TG='TGTA' if I.XN else os.environ.get('TG','TGT')      # bản có đích được chấm
Z=collections.defaultdict(dict)
for z in map(json.loads,open(doi.F)):Z[z['cd'],z['seed']][z['nh']]=z
assert not(I.XN and (os.environ.get('CD') or os.environ.get('TG'))),'xác nhận: không cho đổi nhánh hay chế độ'
NH=('IND3','DIV',TG) if I.XN else ('IND3','DIV','TGT0',TG)
CDS=[os.environ['CD']] if os.environ.get('CD') else list(I.CDS)
DU=[s for s in I.SD if all((s,cd,k) in doi.Z0 for cd in CDS for k in range(3)) and (not I.XN or all(doi.Z0[s,cd,0]['khop'] for cd in CDS)) and all(n in Z[cd,s] for cd in CDS for n in NH)]      # cơ chế thiếu nhánh nào thì loại khỏi mọi nhánh
def ca(cd,s):
    w=I.ca(s,cd);cur,rt=fl(w['st']),fl(J(w['rt']));q=Z[cd,s];b=[doi.Z0[s,cd,k] for k in range(3)];h=fl(b[0]['r']);tk=lambda k:doi.Z0[s,cd,k]['tout']
    ok=lambda n:[fl(p['r']) for p in q[n]['ps'] if p['khop'] and p['r']] if n in q else []
    ind=[fl(x['r']) for x in b if x['khop']]
    P={'một chương trình':([h],tk(0)),'độc lập, 3':(ind,sum(map(tk,range(3)))),'độc lập, 4':(ind+ok('IND3'),sum(map(tk,range(3)))+q.get('IND3',{}).get('tout',0)),'tự soát':(ok('REV') or [h],tk(0)+q.get('REV',{}).get('tout',0)),'đa dạng (h0+3)':([h]+ok('DIV'),tk(0)+q.get('DIV',{}).get('tout',0)),'có đích (h0+3)':([h]+ok(TG),tk(0)+q.get(TG,{}).get('tout',0)),'có đích, không điểm':([h]+ok('TGT0'),tk(0)+q.get('TGT0',{}).get('tout',0)),'ORACLE thực đơn':(ok('MENU') or [h],q.get('MENU',{}).get('tout',0))}
    h_=doi.h0(s,cd);mu=QD.muc(h_,w);A,B=QD.vet(h_,w);W0={a['id']:a['W'] for a in A};sp={}
    for b_ in B:
        if mu[b_['id']]<1e9:
            for x in b_['W']+W0[b_['id']]:k=tuple(x[:3]);sp[k]=min(sp.get(k,1e9),mu[b_['id']])
    return cur,rt,P,sp
g=lambda d,k:d.get(k,N)
if __name__=='__main__':
    print('h0 không khớp nhật ký (loại khi xác nhận):',[s for s in I.SD if any((s,cd,0) in doi.Z0 and not doi.Z0[s,cd,0]['khop'] for cd in CDS)],'| nhánh không điểm TGT0','KHÔNG CHẠY, bỏ qua các dòng của nó' if I.XN else 'có')
    tv=lambda s,cd,n:sum(doi.Z0[s,cd,k]['tin'] for k in range(3 if n=='IND3' else 1))+Z[cd,s][n]['tin']
    print('token vào, gồm h0:',{(cd,n):sum(tv(s,cd,n) for s in DU) for cd in CDS for n in NH})
    print('cơ chế đủ nhánh',len(DU),'/',len(I.SD),'| bản có đích:',TG)
    for cd,ten in[(c,dict(ca='CẢ VẾT HIỆN TẠI',sau='CHỈ SAU KHI AGENT GHI')[c]) for c in CDS]:
        A={s:ca(cd,s) for s in DU};can=sum(H(a[0],a[1]) for a in A.values());print('\n##',ten,'|',len(DU),'ca, ô hư hại',can)
        print(f"{'':18s}| token ra | bản hợp lệ TB | đa số: gỡ, phá, ô sửa sai | chỉ sửa ô nhất trí: gỡ, phá, ô sửa sai | ca im lặng sai (mọi bản hợp lệ cùng một đáp án sai) | ca kho có bản đúng")
        for n in next(iter(A.values()))[2]:
            t=collections.Counter()
            for s,(cur,rt,P,sp) in A.items():
                R,tk=P[n];t['tk']+=tk;t['n']+=len(R);K=set(cur)|set(rt)|set().union(*R)
                for k in K:
                    cn=collections.Counter(g(r,k) for r in R);m=cn.most_common(1)[0];mv=g(R[0],k) if cn[g(R[0],k)]==m[1] else m[0];u=mv if len(cn)==1 else g(cur,k)
                    for a,v in(('m',mv),('u',u)):t[a+'con']+=v!=g(rt,k);t[a+'pha']+=g(cur,k)==g(rt,k)!=v;t[a+'sai']+=v!=g(cur,k) and v!=g(rt,k)
                st={json.dumps(sorted(map(str,r.items()))) for r in R};t['im']+=len(st)==1 and H(R[0],rt)>0;t['co']+=any(H(r,rt)==0 for r in R)
            print(f"{n:18s}| {t['tk']} | {t['n']/len(DU):.1f} | {100*(1-t['mcon']/can):.1f}% {t['mpha']} {t['msai']} | {100*(1-t['ucon']/can):.1f}% {t['upha']} {t['usai']} | {t['im']} | {t['co']}")
        print('-- Câu 5: h0 so với từng đối thủ hợp lệ')
        for n in('độc lập, 4','đa dạng (h0+3)','có đích, không điểm','có đích (h0+3)'):
            q=collections.Counter()
            for cur,rt,P,sp in A.values():
                h,*r=P[n][0];a=H(h,rt)==0
                for x in r:b=H(x,rt)==0;q['h0 đúng, đối thủ đúng' if a and b else 'h0 đúng, đối thủ sai (báo động giả)' if a else 'h0 sai, đối thủ đúng' if b else 'cùng sai giống nhau' if H(h,x)==0 else 'cùng sai khác nhau']+=1
            saica=[(h:=P[n][0][0],P[n][0][1:],rt) for cur,rt,P,sp in A.values() if H(P[n][0][0],rt)>0];ph=sum(any(H(h,x)>0 for x in r) for h,r,rt in saica);dungca=[(P[n][0][0],P[n][0][1:]) for cur,rt,P,sp in A.values() if H(P[n][0][0],rt)==0];gia=sum(any(H(h,x)>0 for x in r) for h,r in dungca)
            # phát hiện theo ô: ô h0 sai mà có đối thủ khác; ô h0 đúng bị nghi oan; ô sai được một đối thủ cho giá trị đúng
            e=d=f=o=0
            for h,r,rt in saica+[(P[n][0][0],P[n][0][1:],rt) for cur,rt,P,sp in A.values() if H(P[n][0][0],rt)==0]:
                for k in set(h)|set(rt)|set().union(*r):
                    kh=any(g(x,k)!=g(h,k) for x in r)
                    if g(h,k)!=g(rt,k):e+=1;d+=kh;f+=any(g(x,k)==g(rt,k) for x in r)
                    else:o+=kh
            print(f"   {n:16s}",dict(q),f'| ca sai được báo {ph}/{len(saica)}, ca đúng bị báo oan {gia}/{len(dungca)} | ô sai: {e}, bị nghi {d}, có đối thủ cho giá trị đúng {f}; ô đúng bị nghi oan {o}')
        # rủi ro - độ phủ trên cùng tập ô h0 sửa
        L=[]
        for s,(cur,rt,P,sp) in A.items():
            h=P['một chương trình'][0][0]
            for k in set(cur)|set(h):
                if g(h,k)==g(cur,k):continue
                z=dict(sai=g(h,k)!=g(rt,k),**{n:sum(g(r,k)==g(h,k) for r in P[n][0])/len(P[n][0]) for n in('độc lập, 4','đa dạng (h0+3)','có đích, không điểm','có đích (h0+3)')});z['chứng thực']=sp.get(k,1e9);z['có đích + chứng thực']=(z['có đích (h0+3)'],z['chứng thực']);L.append(z)
        def duong(key):   # hoà nhau thì lấy kỳ vọng
            G=collections.defaultdict(list)
            for z in L:G[z[key]].append(z['sai'])
            out=[];n=e=0;au=0
            for q in sorted(G,reverse=True):
                b=G[q];r=sum(b)/len(b)
                for _ in b:n+=1;e+=r;au+=e/n
                out.append((round(100*n/len(L)),round(100*e/n,1)))
            return 100*au/len(L),out
        print('-- Rủi ro theo độ phủ, trên',len(L),'ô h0 sửa, sai',sum(z['sai'] for z in L),'| AURC (thấp là tốt); (độ phủ %, rủi ro %)')
        for n in('độc lập, 4','đa dạng (h0+3)','có đích, không điểm','có đích (h0+3)','chứng thực','có đích + chứng thực'):a,o=duong(n);print(f'   {n:22s} {a:.1f}',o[:7])
    c=[z for q in Z.values() for n,z in q.items() if n[:4]=='CHON'];print('\nCâu 4, khâu CHỌN: chọn bản thật',sum(z['dung'] for z in c),'/',len(c));b=[(cd,s) for (cd,s),q in Z.items() if 'IND4' in q]
    print('Câu 4, khâu SINH: trong',len(b),'ca chưa bản nào đúng ở 3 mẫu; có bản đúng sau 6 mẫu:',sum(any(p['khop'] and H(fl(p['r']),ca(*k)[1])==0 for n in('IND3','IND4','IND5') if n in Z[k] for p in Z[k][n]['ps']) for k in b))
