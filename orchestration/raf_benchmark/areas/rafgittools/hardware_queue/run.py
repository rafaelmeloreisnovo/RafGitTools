#!/usr/bin/env python3
"""Hosted controller; fixed synthetic native workload, no remote code execution."""
import argparse, base64, ctypes, hashlib, json, os, pathlib, platform, re, shutil, statistics, subprocess, tempfile, time
import evidence
ROOT=pathlib.Path(__file__).resolve().parent
REPO='rafaelmeloreisnovo/RafGitTools'
QUEUE='orchestration/raf_benchmark/areas/rafgittools/hardware_queue/requests'
TASKS={'relmat256':(256,256), 'triad20':(3840,4)}
def require(ok,msg):
    if not ok: raise ValueError(msg)
def pairs(p):
    d={}
    for k,v in p:
        require(k not in d,'duplicate JSON key'); d[k]=v
    return d
def parse(raw):
    require(0<len(raw)<=4096,'size'); d=json.loads(raw,object_pairs_hook=pairs)
    require(type(d)==dict and set(d)=={'schema','job_id','workload','rounds','samples','seed','input','claim_allowed'},'schema fields')
    require(d['schema']=='raf.hardware-bench.v1' and type(d['job_id'])==str and re.fullmatch('[A-Za-z0-9_-]{1,64}',d['job_id']),'identity')
    require(type(d['workload'])==str and d['workload'] in TASKS and d['input']=='SYNTHETIC_ONLY' and d['claim_allowed'] is False,'allowlist')
    for k,lo,hi in [('rounds',1,TASKS[d['workload']][1]),('samples',1,7),('seed',0,2**32-1)]: require(type(d[k])==int and lo<=d[k]<=hi,k)
    return d
def call(args, timeout=30):
    return subprocess.run(args,check=True,timeout=timeout,stdout=subprocess.PIPE,stderr=subprocess.PIPE).stdout
def fetch(ref,job):
    require(re.fullmatch('[0-9a-f]{40}',ref) and re.fullmatch('[A-Za-z0-9_-]{1,64}',job),'pin/job')
    call(['gh','auth','status','--hostname','github.com'])
    d=json.loads(call(['gh','api',f'repos/{REPO}/contents/{QUEUE}/{job}.json?ref={ref}']))
    require(d['type']=='file' and d['size']<=4096 and d['encoding']=='base64','remote input')
    raw=base64.b64decode(d['content'].replace('\n',''),validate=True)
    require(hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()==d['sha'],'blob mismatch')
    return raw,d['sha']
def sha(b): return hashlib.sha256(b).hexdigest()
def main():
    p=argparse.ArgumentParser(); p.add_argument('--job',required=True); p.add_argument('--ref',required=True); p.add_argument('--authorize-local',action='store_true'); a=p.parse_args()
    require(a.authorize_local,'local consent required')
    raw,blob=fetch(a.ref,a.job); d=parse(raw); require(d['job_id']==a.job,'job mismatch')
    print(execute(raw,a.ref,blob))
def execute(raw,source_ref,source_blob,state=None):
    d=parse(raw); job=d['job_id']
    state=pathlib.Path.home()/'.local/state/rafbenchmark' if state is None else pathlib.Path(state)
    state.mkdir(parents=True,exist_ok=True,mode=0o700)
    require(state.is_dir() and not state.is_symlink() and state.stat().st_uid==os.getuid() and state.stat().st_mode&0o077==0,'private state')
    receipt=state/(job+'-'+sha(raw)+'.json'); require(not receipt.exists(),'already receipted')
    root=pathlib.Path.home()/'.local/state/rafbenchmark'
    root.mkdir(parents=True,exist_ok=True,mode=0o700)
    require(root.is_dir() and not root.is_symlink() and root.stat().st_uid==os.getuid() and root.stat().st_mode&0o077==0,'private global state')
    lock=root/'run.lock'; fd=os.open(lock,os.O_CREAT|os.O_EXCL|os.O_WRONLY,0o600); os.close(fd)
    try:
        require(not receipt.exists(),'already receipted after lock')
        with tempfile.TemporaryDirectory(dir=state) as td:
            so=pathlib.Path(td)/'kernel.so'; source=(ROOT/'kernel.c').read_bytes(); src=pathlib.Path(td)/'kernel.c';src.write_bytes(source)
            cc=shutil.which('clang') or shutil.which('cc'); require(cc is not None,'compiler missing')
            call([cc,'-std=c11','-O2','-Wall','-Wextra','-Werror','-fPIC','-shared',str(src),'-o',str(so)])
            lib=ctypes.CDLL(str(so)); f=lib.raf_rel; f.argtypes=[ctypes.c_uint64,ctypes.c_uint,ctypes.c_uint,ctypes.c_uint];f.restype=ctypes.c_uint64
            crc=lib.raf_crc32c;crc.argtypes=[ctypes.c_uint32,ctypes.c_char_p,ctypes.c_uint];crc.restype=ctypes.c_uint32
            q=lib.raf_q16;q.argtypes=[ctypes.c_int32,ctypes.c_int32];q.restype=ctypes.c_int64
            require(crc(0,b'123456789',9)==0xe3069283 and q(32768,32768)==16384 and q(-32768,32768)==-16384,'KAT')
            n=TASKS[d['workload']][0]; args=(d['seed'],n,d['rounds']); ref=f(*args,1); counts=evidence.oracle(*args); require(f(*args,0)==ref==counts['checksum_u64'],'independent differential')
            samples=[]
            for sample in range(d['samples']):
                row={}
                for mode in ((1,0) if sample%2==0 else (0,1)):
                    t=time.monotonic_ns(); out=f(*args,mode); elapsed=time.monotonic_ns()-t;require(out==ref and elapsed>0,'result');row['dense_ns' if mode else 'sparse_ns']=elapsed
                samples.append(row)
            data={'schema':'raf.hardware-receipt.v1','job':d,'request_ref':source_ref,'request_blob':source_blob,'request_sha256':sha(raw),'kernel_sha256':sha(source),'binary_sha256':sha(so.read_bytes()),'controller_sha256':sha(pathlib.Path(__file__).read_bytes()),'compiler':call([cc,'--version']).decode().splitlines()[0],'machine':platform.machine(),'process_bits':ctypes.sizeof(ctypes.c_void_p)*8,'system':platform.system(),'samples':samples,'dense_median_ns':statistics.median(x['dense_ns'] for x in samples),'sparse_median_ns':statistics.median(x['sparse_ns'] for x in samples),'output_checksum_u64':ref,'work_counts':counts,'measurement_protocol':'RAF_ALTERNATING_ORACLE_V2','rounds_per_sample':d['rounds'],'state':'PASS_SCOPED_SYNTHETIC','claim_allowed':False,'attestation':'TOKEN_VAZIO_INDEPENDENT_DEVICE'}
            encoded=json.dumps(data,sort_keys=True,separators=(',',':')).encode(); out=json.dumps({'payload':data,'payload_sha256':sha(encoded)},indent=2).encode()
            tmp=pathlib.Path(td)/'receipt.json'
            fd=os.open(tmp,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600)
            with os.fdopen(fd,'wb') as stream:
                stream.write(out);stream.flush();os.fsync(stream.fileno())
            os.link(tmp,receipt)
            directory=os.open(state,os.O_RDONLY|os.O_DIRECTORY)
            try:os.fsync(directory)
            finally:os.close(directory)
            require(receipt.read_bytes()==out,'readback');return receipt
    finally: lock.unlink()
if __name__=='__main__': main()
