#!/usr/bin/env python3
"""Mock GitHub transport; actual local native compute and receipts."""
import os,pathlib,subprocess,sys,tempfile,json,hashlib
import session
for entries in [[],[{'type':'file','name':'B.json','size':100},{'type':'file','name':'A.json','size':100}]]:
    assert session.select(entries)==([] if not entries else ['A','B'])
for entries in [[{'type':'symlink','name':'A.json','size':1}],[{'type':'file','name':'../A.json','size':1}],[{'type':'file','name':'A.json','size':1}]*2,[{'type':'file','name':'A.json','size':1}]*21]:
    try: session.select(entries);raise AssertionError('invalid queue accepted')
    except ValueError:pass
with tempfile.TemporaryDirectory() as tmp:
    tmp=pathlib.Path(tmp);bindir=tmp/'bin';bindir.mkdir();home=tmp/'home';home.mkdir()
    gh=bindir/'gh';gh.write_text('''#!/usr/bin/env python3
import sys,json,base64,hashlib
args=sys.argv[1:]
if args[0]=='auth': sys.exit(0)
assert args[0]=='api'
e=args[1];ref='1'*40
if '/git/ref/heads/' in e: print(json.dumps({'object':{'sha':ref}}));sys.exit(0)
assert e.endswith('?ref='+ref)
jobs={}
for id,workload,rounds in [('OMEGA92-RELMAT256','relmat256',32),('OMEGA92-TRIAD20','triad20',2)]:
    jobs[id+'.json']=(json.dumps(dict(schema='raf.hardware-bench.v1',job_id=id,workload=workload,rounds=rounds,samples=5,seed=42,input='SYNTHETIC_ONLY',claim_allowed=False),indent=2)+'\\n').encode()
name=e.split('?')[0].rsplit('/',1)[-1]
if name=='requests': print(json.dumps([dict(type='file',name=n,size=len(b)) for n,b in jobs.items()]));sys.exit(0)
b=jobs[name];print(json.dumps(dict(type='file',size=len(b),encoding='base64',content=base64.b64encode(b).decode(),sha=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\\0'+b).hexdigest())))
''');gh.chmod(0o700)
    env=dict(os.environ,HOME=str(home),PATH=str(bindir)+os.pathsep+os.environ['PATH']);cmd=[sys.executable,str(session.run.ROOT/'session.py'),'--authorize-session']
    for n in [2,0]:
        out=subprocess.run(cmd,env=env,check=True,capture_output=True,text=True,timeout=30).stdout
        assert f'executed {n}' in out;print(out.strip())
    paths=sorted((home/'.local/state/rafbenchmark').glob('*.json'));assert len(paths)==2
    for p in paths:
        r=json.loads(p.read_bytes());v=r['payload'];b=json.dumps(v,sort_keys=True,separators=(',',':')).encode();assert hashlib.sha256(b).hexdigest()==r['payload_sha256'];assert len(v['samples'])==5 and v['claim_allowed'] is False
        print(v['job']['job_id'],'dense_ns',v['dense_median_ns'],'sparse_ns',v['sparse_median_ns'],'checksum',v['output_checksum_u64'])
    # Corruption must prevent a subsequent session from treating receipt as completed.
    r=json.loads(paths[0].read_bytes());r['payload']['dense_median_ns']=0;paths[0].write_text(json.dumps(r));assert subprocess.run(cmd,env=env,capture_output=True,timeout=30).returncode!=0
print('PASS_SCOPED: 6 selector cases, 2 local executions, replay skip, receipt corruption rejection; mock transport')
