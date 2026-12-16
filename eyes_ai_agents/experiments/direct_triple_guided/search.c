#include <stdint.h>
#include <string.h>
#include <math.h>
#include <windows.h>
#define CELLS 1036
#define TIES 256
typedef struct { int panels,lens[9],cells,ct[CELLS],ties,a[TIES],b[TIES],cap; double flog[CELLS+1]; } Dataset;
typedef struct { double energy; int tail,hamming,support,illegal,hist[512],heads[CELLS]; uint8_t states[CELLS][9]; int violated[TIES],nviol; uint8_t top[512]; int topheads[83],ntop,outside[CELLS],nout; } Score;
typedef struct { int key[84]; double energy,initial_energy; int tail,hamming,support,illegal,valid,timed_out; uint64_t proposals,accepted,first_valid,seed,elapsed_ms; } Result;
__declspec(dllexport) uint64_t now_ms(void){return GetTickCount64();}
static int bits(int x){return __builtin_popcount((unsigned)x);}
static uint64_t random64(uint64_t *s){uint64_t x=*s;x^=x>>12;x^=x<<25;x^=x>>27;*s=x;return x*UINT64_C(2685821657736338717);}
static int bounded(uint64_t *s,int n){uint64_t limit=-(uint64_t)n%(uint64_t)n,x;do{x=random64(s);}while(x<limit);return (int)(x%(uint64_t)n);}
static double unit(uint64_t *s){return (random64(s)>>11)*0x1.0p-53;}
static int legal(Score *s,int cap){return !s->hamming&&!s->illegal&&s->support<=cap;}
__declspec(dllexport) void score(const Dataset *d,const int *key,Score *s){
    memset(s,0,sizeof(*s));int offset=0;
    for(int p=0;p<d->panels;p++){
        uint8_t deck[9]={0,1,2,3,4,5,6,7,8};
        for(int t=0;t<d->lens[p];t++,offset++){
            memcpy(s->states[offset],deck,9);int target=key[d->ct[offset]],head=0;uint8_t next[9];int a=0,b=3;
            for(int i=0;i<9;i++){if(target&(1<<deck[i])){head|=1<<i;next[a++]=deck[i];}else next[b++]=deck[i];}
            memcpy(deck,next,9);s->heads[offset]=head;s->hist[head]++;
        }
    }
    for(int i=0;i<512;i++)if(s->hist[i]){if(i==7)s->illegal=s->hist[i];else s->support++;}
    s->tail=d->cells;
    for(int j=0;j<d->cap;j++){
        int best=-1;
        /* Numeric bit masks differ from lex triple order: compare tuples. */
        for(int a=0;a<7;a++)for(int b=a+1;b<8;b++)for(int c=b+1;c<9;c++){
            int h=(1<<a)|(1<<b)|(1<<c);
            if(h==7||s->top[h]||!s->hist[h])continue;
            if(best<0||s->hist[h]>s->hist[best])best=h;
        }
        if(best<0)break;s->top[best]=1;s->topheads[s->ntop++]=best;s->tail-=s->hist[best];
    }
    for(int i=0;i<d->cells;i++)if(!s->top[s->heads[i]])s->outside[s->nout++]=i;
    for(int i=0;i<d->ties;i++){
        int delta=s->heads[d->a[i]]^s->heads[d->b[i]];
        s->hamming+=bits(delta);if(delta)s->violated[s->nviol++]=i;
    }
    s->energy=8.0*s->hamming+2.0*s->tail+d->flog[d->cells]+64.0*s->illegal;
    for(int i=0;i<512;i++)if(s->hist[i])s->energy-=d->flog[s->hist[i]];
}
static int desired_cardmask(Score *s,int cell,int head){int out=0;for(int i=0;i<9;i++)if(head&(1<<i))out|=1<<s->states[cell][i];return out;}
__declspec(dllexport) void search(const Dataset *d,uint64_t seed,uint64_t deadline,int max_proposals,Result *out){
    uint64_t begin=now_ms(),rng=seed;memset(out,0,sizeof(*out));out->seed=seed;
    int key[84],inverse[512],count=0;
    for(int a=0;a<7;a++)for(int b=a+1;b<8;b++)for(int c=b+1;c<9;c++)key[count++]=(1<<a)|(1<<b)|(1<<c);
    for(int i=83;i>0;i--){int j=bounded(&rng,i+1),temp=key[i];key[i]=key[j];key[j]=temp;}
    memset(inverse,-1,sizeof(inverse));for(int i=0;i<84;i++)inverse[key[i]]=i;
    Score buffers[2],*cur=&buffers[0],*candidate=&buffers[1];score(d,key,cur);out->initial_energy=cur->energy;
    double best=cur->energy;memcpy(out->key,key,sizeof(key));
    if(legal(cur,d->cap)){out->valid=1;out->first_valid=0;}
    for(int step=0;step<max_proposals&&!out->valid;step++){
        if(!(step%512)&&now_ms()>=deadline){out->timed_out=1;break;}
        int kind=bounded(&rng,100),x=-1,y=-1;
        if(kind<70&&cur->nviol){
            int tie=cur->violated[bounded(&rng,cur->nviol)],flip=bounded(&rng,2);
            int a=flip?d->a[tie]:d->b[tie],b=flip?d->b[tie]:d->a[tie];
            x=d->ct[a];y=inverse[desired_cardmask(cur,a,cur->heads[b])];
        }else if(kind>=70&&kind<85&&cur->nout&&cur->ntop){
            int cell=cur->outside[bounded(&rng,cur->nout)],nearest[83],num=0,minimum=99;
            for(int j=0;j<cur->ntop;j++){int h=cur->topheads[j],distance=bits(h^cur->heads[cell]);
                if(distance<minimum){minimum=distance;num=0;}if(distance==minimum)nearest[num++]=h;}
            x=d->ct[cell];y=inverse[desired_cardmask(cur,cell,nearest[bounded(&rng,num)])];
        }
        if(x<0||y<0||x==y){x=bounded(&rng,84);y=bounded(&rng,83);if(y>=x)y++;}
        int temp=key[x];key[x]=key[y];key[y]=temp;inverse[key[x]]=x;inverse[key[y]]=y;
        score(d,key,candidate);double temperature=60.0*exp(log(0.35/60.0)*((step%50000)/49999.0));
        int accept=candidate->energy<=cur->energy||unit(&rng)<exp((cur->energy-candidate->energy)/temperature);
        out->proposals++;
        if(legal(candidate,d->cap)){
            out->valid=1;out->first_valid=out->proposals;memcpy(out->key,key,sizeof(key));break;
        }
        if(accept){Score *tmp=cur;cur=candidate;candidate=tmp;out->accepted++;
            if(cur->energy<best){best=cur->energy;memcpy(out->key,key,sizeof(key));}
        }else {temp=key[x];key[x]=key[y];key[y]=temp;inverse[key[x]]=x;inverse[key[y]]=y;}
    }
    score(d,out->key,cur);out->energy=cur->energy;out->tail=cur->tail;out->hamming=cur->hamming;out->support=cur->support;out->illegal=cur->illegal;out->elapsed_ms=now_ms()-begin;
}
