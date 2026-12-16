#include "clip_five.c"
#include <string.h>
typedef struct {int n,m;B v[128][6],r[300][3];} Link;
typedef struct {Search s;Link ties[7][7];int at[83],ix[83];const B *orig;Row *sel[7];int ord[7];} Ctx;
static inline int fits(Link *z,Row *a,Row *b){
 for(int i=0;i<z->n;i++){
  B *p=z->v[i];
  int x=mod(a->p[p[1]]-p[0]),y=mod(a->p[p[4]]-p[3]);
  if(x-(mod(b->p[p[2]]-p[0])<x)!=y-(mod(b->p[p[5]]-p[3])<y))return 0;
 }
 return 1;
}
static inline U extra(Link *z,Row *a,Row *b){
 U h=0;
 for(int i=0;i<z->m;i++){
   B *p=z->r[i];int v=mod(a->p[p[1]]-p[0]);
   h|=BIT(v-(mod(b->p[p[2]]-p[0])<v));
 }
 return h;
}
// Each repeated pair must be compatible with some placement of its predecessor pair.
static int reduce(Ctx *c,int i,int j){
 Search *s=&c->s;Link *z=&c->ties[i][j];
 for(int u=0;u<z->n;u++){
   B *p=z->v[u];int ok[83][3]={0};
   for(int k=0;k<s->count[j];k++){
     Row *b=s->r[j]+k;
     int l=mod(b->p[p[2]]-p[0]),r=mod(b->p[p[5]]-p[3]);
     if(l==r){for(int v=0;v<83;v++)ok[v][1]=1;continue;}
     for(int v=0;v<83;v++){
       if(v==l)continue;
       int w=v-(l<v);w+=(w>=r);
       if(w<83)ok[v][1+w-v]=1;
     }
   }
   int n=0;
   for(int k=0;k<s->count[i];k++){
      Row *a=s->r[i]+k;int x=mod(a->p[p[1]]-p[0]),y=mod(a->p[p[4]]-p[3]);
      if(ok[x][1+y-x])s->r[i][n++]=*a;
   }
   s->count[i]=n;if(!n)return 0;
 }
 return 1;
}
static int dfs(Ctx *c,int depth,U occupied,U e,U h){
 Search *s=&c->s;
 if(depth==s->m)return 1;
 int i=c->ord[depth];
 for(int k=0;k<s->count[i];k++){
   Row *a=s->r[i]+k;
   if(occupied&a->occ)continue;
   if(++s->nodes>s->limit)return -1;
   U g=e|a->edges,f=h|a->heads;
   if(cover(g,f)>s->cap)continue;
   for(int u=0;u<depth;u++){
     int j=c->ord[u];Row *b=c->sel[j];
     if(!fits(&c->ties[i][j],a,b)||!fits(&c->ties[j][i],b,a))goto skip;
     f|=extra(&c->ties[i][j],a,b)|extra(&c->ties[j][i],b,a);
   }
   if(cover(g,f)>s->cap)continue;
   c->sel[i]=a;
   int v=dfs(c,depth+1,occupied|a->occ,g,f);
   if(v)return v;
   skip:;
 }
 return 0;
}
__declspec(dllexport) int linkscan(const B *src,const B *orig,int cap,int m,int limit,uint64_t *stats){
 Ctx c={0};Search *s=&c.s;s->m=m;s->cap=cap;s->limit=limit;c.orig=orig;
 memset(c.at,-1,sizeof(c.at));
 int ret=0;const B *rows[7];
 for(int i=0;i<m;i++){
   int ns=src[1]+256*src[2];rows[i]=src;
   for(int x=0;x<src[0];x++){c.at[src[6+x]]=i;c.ix[src[6+x]]=x;}
   s->r[i]=malloc(sizeof(Row)*83*ns);
   if(!s->r[i]){ret=-2;goto done;}
   s->count[i]=gen(src,orig,cap,s->r[i]);
   if(!s->count[i])goto done;
   src+=6+src[0]*(ns+1)+src[3]*6+(src[4]+256*src[5])*3;
 }
 for(int i=0;i<m;i++){
   const B *p=rows[i],*r=p+6+p[0]*(1+p[1]+256*p[2]);
   for(int k=0;k<p[3];k++,r+=6){
     int j=c.at[r[2]];if(j<0||j==i||j!=c.at[r[5]])continue;
     Link *z=&c.ties[i][j];B *v=z->v[z->n++];
     for(int a=0;a<6;a++)v[a]=a%3?c.ix[r[a]]:orig[r[a]];
   }
   for(int k=0;k<p[4]+256*p[5];k++,r+=3){
     int j=c.at[r[2]];if(j<0||j==i)continue;
     Link *z=&c.ties[i][j];B *v=z->r[z->m++];
     for(int a=0;a<3;a++)v[a]=a?c.ix[r[a]]:orig[r[a]];
   }
 }
 for(int i=m-1;i>=0;i--)for(int j=0;j<m;j++)if(!reduce(&c,i,j))goto done;
 for(int i=0;i<m;i++){stats[i+1]=s->count[i];c.ord[i]=i;}
 if(m>=3){c.ord[0]=1;c.ord[1]=0;c.ord[2]=2;}
 ret=dfs(&c,0,0,0,0);
 done:
 stats[0]=s->nodes;
 for(int i=0;i<m;i++)free(s->r[i]);
 return ret;
}
