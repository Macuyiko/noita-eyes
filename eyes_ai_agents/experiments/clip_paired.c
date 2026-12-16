#include "clip_embed.c"
typedef struct {U nbr[83][4];int sizes[83][4];} Obs;
static void setup(Obs *o,const B *feat){
 for(int i=0;i<83;i++){
    U a=0,b=0;
    for(int j=0;j<83;j++){
        int flag=feat[(83*i+j)*4];
        if(flag&1)a|=BIT(j);if(flag&2)b|=BIT(j);
    }
    o->nbr[i][0]=a|b;o->nbr[i][1]=a;o->nbr[i][2]=b;o->nbr[i][3]=a&b;
    for(int j=0;j<4;j++)o->sizes[i][j]=pop(o->nbr[i][j]);
 }
}
static int pairs(Graph *g,const Obs *o){
 U d=g->z.types[0],e=g->z.types[1],set[4]={d|e,d,e,d&e};
 U lower[4][4][84],upper[4][4][84];
 for(int a=0;a<4;a++)for(int b=0;b<4;b++){
    U *l=lower[a][b],*u=upper[a][b];
    memset(l,0,84*sizeof(U));memset(u,0,84*sizeof(U));
    for(int j=1;j<=82;j++){
        U y=rot(set[b],j);
        l[pop(set[a]&y)]|=BIT(j);u[pop(set[a]|y)]|=BIT(j);
    }
    for(int k=82;k>=0;k--){l[k]|=l[k+1];u[k]|=u[k+1];}
 }
 const int order[]={26,60,54,5,13,63,21,47,25};
 for(int h=0;h<83;h++){
   int i=h<9?order[h]:h;
   for(int j=0;j<83;j++)if(i!=j){
     U v=opts(&g->z,g->feat+4*(83*i+j));
     for(int a=0;a<4 && v;a++)for(int b=0;b<4;b++){
        U x=o->nbr[i][a],y=o->nbr[j][b];
        v&=lower[a][b][pop(x&y)]&upper[a][b][pop(x|y)];
     }
     if(!v)return 0;
     g->m[i][j]=v;
   }
 }
 return 1;
}
__declspec(dllexport) void paired(const B *src,const B *feat,int len,int cap,int *out){
 Graph g;Obs o;g.feat=feat;g.cap=cap;setup(&o,feat);
 U domain[83];for(int i=0;i<83;i++)domain[i]=ALL;
 for(int k=0;k<len;k++){
  memset(g.m,0,sizeof(g.m));g.n=0;
  if(chart(src+k*5,feat,&g.z)){out[k]=-2;continue;}
  if(!pairs(&g,&o)){out[k]=0;continue;}
  int v=step(&g,26,0,ALL^BIT(26),domain,0);
  out[k]=v?-v-2:g.n;
 }
}
