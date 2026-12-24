"""Explicit private Drive outbox, exact-byte readback, preallocated IDs."""
import json,os,re,uuid,urllib.request,urllib.error
import run,evidence
from archive_receipts import archive,publish
from supabase_session import NoRedirect
ID=re.compile('[A-Za-z0-9_-]{1,256}')
FIELDS='id,name,parents,shared,trashed,mimeType,capabilities(canAddChildren)'
class Drive:
    def __init__(self,token):
        run.require(type(token)==str and 0<len(token)<=4096 and not any(c.isspace() for c in token),'Drive token')
        self.token=token;self.opener=urllib.request.build_opener(urllib.request.ProxyHandler({}),NoRedirect())
    def request(self,path,body=None,kind=None):
        headers={'Authorization':'Bearer '+self.token,'Cache-Control':'no-store'}
        if kind:headers['Content-Type']=kind
        req=urllib.request.Request('https://www.googleapis.com'+path,data=body,headers=headers)
        try:
            with self.opener.open(req,timeout=30) as r:b=r.read(65537)
        except urllib.error.HTTPError as e:
            if e.code==404:return None
            raise RuntimeError('Drive HTTP '+str(e.code)) from None
        run.require(len(b)<=65536,'Drive response size');return b
    def metadata(self,id):
        run.require(ID.fullmatch(id),'Drive ID');b=self.request('/drive/v3/files/'+id+'?fields='+FIELDS);return json.loads(b) if b is not None else None
    def new_id(self):
        return json.loads(self.request('/drive/v3/files/generateIds?count=1&space=drive'))['ids'][0]
    def read(self,id):return self.request('/drive/v3/files/'+id+'?alt=media')
    def create(self,id,folder,name,raw):
        boundary='raf_'+uuid.uuid4().hex
        meta=evidence.canonical(dict(id=id,name=name,parents=[folder],mimeType='application/json'))
        body=b'--'+boundary.encode()+b'\r\nContent-Type: application/json; charset=UTF-8\r\n\r\n'+meta+b'\r\n--'+boundary.encode()+b'\r\nContent-Type: application/json\r\n\r\n'+raw+b'\r\n--'+boundary.encode()+b'--\r\n'
        return self.request('/upload/drive/v3/files?uploadType=multipart&fields=id',body,'multipart/related; boundary='+boundary)

def private_folder(drive,folder):
    run.require(ID.fullmatch(folder),'folder id');m=drive.metadata(folder)
    run.require(m and m['id']==folder and m['shared'] is False and m['trashed'] is False and m['mimeType']=='application/vnd.google-apps.folder' and m['capabilities']['canAddChildren'] is True,'private writable folder required')

def send(drive,folder,path):
    private_folder(drive,folder)
    run.require(path.is_file() and not path.is_symlink() and path.stat().st_mode&0o077==0,'private source')
    with path.open('rb') as f:raw=f.read(32769)
    run.require(0<len(raw)<=32768 and path.name.endswith('.json'),'archive size/type')
    binding=dict(folder=folder,name=path.name,sha256=run.sha(raw));journal=path.with_name(path.name+'.drive-id.json')
    if not journal.exists():
        id=drive.new_id();run.require(ID.fullmatch(id),'generated id')
        publish(journal,evidence.canonical(dict(binding=binding,id=id)))
    run.require(journal.is_file() and not journal.is_symlink() and journal.stat().st_mode&0o077==0,'private journal')
    with journal.open('rb') as f:j=json.loads(f.read(4097))
    run.require(j['binding']==binding and ID.fullmatch(j['id']),'upload journal binding');id=j['id']
    if drive.metadata(id) is None:
        try:drive.create(id,folder,path.name,raw)
        except Exception:
            if drive.metadata(id) is None:raise
    m=drive.metadata(id);run.require(m and m['id']==id and m['name']==path.name and m['parents']==[folder] and m['shared'] is False and m['trashed'] is False and m['mimeType']=='application/json','Drive metadata readback')
    run.require(drive.read(id)==raw,'Drive exact byte readback')
    return dict(id=id,**binding)

def sync_job(api,drive,folder,owner,state,job):
    receipt,manifest=archive(api,owner,state,job)
    results=[send(drive,folder,p) for p in (receipt,manifest)]
    publish(receipt.with_name(receipt.name+'.drive-receipt.json'),evidence.canonical(dict(state='DRIVE_READBACK_VERIFIED',files=results,claim_allowed=False)))
    return results

def main():
    import argparse,getpass
    from supabase_session import Api,owner_state
    p=argparse.ArgumentParser();p.add_argument('--job',required=True);p.add_argument('--folder',required=True);p.add_argument('--authorize-upload',action='store_true');a=p.parse_args()
    run.require(a.authorize_upload,'explicit private upload consent')
    api=Api(input('Supabase project ref: ').strip(),getpass.getpass('Publishable key: ').strip());owner=api.login(input('Supabase Auth email: ').strip(),getpass.getpass('Password: '))
    drive=Drive(getpass.getpass('Short-lived Drive OAuth token: '));private_folder(drive,a.folder)
    print(json.dumps(sync_job(api,drive,a.folder,owner,owner_state(owner),a.job)))
if __name__=='__main__':main()
