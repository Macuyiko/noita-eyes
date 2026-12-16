#include <stdint.h>
#include <string.h>
typedef unsigned __int128 Mask;
typedef unsigned char byte;
#define ONE ((Mask)1)
#define FULL ((ONE<<83)-1)
static inline Mask move(Mask a,int i){return ((a<<i)|(a>>(83-i)))&FULL;}
static inline int size(Mask a){return __builtin_popcountll((uint64_t)a)+__builtin_popcountll((uint64_t)(a>>64));}
typedef struct {int next,x,y;} Link;
typedef struct {int start[83][83],n;Link links[9000];int deg[4]; Mask nbr[83][4];byte cap[83][83][4][4];} Graph;
static void init(Graph *g,const byte *edges){
 memset(g,0,sizeof(*g));
 for(int i=0;i<83;i++){
    Mask *v=g->nbr[i];
    for(int j=0;j<83;j++){
        if(edges[83*i+j])v[1]|=ONE<<j;
        if(edges[83*j+i])v[2]|=ONE<<j;
    }
    v[0]=v[1]|v[2];v[3]=v[1]&v[2];
    for(int a=0;a<4;a++)if(size(v[a])>g->deg[a])g->deg[a]=size(v[a]);
 }
 for(int i=0;i<83;i++)for(int j=0;j<83;j++)for(int a=0;a<4;a++)for(int b=0;b<4;b++)
    g->cap[i][j][a][b]=size(g->nbr[i][a]&g->nbr[j][b]);
}
typedef struct {int pos[83],path[83];Mask tern[9][83],lim[4][4][84],dom[83][83],shape[4];int nodes,budget;const Graph *g;const byte *edges;const byte *order;int k,p;Mask lag[2];const byte *lags;} Search;
static Mask possibilities(Search *s,int i,int j){
 Mask d=FULL^1;
 if(s->lags[83*i+j])d&=s->lag[0];
 if(s->lags[83*j+i])d&=s->lag[1];
 if(s->edges[i*83+j])d&=s->shape[1];
 if(s->edges[j*83+i])d&=s->shape[2];
 for(int a=0;a<4 && d;a++)for(int b=0;b<4;b++){
    int k=s->g->cap[i][j][a][b],u=size(s->g->nbr[i][a])+size(s->g->nbr[j][b])-k;
    int high=size(s->shape[a])+size(s->shape[b])-u;
    if(high<k)return 0;
    Mask *L=s->lim[a][b];
    d&=L[k];if(high<82)d&=~L[high+1];
 }
 return d;
}
static int place(Search *s,int i,int offset,const Mask *prev,int depth){
 s->pos[i]=offset;s->path[depth-1]=i;
 if(depth==83)return 1;
 if(++s->nodes>s->budget)return -1;
 Mask next[83];int choice=-1,min=84;
 for(int u=0;u<83;u++){
    int j=s->order[u];
    if(!prev[j]||j==i){next[j]=0;continue;}
    Mask m=s->dom[i][j];
    if(!m){m=possibilities(s,i,j);s->dom[i][j]=m;}
    Mask q=prev[j]&move(m,offset);
    if(!q)return 0;
    int n=size(q);if(n<min){choice=j;min=n;}next[j]=q;
 }
 for(int u=0;u<depth-1;u++){
    int j=s->path[u],d=(83+s->pos[j]-offset)%83;
    for(int z=s->g->start[i][j];z;z=s->g->links[z].next){
       Link link=s->g->links[z];int y=link.y;
       Mask q=move(s->tern[link.x][d],offset);
       if(!next[y]){if(!(q&(ONE<<s->pos[y])))return 0;continue;}
       next[y]&=q;
       if(!next[y])return 0;
       int n=size(next[y]);if(n<min){choice=y;min=n;}
    }
 }
 Mask m=next[choice];
 for(int k=0;m;k++,m>>=1)if(m&1){
    int r=place(s,choice,k,next,depth+1);
    if(r)return r;
 }
 return 0;
}
static int solve(Search *s,const byte *shifts,const byte *pin){
 Mask *v=s->shape;
 v[1]=0;v[2]=0;
 int delta[7]={0,1,-1,s->p,-s->p,s->p-1,1-s->p};
 Mask all=0;
 for(int i=0;i<s->k;i++)for(int j=0;j<7;j++){
   int t=delta[j];
   int u=(shifts[i]+83+t)%83;
   all|=ONE<<u;if(u){v[1]|=ONE<<u;v[2]|=ONE<<(83-u);}
 }
 v[0]=v[1]|v[2];v[3]=v[1]&v[2];
 for(int i=0;i<4;i++)if(size(v[i])<s->g->deg[i])return 0;
 s->lag[0]=0;s->lag[1]=0;
 for(int a=0;a<s->k;a++){
    s->lag[0]|=move(all,shifts[a]);
    s->lag[1]|=move(v[2]|(all&1),83-shifts[a]);
 }
 if(!(s->lag[0]&1))return 0;
 // For each pair of neighbor categories a,b, lim[k] contains
 // displacements allowing >=k shared positions.
 for(int i=0;i<4;i++)for(int j=0;j<4;j++){
    Mask *L=s->lim[i][j];memset(L,0,84*sizeof(Mask));
    for(int t=1;t<=82;t++)L[size(v[i]&move(v[j],t))]|=ONE<<t;
    for(int t=82;t>=0;t--)L[t]|=L[t+1];
 }
 memset(s->tern,0,sizeof(s->tern));
 int P[3]={0,1,s->p};
 for(int a=0;a<3;a++)for(int b=0;b<3;b++)for(int c=0;c<3;c++)
 for(int l=0;l<s->k;l++)for(int m=0;m<s->k;m++){
    int y=(83+shifts[l]+P[b]-P[a])%83;
    int z=(83+shifts[m]+P[c]-P[b]+y)%83;
    if(!y||y==z)continue;
    int pos[3]={0,y,z};
    for(int i=0;i<3;i++)for(int j=0;j<3;j++)if(i!=j){
       int d=(pos[j]-pos[i]+83)%83,e=(pos[3-i-j]-pos[i]+83)%83;
       s->tern[3*i+j][d]|=ONE<<e;
    }
 }
 Mask prev[83];
 for(int i=0;i<83;i++)prev[i]=pin?(ONE<<pin[i]):FULL;
 memset(s->dom,0,sizeof(s->dom));s->nodes=0;
 int r=place(s,s->order[0],pin?pin[s->order[0]]:0,prev,1);
 return r==0?s->nodes:-r-2;
}

__declspec(dllexport) int evalset(const byte *edges,const byte *order,const byte *list,int len,int budget,int *out,int k,int p,const byte *lags,const byte *pin,const byte *triples,int nt){
 Graph g;Search s;init(&g,edges);s.g=&g;s.edges=edges;s.order=order;s.budget=budget;s.lags=lags;s.k=k;s.p=p;
 for(int t=0;t<nt;t++){
    const byte *r=triples+3*t;
    for(int i=0;i<3;i++)for(int j=0;j<3;j++)if(i!=j&&r[i]!=r[j]){
        int *h=&g.start[r[i]][r[j]],n=++g.n;
        if(n>=9000)return -1;
        g.links[n]=(Link){*h,3*i+j,r[3-i-j]};*h=n;
    }
 }
 for(int i=0;i<len;i++)out[i]=solve(&s,list+k*i,pin);
 return len;
}

