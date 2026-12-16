// N117 own interacting-population state mechanics. T,G,A,P compile-time only.
extern "C" {
__device__ unsigned next32(unsigned &s) {s^=s<<13;s^=s>>17;s^=s<<5;return s;}
__device__ double reduce32(double x) {
    for(int d=16;d;d/=2) x+=__shfl_down_sync(0xffffffff,x,d);return x;
}
__device__ double gram(const short *codes,const int *key,const int *w,const double *quad,int g) {
    int j=w[g];return quad[((key[codes[j]]*A+key[codes[j+1]])*A+key[codes[j+2]])*A+key[codes[j+3]]];
}
__device__ void form_codes(const unsigned char *raw,const unsigned char *first,
                          const unsigned char *repeat,const unsigned char *seen_n,
                          const unsigned long long *seen_lo,const unsigned long long *seen_hi,
                          const unsigned char *order,const int *key,short *codes,
                          int *freq,int *lc,int *inv,unsigned long long *pl,
                          unsigned long long *ph,int *bad) {
    int lane=threadIdx.x;
    for(int i=lane;i<83;i+=32) inv[order[i]]=i;
    for(int c=lane;c<82;c+=32) freq[c]=0;
    for(int c=lane;c<A;c+=32) lc[c]=0;
    if(!lane) {
        *bad=0;unsigned long long l=0,h=0;
        for(int i=0;i<83;++i) {
            pl[i]=l;ph[i]=h;int c=order[i];
            if(c<64) l|=1ull<<c;else h|=1ull<<(c-64);
        }
    }
    __syncwarp();
    for(int j=lane;j<T;j+=32) {
        int code=repeat[j];
        if(first[j]) {
            int p=inv[raw[j]];
            code=int(seen_n[j])+p-__popcll(pl[p]&seen_lo[j])-__popcll(ph[p]&seen_hi[j])-1;
        }
        codes[j]=code;
        if(code<0 || code>=82) atomicOr(bad,1);else atomicAdd(freq+code,1);
    }
    __syncwarp();
    if(!*bad) for(int c=lane;c<82;c+=32) atomicAdd(lc+key[c],freq[c]);
    __syncwarp();
}
__global__ void initialize(const unsigned char *raw,const unsigned char *first,
                           const unsigned char *repeat,const unsigned char *seen_n,
                           const unsigned long long *seen_lo,const unsigned long long *seen_hi,
                           const int *w,const double *quad,const double *mono,
                           unsigned char *orders,int *maps,unsigned char *bestorders,int *bestmaps,
                           short *allcodes,int *allfreq,int *allcounts,double *allcache,
                           double *totals,double *priors,unsigned long long *accepted,int *valid) {
    int row=blockIdx.x,lane=threadIdx.x;
    __shared__ unsigned char order[83];__shared__ int key[82],freq[82],lc[A],inv[83],bad;
    __shared__ short codes[T];__shared__ unsigned long long pl[83],ph[83];
    for(int c=lane;c<83;c+=32) order[c]=orders[row*83+c];
    for(int c=lane;c<82;c+=32) key[c]=maps[row*82+c];__syncwarp();
    form_codes(raw,first,repeat,seen_n,seen_lo,seen_hi,order,key,codes,freq,lc,inv,pl,ph,&bad);
    if(bad) {if(!lane) valid[row]=0;return;}
    for(int c=lane;c<83;c+=32) bestorders[row*83+c]=order[c];
    for(int c=lane;c<82;c+=32) {bestmaps[row*82+c]=key[c];allfreq[row*82+c]=freq[c];}
    for(int c=lane;c<A;c+=32) allcounts[row*A+c]=lc[c];
    for(int j=lane;j<T;j+=32) allcodes[((long long)row)*T+j]=codes[j];
    double grams=0,prior=0;
    for(int g=lane;g<G;g+=32) {double v=gram(codes,key,w,quad,g);allcache[((long long)row)*G+g]=v;grams+=v;}
    for(int c=lane;c<A;c+=32) prior+=mono[c*(T+1)+lc[c]];
    grams=reduce32(grams);prior=reduce32(prior);
    if(!lane) {totals[row*2]=totals[row*2+1]=grams+prior;priors[row]=prior;accepted[row*2]=accepted[row*2+1]=0;valid[row]=1;}
}
__global__ void fresh(const unsigned char *raw,const unsigned char *first,
                      const unsigned char *repeat,const unsigned char *seen_n,
                      const unsigned long long *seen_lo,const unsigned long long *seen_hi,
                      const int *w,const double *quad,const double *mono,
                      const unsigned char *orders,const int *maps,double *scores,int *valid) {
    int row=blockIdx.x,lane=threadIdx.x;
    __shared__ unsigned char order[83];__shared__ int key[82],freq[82],lc[A],inv[83],bad;
    __shared__ short codes[T];__shared__ unsigned long long pl[83],ph[83];
    for(int c=lane;c<83;c+=32) order[c]=orders[row*83+c];
    for(int c=lane;c<82;c+=32) key[c]=maps[row*82+c];__syncwarp();
    form_codes(raw,first,repeat,seen_n,seen_lo,seen_hi,order,key,codes,freq,lc,inv,pl,ph,&bad);
    if(bad) {if(!lane) {scores[row]=-1e300;valid[row]=0;}return;}
    double value=0;
    for(int g=lane;g<G;g+=32) value+=gram(codes,key,w,quad,g);
    for(int c=lane;c<A;c+=32) value+=mono[c*(T+1)+lc[c]];
    value=reduce32(value);if(!lane) {scores[row]=value;valid[row]=1;}
}
__global__ void advance(const int *firstpos,const int *w,const double *quad,const double *mono,
                        unsigned char *orders,int *maps,unsigned char *bestorders,int *bestmaps,
                        short *allcodes,int *allfreq,int *allcounts,double *allcache,
                        double *totals,double *priors,unsigned *rng,unsigned long long *accepted,
                        double temperature,int start,int steps,int traceSteps,int *traceI,double *traceD) {
    int row=blockIdx.x,lane=threadIdx.x;
    __shared__ unsigned char order[83],bq[83];__shared__ int key[82],bk[82],freq[82],lc[A];
    __shared__ short codes[T];__shared__ double cached[G],total,best,prior,trialprior,u;
    __shared__ unsigned state;__shared__ unsigned long long accf,accq;
    __shared__ int kind,index,second,old,letter,mass,legal,active,take,improved,a,b,nchanges;
    __shared__ int changed[P],oldcodes[P],newcodes[P];
    for(int c=lane;c<83;c+=32) {order[c]=orders[row*83+c];bq[c]=bestorders[row*83+c];}
    for(int c=lane;c<82;c+=32) {key[c]=maps[row*82+c];bk[c]=bestmaps[row*82+c];freq[c]=allfreq[row*82+c];}
    for(int c=lane;c<A;c+=32) lc[c]=allcounts[row*A+c];
    for(int j=lane;j<T;j+=32) codes[j]=allcodes[((long long)row)*T+j];
    for(int g=lane;g<G;g+=32) cached[g]=allcache[((long long)row)*G+g];
    if(!lane) {total=totals[row*2];best=totals[row*2+1];prior=priors[row];state=rng[row];accf=accepted[row*2];accq=accepted[row*2+1];}__syncwarp();
    for(int step=0;step<steps;++step) {
        if(!lane) {
            unsigned r1=next32(state),r2=next32(state),r3=next32(state),r4=next32(state),r5=next32(state);
            kind=(r1%100<45)?1:0;index=r2%82;second=-1;old=-1;letter=-1;mass=0;legal=1;active=1;take=0;improved=0;nchanges=0;
            u=(double(r5)+.5)/4294967296.;
            if(kind==0) {
                second=(r3%10<8)?-1:int(r4%82);old=key[index];letter=second<0?int(r4%A):key[second];active=(old!=letter);
                if(active) {mass=freq[index]-(second<0?0:freq[second]);key[index]=letter;if(second>=0) key[second]=old;lc[old]-=mass;lc[letter]+=mass;}
            } else {
                a=order[index];b=order[index+1];
                for(int p=0;p<P;++p) {
                    int ja=firstpos[p*83+a],jb=firstpos[p*83+b],j,delta;
                    if(ja<0 && jb<0) continue;
                    if(ja>=0 && (jb<0 || ja<jb)) {j=ja;delta=1;} else {j=jb;delta=-1;}
                    int nc=codes[j]+delta;changed[nchanges]=j;oldcodes[nchanges]=codes[j];newcodes[nchanges]=nc;++nchanges;
                    if(nc<0 || nc>=82) legal=0;
                }
                active=legal;
                if(active) {
                    order[index]=b;order[index+1]=a;
                    for(int z=0;z<nchanges;++z) {int oc=oldcodes[z],nc=newcodes[z];codes[changed[z]]=nc;--freq[oc];++freq[nc];--lc[key[oc]];++lc[key[nc]];}
                }
            }
            trialprior=prior;
            if(active) {trialprior=0;for(int c=0;c<A;++c) trialprior+=mono[c*(T+1)+lc[c]];}
        }
        __syncwarp();double delta=0;
        if(active) {
            if(!lane) delta=trialprior-prior;
            for(int g=lane;g<G;g+=32) delta+=gram(codes,key,w,quad,g)-cached[g];
        }
        delta=reduce32(delta);
        if(!lane && active) {
            take=(delta>=0 || u<exp(delta/temperature));
            if(take) {if(kind) ++accq;else ++accf;total+=delta;prior=trialprior;if(total>best) {best=total;improved=1;}}
            else if(!kind) {key[index]=old;if(second>=0) key[second]=letter;lc[old]+=mass;lc[letter]-=mass;}
            else {
                order[index]=a;order[index+1]=b;
                for(int z=0;z<nchanges;++z) {int oc=oldcodes[z],nc=newcodes[z];codes[changed[z]]=oc;++freq[oc];--freq[nc];++lc[key[oc]];--lc[key[nc]];}
            }
        }
        __syncwarp();
        if(take) for(int g=lane;g<G;g+=32) cached[g]=gram(codes,key,w,quad,g);
        if(improved) {
            for(int c=lane;c<83;c+=32) bq[c]=order[c];
            for(int c=lane;c<82;c+=32) bk[c]=key[c];
        }
        if(!lane && traceSteps) {
            long long z=((long long)row*traceSteps+start+step);
            traceI[z*8]=kind;traceI[z*8+1]=index;traceI[z*8+2]=second;traceI[z*8+3]=letter;
            traceI[z*8+4]=legal;traceI[z*8+5]=active;traceI[z*8+6]=take;traceI[z*8+7]=improved;
            traceD[z*3]=delta;traceD[z*3+1]=total;traceD[z*3+2]=best;
        }
        __syncwarp();
    }
    for(int c=lane;c<83;c+=32) {orders[row*83+c]=order[c];bestorders[row*83+c]=bq[c];}
    for(int c=lane;c<82;c+=32) {maps[row*82+c]=key[c];bestmaps[row*82+c]=bk[c];allfreq[row*82+c]=freq[c];}
    for(int c=lane;c<A;c+=32) allcounts[row*A+c]=lc[c];
    for(int j=lane;j<T;j+=32) allcodes[((long long)row)*T+j]=codes[j];
    for(int g=lane;g<G;g+=32) allcache[((long long)row)*G+g]=cached[g];
    if(!lane) {totals[row*2]=total;totals[row*2+1]=best;priors[row]=prior;rng[row]=state;accepted[row*2]=accf;accepted[row*2+1]=accq;}
}
}
