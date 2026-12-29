import json,os,pathlib,tempfile,uuid
import archive_receipts as a,run,supabase_session as s
OWNER='00000000-0000-4000-8000-000000000101';CID='00000000-0000-4000-8000-000000000102'
class Api:
    def request(self,path):
        if 'raf_bench_jobs_v1?' in path:return [j]
        if 'raf_bench_claims_v1?' in path:return [c]
        if 'raf_bench_receipts_v1?' in path:return [r]
        raise AssertionError(path)
with tempfile.TemporaryDirectory() as td:
    os.environ['HOME']=td;state=s.owner_state(OWNER)
    d=dict(schema='raf.hardware-bench.v1',job_id='ARCHIVE',workload='relmat256',rounds=1,samples=1,seed=42,input='SYNTHETIC_ONLY',claim_allowed=False);raw=json.dumps(d).encode();h=run.sha(raw)
    path=run.execute(raw,s.owner_ref(OWNER),h,state=state,claim_id=CID);b=path.read_bytes();common=dict(job_id='ARCHIVE',owner_id=OWNER,request_sha256=h)
    j=dict(common,request_text=raw.decode());c=dict(common,claim_id=CID);r=dict(c,receipt_text=b.decode(),receipt_sha256=run.sha(b))
    dest,manifest=a.archive(Api(),OWNER,state,'ARCHIVE');assert dest.read_bytes()==b and json.loads(manifest.read_bytes())['receipt_sha256']==run.sha(b)
    assert a.archive(Api(),OWNER,state,'ARCHIVE')==(dest,manifest)
    r['claim_id']=str(uuid.uuid4())
    try:a.archive(Api(),OWNER,state,'ARCHIVE');raise AssertionError('wrong claim')
    except ValueError:pass
    r['claim_id']=CID;dest.write_text('corrupt')
    try:a.archive(Api(),OWNER,state,'ARCHIVE');raise AssertionError('overwrite')
    except ValueError:pass
    assert dest.read_text()=='corrupt'
print('PASS_SCOPED archive: native receipt, exact bytes, manifest, repeat, wrong claim and conflict rejection')
