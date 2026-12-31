"""Offline accounting only. No HTTP sender or credentials. Units: half-microdollars."""
import sqlite3,json,time,hashlib
from contextlib import contextmanager
CAP=20_000_000
HOLD=5*128000+20*800
MODEL='gpt-4o'
def send(*args,**kwargs):
    raise PermissionError('paid dispatch disabled')
class Ledger:
    def __init__(self,path):
        self.db=sqlite3.connect(path,timeout=10,isolation_level=None)
        self.db.execute('pragma synchronous=FULL')
        self.db.execute('''create table if not exists calls(
           request text primary key, episode integer, role text, hash text unique,
           reserved_at real, charge integer, response text unique, usage text, settled_at real)''')
    @contextmanager
    def transaction(self):
        self.db.execute('begin immediate')
        try:
            yield
            self.db.commit()
        except BaseException:
            self.db.rollback()
            raise
    def reserve(self,uid,episode,role,body):
        if not uid or type(episode)!=int or episode not in range(10) or role not in ('agent','tool'):
            raise ValueError()
        if set(body)!={'model','messages','max_tokens','n','stream'} or body['model']!=MODEL or body['n']!=1 or body['stream'] is not False or body['max_tokens']!=800:
            raise ValueError()
        if not body['messages'] or any(set(m)!={'role','content'} or m['role'] not in ('user','system','assistant') or type(m['content'])!=str for m in body['messages']):
            raise ValueError()
        digest=hashlib.sha256(json.dumps([episode,role,body],sort_keys=True).encode()).hexdigest()
        with self.transaction():
            total,open_calls=self.db.execute('select coalesce(sum(charge),0),count(*)-count(response) from calls').fetchone()
            if open_calls or total+HOLD>CAP:raise PermissionError('pending call or budget exhausted')
            if self.db.execute('select count(*) from calls where episode=?',(episode,)).fetchone()[0]>=4:raise PermissionError('episode exhausted')
            self.db.execute('insert into calls values(?,?,?,?,?,?,NULL,NULL,NULL)',(uid,episode,role,digest,time.time(),HOLD))
    def settle(self,uid,response,usage):
        p,c,t=[usage[k] for k in ('prompt_tokens','completion_tokens','total_tokens')]
        if not response or any(type(x)!=int for x in (p,c,t)) or not(0<p<=128000 and 0<=c<=800 and p+c==t):
            raise ValueError('invalid usage, reservation retained')
        with self.transaction():
            count=self.db.execute('update calls set charge=?,response=?,usage=?,settled_at=? where request=? and response is null',
               (p*5+c*20,response,json.dumps(usage),time.time(),uid)).rowcount
            if count!=1:raise ValueError('unexpected settlement')
