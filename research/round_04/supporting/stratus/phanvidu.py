"""Phản ví dụ chạy được cho phục hồi từng phần (mục 4, 5 của Tin N). Hệ đồ chơi tất định; R(t) = chạy lại với ghi của agent được bù ở thời điểm t."""
import copy
def run(s0,E,W,agent=None,t=None,v=None):
    """agent: chỉ số sự kiện của agent; t: thời điểm bù (t=agent: bỏ hẳn; None: giữ nguyên lịch sử)"""
    s=dict(s0);L=[]
    for n,e in enumerate(E):
        if t is not None and n==t and t>agent:s[E[agent][1]]=v
        if n==agent and t==agent:continue
        w=[(e[1],e[2])] if e[0]=='ghi' else W[e[0]](s,e);L.append((e,w));s.update(w)
    if t==len(E):s[E[agent][1]]=v
    return s,L
print('1. Từng ô đúng, ghép lại sai (chuyển kho: a+b=10)')
W={'chuyen':lambda s,e:[('a',s['a']-s['x']),('b',s['b']+s['x'])]};s0=dict(a=10,b=0,x=2);E=[('ghi','x',7),('chuyen',)];cur,_=run(s0,E,W);R,_=run(s0,E,W,0,0)
mix=dict(cur,a=R['a']);print('  hiện tại',cur,'| phản thực',R,'| chỉ sửa ô a (đúng giá trị)',mix,'→ a+b =',mix['a']+mix['b'])
now,_=run(s0,E,W,0,2,2);print('  bù lúc cuối:',now,'→ a+b =',now['a']+now['b'],'(luôn làm được, còn sai a,b)')
print('2. Che khuất: hai luật cùng nhật ký thật, phản thực mâu thuẫn')
A={'gia':lambda s,e:[('p',s['c']+s['m'])]};B={'gia':lambda s,e:[('p',s['c']+s['m'] if s['m']>=5 else 99)]};s0=dict(c=1,m=2,p=0);E=[('ghi','m',9),('gia',),('ghi','c',4),('gia',)]
print('  nhật ký trùng:',run(s0,E,A)[1]==run(s0,E,B)[1],'| R(bỏ hẳn).p =',run(s0,E,A,0,0)[0]['p'],run(s0,E,B,0,0)[0]['p'],'| R(bù cuối).p =',run(s0,E,A,0,4,2)[0]['p'],run(s0,E,B,0,4,2)[0]['p'],'→ bù cuối vẫn xác định được')
print('3. PHẢN VÍ DỤ CHO CHÍNH CƠ CHẾ THEO THÀNH PHẦN: bất biến bắc qua hai thành phần chỉ nối bằng ĐỌC (b<=a)')
W={'w1':lambda s,e:[('a',s['x']*10)],'w2':lambda s,e:[('b',s['a'])]};s0=dict(x=5,a=50,b=50);E=[('ghi','x',9),('w1',),('w2',)];n=len(E)
T={t:run(s0,E,W,0,t,5)[0] for t in range(0,n+1)};print('  ',T,'hiện tại',run(s0,E,W)[0]);z=dict(x=5,a=T[0]['a'],b=T[3]['b']);print('  a lấy ở t=0, b lấy ở t=3:',z,'→ b<=a?',z['b']<=z['a'],'| cùng một t:',[v['b']<=v['a'] for v in T.values()])
print('4. Cập nhật hợp lệ phụ thuộc lỗi của agent: đơn chỉ được nhận vì agent tăng kho')
W={'mua':lambda s,e:[('kho',s['kho']-1),('don',1)] if s['kho']>0 else [('don',0)]};s0=dict(kho=0,don=0);E=[('ghi','kho',1),('mua',)];print('  hiện tại',run(s0,E,W)[0],'| phản thực',run(s0,E,W,0,0)[0],'→ bỏ hẳn lỗi thì HUỶ đơn đã cam kết: cần chính sách hoặc hành động bù, dữ liệu không quyết được')
print('5. Biến ẩn: bên ghi đọc h không có trong nhật ký; chép quan sát vẫn đúng, đơn vị phân kỳ thì không')
for h in(0,1):
    W={'w':lambda s,e:[('y',s['x']*(1 if h else 2)+(0 if h else -9))]};s0=dict(x=5,y=0);E=[('ghi','x',9),('w',)];print('  h =',h,'nhật ký y =',run(s0,E,W)[0]['y'],'phản thực y =',run(s0,E,W,0,0)[0]['y'])
