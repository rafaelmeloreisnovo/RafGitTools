"""Explicit owner-scoped reconciliation of one immutable local session journal."""
import argparse,getpass,json,math,re,uuid
import run
from supabase_session import Api,owner_state
EVENTS='/rest/v1/raf_bench_events_v1'
FIELDS={'owner_id','session_id','job_id','request_sha256','event_type','code'}
CODES={'SESSION_STARTED':{'LOCAL_AUTHORIZED'},'SESSION_STOPPED':{'TIME_LIMIT','USER_STOP','SESSION_ERROR'},'JOB_STARTED':{'DISPATCHED'},'JOB_RETURNED':{'READBACK_VERIFIED'},'JOB_FAILED':{'EXECUTION_OR_TRANSPORT_ERROR'}}
def read_journal(path,owner,sid):
    run.require(str(uuid.UUID(owner))==owner and str(uuid.UUID(sid))==sid,'identity')
    run.require(path.is_file() and not path.is_symlink(),'journal file')
    with path.open('rb') as f:raw=f.read(262145)
    run.require(0<len(raw)<=262144 and raw.endswith(b'\n'),'journal size or partial tail')
    out=[];seen=set()
    for line in raw.splitlines():
        d=json.loads(line,object_pairs_hook=run.pairs)
        run.require(type(d)==dict and set(d)==FIELDS|{'local_utc_epoch'},'journal fields')
        stamp=d.pop('local_utc_epoch');run.require(type(stamp) in (int,float) and math.isfinite(stamp),'local time')
        run.require(d['owner_id']==owner and d['session_id']==sid,'journal scope')
        kind=d['event_type'];job=d['job_id'];digest=d['request_sha256']
        run.require(kind in CODES and d['code'] in CODES[kind],'event code')
        if kind.startswith('SESSION_'):run.require(job is None and digest is None,'session event')
        else:run.require(type(job)==str and re.fullmatch('[A-Za-z0-9_-]{1,64}',job) and type(digest)==str and re.fullmatch('[a-f0-9]{64}',digest),'job event')
        key=(kind,job);run.require(key not in seen,'duplicate journal event');seen.add(key);out.append(d)
    run.require(len(out)<=512 and out[0]['event_type']=='SESSION_STARTED','journal bounds/start')
    return out

def lookup(api,row):
    path=EVENTS+'?select='+','.join(sorted(FIELDS))+'&owner_id=eq.'+row['owner_id']+'&session_id=eq.'+row['session_id']+'&event_type=eq.'+row['event_type']+'&job_id='+('is.null' if row['job_id'] is None else 'eq.'+row['job_id'])
    got=api.request(path);run.require(type(got)==list and len(got)<=1,'event identity')
    if got:run.require(got[0]==row,'remote event conflict')
    return bool(got)

def replay(api,rows):
    sent=0
    for row in rows:
        if lookup(api,row):continue
        try:api.request(EVENTS,row,'POST')
        except Exception:
            # Lost acknowledgment or concurrent insert: accept only exact readback.
            if not lookup(api,row):raise
        run.require(lookup(api,row),'event readback');sent+=1
    return sent

def main():
    p=argparse.ArgumentParser();p.add_argument('--session-id',required=True);p.add_argument('--authorize-replay',action='store_true');a=p.parse_args()
    run.require(a.authorize_replay,'explicit replay consent')
    sid=str(uuid.UUID(a.session_id));api=Api(input('Supabase project ref: ').strip(),getpass.getpass('Publishable key: ').strip());owner=api.login(input('Supabase Auth email: ').strip(),getpass.getpass('Password: '))
    state=owner_state(owner);run.require(not (state/'middleware.lock').exists(),'stop active middleware before replay')
    rows=read_journal(state/('events-'+sid+'.jsonl'),owner,sid)
    print('EVENTS_RECONCILED',len(rows),'submitted_or_recovered',replay(api,rows))
if __name__=='__main__':main()
