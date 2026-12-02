/* Synthetic reference kernels; no clock, heap or platform API in compute. */
#include <stdint.h>
uint64_t raf_mix(uint64_t x) { x ^= x >> 30; x *= UINT64_C(0xbf58476d1ce4e5b9); x ^= x >> 27; x *= UINT64_C(0x94d049bb133111eb); return x ^ (x >> 31); }
uint64_t raf_rel(uint64_t seed, unsigned n, unsigned rounds, unsigned dense) {
    if(n==0 || n>3840 || rounds==0 || rounds>256 || dense>1) return UINT64_MAX;
    uint64_t sum=0;
    for(unsigned r=0;r<rounds;r++) {
        unsigned a[3840], k=0;
        unsigned char active[3840];
        for(unsigned i=0;i<n;i++) { unsigned on=(raf_mix(seed+r*(uint64_t)n+i)&7)==0; active[i]=(unsigned char)on; if(on) a[k++]=i; }
        if(dense) {
            for(unsigned i=0;i<n;i++) for(unsigned j=i+1;j<n;j++) if(active[i]&&active[j]) sum+=(uint64_t)i*n+j+1;
        } else for(unsigned i=0;i<k;i++) for(unsigned j=i+1;j<k;j++) sum+=(uint64_t)a[i]*n+a[j]+1;
    }
    return sum;
}
uint32_t raf_crc32c(uint32_t c, const unsigned char *p, unsigned n) {
    c=~c; for(unsigned i=0;i<n;i++){c^=p[i];for(unsigned b=0;b<8;b++)c=(c>>1)^(UINT32_C(0x82f63b78)&(0u-(c&1u)));}return ~c;
}
int64_t raf_q16(int32_t a,int32_t b) { return ((int64_t)a*b)/65536; }
/* Two strategies for the same synthetic input, never an arbitrary executable. */
uint64_t raf_bitbench(uint64_t seed,unsigned rounds,unsigned mode,unsigned kind) {
    if(!rounds || rounds>32 || mode>1 || kind>1) return UINT64_MAX;
    uint64_t sum=0;
    static const uint32_t nib[16]={0x00000000u,0x105ec76fu,0x20bd8edeu,0x30e349b1u,0x417b1dbcu,0x5125dad3u,0x61c69362u,0x7198540du,0x82f63b78u,0x92a8fc17u,0xa24bb5a6u,0xb21572c9u,0xc38d26c4u,0xd3d3e1abu,0xe330a81au,0xf36e6f75u};
    for(unsigned r=0;r<rounds;r++) {
        uint32_t c=UINT32_MAX;
        for(unsigned i=0;i<4096;i++) {
            uint64_t x=raf_mix(seed+(uint64_t)r*4096+i);
            if(kind==0) {
                c^=(uint32_t)(x&255u);
                if(mode) for(unsigned b=0;b<8;b++) c=(c>>1)^(UINT32_C(0x82f63b78)&(0u-(c&1u)));
                else {c=(c>>4)^nib[c&15u];c=(c>>4)^nib[c&15u];}
            } else {
                int32_t a=(int32_t)(x&65535u)-32768,b=(int32_t)((x>>16)&65535u)-32768;
                int64_t p=(int64_t)a*b;
                int64_t q=mode?p/65536:(p<0?-(int64_t)((uint64_t)(-p)>>16):(int64_t)((uint64_t)p>>16));
                sum+=(uint64_t)q;
            }
        }
        if(kind==0) sum+=(uint32_t)~c;
    }
    return sum;
}
