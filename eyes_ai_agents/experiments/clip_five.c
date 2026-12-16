#include <stdint.h>
#include <stdlib.h>
typedef unsigned __int128 U;
typedef unsigned char B;
#define BIT(i) (((U)1)<<(i))
#define ALL (BIT(83)-1)
static inline U rot(U x,int n){return ((x<<n)|(x>>(83-n)))&ALL;}
static inline int cnt(U x){return __builtin_popcountll(x)+__builtin_popcountll(x>>64);}
static inline int mod(int a){return a<0?a+83:a;}
typedef struct {U occ,edges,heads;B p[8];} Row;
static inline int cover(U e,U h){
 e&=~(h|(h<<1));
 int v=cnt(h);
 // Choose alternating marked edges, restarting at each gap.
 U a=e&~(e<<1),p=e&(e<<1);
 for(int i=2;i<=64 && p;i*=2){a|=p&(a<<i);p&=p<<i;}
 return v+cnt(a);
}
__declspec(dllexport) int cost(uint64_t a,uint64_t b,uint64_t c,uint64_t d){
 return cover(a|((U)b<<64),c|((U)d<<64));
}
static int gen(const B *src,const B *orig,int cap,Row *rows){
 int n=src[0],ns=src[1]+256*src[2],nt=src[3],nr=src[4]+256*src[5],size=0;
 const B *labels=src+6,*shapes=labels+n,*ties=shapes+n*ns,*reads=ties+6*nt;
 for(int k=0;k<ns;k++)for(int t=0;t<83;t++){
   int pos[83];U dom[83],occ=0,e=0,h=0;
   for(int i=0;i<83;i++)pos[i]=-1;
   for(int i=0;i<n;i++){int x=labels[i];pos[x]=(t+shapes[k*n+i])%83;occ|=BIT(pos[x]);}
   for(int i=0;i<83;i++)dom[i]=pos[i]<0?(ALL^occ):BIT(pos[i]);
   for(int z=0;z<2;z++){
    for(int i=0;i<nt;i++){
      const B *r=ties+6*i;
      int l=orig[r[0]],m=orig[r[3]],v=mod(pos[r[1]]-l),w=mod(pos[r[4]]-m);
      if(abs(v-w)>1)goto skip;
      U a=rot(BIT(v)-1,l),b=rot(BIT(w)-1,m);
      int x=r[2],y=r[5];
      if(v==w){
        if(!(dom[x]&a))dom[y]&=~b;
        if(!(dom[x]&~a))dom[y]&=b;
        if(!(dom[y]&b))dom[x]&=~a;
        if(!(dom[y]&~b))dom[x]&=a;
      }else if(v<w){dom[x]&=~a;dom[y]&=b;}
      else {dom[x]&=a;dom[y]&=~b;}
      if(!dom[x]||!dom[y])goto skip;
    }
   }
   for(int i=0;i<nr;i++){
      const B *r=reads+3*i;
      int l=orig[r[0]],v=mod(pos[r[1]]-l);
      U a=rot(BIT(v)-1,l),d=dom[r[2]]&~BIT(pos[r[1]]);
      if(!d)goto skip;
      if(!(d&a))h|=BIT(v);
      else if(!(d&~a))h|=BIT(v-1);
      else e|=BIT(v);
   }
   if(cover(e,h)<=cap){
      Row *w=rows+size++; w->occ=occ;w->edges=e;w->heads=h;
      for(int i=0;i<n;i++)w->p[i]=pos[labels[i]];
   }
   skip:;
 }
 return size;
}
typedef struct {Row *r[8];int count[8],cap,m;uint64_t nodes,limit;} Search;
static int visit(Search *s,int i,U a,U e,U h){
 if(i==s->m)return 1;
 for(int j=0;j<s->count[i];j++){
  Row *r=s->r[i]+j;
  if(r->occ&a)continue;
  if(++s->nodes>s->limit)return -1;
  if(cover(r->edges|e,r->heads|h)>s->cap)continue;
  int v=visit(s,i+1,a|r->occ,e|r->edges,h|r->heads);
  if(v)return v;
 }
 return 0;
}
__declspec(dllexport) int scan(const B *src,const B *orig,int cap,int m,int limit,uint64_t *stats){
 Search s={0};s.m=m;s.cap=cap;s.limit=limit;
 int ret=0;
 for(int i=0;i<m;i++){
   int ns=src[1]+256*src[2];
   s.r[i]=malloc(sizeof(Row)*83*ns);
   if(!s.r[i]){ret=-2;goto done;}
   stats[i+1]=s.count[i]=gen(src,orig,cap,s.r[i]);
   if(!s.count[i])goto done;
   src+=6+src[0]*(ns+1)+src[3]*6+(src[4]+256*src[5])*3;
 }
 ret=visit(&s,0,0,0,0);
 done:
 stats[0]=s.nodes;
 for(int i=0;i<m;i++)free(s.r[i]);
 return ret;
}
