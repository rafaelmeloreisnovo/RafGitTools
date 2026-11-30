"""Adversarial oracle, native bounds and independently rehashed receipt tests."""
import ctypes,json,pathlib,subprocess,tempfile,itertools,random
import evidence as e
import run

def rejects(fn):
    try:fn()
    except (ValueError,KeyError,TypeError):return
    raise AssertionError('invalid accepted')

with tempfile.TemporaryDirectory() as td:
    so=pathlib.Path(td)/'k.so'
    subprocess.run(['cc','-std=c11','-O2','-Wall','-Wextra','-Werror','-fPIC','-shared',str(run.ROOT/'kernel.c'),'-o',str(so)],check=True)
    f=ctypes.CDLL(str(so)).raf_rel;f.argtypes=[ctypes.c_uint64,ctypes.c_uint,ctypes.c_uint,ctypes.c_uint];f.restype=ctypes.c_uint64
    cases=0
    for n in (1,2,7,16,64,192,256,3840):
        for seed in (0,1,42,2**32-1,2**64-1):
            for rounds in (1,2):
                expected=e.oracle(seed,n,rounds)
                brute=0;pairs=0;active=0
                for r in range(rounds):
                    bits=[i for i in range(n) if e.mix(seed+r*n+i)&7==0]
                    active+=len(bits)
                    for i,j in itertools.combinations(bits,2):brute+=i*n+j+1;pairs+=1
                assert expected['checksum_u64']==brute and expected['active_pairs']==pairs and expected['active_positions']==active
                assert f(seed,n,rounds,0)==f(seed,n,rounds,1)==brute
                cases+=1
    for n,r,d in [(0,1,0),(3841,1,0),(1,0,0),(1,257,0),(1,1,2)]:assert f(0,n,r,d)==e.MASK
    job=dict(schema='raf.hardware-bench.v1',job_id='ADVERSARIAL',workload='relmat256',rounds=1,samples=2,seed=42,input='SYNTHETIC_ONLY',claim_allowed=False)
    h=e.sha(e.canonical(job));o=e.oracle(42,256,1)
    p=dict(schema='raf.hardware-receipt.v1',job=job,request_sha256=h,claim_allowed=False,state='PASS_SCOPED_SYNTHETIC',output_checksum_u64=o['checksum_u64'],rounds_per_sample=1,samples=[dict(dense_ns=10,sparse_ns=4),dict(dense_ns=20,sparse_ns=6)],dense_median_ns=15,sparse_median_ns=5,work_counts=o,kernel_sha256='a'*64,binary_sha256='b'*64,controller_sha256='c'*64)
    def encode(v):return e.canonical(dict(payload=v,payload_sha256=e.sha(e.canonical(v))))
    assert e.validate(encode(p),job,h)['payload']==p
    changes=[dict(output_checksum_u64=0),dict(dense_median_ns=16),dict(samples=[]),dict(samples=[dict(dense_ns=True,sparse_ns=1)]*2),dict(rounds_per_sample=2),dict(work_counts=dict(o,active_pairs=0)),dict(kernel_sha256='invalid'),dict(claim_allowed=True),dict(request_sha256='wrong'),dict(state='PASS_GLOBAL')]
    for delta in changes:rejects(lambda:e.validate(encode(dict(p,**delta)),job,h))
    rejects(lambda:e.validate(b'{"payload":{},"payload":{},"payload_sha256":"x"}',job,h))
print(f'PASS_SCOPED: {cases} dense/sparse/algebraic/enumerated cases, 5 native bounds, 11 adversarial receipts')
