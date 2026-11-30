#!/usr/bin/env python3
import ctypes,json,pathlib,subprocess,tempfile
import run
with tempfile.TemporaryDirectory() as td:
    so=pathlib.Path(td)/'test.so'
    subprocess.run(['cc','-std=c11','-O2','-Wall','-Wextra','-Werror','-fPIC','-shared',str(run.ROOT/'kernel.c'),'-o',str(so)],check=True)
    l=ctypes.CDLL(str(so));f=l.raf_rel;f.argtypes=[ctypes.c_uint64,ctypes.c_uint,ctypes.c_uint,ctypes.c_uint];f.restype=ctypes.c_uint64
    for n in [1,64,192,256,3840]:
        for seed in [0,1,42,2**32-1]: assert f(seed,n,2,0)==f(seed,n,2,1)
    c=l.raf_crc32c;c.argtypes=[ctypes.c_uint32,ctypes.c_char_p,ctypes.c_uint];c.restype=ctypes.c_uint32;assert c(0,b'123456789',9)==0xe3069283
    q=l.raf_q16;q.argtypes=[ctypes.c_int32,ctypes.c_int32];q.restype=ctypes.c_int64;assert q(-32768,32768)==-16384 and q(32768,32768)==16384
    j=dict(schema='raf.hardware-bench.v1',job_id='TEST',workload='triad20',rounds=1,samples=1,seed=42,input='SYNTHETIC_ONLY',claim_allowed=False); assert run.parse(json.dumps(j).encode())==j
    for k,v in [('rounds',True),('rounds',5),('job_id','../x'),('workload','shell'),('claim_allowed',True),('samples',0),('input','PRIVATE')]:
        try: run.parse(json.dumps(dict(j,**{k:v})).encode());raise AssertionError(k)
        except ValueError: pass
print('PASS_SCOPED: 20 differential, 3 KAT, 8 parser cases')
