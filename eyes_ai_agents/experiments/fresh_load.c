#include "fresh_inputs.c"
#define ALL (((U)1<<83)-1)
static inline int low(U v){return (uint64_t)v?__builtin_ctzll((uint64_t)v):64+__builtin_ctzll((uint64_t)(v>>64));}
typedef struct {U mask[83][83],ban[83][83];U pos[83];int nt,t[32][84],target[32],depth[32],k,m,n[83],needs[83][83],shifts[83];uint64_t nodes,limit;} Search;
static int visit(Search *s,U reads,U left,U *legal){
 if(!left)return 1;
 if(++s->nodes>s->limit)return -1;
 int slack=s->k-count(reads);
 if(slack>=1 && slack<=16){
   for(int a=0;a<s->nt;a++){
     int* t=s->t[a];int n=t[0],d=s->depth[a];
     int goal=s->target[a]-slack*n;
     if(goal<=count(reads))continue;
     U v[8]={0};
     for(int b=1;b<=n;b++){
       U x=rot(reads,t[b],83);
       for(int l=0;l<d;l++){U prev=v[l];v[l]|=x;x&=prev;}
     }
     for(int l=0;l<d;l++)goal-=count(v[l]);
     if(goal>0)return 0;
   }
 }
 U allowed=0,remain=left,covered=0;int demand=0;
 int choice=-1,min=84;
 while(left){
   int i=low(left);left&=left-1;
   U cand=legal[i],opts=cand;
   if(slack<s->n[i]){
     if(slack<=2){
       U a=cand,b=cand,c=cand;
       for(int l=0;l<s->n[i];l++){
         U x=rot(reads,s->needs[i][l],83);
         if(slack==2)c=(c&x)|b;
         if(slack)b=(b&x)|a;
         a&=x;
         if(!(slack==2?c:slack?b:a))return 0;
       }
       opts=slack==2?c:slack?b:a;
     }else{
       opts=0;int sz=0;
       while(cand){
         int j=low(cand);cand&=cand-1;
         if(count(s->mask[i][j]&~reads)<=slack){opts|=(U)1<<j;if(++sz>=min)break;}
       }
     }
   }
   int sz=count(opts);
   if(!sz)return 0;
   if(sz<min){choice=i;min=sz;allowed=opts;}
      if(slack<=2){
     U p=s->pos[i];
     demand+=count(p);
     while(p){covered|=rot(opts,low(p),83);p&=p-1;}
     if(count(covered)<demand)return 0;
   }else if(min==1)break;
 }
 int i=choice;
 remain^=(U)1<<i;
 while(allowed){
   int j=low(allowed);allowed&=allowed-1;
   U next[83],x=remain;
   while(x){
     int l=low(x);x&=x-1;
     next[l]=legal[l]&~rot(s->ban[i][l],j,83);
     if(!next[l])goto skip;
   }
   int v=visit(s,reads|s->mask[i][j],remain,next);
   if(v){s->shifts[i]=j;return v;}
   skip:;
 }
 return 0;
}
__declspec(dllexport) int scan(const int64_t *p,int k,int m,int cap,uint64_t *stats,const unsigned char *rules,int nr,const unsigned char *cuts,int nc){
 Search s={0};s.k=k;s.m=m;s.limit=cap;
 s.nt=nc;
 for(int i=0;i<nc;i++){
    s.depth[i]=*cuts++;
    s.target[i]=cuts[0]+256*cuts[1];cuts+=2;
    int n=s.t[i][0]=*cuts++;
    for(int j=1;j<=n;j++)s.t[i][j]=*cuts++;
 }
 U legal[83];
 for(int i=0;i<m;i++){
   int size=*p++;U a=readset(&p,(int[4]){0},83);U b=readset(&p,(int[4]){0},83);
   s.pos[i]=a;if(count(a)!=size||count(b)>k)return 0;
   for(int j=0;j<83;j++)s.mask[i][j]=rot(b,j,83);
   while(b){s.needs[i][s.n[i]++]=83-low(b);b&=b-1;}
 }
 for(int z=0;z<nr;z++,rules+=3){
    int i=rules[0],j=rules[1],t=rules[2];
    if(i==j){if(!t)return 0;continue;}
    s.ban[i][j]|=(U)1<<t;s.ban[j][i]|=(U)1<<((83-t)%83);
 }
 for(int j=0;j<m;j++)legal[j]=ALL^s.ban[0][j];
 int z=visit(&s,s.mask[0][0],((U)1<<m)-2,legal);
 *stats=s.nodes;for(int u=0;u<m;u++)stats[u+1]=s.shifts[u];return z;
}



