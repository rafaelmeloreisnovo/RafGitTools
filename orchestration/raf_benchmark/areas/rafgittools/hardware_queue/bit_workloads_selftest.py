import ctypes,json,os,pathlib,subprocess,tempfile
import run,evidence
with tempfile.TemporaryDirectory() as td:
    os.environ['HOME']=td
    so=pathlib.Path(td)/'bits.so'
    subprocess.run(['cc','-std=c11','-O2','-Wall','-Wextra','-Werror','-shared','-fPIC',str(run.ROOT/'kernel.c'),'-o',str(so)],check=True)
    f=ctypes.CDLL(str(so)).raf_bitbench;f.argtypes=[ctypes.c_uint64,ctypes.c_uint,ctypes.c_uint,ctypes.c_uint];f.restype=ctypes.c_uint64
    count=0
    for kind,work in enumerate(('crc32c4096','q16signed4096')):
        for seed in (0,1,42,2**32-1):
            for rounds in (1,2,32):
                d=dict(schema='raf.hardware-bench.v1',job_id='BITS',workload=work,rounds=rounds,samples=2,seed=seed,input='SYNTHETIC_ONLY',claim_allowed=False)
                assert f(seed,rounds,0,kind)==f(seed,rounds,1,kind)==evidence.expected_counts(d)['checksum_u64'];count+=1
        raw=json.dumps(d).encode();p=run.execute(raw,'TEST',run.sha(raw));r=evidence.validate(p.read_bytes(),d,run.sha(raw))['payload'];print(work,r['work_counts'],r['dense_median_ns'],r['sparse_median_ns'])
    for r,m,k in [(0,0,0),(33,0,0),(1,2,0),(1,0,2)]:assert f(0,r,m,k)==evidence.MASK
print(f'PASS_SCOPED {count} three-way cases, 2 native receipts, 4 bounds')
