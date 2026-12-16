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
thread_local int budget;
int priority_order[83];
bool place(int*p,mask H,mask U,mask done){
 if(--budget<0)return true;
 int best=-1,bn=84;mask options=0;
 for(int c:priority_order){
   if(!N[c] || (done>>c&1))continue;
   mask domain=0;int ct=0;
   for(int z=0;z<83;z++){
     if(U>>z&1)continue;
     int j=0; mask A=H;
     for(;j<N[c];j++){
       int h=R[c][j].f(z,p);
       if(!h || h==p[0])break;
       A|=mask(1)<<h;if(A&(A>>1))break;
     }
     if(j==N[c]){
       domain|=mask(1)<<z;
       if(++ct>=bn)break;
     }
   }
   if(!ct)return false;
   if(ct<bn){bn=ct;best=c;options=domain;if(bn==1)break;}
 }
 if(best<0)return true;
 for(int z=0;z<83;z++)if(options>>z&1){
    mask A=H;
    for(int j=0;j<N[best];j++)A|=mask(1)<<R[best][j].f(z,p);
    if(__builtin_popcountll(A)+__builtin_popcountll(A>>64)<=37 &&
       place(p,A,U|(mask(1)<<z),done|(mask(1)<<best)))return true;
 }
 return false;
}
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
 if(__builtin_popcountll(H)+__builtin_popcountll(H>>64)>37)return false;

 mask done=0;
 for(int i=0;i<83;i++)if(r[i]>=0)done|=mask(1)<<i;
 return place(p,H,U,done);
}
void make(int k,int *cut,int *order,int flip,int*p){
 int s=0;
 for(int i=0;i<k;i++){
   int a=order[i],len=cut[a+1]-cut[a];
   for(int j=0;j<len;j++)p[m(cut[a]+j)]=s+((flip>>a&1)?len-j-1:j);
   s+=len;
 }
 int d=34-p[67];
 for(int i=0;i<83;i++)p[i]=m(p[i]+d);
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
     make(k,cut,order,f,p);a++;
     budget=20000; if(test(p)){
       b++;
       #pragma omp critical
       {{printf("candidate %d ",budget);for(int j:p)printf("%d ",j);puts("");}}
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
  if(mode==0){int p[83];for(int&i:p)scanf("%d",&i);for(int i=0;i<83;i++)priority_order[i]=i;sort(priority_order,priority_order+83,[](int a,int b){return N[a]>N[b];});budget=200;assert(p[67]==34 && test(p));continue;}
  for(int i=0;i<83;i++)priority_order[i]=i;sort(priority_order,priority_order+83,[](int a,int b){return N[a]>N[b];});for(int k=4;k<=5;k++){
    total=passed=0;
    #pragma omp parallel for schedule(dynamic,1) num_threads(10)
    for(int i=0;i<=83-k;i++){
       int cut[6]={i};rec(k,cut,1);
    }
    printf("%d %lld %lld\n",k,total,passed);fflush(stdout);
  }
 }
}
