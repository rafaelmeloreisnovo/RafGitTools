"""Independent synthetic CRC32C and signed Q16 references; no producer claims."""
SIZE=4096
TASKS={'crc32c4096':(SIZE,32),'q16signed4096':(SIZE,32)}
LABELS={'crc32c4096':['bitwise','nibble'], 'q16signed4096':['division','magnitude_shift']}

def expected(job,mix):
    n=SIZE; rounds=job['rounds']; seed=job['seed']; total=0
    if job['workload']=='crc32c4096':
        table=[]
        for i in range(256):
            c=i
            for _ in range(8):c=(c>>1)^(0x82f63b78 if c&1 else 0)
            table.append(c)
        for r in range(rounds):
            c=0xffffffff
            for i in range(n):c=(c>>8)^table[(c^mix(seed+r*n+i))&255]
            total+=c^0xffffffff
        return dict(checksum_u64=total,bytes=n*rounds,crc_messages=rounds)
    if job['workload']!='q16signed4096':raise ValueError('workload')
    for r in range(rounds):
        for i in range(n):
            x=mix(seed+r*n+i);a=(x&0xffff)-32768;b=((x>>16)&0xffff)-32768;p=a*b
            total+=(-1 if p<0 else 1)*(abs(p)//65536)
    return dict(checksum_u64=total&((1<<64)-1),q16_products=n*rounds)
