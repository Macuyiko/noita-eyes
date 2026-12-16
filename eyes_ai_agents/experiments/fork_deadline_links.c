#include <stdint.h>
#include <string.h>
typedef unsigned __int128 B;
#define N 83
#define ALL ((((B)1)<<83)-1)
#define BIT(i) (((B)1)<<(i))
typedef struct {B a[18][83];} Board;
static int E[18][3],L,cap,nodes,prefer[18][83],dep;
static inline int ix(B a){return (uint64_t)a?__builtin_ctzll((uint64_t)a):64+__builtin_ctzll((uint64_t)(a>>64));}
static inline B rot(B a,int i){return ((a<<i)&ALL)|(a>>(83-i));}
static int links[13][5];
static int dfs(Board *b,int depth){
 if(++nodes>cap)return -1;
 if(depth>dep)dep=depth;
 int change=1;
 while(change){
  change=0;
  for(int s=0;s<=L;s++){
   B fixed=0,seen=0,multi=0,*r=b->a[s];
   for(int i=0;i<N;i++){
    B x=r[i];if(!x)return 0;
    if(!(x&(x-1))){if(x&fixed)return 0;fixed|=x;}
    multi|=seen&x;seen|=x;
   }
   if(seen!=ALL)return 0;
   for(int i=0;i<N;i++){
    B x=r[i],z=x&~multi;
    if(!(x&(x-1)))continue; if(z&(z-1))return 0;
    if(!z)z=x&~fixed;
    if(!z)return 0;
    if(z!=x){change=1;r[i]=z;}
   }
  }
  for(int z=0;z<13;z++){
   int *r=links[z];B *x=&b->a[r[0]][r[1]],*y=&b->a[r[2]][r[3]];
   B v=rot(*x,r[4])&*y;
   if(!v)return 0;
   if(*y!=v||*x!=rot(v,83-r[4])){*y=v;*x=rot(v,83-r[4]);change=1;}
  }
  B *p=b->a[L];
  for(int e=0;e<L-1;e++){
   B *u=b->a[E[e][0]],*v=b->a[E[e][1]],sup[N]={0};
   int t=E[e][2];
   for(int i=0;i<N;i++){
    B x=rot(u[i],83-t),y=v[i],a=0,h=0;
    for(B l=y;l;l&=l-1){
     int j=ix(l);B m=x&p[j];
     if(m){a|=m;h|=BIT(j);sup[j]|=m;}
    }
    if(!a)return 0;
    if(x!=a||h!=y){change=1;u[i]=rot(a,t);v[i]=h;}
   }
   for(int j=0;j<N;j++)if(p[j]!=sup[j]){change=1;p[j]=sup[j];}
  }
 }
 int best=100,s0=0,i0=0,rev=0;
 B choices=0;
 for(int s=L;s>=0;s--){
  B inv[N]={0};
  for(int i=0;i<N;i++){
   B x=b->a[s][i];int n=__builtin_popcountg(x);
   if(n>1&&n<best){best=n;s0=s;i0=i;rev=0;choices=x;}
   for(;x;x&=x-1)inv[ix(x)]|=BIT(i);
  }
  for(int i=0;i<N;i++){
   int n=__builtin_popcountg(inv[i]);
   if(n>1&&n<best){best=n;s0=s;i0=i;rev=1;choices=inv[i];}
  }
 }
 if(!choices)return 1;
 int fav=-1;
 if(rev){for(int i=0;i<N;i++)if(prefer[s0][i]==i0)fav=i;}
 else fav=prefer[s0][i0];
 while(choices){
  int j=(fav>=0&&(choices&BIT(fav)))?fav:ix(choices);choices^=BIT(j);
  Board c=*b;
  c.a[s0][rev?j:i0]=BIT(rev?i0:j);
  int ok=dfs(&c,depth+1);
  if(ok){if(ok==1)*b=c;return ok;}
 }
 return 0;
}
__declspec(dllexport) int solve(unsigned char *d,int *edges,int l,int *hint,int limit,int *ans,int *ties){
 memcpy(links,ties,sizeof(links));
 Board b={0};L=l;cap=limit;nodes=dep=0;
 memcpy(E,edges,(L-1)*3*sizeof(int));memcpy(prefer,hint,(L+1)*N*sizeof(int));
 for(int s=0;s<=L;s++)for(int i=0;i<N;i++)for(int j=0;j<N;j++)if(*d++)b.a[s][i]|=BIT(j);
 int ok=dfs(&b,0);*ans++=nodes;*ans++=dep;
 if(ok==1)for(int s=0;s<=L;s++)for(int i=0;i<N;i++)*ans++=ix(b.a[s][i]);
 return ok;
}

