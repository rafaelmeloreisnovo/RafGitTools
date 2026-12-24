"""Local child process: fixed C workload only, with clocks outside the kernel."""
import ctypes, json, pathlib, sys, time
import evidence

def measure(so, d):
    lib=ctypes.CDLL(str(so)); f=lib.raf_rel
    f.argtypes=[ctypes.c_uint64,ctypes.c_uint,ctypes.c_uint,ctypes.c_uint];f.restype=ctypes.c_uint64
    crc=lib.raf_crc32c;crc.argtypes=[ctypes.c_uint32,ctypes.c_char_p,ctypes.c_uint];crc.restype=ctypes.c_uint32
    q=lib.raf_q16;q.argtypes=[ctypes.c_int32,ctypes.c_int32];q.restype=ctypes.c_int64
    evidence.require(crc(0,b'123456789',9)==0xe3069283 and q(32768,32768)==16384 and q(-32768,32768)==-16384,'KAT')
    n,limit=evidence.TASKS[d['workload']]
    evidence.require(type(d['rounds'])==int and 1<=d['rounds']<=limit and type(d['samples'])==int and 1<=d['samples']<=7,'worker bounds')
    args=(d['seed'],n,d['rounds'])
    if d['workload'] in evidence.bit_workloads.TASKS:
        native=lib.raf_bitbench;native.argtypes=[ctypes.c_uint64,ctypes.c_uint,ctypes.c_uint,ctypes.c_uint];native.restype=ctypes.c_uint64
        kind=0 if d['workload']=='crc32c4096' else 1
        def f(seed,n,rounds,mode):return native(seed,rounds,mode,kind)
    ref=f(*args,1);counts=evidence.expected_counts(d)
    evidence.require(f(*args,0)==ref==counts['checksum_u64'],'independent differential')
    samples=[]
    for sample in range(d['samples']):
        row={}
        for mode in ((1,0) if sample%2==0 else (0,1)):
            t=time.monotonic_ns();out=f(*args,mode);elapsed=time.monotonic_ns()-t
            evidence.require(out==ref and elapsed>0,'result');row['dense_ns' if mode else 'sparse_ns']=elapsed
        samples.append(row)
    return dict(samples=samples,checksum=ref,counts=counts)

if __name__=='__main__':
    raw=sys.stdin.buffer.read(4097);evidence.require(0<len(raw)<=4096,'worker input')
    print(json.dumps(measure(pathlib.Path(sys.argv[1]),json.loads(raw)),allow_nan=False))
