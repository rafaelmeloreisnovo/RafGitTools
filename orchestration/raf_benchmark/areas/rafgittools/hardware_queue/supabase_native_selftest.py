"""Real C compute with simulated Supabase transport; no credentials or live data."""
import json,os,pathlib,tempfile
import run
import claim
import supabase_session as s
OWNER='00000000-0000-4000-8000-000000000101'
def make_job(id,workload,rounds):
    d=dict(schema='raf.hardware-bench.v1',job_id=id,workload=workload,rounds=rounds,samples=2,seed=42,input='SYNTHETIC_ONLY',claim_allowed=False)
    raw=json.dumps(d).encode();return dict(job_id=id,owner_id=OWNER,request_text=raw.decode(),request_sha256=run.sha(raw))
class Api:
    def __init__(self): self.jobs=[make_job('SYNTH-A','relmat256',32),make_job('SYNTH-B','triad20',2)];self.receipts={};self.claims={};self.fail=True
    def request(self,path,body=None,method='GET'):
        if path==claim.BASE and method=='POST':
            assert body['job_id'] not in self.claims;self.claims[body['job_id']]=body;return None
        if path.startswith(claim.BASE+'?'):
            j=path.rsplit('=eq.',1)[-1];return [self.claims[j]] if j in self.claims else []
        if path.startswith('/rest/v1/raf_bench_jobs_v1?'):return self.jobs
        if method=='POST':
            if self.fail:self.fail=False;raise RuntimeError('simulated lost transport before insert')
            assert body['owner_id']==OWNER and body['receipt_sha256']==run.sha(body['receipt_text'].encode());assert body['job_id'] not in self.receipts
            self.receipts[body['job_id']]=body;return None
        j=path.rsplit('=eq.',1)[-1];return [self.receipts[j]] if j in self.receipts else []
with tempfile.TemporaryDirectory() as td:
    os.environ['HOME']=td;api=Api()
    try:s.dispatch(api,OWNER);raise AssertionError('failure hidden')
    except RuntimeError:pass
    state=s.owner_state(OWNER);files=list(state.glob('*.json'));assert len(files)==1 and not api.receipts
    original=files[0].read_bytes();s.dispatch(api,OWNER);assert len(api.receipts)==2 and files[0].read_bytes()==original
    s.dispatch(api,OWNER);assert len(list(state.glob('*.json')))==2
    for row in api.receipts.values():
        p=json.loads(row['receipt_text'])['payload'];assert p['output_checksum_u64']>0 and len(p['samples'])==2 and p['claim_allowed'] is False
        print(p['job']['job_id'],p['output_checksum_u64'],p['dense_median_ns'],p['sparse_median_ns'])
    other='00000000-0000-4000-8000-000000000102'
    assert s.owner_state(other)!=state and not list(s.owner_state(other).glob('*.json'))
    row=api.receipts['SYNTH-A'];raw=row['receipt_text'].encode();job=json.loads(row['receipt_text'])['payload']['job']
    try:s.validate_receipt(raw,job,row['request_sha256'],other);raise AssertionError('cross-owner receipt accepted')
    except ValueError:pass
    api.jobs[0]['owner_id']='wrong'
    try:s.dispatch(api,OWNER);raise AssertionError('owner mismatch accepted')
    except ValueError:pass
    api.jobs[0]['owner_id']=OWNER;api.receipts['SYNTH-A']['receipt_text']='{}'
    try:s.dispatch(api,OWNER);raise AssertionError('corrupt receipt accepted')
    except ValueError:pass
print('PASS_SCOPED: 2 native executions, upload retry, replay, owner mismatch, receipt corruption; mock transport')
