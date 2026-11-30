#!/usr/bin/env python3
"""Foreground middleware pilot; bounded local authorization, owner-scoped events."""
import argparse, getpass, json, os, pathlib, time, uuid
import run
from supabase_session import Api, validate_receipt, owner_state, owner_ref
from claim import reserve

PENDING='/rest/v1/raf_bench_pending_v1?select=job_id,owner_id,request_text,request_sha256&order=created_at,job_id&limit=4'
EVENTS='/rest/v1/raf_bench_events_v1'
RECEIPTS='/rest/v1/raf_bench_receipts_v1'

def validate_batch(rows,owner):
    run.require(type(rows)==list and len(rows)<=4,'batch limit')
    out=[]; seen=set()
    for j in rows:
        raw=j['request_text'].encode('utf-8'); d=run.parse(raw); h=run.sha(raw)
        run.require(j['owner_id']==owner and d['job_id']==j['job_id'] and h==j['request_sha256'],'job binding')
        run.require(d['job_id'] not in seen,'duplicate job')
        seen.add(d['job_id']);out.append((raw,d,h))
    return out

def event(api,owner,sid,log,kind,code,job=None,digest=None):
    row=dict(owner_id=owner,session_id=sid,job_id=job,request_sha256=digest,event_type=kind,code=code)
    log.write(json.dumps(dict(row,local_utc_epoch=time.time()),sort_keys=True)+'\n')
    log.flush();os.fsync(log.fileno())
    api.request(EVENTS,row,'POST')

def consume(api,owner,sid,log,item,state):
    raw,d,h=item; job=d['job_id']
    path=RECEIPTS+'?select=receipt_text,receipt_sha256&job_id=eq.'+job
    event(api,owner,sid,log,'JOB_STARTED','DISPATCHED',job,h)
    try:
        existing=api.request(path)
        run.require(type(existing)==list and len(existing)<=1,'receipt lookup')
        if existing:
            b=existing[0]['receipt_text'].encode('utf-8')
            run.require(run.sha(b)==existing[0]['receipt_sha256'],'server hash')
            validate_receipt(b,d,h,owner)
        else:
            cid=reserve(api,state,owner,job,h)
            local=state/(job+'-'+h+'.json')
            if not local.exists():local=run.execute(raw,owner_ref(owner),h,state=state,claim_id=cid)
            run.require(local.is_file() and not local.is_symlink(),'local receipt file')
            with local.open('rb') as f:b=f.read(32769)
            run.require(len(b)<=32768,'receipt size')
            validate_receipt(b,d,h,owner,cid)
            api.request(RECEIPTS,dict(job_id=job,owner_id=owner,request_sha256=h,receipt_text=b.decode('utf-8'),receipt_sha256=run.sha(b)),'POST')
            reread=api.request(path)
            run.require(len(reread)==1 and reread[0]['receipt_text'].encode('utf-8')==b and reread[0]['receipt_sha256']==run.sha(b),'server readback')
        event(api,owner,sid,log,'JOB_RETURNED','READBACK_VERIFIED',job,h)
        print('RECEIPTED',job,flush=True)
    except Exception:
        try:event(api,owner,sid,log,'JOB_FAILED','EXECUTION_OR_TRANSPORT_ERROR',job,h)
        except Exception:print('EVENT_UPLOAD_PENDING_LOCAL',flush=True)
        raise

def watch(api,owner,state,minutes,interval,on_return=None):
    run.require(type(minutes)==int and 1<=minutes<=120 and type(interval)==int and 10<=interval<=60,'session bounds')
    state.mkdir(parents=True,exist_ok=True,mode=0o700)
    run.require(state.is_dir() and not state.is_symlink() and state.stat().st_uid==os.getuid() and state.stat().st_mode&0o077==0,'private state')
    lock=state/'middleware.lock'
    fd=os.open(lock,os.O_CREAT|os.O_EXCL|os.O_WRONLY,0o600);os.close(fd)
    sid=str(uuid.uuid4());deadline=time.monotonic()+minutes*60
    try:
        fd=os.open(state/('events-'+sid+'.jsonl'),os.O_CREAT|os.O_EXCL|os.O_WRONLY,0o600)
        with os.fdopen(fd,'w',encoding='utf-8') as log:
            code='SESSION_ERROR'
            try:
                event(api,owner,sid,log,'SESSION_STARTED','LOCAL_AUTHORIZED')
                while time.monotonic()<deadline:
                    for item in validate_batch(api.request(PENDING),owner):
                        if time.monotonic()>=deadline:break
                        consume(api,owner,sid,log,item,state)
                        if on_return is not None:on_return(item[1]['job_id'])
                    delay=min(interval,max(0,deadline-time.monotonic()))
                    if delay:time.sleep(delay)
                code='TIME_LIMIT'
            except KeyboardInterrupt:code='USER_STOP'
            finally:
                try:event(api,owner,sid,log,'SESSION_STOPPED',code)
                except Exception:print('EVENT_UPLOAD_PENDING_LOCAL',flush=True)
    finally:lock.unlink()
def main():
    p=argparse.ArgumentParser();p.add_argument('--authorize-session',action='store_true');p.add_argument('--minutes',type=int,default=30);p.add_argument('--interval',type=int,default=15);a=p.parse_args()
    run.require(a.authorize_session,'explicit local authorization required')
    run.require(1<=a.minutes<=120 and 10<=a.interval<=60,'session bounds')
    api=Api(input('Supabase project ref: ').strip(),getpass.getpass('Publishable key: ').strip())
    owner=api.login(input('Supabase Auth email: ').strip(),getpass.getpass('Password: '))
    print('AUTH_UID',owner,flush=True)
    watch(api,owner,owner_state(owner),a.minutes,a.interval)
if __name__=='__main__':main()
