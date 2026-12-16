#include <stdint.h>
typedef unsigned __int128 U;
static U rot(U v,int j,int n){
 return ((v<<j)|(v>>(n-j)))&(((U)1<<n)-1);
}
typedef struct {int n,cap,m;U pos[12],heads[12];int64_t *vis;uint64_t nodes;} Scan;
static int fits(Scan *s,int i,U placed,U used){
 if(++s->nodes>200000)return -1;
 if(i==s->m)return 1;
 int ok=0;
 for(int j=0;j<s->n;j++){
  U w=rot(s->pos[i],j,s->n);if(placed&w)continue;
  U h=used|rot(s->heads[i],j,s->n);
  if(__builtin_popcountll((uint64_t)h)+__builtin_popcountll((uint64_t)(h>>64))>s->cap)continue;
  ok=1;
  int r=fits(s,i+1,placed|w,h);
  if(r)return r;
 }
 if(!ok)s->vis[i]++;
 return 0;
}
static U readset(const int64_t **pp,int *v,int n){
 const int64_t *p=*pp;
 int k=*p++;
 U out=0;
 for(int i=0;i<k;i++,p+=7){
  int j=(p[0]+p[1]*v[0]+p[2]*v[1]+p[3]*v[2]+p[4]*v[3])%n;
  U x=(U)(uint64_t)p[5]|((U)(uint64_t)p[6]<<64);
  out|=rot(x,j,n);
 }
 *pp=p;return out;
}
static int count(U x){return __builtin_popcountll((uint64_t)x)+__builtin_popcountll((uint64_t)(x>>64));}
__declspec(dllexport) void census(int n,int cap,int m,int from,int to,const int64_t *data,int64_t *stats){
 Scan s={0};s.n=n;s.m=m;s.cap=cap;s.vis=stats+100;
 for(int t=from;t<to;t++){
  int v[4]={t%n,t/n%n,t/n/n%n,t/n/n/n};
  const int64_t *p=data;
  for(int i=0;i<m;i++){
   int size=*p++;
   s.pos[i]=readset(&p,v,n);
   if(count(s.pos[i])!=size){stats[85+i]++;goto done;}
   s.heads[i]=readset(&p,v,n);
   if(i==0){stats[count(s.heads[0])]++;if(count(s.heads[0])>cap)goto done;}
  }
  s.nodes=0;
  int r=fits(&s,1,s.pos[0],s.heads[0]);
  stats[113+r]++;
  if(r==1)stats[115]=t;
  if(r==-1)stats[116]=t;
 done:;
 }
}
