"""Local smoke only. WSL loopback -> Windows loopback, fixed chat backend, no tools executed."""
import json,subprocess,sys,threading
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
MODEL='qwen3.5:9b'
class Handler(BaseHTTPRequestHandler):
    def do_POST(self):
        n=int(self.headers.get('Content-Length',0))
        print("request_bytes", n, flush=True)
        if self.path!='/v1/chat/completions' or not 0<n<=4194304:
            return self.send_error(400)
        data=json.loads(self.rfile.read(n))
        if data.get('model')!=MODEL or data.get('stream'):
            return self.send_error(403)
        payload=dict(model=MODEL,messages=data['messages'],stream=False,think=False,
                     options=dict(temperature=0,num_predict=min(256,data.get('max_tokens') or 256)))
        # CrewAI appends an Observation to an assistant turn. End prefill explicitly.
        if payload['messages'][-1]['role']=='assistant':
            payload['messages'].append(dict(role='user',content='Continue.'))
            print('assistant prefill closed',flush=True)
        if data.get('stop'):payload['options']['stop']=data['stop'] if isinstance(data['stop'],list) else [data['stop']]
        if data.get('tools'):payload['tools']=data['tools']
        p=subprocess.run(['curl.exe','-q','-fsS','--noproxy','*','--max-time','120',
                          '-H','Content-Type: application/json','--data-binary','@-',
                          'http://127.0.0.1:11459/api/chat'],input=json.dumps(payload).encode(),capture_output=True)
        if p.returncode:return self.send_error(502)
        response=json.loads(p.stdout)
        msg=response['message']
        for i,tc in enumerate(msg.get('tool_calls',[])):
            tc.update(id=f'local-{i}',type='function')
            tc['function']['arguments']=json.dumps(tc['function']['arguments'])
        usage=dict(prompt_tokens=response['prompt_eval_count'],completion_tokens=response['eval_count'])
        usage['total_tokens']=sum(usage.values())
        print('local',MODEL,usage,flush=True)
        output=dict(id='local-only',model=MODEL,object='chat.completion',created=0,usage=usage,
                    choices=[dict(index=0,message=msg,finish_reason='tool_calls' if msg.get('tool_calls') else response.get('done_reason','stop'))])
        buf=json.dumps(output).encode()
        self.send_response(200)
        self.send_header('Content-Type','application/json')
        self.send_header('Content-Length',str(len(buf)))
        self.end_headers()
        self.wfile.write(buf)
def server():
    return ThreadingHTTPServer(('127.0.0.1',11460),Handler)
if __name__=='__main__':server().serve_forever()
