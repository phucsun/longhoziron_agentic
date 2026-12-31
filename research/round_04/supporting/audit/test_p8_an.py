"""Kiểm phần phân tích P8 với dữ liệu giả có đáp án biết trước (thư mục tạm, không chạm kết quả thật)."""
import os,json,sys,tempfile,io,contextlib
H=os.path.dirname(os.path.abspath(__file__));os.environ['FAKE']='1';sys.argv=['x'];sys.path.insert(0,H+'/../arch_pilot');os.chdir(H+'/../arch_pilot');import p8_closed as m
R=m.data('14k');d=m.data('112k');t=tempfile.mkdtemp();os.makedirs(t+'/p');os.symlink(os.path.realpath(m.P+'/data'),t+'/p/data');os.symlink(os.path.abspath('data_2wiki_800.json'),t+'/data_2wiki_800.json');m.P=t+'/p';os.chdir(t)
def e(r,ok): T='<answer>'+(r['a'][0] if ok else 'zzqq')+'</answer>';p=m.answer(T);return dict(id=r['id'],gold=r['a'],trace=T,pred=p,sub_em=int(m.sub_em(p,r['a'])),strict=m.st1(p,r['a']),status='answered',rounds=[],n_chunks=4,calls=0,rin=0,seq=0,lin=0,sec=0)
w=lambda f,X:open(f,'w').writelines(json.dumps(x)+'\n' for x in X)
def go(n=256): 
    w('p/e2s.jsonl',[dict(id=r['id'],A=e(r,True)) for r in R]);w('p8_R5_14k.jsonl',[e(r,i%10!=0) for i,r in enumerate(R[:n])]);w('p8_RA_14k.jsonl',[e(r,True) for r in R])
    w('p7.jsonl',[dict(id=r['id'],trace='x',s=2) for r in d]);w('p8_R5_112k.jsonl',[e(r,i%2) for i,r in enumerate(d)]);b=io.StringIO()
    with contextlib.redirect_stdout(b): m.an()
    return b.getvalue()
o=go();print(o);exp=100*sum(i%10==0 for i in range(140,256))/116
assert 'R5 thiếu 0 / 116 câu xác nhận => đủ mẫu' in o and f'chênh Sub_EM {-exp:+.1f}' in o.split('\n')[1] and 'CHƯA xem 116' in o
assert 'RA − R5 116 / 116 câu (đủ mẫu)' in o and 'thắng 12 thua 0' in o and 'p = 0.0005' in o
assert '| 0 (Sub_EM) 0 (strict) 12 (Sub_EM) 12 (strict)' in o,'không trả lời phải tính sai, kể cả vàng là "no"'
assert 'R5 thiếu 6 / 116 câu xác nhận => KHÔNG ĐƯỢC PHÁN QUYẾT' in go(250);
def chan(f):
    try: f()
    except ValueError: return True
    return False
assert chan(lambda:m.chot(R[:255],[r['id'] for r in R[140:255]]));assert chan(lambda:m.chot(R[:255]+[R[0]],[r['id'] for r in R[140:255]]+[R[0]['id']])),'trùng giữa hai tập phải bị chặn'
go();open('p8_RA_14k.jsonl','a').write(json.dumps(e(R[200],True))+'\n');assert chan(m.an),'kết quả trùng ID phải bị chặn'
print('ĐẠT')
