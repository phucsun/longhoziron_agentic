"""Sau khi P4 xong: chạy lại P4 CHỈ từ cache với luật gán đoạn chặt (chuỗi liên tiếp, bỏ dấu cách và dấu câu) để xem kết luận P4 có phụ thuộc paras() không. Không ghi đè p4.json."""
import os,sys,re
H=os.path.dirname(os.path.abspath(__file__));A=H+'/../arch_pilot';sys.path.insert(0,A);os.chdir(A)
s=open('p4_setreader.py').read();s=s.replace("open('p4.json','w')","open('../audit/p4_strict.json','w')").replace('__file__',repr(os.path.abspath('p4_setreader.py')))
a,b=s.index('def paras'),s.index('def items')
s=s[:a]+'''def paras(ev,K):
    B=[re.sub(r'^Paragraph \\d+: ','',b).strip() for b in re.split(r'(?:^|\\n\\n)(?=Paragraph \\d+: )',K) if b.strip()];z=lambda x:re.sub(r'\\W','',x.lower());O=set()
    for f in re.split(r'\\.\\.\\.|…|\\\\n|\\n',re.sub(r'Paragraph \\d+:','',ev)):
        if len(z(f))>=8: O|={b for b in B if z(f) in z(b)}
    return O
'''+s[b:]
import common
def no(*a): raise SystemExit('thiếu cache: P4 chưa chạy xong')
common.urllib.request.urlopen=no
sys.argv=['x'];exec(s)
