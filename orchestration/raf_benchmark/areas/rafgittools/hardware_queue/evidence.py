"""Independent algebraic oracle for the bounded synthetic pair benchmark."""
import hashlib, json, statistics
import bit_workloads
MASK=(1<<64)-1
TASKS={'relmat256':(256,256),'triad20':(3840,4),**bit_workloads.TASKS}
def require(ok,msg):
    if not ok: raise ValueError(msg)
def mix(x):
    x&=MASK
    x=((x^(x>>30))*0xbf58476d1ce4e5b9)&MASK
    x=((x^(x>>27))*0x94d049bb133111eb)&MASK
    return x^(x>>31)
def oracle(seed,n,rounds):
    require(type(n)==int and 1<=n<=3840 and type(rounds)==int and 1<=rounds<=256 and type(seed)==int and 0<=seed<=MASK,'oracle bounds')
    # For each active j, contribution from all earlier i is n*sum(i)+count*(j+1).
    total=0; pairs=0; active=0
    for r in range(rounds):
        count=0; prefix=0
        for j in range(n):
            if mix(seed+r*n+j)&7==0:
                total+=n*prefix+count*(j+1);pairs+=count;prefix+=j;count+=1
        active+=count
    return {'checksum_u64':total&MASK,'active_positions':active,'active_pairs':pairs,'candidate_pairs':rounds*n*(n-1)//2}
def expected_counts(job):
    if job['workload'] in bit_workloads.TASKS:return bit_workloads.expected(job,mix)
    n,_=TASKS[job['workload']];return oracle(job['seed'],n,job['rounds'])
def canonical(o):return json.dumps(o,sort_keys=True,separators=(',',':'),allow_nan=False).encode()
def sha(b):return hashlib.sha256(b).hexdigest()
def unique(items):
    d={}
    for k,v in items:
        require(k not in d,'duplicate key');d[k]=v
    return d
def validate(raw,job,expected):
    require(type(raw)==bytes and 0<len(raw)<=32768,'receipt size')
    r=json.loads(raw,object_pairs_hook=unique);require(type(r)==dict and set(r)=={'payload','payload_sha256'},'receipt fields')
    p=r['payload'];require(type(p)==dict and r['payload_sha256']==sha(canonical(p)),'receipt payload hash')
    require(p['schema']=='raf.hardware-receipt.v1' and p['job']==job and p['request_sha256']==expected and p['claim_allowed'] is False and p['state']=='PASS_SCOPED_SYNTHETIC','receipt binding')
    o=expected_counts(job)
    if job['workload'] in bit_workloads.TASKS:require(p.get('strategy_labels')==bit_workloads.LABELS[job['workload']],'strategy labels')
    require(type(p['output_checksum_u64'])==int and p['output_checksum_u64']==o['checksum_u64'],'oracle mismatch')
    require(p['rounds_per_sample']==job['rounds'],'rounds')
    samples=p['samples'];require(type(samples)==list and len(samples)==job['samples'],'sample count')
    for s in samples:
        require(type(s)==dict and set(s)=={'dense_ns','sparse_ns'} and all(type(v)==int and 0<v<=120_000_000_000 for v in s.values()),'sample shape/range')
    for k in ('dense','sparse'):
        median=p[k+'_median_ns'];require(type(median) in (int,float) and median==statistics.median(s[k+'_ns'] for s in samples),'median')
    if 'work_counts' in p:require(p['work_counts']==o,'work count mismatch')
    for k in ('kernel_sha256','binary_sha256','controller_sha256'):
        v=p[k];require(type(v)==str and len(v)==64 and all(c in '0123456789abcdef' for c in v),'artifact hash')
    return r
