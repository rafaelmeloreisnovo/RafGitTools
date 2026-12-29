"""Prepare verified exact-byte receipts for private Drive custody, without cloud write credentials."""
import argparse,getpass,json,os,pathlib,re
import run, evidence
from supabase_session import Api,owner_state,validate_receipt
from claim import BASE

def read_one(api,path):
    rows=api.request(path);run.require(type(rows)==list and len(rows)==1,'expected single row');return rows[0]
def publish(path,raw):
    try:fd=os.open(path,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,0o600)
    except FileExistsError:
        run.require(path.is_file() and not path.is_symlink() and path.stat().st_mode&0o077==0,'private archive file')
        with path.open('rb') as f:run.require(f.read(len(raw)+1)==raw,'archive conflict')
        return False
    with os.fdopen(fd,'wb') as f:f.write(raw);f.flush();os.fsync(f.fileno())
    fd=os.open(path.parent,os.O_RDONLY|os.O_DIRECTORY)
    try:os.fsync(fd)
    finally:os.close(fd)
    run.require(path.read_bytes()==raw,'archive readback');return True

def archive(api,owner,state,job):
    run.require(type(job)==str and re.fullmatch('[A-Za-z0-9_-]{1,64}',job),'job identity')
    suffix='&job_id=eq.'+job
    j=read_one(api,'/rest/v1/raf_bench_jobs_v1?select=job_id,owner_id,request_text,request_sha256'+suffix)
    raw=j['request_text'].encode('utf-8');d=run.parse(raw);h=run.sha(raw)
    run.require(j['job_id']==d['job_id']==job and j['owner_id']==owner and j['request_sha256']==h,'job identity/hash')
    c=read_one(api,BASE+'?select=job_id,owner_id,request_sha256,claim_id'+suffix)
    run.require(c['job_id']==job and c['owner_id']==owner and c['request_sha256']==h,'claim identity')
    r=read_one(api,'/rest/v1/raf_bench_receipts_v1?select=job_id,owner_id,request_sha256,claim_id,receipt_text,receipt_sha256'+suffix)
    b=r['receipt_text'].encode('utf-8');digest=run.sha(b)
    run.require(r['job_id']==job and r['owner_id']==owner and r['request_sha256']==h and r['receipt_sha256']==digest and r['claim_id']==c['claim_id'],'receipt row binding')
    validate_receipt(b,d,h,owner,c['claim_id'])
    dest=state/'archive';dest.mkdir(mode=0o700,exist_ok=True)
    run.require(dest.is_dir() and not dest.is_symlink() and dest.stat().st_uid==os.getuid() and dest.stat().st_mode&0o077==0,'private archive directory')
    stem=job+'-'+digest
    receipt=dest/(stem+'.json');manifest=dest/(stem+'.manifest.json')
    publish(receipt,b)
    info=dict(schema='raf.benchmark-archive.v1',job_id=job,owner_id=owner,request_sha256=h,claim_id=c['claim_id'],receipt_sha256=digest,receipt_bytes=len(b),receipt_file=receipt.name,archive_state='LOCAL_VERIFIED_DRIVE_NOT_SYNCED',claim_allowed=False)
    publish(manifest,evidence.canonical(info)+b'\n')
    return receipt,manifest

def main():
    p=argparse.ArgumentParser();p.add_argument('--job',required=True);p.add_argument('--authorize-export',action='store_true');a=p.parse_args();run.require(a.authorize_export,'explicit export consent')
    api=Api(input('Supabase project ref: ').strip(),getpass.getpass('Publishable key: ').strip());owner=api.login(input('Supabase Auth email: ').strip(),getpass.getpass('Password: '))
    for path in archive(api,owner,owner_state(owner),a.job):print(path)
if __name__=='__main__':main()
