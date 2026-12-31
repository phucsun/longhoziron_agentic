import os,runpy,io,subprocess,contextlib,json,platform
from pathlib import Path
from unittest.mock import patch
os.chdir(Path(__file__).resolve().parents[2]/'supporting/stratus/src')
arch=platform.processor()
with patch('subprocess.run',return_value=subprocess.CompletedProcess([],0)) as mock,contextlib.redirect_stdout(io.StringIO()):
    runpy.run_path('eval/eval.py')['main']()
assert len(mock.call_args_list)==86
for call in mock.call_args_list:print(json.dumps(call.args[0]))
