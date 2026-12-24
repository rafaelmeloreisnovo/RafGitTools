#!/usr/bin/env python3
"""One explicitly authorized, bounded batch; no daemon or remote code."""
import argparse,json,pathlib,re,subprocess,sys
import run
INBOX='benchmark/inbox-v1'
def select(entries):
    run.require(type(entries)==list and len(entries)<=20,'queue limit')
    ids=[]
    for e in entries:
        run.require(type(e)==dict and e.get('type')=='file' and type(e.get('name'))==str and re.fullmatch('[A-Za-z0-9_-]{1,64}\\.json',e['name']) and type(e.get('size'))==int and 0<e['size']<=4096,'invalid inbox entry')
        ids.append(e['name'][:-5])
    run.require(len(ids)==len(set(ids)),'duplicate job')
    return sorted(ids)
def main():
    p=argparse.ArgumentParser();p.add_argument('--authorize-session',action='store_true');a=p.parse_args()
    run.require(a.authorize_session,'local session consent required')
    run.call(['gh','auth','status','--hostname','github.com'])
    ref=json.loads(run.call(['gh','api',f'repos/{run.REPO}/git/ref/heads/{INBOX}']))['object']['sha']
    run.require(type(ref)==str and re.fullmatch('[0-9a-f]{40}',ref),'invalid inbox ref')
    jobs=select(json.loads(run.call(['gh','api',f'repos/{run.REPO}/contents/{run.QUEUE}?ref={ref}'])))
    # Validate the whole batch before executing any job. Every fetch is commit-pinned.
    pending=[]
    for job in jobs:
        raw,_=run.fetch(ref,job);d=run.parse(raw);run.require(d['job_id']==job,'job mismatch')
        receipt=pathlib.Path.home()/'.local/state/rafbenchmark'/(job+'-'+run.sha(raw)+'.json')
        if receipt.exists():
            row=json.loads(receipt.read_bytes());payload=row['payload'];encoded=json.dumps(payload,sort_keys=True,separators=(',',':')).encode()
            run.require(row['payload_sha256']==run.sha(encoded) and payload['request_sha256']==run.sha(raw) and payload['job']==d,'receipt mismatch')
            print('ALREADY_RECEIPTED',job)
        else: pending.append(job)
    for job in pending:
        subprocess.run([sys.executable,str(run.ROOT/'run.py'),'--job',job,'--ref',ref,'--authorize-local'],check=True,timeout=120)
    print('SESSION_COMPLETE',ref,'jobs',len(jobs),'executed',len(pending))
if __name__=='__main__':main()
