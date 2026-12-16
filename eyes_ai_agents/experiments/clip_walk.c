#include <stdint.h>
#include <math.h>
#include <string.h>
typedef unsigned char B;
static inline uint32_t rnd(uint64_t *z){*z^=*z<<13;*z^=*z>>7;*z^=*z<<17;return *z>>24;}
static int score(B *r,int n,int ng){
 uint64_t a=0,b=0;int cost=0;
 for(int i=0;i<n;i++){
   int u=r[i];uint64_t t=(uint64_t)1<<(u%64);
   if(u<64){cost+=!!(a&t);a|=t;}else{cost+=!!(b&t);b|=t;}
 }
 B tbl[83]={0};
 for(int i=0;i<ng;i++){
    int u=r[n+i],v=1+r[n+ng+i];
    if(u<3||v>3)cost++;
    else if(tbl[u]&&tbl[u]!=v)cost++;
    else tbl[u]=v;
 }
 return cost;
}
__declspec(dllexport) int walk(uint64_t z,int n,int ng,int nv,int nb,const B *cols,int restarts,int steps,int maxout,B *out,int *stats){
 int N=n+2*ng,total=0;
 B r[320],trial[320],x[160];
 for(int it=0;it<restarts;it++){
   memset(r,0,N);
   for(int i=0;i<nv;i++){
     x[i]=rnd(&z)%(i<nb?3:83);
     for(int j=0;j<N;j++)r[j]=(r[j]+x[i]*cols[i*N+j])%83;
   }
   int val=score(r,n,ng),best=val;
   for(int step=0;step<steps;step++){
     int i=rnd(&z)%nv,lim=i<nb?3:83;
     int u=(x[i]+1+rnd(&z)%(lim-1))%lim,d=(u+83-x[i])%83;
     for(int j=0;j<N;j++)trial[j]=(r[j]+d*cols[i*N+j])%83;
     int w=score(trial,n,ng);
     if(w>val && rnd(&z)*0x1p-32>=exp((val-w)*(1.3+6.*(step%10000)/10000.)))continue;
     memcpy(r,trial,N);x[i]=u;val=w;
     if(w<best)best=w;
     if(!w){
       memcpy(out+total*nv,x,nv);total++;break;
     }
   }
   stats[best]++;
   if(total==maxout)break;
 }
 return total;
}
