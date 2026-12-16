// N113: one cooperative warp per independently fitted rank sequence.
// T,G,A are compile-time dimensions. No target or language data in this file.
extern "C" {
__device__ unsigned next32(unsigned &s) {
    s ^= s << 13; s ^= s >> 17; s ^= s << 5; return s;
}
__device__ double reduce32(double x) {
    for (int d=16; d; d/=2) x += __shfl_down_sync(0xffffffff,x,d);
    return x;
}
__device__ double gram(const unsigned char *q, const int *key,
                       const int *windows, const double *quad, int g) {
    int j=windows[g];
    return quad[((key[q[j]]*A+key[q[j+1]])*A+key[q[j+2]])*A+key[q[j+3]]];
}
__device__ bool contains(const unsigned char *q, const int *windows,int g,int c) {
    int j=windows[g];
    return q[j]==c || q[j+1]==c || q[j+2]==c || q[j+3]==c;
}
__global__ void structure(const unsigned char *table, const int *windows,
                          unsigned short *freq, unsigned short *offsets,
                          unsigned short *affected) {
    int row=blockIdx.x;
    if (threadIdx.x) return;
    const unsigned char *q=table+((long long)row)*T;
    unsigned short *f=freq+row*83, *o=offsets+row*84;
    unsigned short *out=affected+((long long)row)*(4*G);
    int sizes[83]={0}, cursor[83];
    for(int c=0;c<83;++c) f[c]=0;
    for(int j=0;j<T;++j) ++f[q[j]];
    for(int g=0;g<G;++g) {
        int j=windows[g];
        for(int k=0;k<4;++k) {
            bool first=true;
            for(int h=0;h<k;++h) if(q[j+h]==q[j+k]) first=false;
            if(first) ++sizes[q[j+k]];
        }
    }
    o[0]=0;
    for(int c=0;c<83;++c) {o[c+1]=o[c]+sizes[c];cursor[c]=o[c];}
    for(int g=0;g<G;++g) {
        int j=windows[g];
        for(int k=0;k<4;++k) {
            bool first=true;
            for(int h=0;h<k;++h) if(q[j+h]==q[j+k]) first=false;
            if(first) out[cursor[q[j+k]]++]=g;
        }
    }
}
__global__ void initialize(const unsigned char *table,const int *windows,
                          const unsigned short *freq,const double *quad,
                          const double *mono,const int *initial,
                          int *current,int *bestkey,int *counts,double *cache,
                          double *totals,unsigned long long *accepted) {
    int row=blockIdx.x, lane=threadIdx.x;
    __shared__ unsigned char q[T];
    __shared__ int key[83], lc[A];
    const unsigned short *f=freq+row*83;
    for(int j=lane;j<T;j+=32) q[j]=table[((long long)row)*T+j];
    for(int c=lane;c<83;c+=32) {
        key[c]=initial[row*83+c];
        current[row*83+c]=bestkey[row*83+c]=key[c];
    }
    for(int c=lane;c<A;c+=32) lc[c]=0;
    __syncwarp();
    if(!lane) for(int c=0;c<83;++c) lc[key[c]]+=f[c];
    __syncwarp();
    double sum=0;
    for(int g=lane;g<G;g+=32) {
        double v=gram(q,key,windows,quad,g);
        cache[((long long)row)*G+g]=v;sum+=v;
    }
    for(int c=lane;c<A;c+=32) {
        counts[row*A+c]=lc[c];sum+=mono[c*(T+1)+lc[c]];
    }
    sum=reduce32(sum);
    if(!lane) {totals[row*2]=totals[row*2+1]=sum;accepted[row]=0;}
}
__global__ void advance(const unsigned char *table,const int *windows,
                       const unsigned short *freq,const unsigned short *offsets,
                       const unsigned short *affected,const double *quad,
                       const double *mono,const double *temperatures,
                       int *current,int *bestkey,int *counts,double *cache,
                       double *totals,unsigned *rng,unsigned long long *accepted,
                       int start,int steps,int traceSteps,int *traceI,double *traceD) {
    int row=blockIdx.x,lane=threadIdx.x;
    const unsigned short *f=freq+row*83,*o=offsets+row*84;
    const unsigned short *af=affected+((long long)row)*(4*G);
    __shared__ unsigned char q[T];
    __shared__ int key[83], bk[83], lc[A];
    __shared__ double cached[G], total,best,u;
    __shared__ unsigned state;
    __shared__ unsigned long long acc;
    __shared__ int first,second,old,letter,mass,active,take,improved;
    for(int j=lane;j<T;j+=32) q[j]=table[((long long)row)*T+j];
    for(int c=lane;c<83;c+=32) {key[c]=current[row*83+c];bk[c]=bestkey[row*83+c];}
    for(int c=lane;c<A;c+=32) lc[c]=counts[row*A+c];
    for(int g=lane;g<G;g+=32) cached[g]=cache[((long long)row)*G+g];
    if(!lane) {total=totals[row*2];best=totals[row*2+1];state=rng[row];acc=accepted[row];}
    __syncwarp();
    for(int step=0;step<steps;++step) {
        if(!lane) {
            unsigned r1=next32(state),r2=next32(state),r3=next32(state),r4=next32(state);
            first=r1%83;second=(r2%10<8)?-1:int(r3%83);
            old=key[first];letter=second<0?int(r3%A):key[second];
            mass=int(f[first])-(second<0?0:int(f[second]));
            active=(old!=letter);take=0;improved=0;
            u=(double(r4)+0.5)/4294967296.0;
            if(active) {key[first]=letter;if(second>=0) key[second]=old;}
        }
        __syncwarp();
        double delta=0;
        if(active) {
            if(!lane) delta=mono[old*(T+1)+lc[old]-mass]+mono[letter*(T+1)+lc[letter]+mass]
                               -mono[old*(T+1)+lc[old]]-mono[letter*(T+1)+lc[letter]];
            for(int i=o[first]+lane;i<o[first+1];i+=32) {
                int g=af[i];delta+=gram(q,key,windows,quad,g)-cached[g];
            }
            if(second>=0) for(int i=o[second]+lane;i<o[second+1];i+=32) {
                int g=af[i];if(!contains(q,windows,g,first)) delta+=gram(q,key,windows,quad,g)-cached[g];
            }
        }
        delta=reduce32(delta);
        if(!lane && active) {
            take=(delta>=0 || u<exp(delta/temperatures[start+step]));
            if(take) {
                ++acc;lc[old]-=mass;lc[letter]+=mass;total+=delta;
                if(total>best) {best=total;improved=1;}
            } else {key[first]=old;if(second>=0) key[second]=letter;}
        }
        __syncwarp();
        if(take) {
            for(int i=o[first]+lane;i<o[first+1];i+=32) {int g=af[i];cached[g]=gram(q,key,windows,quad,g);}
            if(second>=0) for(int i=o[second]+lane;i<o[second+1];i+=32) {
                int g=af[i];if(!contains(q,windows,g,first)) cached[g]=gram(q,key,windows,quad,g);
            }
        }
        if(improved) for(int c=lane;c<83;c+=32) bk[c]=key[c];
        if(!lane && traceSteps) {
            long long z=((long long)row*traceSteps+start+step);
            traceI[z*4]=first;traceI[z*4+1]=second;traceI[z*4+2]=letter;traceI[z*4+3]=take;
            traceD[z*3]=delta;traceD[z*3+1]=total;traceD[z*3+2]=best;
        }
        __syncwarp();
    }
    for(int c=lane;c<83;c+=32) {current[row*83+c]=key[c];bestkey[row*83+c]=bk[c];}
    for(int c=lane;c<A;c+=32) counts[row*A+c]=lc[c];
    for(int g=lane;g<G;g+=32) cache[((long long)row)*G+g]=cached[g];
    if(!lane) {totals[row*2]=total;totals[row*2+1]=best;rng[row]=state;accepted[row]=acc;}
}
}
