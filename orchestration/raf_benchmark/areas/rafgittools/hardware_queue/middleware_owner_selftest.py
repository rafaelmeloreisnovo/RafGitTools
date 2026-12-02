"""Actual native compute, simulated Supabase and clock, per-owner local state."""
import json,os,pathlib,tempfile
import run, middleware as m, supabase_session as s
import claim
A='00000000-0000-4000-8000-000000000101'
B='00000000-0000-4000-8000-000000000102'
def job(id,owner):
    d=dict(schema='raf.hardware-bench.v1',job_id=id,workload='relmat256',rounds=1,samples=1,seed=42,input='SYNTHETIC_ONLY',claim_allowed=False);raw=json.dumps(d).encode();return dict(job_id=id,owner_id=owner,request_text=raw.decode(),request_sha256=run.sha(raw))
class Clock:
    def __init__(self):self.t=0
    def monotonic(self):return self.t
    def time(self):return self.t
    def sleep(self,d):self.t+=d
class Api:
    def __init__(self):self.events=[];self.receipts={};self.claims={};self.poll=0;self.lost_ack=True
    def request(self,path,body=None,method='GET'):
        if path==claim.BASE and method=='POST':
            assert body['job_id'] not in self.claims;self.claims[body['job_id']]=body;return None
        if path.startswith(claim.BASE+'?'):
            j=path.rsplit('=eq.',1)[-1];return [self.claims[j]] if j in self.claims else []
        if path==m.PENDING:
            self.poll+=1;return [job(n,A) for n in (['A'] if self.poll==1 else ['A','B']) if n not in self.receipts]
        if path==m.EVENTS:self.events.append(body);return None
        if path==m.RECEIPTS:
            self.receipts[body['job_id']]=body
            if self.lost_ack:self.lost_ack=False;raise RuntimeError('lost ACK after commit')
            return None
        j=path.rsplit('=eq.',1)[-1];return [self.receipts[j]] if j in self.receipts else []
with tempfile.TemporaryDirectory() as td:
    os.environ['HOME']=td;state=s.owner_state(A);other=s.owner_state(B);m.time=Clock();api=Api()
    m.watch(api,A,state,1,10)
    assert not api.lost_ack and len(api.receipts)==2 and len(list(state.glob('*.json')))==2 and not list(other.glob('*.json'))
    assert [e['event_type'] for e in api.events]==['SESSION_STARTED','JOB_STARTED','JOB_RETURNED','JOB_STARTED','JOB_RETURNED','SESSION_STOPPED']
    assert api.events[-1]['code']=='TIME_LIMIT' and not (state/'middleware.lock').exists()
    for row in api.receipts.values():
        payload=json.loads(row['receipt_text'])['payload'];assert payload['request_ref']==s.owner_ref(A)
        try:s.validate_receipt(row['receipt_text'].encode(),payload['job'],row['request_sha256'],B);raise AssertionError('cross owner')
        except ValueError:pass
    for invalid in ('../escape','not-a-uuid'):
        try:s.owner_state(invalid);raise AssertionError('invalid owner')
        except ValueError:pass
    lock=state.parent.parent/'run.lock';lock.touch(mode=0o600)
    j=job('LOCKED',B)
    try:run.execute(j['request_text'].encode(),s.owner_ref(B),j['request_sha256'],state=other);raise AssertionError('concurrent compute')
    except FileExistsError:pass
    lock.unlink()
    other.chmod(0o755)
    try:s.owner_state(B);raise AssertionError('public state')
    except ValueError:pass
print('PASS_SCOPED native middleware: two dynamic jobs, six events, isolated state, two cross-owner receipt rejections, invalid owner, global compute lock and ACL rejection')
