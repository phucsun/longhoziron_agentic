import pilot46
from unittest.mock import patch
from types import SimpleNamespace
from pathlib import Path
import json
def fake(cmd,**kw):
 if 'view' in cmd: return json.dumps(dict(users=[{}],contexts=[{'context':{}}]))
 if 'whoami' in cmd: return json.dumps({'status':{'userInfo':{'username':'system:serviceaccount:test-social-network:'+Path(cmd[4]).name}}})
 return 'fixture'
with patch('pilot46.sp.check_output',side_effect=fake),patch('pilot46.sp.run',return_value=SimpleNamespace(stdout='no')) as probe:
 try:pilot46.setup()
 except RuntimeError as e:assert str(e)=='RBAC mismatch'
 else: raise AssertionError
 assert probe.call_count==1
 print('denied pod read: failed closed')
