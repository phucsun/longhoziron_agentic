class Agent:
    """One-target-read interface. No target names until start. No future branch input."""
    def __init__(self,policy):
        self.policy=policy
        self.memory={}
        self.seen=[]
        self.obligations=[]
        self.spent=0
    def start(self,key):self.seen.append(key)
    def passive(self,key,old):self.memory[key]=old
    def ask(self,key):
        self.obligations.append(key)
        if key in self.memory or self.policy=='none':return False
        take=(self.policy=='all' or (not self.spent and
            (self.policy=='online' or (isinstance(self.policy,dict) and self.policy.get(str((len(self.seen),len(self.obligations))),False)) or self.policy=='at'+str(len(self.seen)) or self.policy=='patch'+str(len(self.obligations)))))
        self.spent+=int(take)
        return take
    def plan(self,query):
        need=[k for k in self.obligations if k in query]
        if any(k not in self.memory for k in need):return None
        return {k:self.memory[k] for k in need}
