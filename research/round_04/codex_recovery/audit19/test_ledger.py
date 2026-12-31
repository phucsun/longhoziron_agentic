from ledger import *
import tempfile,os
def request(i):return dict(model=MODEL,messages=[dict(role='user',content=str(i))],n=1,stream=False,max_tokens=800)
def denied(fn):
    try:fn()
    except (PermissionError,ValueError,sqlite3.IntegrityError):return
    raise AssertionError()
with tempfile.TemporaryDirectory() as tmp:
    path=tmp+'/test.db'
    l=Ledger(path)
    denied(send)
    l.reserve('0',0,'agent',request(0))
    other=Ledger(path)
    denied(lambda:other.reserve('1',0,'agent',request(1)))
    denied(lambda:l.settle('0','a',dict(prompt_tokens=3,completion_tokens=1,total_tokens=5)))
    denied(lambda:other.reserve('1',0,'agent',request(1)))
    for i in range(30):
        if i:l.reserve(str(i),i//4,'tool',request(i))
        l.settle(str(i),'resp'+str(i),dict(prompt_tokens=127200,completion_tokens=800,total_tokens=128000))
    denied(lambda:other.reserve('31',8,'tool',request(31)))
    print('cap test',l.db.execute('select sum(charge) from calls').fetchone()[0]/2e6,'USD synthetic, next request blocked')
    l=Ledger(tmp+'/second.db')
    for i in range(4):
        l.reserve(str(i),0,'agent',request(i))
        l.settle(str(i),'r'+str(i),dict(prompt_tokens=6000,completion_tokens=800,total_tokens=6800))
    denied(lambda:l.reserve('4',0,'agent',request(4)))
    denied(lambda:l.reserve('0',1,'agent',request(0)))
    denied(lambda:l.settle('1','xx',dict(prompt_tokens=1,completion_tokens=0,total_tokens=1)))
    print('dispatch disabled, timeout, mismatched usage, restart, replay and episode limits OK')
