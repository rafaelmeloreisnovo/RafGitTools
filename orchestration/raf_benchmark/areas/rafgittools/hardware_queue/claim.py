"""Durable per-job reservation. No automatic expiry, deletion or reassignment."""
import os, re, uuid
import run
BASE='/rest/v1/raf_bench_claims_v1'
FIELDS={'job_id','owner_id','request_sha256','claim_id'}
def reserve(api,state,owner,job,digest):
    run.require(str(uuid.UUID(owner))==owner and len(digest)==64 and all(c in '0123456789abcdef' for c in digest),'claim identity')
    run.require(type(job)==str and re.fullmatch('[A-Za-z0-9_-]{1,64}',job),'job identity')
    path=state/('claim-'+job+'-'+digest+'.lock')
    try:
        fd=os.open(path,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600)
    except FileExistsError:pass
    else:
        with os.fdopen(fd,'w') as stream:
            stream.write(str(uuid.uuid4()));stream.flush();os.fsync(stream.fileno())
        fd=os.open(state,os.O_RDONLY|os.O_DIRECTORY)
        try:os.fsync(fd)
        finally:os.close(fd)
    run.require(path.is_file() and not path.is_symlink() and path.stat().st_mode&0o077==0,'private claim')
    with path.open() as stream:cid=stream.read(37)
    run.require(str(uuid.UUID(cid))==cid,'claim journal')
    row=dict(job_id=job,owner_id=owner,request_sha256=digest,claim_id=cid)
    url=BASE+'?select=job_id,owner_id,request_sha256,claim_id&job_id=eq.'+job
    def lookup():
        rows=api.request(url);run.require(type(rows)==list and len(rows)<=1,'claim response')
        if rows:run.require(rows[0]==row,'BLOCKED_CLAIM_HELD_BY_OTHER_DEVICE')
        return bool(rows)
    if not lookup():
        try:api.request(BASE,row,'POST')
        except Exception:
            if not lookup():raise
        run.require(lookup(),'claim readback')
    return cid
