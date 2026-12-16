#include "fresh_inputs.c"
typedef struct {U pos[83][83],inp[83][83];int k,m;int shifts[83];uint64_t nodes,limit;} Search;
static int visit(Search *s,U occupied,U reads,U left){
 if(!left)return 1;
 if(++s->nodes>s->limit)return -1;
 U remaining=left;int choice=-1,min=84;U allowed=0;
 int slack=s->k-count(reads);
 while(left){
   int i=(uint64_t)left?__builtin_ctzll((uint64_t)left):64+__builtin_ctzll((uint64_t)(left>>64));
   left&=left-1;
   int size=0;U options=0;
   for(int j=0;j<83;j++){
    if(!(s->pos[i][j]&occupied) && count(s->inp[i][j]&~reads)<=slack){
     options|=(U)1<<j;if(++size>=min)break;
    }
   }
   if(!size)return 0;
   if(size<min){min=size;choice=i;allowed=options;}
 }
 int i=choice;
 for(int d=0;d<=slack;d++)for(int j=0;j<83;j++)if((allowed>>j)&1 && count(s->inp[i][j]&~reads)==d){
   int v=visit(s,occupied|s->pos[i][j],reads|s->inp[i][j],remaining^((U)1<<i));
   if(v){s->shifts[i]=j;return v;}
 }
 return 0;
}
__declspec(dllexport) int one(const int64_t *p,int k,int m,int cap,uint64_t *stats){
 Search s={0};s.k=k;s.m=m;s.limit=cap;
 int v[4]={0};
 for(int i=0;i<m;i++){
   int size=*p++;U a=readset(&p,v,83);U b=readset(&p,v,83);
   if(count(a)!=size||count(b)>k)return 0;
   for(int j=0;j<83;j++){s.pos[i][j]=rot(a,j,83);s.inp[i][j]=rot(b,j,83);}
 }
 int z=visit(&s,s.pos[0][0],s.inp[0][0],((U)1<<m)-2);
 *stats=s.nodes;for(int u=0;u<m;u++)stats[u+1]=s.shifts[u];return z;
}

