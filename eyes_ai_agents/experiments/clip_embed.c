#include "clip_graph.c"
typedef struct {U m[83][83];const B *feat;Charts z;int cap,n;int labels[83];} Graph;
static inline U get(Graph *g,int a,int b){
 U v=g->m[a][b];
 if(!v){v=opts(&g->z,g->feat+4*(a*83+b));g->m[a][b]=v;}
 return v;
}
static int step(Graph *g,int root,int shift,U left,const U *domain,int depth){
 if(!left)return 1;
 if(++g->n>g->cap)return -1;
 U next[83],todo=left;int best=-1,size=84;
 while(todo){
    int i=low(todo);todo&=todo-1;
    U u=next[i]=domain[i]&rot(get(g,root,i),shift);
    if(!u)return 0;
    int a=pop(u);if(a<size){best=i;size=a;}
 }
 U cand=next[best];
 while(cand){
    int j=low(cand);cand&=cand-1;
    int v=step(g,best,j,left^BIT(best),next,depth+1);
    if(v)return v;
 }
 return 0;
}
__declspec(dllexport) void test_range(const B *src,const B *feat,int len,int cap,int *out){
 Graph g;g.feat=feat;g.cap=cap;
 U domain[83];for(int i=0;i<83;i++)domain[i]=ALL;
 for(int k=0;k<len;k++){
  memset(g.m,0,sizeof(g.m));g.n=0;
  if(chart(src+k*5,feat,&g.z)){out[k]=-2;continue;}
  int v=step(&g,60,0,ALL^BIT(60),domain,0);
  out[k]=v?-v-2:g.n;
 }
}
