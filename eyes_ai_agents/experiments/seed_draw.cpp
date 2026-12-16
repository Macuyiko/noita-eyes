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
int main(){
 unsigned int u;
 while(scanf("%u",&u)==1){
    uint32_t r[438];draws(u,r);
    for(int j=344;j<426;j++)printf("%u ",r[j]>>1);
    for(int d=0;d<2;d++){
       int p[83],q[83];make(u,p,q,d);
       for(int x:p)printf("%d ",x);
       for(int x:q)printf("%d ",x);
    }
    puts("");
 }
 return 0;
}
