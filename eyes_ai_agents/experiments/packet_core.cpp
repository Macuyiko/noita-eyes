#include <algorithm>
#include <cstdio>
#include <cassert>
#include <omp.h>
using namespace std;
using mask=unsigned __int128;
int m(int x){return x<0?x+83:x>=83?x-83:x;}
struct Pos{int c,a,b,d;
 int f(int x,int*p)const{
   x=m(x-a);
   if(b>=0)x=m(p[x]-b);
   if(d>=0)x=m(p[x]-d);
   return x;
 }
 int g(int x,int*q)const{
   if(d>=0)x=q[m(x+d)];
   if(b>=0)x=q[m(x+b)];
   return m(x+a);
 }
 void read(){scanf("%d%d%d%d",&c,&a,&b,&d);}
};
struct Edge{Pos u,v;};
int n,L; Edge E[200]; Pos R[83][300]; int N[83];
bool test(int*p){
 int q[83],r[83];fill(r,r+83,-1);
 mask H=1,U=0;
 if(!p[0])return false;
 for(int i=0;i<83;i++)q[p[i]]=i;
 for(int i=0;i<n;i++){
   auto &e=E[i];int c=e.v.c;
   int h=e.u.c<0?0:e.u.f(r[e.u.c],p);
   int z=e.v.g(h,q);
   if(r[c]>=0){if(r[c]!=z)return false;continue;}
   if(U>>z&1)return false;
   U|=mask(1)<<z;r[c]=z;
   for(int j=0;j<N[c];j++){
     int a=R[c][j].f(z,p);
     if(!a || a==p[0])return false;
     H|=mask(1)<<a;
   }
   if(H&(H>>1))return false;
 }
 return __builtin_popcountll(H)+__builtin_popcountll(H>>64)<=37;
}
inline bool fast(int *p,int *q,int cut){
#include "packet_core.inc"
}
void make(int k,int *cut,int *order,int flip,int*p){
 int s=0;
 for(int i=0;i<k;i++){
   int a=order[i],len=cut[a+1]-cut[a];
   for(int j=0;j<len;j++)p[m(cut[a]+j)]=s+((flip>>a&1)?len-j-1:j);
   s+=len;
 }

}
long long total=0,passed=0;
void rec(int k,int*cut,int t){
 if(t<k){for(int i=cut[t-1]+1;i<=83-k+t;i++){cut[t]=i;rec(k,cut,t+1);}return;}
 cut[k]=cut[0]+83;
 int order[5]={0,1,2,3,4},p[83];
 long long a=0,b=0;
 do{
   if(k==5){
     bool skip=false;
     for(int i=0;i<k;i++)if(order[(i+1)%k]==(order[i]+1)%k)skip=true;
     if(skip)continue;
   }
   for(int f=0;f<(k==5?1:1<<k);f++){
     make(k,cut,order,f,p);a+=83;
     int q[83];for(int j=0;j<83;j++)q[p[j]]=j;
     for(int d=0;d<83;d++)if(fast(p,q,d)){
       b++;
       #pragma omp critical
       {int x[83];printf("candidate ");for(int j=0;j<83;j++){x[j]=m(p[j]+d);printf("%d ",x[j]);}puts("");assert(test(x));}
     }
   }
 }while(next_permutation(order+1,order+k));
 #pragma omp atomic
 total+=a;
 #pragma omp atomic
 passed+=b;
}
int main(){
 int mode;
 while(scanf("%d%d%d",&mode,&n,&L)==3){
  fill(N,N+83,0);
  for(int i=0;i<n;i++){E[i].u.read();E[i].v.read();}
  for(int i=0;i<L;i++){Pos x;x.read();R[x.c][N[x.c]++]=x;}
  if(mode==0){int p[83];for(int&i:p)scanf("%d",&i);assert(test(p));continue;}
  for(int t=0;t<100000;t++){
    int p[83],q[83],x[83],d=t%83;
    for(int i=0;i<83;i++)p[i]=i;
    for(int i=82;i>0;i--)swap(p[i],p[rand()%(i+1)]);
    for(int i=0;i<83;i++){q[p[i]]=i;x[i]=m(p[i]+d);}
    assert(test(x)==fast(p,q,d));
  }
  for(int k=4;k<=5;k++){
    total=passed=0;
    #pragma omp parallel for schedule(dynamic,1) num_threads(10)
    for(int i=0;i<=83-k;i++){
       int cut[6]={i};rec(k,cut,1);
    }
    printf("%d %lld %lld\n",k,total,passed);fflush(stdout);
  }
 }
 return 0;
}
