#!/usr/bin/env python3
"""Owner-scoped Supabase transport. No GitHub credentials, remote code or daemon."""
import argparse, getpass, json, os, pathlib, re, urllib.request, urllib.error, uuid
import run
import evidence
from claim import reserve
class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self,*args,**kwargs): return None
class Api:
    def __init__(self,ref,key):
        run.require(re.fullmatch('[a-z0-9]{20}',ref) is not None,'project ref')
        run.require(key.startswith('sb_publishable_'),'use publishable key only, never secret/service role')
        self.base='https://'+ref+'.supabase.co';self.key=key;self.jwt=None
        self.opener=urllib.request.build_opener(NoRedirect())
    def request(self,path,body=None,method='GET'):
        headers={'apikey':self.key,'Accept':'application/json'}
        if self.jwt: headers['Authorization']='Bearer '+self.jwt
        if body is not None: headers['Content-Type']='application/json'
        if method=='POST' and path.startswith('/rest/'): headers['Prefer']='return=minimal'
        req=urllib.request.Request(self.base+path,data=None if body is None else json.dumps(body).encode(),headers=headers,method=method)
        try:
            with self.opener.open(req,timeout=30) as response:
                b=response.read(2_000_001);run.require(len(b)<=2_000_000,'response too large')
                return json.loads(b) if b else None
        except urllib.error.HTTPError as e: raise RuntimeError('Supabase HTTP '+str(e.code)) from None
    def login(self,email,password):
        x=self.request('/auth/v1/token?grant_type=password',{'email':email,'password':password},'POST')
        self.jwt=x['access_token'];return str(uuid.UUID(x['user']['id']))
def owner_state(owner):
    run.require(type(owner)==str and str(uuid.UUID(owner))==owner,'canonical owner')
    root=pathlib.Path.home()/'.local/state/rafbenchmark'
    for path in (root,root/'owners',root/'owners'/owner):
        path.mkdir(parents=True,exist_ok=True,mode=0o700)
        st=path.lstat()
        run.require(path.is_dir() and not path.is_symlink() and st.st_uid==os.getuid() and st.st_mode&0o077==0,'private owner state')
    return root/'owners'/owner
def owner_ref(owner):return 'SUPABASE_OWNER_MAILBOX_V2:'+owner
def validate_receipt(raw,job,expected,owner=None,claim_id=None):
    r=evidence.validate(raw,job,expected)
    if owner is not None:run.require(r['payload']['request_ref']==owner_ref(owner),'receipt owner binding')
    if claim_id is not None:run.require(r['payload'].get('claim_id')==claim_id,'claim binding')
    return r

def dispatch(api,owner):
    state=owner_state(owner)
    jobs=api.request('/rest/v1/raf_bench_jobs_v1?select=job_id,owner_id,request_text,request_sha256&order=created_at,job_id&limit=21')
    run.require(type(jobs)==list and len(jobs)<=20,'batch limit; partition before execution')
    todo=[]
    for j in jobs:
        raw=j['request_text'].encode('utf-8');d=run.parse(raw);h=run.sha(raw)
        run.require(j['owner_id']==owner and d['job_id']==j['job_id'] and h==j['request_sha256'],'job binding')
        todo.append((raw,d,h))
    for raw,d,h in todo:
        job=d['job_id'];path='/rest/v1/raf_bench_receipts_v1?select=receipt_text,receipt_sha256&job_id=eq.'+job
        existing=api.request(path)
        run.require(type(existing)==list and len(existing)<=1,'receipt lookup')
        if existing:
            b=existing[0]['receipt_text'].encode();run.require(run.sha(b)==existing[0]['receipt_sha256'],'server receipt hash');validate_receipt(b,d,h,owner)
            print('ALREADY_RECEIPTED',job);continue
        cid=reserve(api,state,owner,job,h)
        local=state/(job+'-'+h+'.json')
        if not local.exists(): local=run.execute(raw,owner_ref(owner),h,state=state,claim_id=cid)
        run.require(local.is_file() and not local.is_symlink(),'local receipt file')
        with local.open('rb') as stream:b=stream.read(32769)
        run.require(len(b)<=32768,'receipt size');validate_receipt(b,d,h,owner,cid)
        api.request('/rest/v1/raf_bench_receipts_v1',{'job_id':job,'owner_id':owner,'request_sha256':h,'receipt_text':b.decode('utf-8'),'receipt_sha256':run.sha(b)},'POST')
        reread=api.request(path);run.require(len(reread)==1 and reread[0]['receipt_text'].encode()==b and reread[0]['receipt_sha256']==run.sha(b),'server readback')
        print('RECEIPTED',job,run.sha(b))
    print('SESSION_COMPLETE',len(todo))
def main():
    p=argparse.ArgumentParser();p.add_argument('--authorize-session',action='store_true');p.add_argument('--identity-only',action='store_true');a=p.parse_args()
    run.require(a.identity_only or a.authorize_session,'local consent required')
    api=Api(input('Supabase project ref: ').strip(),getpass.getpass('Publishable key: ').strip())
    owner=api.login(input('Supabase Auth email: ').strip(),getpass.getpass('Password: '))
    print('AUTH_UID',owner)
    if not a.identity_only:dispatch(api,owner)
if __name__=='__main__':main()
