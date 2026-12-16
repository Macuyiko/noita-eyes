#define main calendar_legacy
#include "pair_seed_calendar.c"
#undef main
#include <cassert>
#include <chrono>
#include <random>
using mask=unsigned __int128;
inline int m(int x){return x<0?x+83:x>=83?x-83:x;}
inline mask bit(int i){return mask(1)<<i;}
inline int pop(mask x){return __builtin_popcountll(x)+__builtin_popcountll(x>>64);}
#include "seed_fast.inc"
void make(uint32_t seed,int *p,int*q,int dir){
    uint32_t r[438]; draws(seed,r);
    for(int i=0;i<83;i++)p[i]=i;
    for(int i=0;i<82;i++){
        int k=dir?i+1:82-i;
        int j=(r[344+i]>>1)%(k+1);
        std::swap(p[k],p[j]);
    }
    for(int i=0;i<83;i++)q[p[i]]=i;
}
int main(int argc,char**argv){
    int i,p[83],q[83];int n=0;
    while(scanf("%d",&i)==1){
        for(int j=0;j<83;j++){assert(scanf("%d",p+j)==1);q[p[j]]=j;}
        assert(check[i](p,q));n++;
    }
    fprintf(stderr,"controls %d\n",n);
    if(argc==1)return 0;
    auto t=std::chrono::steady_clock::now();
    long long lo=atoll(argv[1]),hi=atoll(argv[2]);
    int pilot=atoi(argv[3]);
    #pragma omp parallel for schedule(dynamic,1024) num_threads(12)
    for(long long seed=lo;seed<hi;seed++){
        int a[83],b[83];
        for(int dir=0;dir<(pilot?1:2);dir++){
            if(!pilot)make(seed,a,b,dir);
            else{
                std::mt19937 rng(seed);
                for(int j=0;j<83;j++)a[j]=j;
                for(int j=82;j>0;j--)std::swap(a[j],a[std::uniform_int_distribution<int>(0,j)(rng)]);
                for(int j=0;j<83;j++)b[a[j]]=j;
            }
            for(int inv=0;inv<(pilot?1:2);inv++){
                for(int idx=0;idx<13;idx++)if(check[idx](inv?b:a,inv?a:b)){
                    #pragma omp critical
                    printf("%lld %d %d %d\n",seed,dir,inv,idx);
                }
            }
        }
    }
    fprintf(stderr,"elapsed %.3f\n",std::chrono::duration<double>(std::chrono::steady_clock::now()-t).count());
}
