"""Middleware control-flow test with simulated API, clock and native runner."""
import hashlib,json,pathlib,sys,tempfile,types

def require(ok,msg):
    if not ok:raise ValueError(msg)
def sha(b):return hashlib.sha256(b).hexdigest()
def canonical(p):return json.dumps(p,sort_keys=True,separators=(',',':')).encode()
def validate_receipt(b,d,h,owner=None,claim_id=None):
    r=json.loads(b);p=r['payload'];require(r['payload_sha256']==sha(canonical(p)) and p['job']==d and p['request_sha256']==h,'receipt binding');return r
fake=types.ModuleType('run');fake.require=require;fake.parse=json.loads;fake.sha=sha
sys.modules['run']=fake
adapter=types.ModuleType('supabase_session');adapter.Api=object;adapter.validate_receipt=validate_receipt;adapter.owner_state=lambda owner:None;adapter.owner_ref=lambda owner:'SUPABASE_OWNER_MAILBOX_V2:'+owner;sys.modules['supabase_session']=adapter
claim=types.ModuleType('claim');claim.reserve=lambda *a:'synthetic-claim';sys.modules['claim']=claim
import middleware as m
owner='owner'; calls=[]
def job(n):
    d={'job_id':n};raw=json.dumps(d).encode();return dict(job_id=n,owner_id=owner,request_text=raw.decode(),request_sha256=sha(raw))
class Api:
    def __init__(self):self.events=[];self.receipts={};self.poll=0
    def request(self,path,body=None,method='GET'):
        if path==m.PENDING:
            self.poll+=1
            return [job(n) for n in (['A'] if self.poll==1 else ['A','B']) if n not in self.receipts]
        if path==m.EVENTS:self.events.append(body);return None
        if path==m.RECEIPTS:
            self.receipts[body['job_id']]=body;return None
        return [self.receipts[path.rsplit('=eq.',1)[-1]]] if path.rsplit('=eq.',1)[-1] in self.receipts else []
class Clock:
    def __init__(self):self.t=0
    def monotonic(self):return self.t
    def time(self):return self.t
    def sleep(self,d):self.t+=d
m.time=Clock()
with tempfile.TemporaryDirectory() as td:
    state=pathlib.Path(td)/'state'
    def execute(raw,ref,h,state=None,claim_id=None):
        d=json.loads(raw);calls.append(d['job_id']);p=dict(job=d,request_sha256=h);f=state/(d['job_id']+'-'+h+'.json');f.write_bytes(canonical(dict(payload=p,payload_sha256=sha(canonical(p)))));return f
    fake.execute=execute;api=Api();m.watch(api,owner,state,1,10)
    assert calls==['A','B'] and len(api.receipts)==2 and api.poll==6
    assert [e['event_type'] for e in api.events]==['SESSION_STARTED','JOB_STARTED','JOB_RETURNED','JOB_STARTED','JOB_RETURNED','SESSION_STOPPED']
    assert api.events[-1]['code']=='TIME_LIMIT' and not (state/'middleware.lock').exists()
    assert len(list(state.glob('events-*.jsonl')))==1
    for bad in [[job('A'),job('A')],[dict(job('A'),owner_id='wrong')],[dict(job('A'),request_sha256='bad')],[job(str(i)) for i in range(5)]]:
        try:m.validate_batch(bad,owner);raise AssertionError('invalid batch')
        except ValueError:pass
    class Fail(Api):
        def request(self,path,body=None,method='GET'):
            if path==m.PENDING:return [job('C')]
            if path==m.RECEIPTS:raise RuntimeError('transport failed')
            return super().request(path,body,method)
    api=Fail();m.time=Clock()
    try:m.watch(api,owner,state,1,10);raise AssertionError('failure not propagated')
    except RuntimeError:pass
    assert [e['event_type'] for e in api.events]==['SESSION_STARTED','JOB_STARTED','JOB_FAILED','SESSION_STOPPED']
    assert api.events[-1]['code']=='SESSION_ERROR' and not (state/'middleware.lock').exists()
print('PASS_SCOPED simulated API/clock/native runner: dynamic arrival, return readback, expiry, four invalid batches, failure events, lock release')
