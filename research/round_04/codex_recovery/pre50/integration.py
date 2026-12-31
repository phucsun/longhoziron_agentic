"""STRATUS runtime overlay. Dedicated single-flight writer and blocking audit required."""
import json,os,subprocess
from pathlib import Path
from semantic import Transition,replay,need,Unknown
from adapter import spec,rv,uid,compile_patch,history
from stratus.tools.mitigation.write_history_recovery import WriteHistoryRecovery,merge_assignment

def decide(b,w,l,events,actor,writer,controller):
    need(uid(b)==uid(w)==uid(l),'uid')
    need(actor and len({actor,writer,controller})==3,'ambiguous principal')
    chain=[]; seen=set();tip=rv(b)
    for e in events:
        ref=e['objectRef']
        need(e['stage']=='ResponseComplete' and not e.get('impersonatedUser'),'audit stage')
        token=e['auditID']
        need(token not in seen,'duplicate audit')
        seen.add(token)
        who=e['user']['username']
        status=ref.get('subresource')=='status' and who==controller and e['verb']=='update'
        if status and e['responseStatus']['code']==409:continue
        need(e['responseStatus']['code']==200,'unmodelled rejection')
        obj=e['responseObject'];req=e['requestObject']
        need(uid(obj)==uid(b) and int(rv(obj))>int(tip),'order or UID')
        tests=[];writes=[]
        if status:
            need(req['metadata']['resourceVersion']==tip,'status gap')
            if not chain:
                need(spec(obj)==spec(b),'prior effect')
                tip=rv(obj);continue
            kind='invariant'
        else:
            need(e['verb']=='patch' and not ref.get('subresource'),'unsupported operation')
            if not chain:
                need(who==actor and spec(obj)==spec(w) and int(rv(obj))<=int(rv(w)),'receipt binding')
                kind='agent'
            else:
                need(who==writer,'unknown provenance')
                kind='assignment'
                if isinstance(req,list):
                    for op in req:
                        parts=op['path'].split('/')
                        need(len(parts)==3 and parts[:2]==['','spec'] and '~' not in parts[2],'path')
                        need(op['op']=='replace' or (op['op']=='test' and not writes),'program')
                        (tests if op['op']=='test' else writes).append(((parts[2],),op['value']))
                else:
                    need(os.getenv('STRATUS_LITERAL_MERGE')=='1' and set(req)=={'spec'},'writer contract')
                    for key,v in req['spec'].items():
                        val=merge_assignment(chain[-1].state[key],v,spec(obj)[key])
                        need(not isinstance(v,dict) or chain[-1].state[key]==spec(b)[key],'overlapping nested merge')
                        writes.append(((key,),val))
        chain.append(Transition(token,tip,rv(obj),spec(obj),tuple(tests),tuple(writes),kind))
        tip=rv(obj)
    need(chain and rv(w) in [x.after for x in chain],'missing receipt')
    dest,proof=replay(spec(b),spec(l),rv(l),chain,chain[0].token)
    ops=compile_patch('ours',uid(b),rv(l),spec(l),dest,history())
    need(ops[:2]==[dict(op='test',path='/metadata/'+k,value=l['metadata'][k]) for k in ('uid','resourceVersion')],'guards')
    return ops,dest,proof

class SemanticRecovery(WriteHistoryRecovery):
    def attach_tool(self,tool):
        super().attach_tool(tool)
        generate=tool._gen_rollback_commands
        def capture(*a,**kw):
            cursor=self.cursor()
            node=generate(*a,**kw)
            self.offsets[id(node)]=cursor
            return node
        tool._gen_rollback_commands=capture
    def cursor(self):
        if not hasattr(self,'offsets'):self.offsets={}
        f=Path(self.config.audit_log_path).stat()
        return f.st_ino,f.st_size
    def records(self,node,ref):
        inode,offset=self.offsets[id(node)]
        need(os.getenv('SCR_BLOCKING_AUDIT')=='1' and os.getenv('STRATUS_DEDICATED_WRITER')=='1','contract')
        kind,name,ns=ref
        need(kind in ('Deployment','Service') and ns==self.config.namespace,'scope')
        with open(self.config.audit_log_path,'rb') as f:
            st=os.fstat(f.fileno())
            need(st.st_ino==inode and st.st_size>=offset,'rotated')
            f.seek(offset);buf=f.read(st.st_size-offset)
        need(buf.endswith(b'\n'),'partial audit')
        result=[]
        for line in buf.splitlines():
            e=json.loads(line);r=e.get('objectRef',{})
            if (r.get('resource'),r.get('name'),r.get('namespace'))!=(kind.lower()+'s',name,ns):continue
            if e['verb'] in ('get','list','watch') or 'dryRun=' in e['requestURI']:continue
            result.append(e)
        return result
    def commit(self,ref,ops):
        kind,name,ns=ref
        env=None
        if os.getenv('PILOT_AGENT_CONFIG'):
            from pilot46 import env as agent_env
            env=agent_env()
        return subprocess.run(['kubectl','patch',kind.lower(),name,'-n',ns,'--type=json','-p',json.dumps(ops),'-o','json'],capture_output=True,text=True,env=env,timeout=30)
    def attach_rollback(self,tool):
        self._ensure_journal()
        stack=tool.action_stack
        def recover(argument):
            if not stack.stack:return 'No more actions to rollback.'
            node=stack.peek()
            try:
                ref,b,w=self.receipts[id(node)]
                failed=set()
                for i in range(2):
                    l=self._get(ref)
                    events=self.records(node,ref)
                    if failed:
                        failures=[e for e in events if e['responseStatus']['code'] in (409,422) and e['user']['username']==self.config.audit_actor and json.dumps(e['requestObject'],sort_keys=True) in failed]
                        need(len(failures)==1,'retry provenance')
                        events.remove(failures[0])
                    ops,dest,proof=decide(b,w,l,events,self.config.audit_actor,os.environ['STRATUS_MERGE_PRINCIPAL'],os.environ['SCR_CONTROLLER'])
                    self.log('recovery_plan',ops=ops,proof=proof,rv=rv(l))
                    res=self.commit(ref,ops)
                    if not res.returncode:break
                    need(not i and rv(self._get(ref))!=rv(l),'commit rejected')
                    self.log('stale_plan',rv=rv(l));failed.add(json.dumps(ops,sort_keys=True))
                self.log('version_guarded_rollback',uid=uid(b),rv=rv(l))
                back=self._get(ref)
                need(uid(back)==uid(b) and spec(back)==dest and stack.peek() is node,'readback')
                self.log('readback_verified',spec=spec(back),rv=rv(back))
                stack.pop();del self.receipts[id(node)]
                return f'Recovered {ref[0]}/{ref[1]} using write history, UID/resourceVersion guard and readback.'
            except (Unknown,KeyError,ValueError,TypeError,RuntimeError,OSError,subprocess.SubprocessError) as ex:
                self.log('refused',reason=str(ex))
                return 'Recovery refused: '+str(ex)
        tool._run=recover

def install():
    import stratus.crew as crew
    crew.WriteHistoryRecovery=SemanticRecovery
