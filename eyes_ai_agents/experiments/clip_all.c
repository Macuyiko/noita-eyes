#include <stdio.h>
#include <stdint.h>
#include <string.h>
#define M 83
typedef struct {int m,c;} Map;
typedef unsigned __int128 Bits;
static int mod(int x){return (x+83*100)%83;}
static Map mul(Map a,Map b){return (Map){a.m*b.m%M,mod(a.m*b.c+a.c)};}
static int val(Map a,int x){return mod(a.m*x+a.c);}
static int inv[83];
static Map rev(Map a){return (Map){inv[a.m],mod(-inv[a.m]*a.c)};}
static int east[150],west[150],rank[83],occ[83],p,label,sz,stack[83];
static Map R,T,C,F,G;
static int head[83][83],n[83];
static Map edge[83][83];
static int place(int x,int v){
 if(rank[x]>=0)return rank[x]==v;
 if(occ[v])return 0;
 rank[x]=v;occ[v]=1;stack[sz++]=x;
 for(int k=0;k<n[x];k++)if(!place(head[x][k],val(edge[x][k],v)))return 0;
 return 1;
}
static void back(int mark){while(sz>mark){int x=stack[--sz];occ[rank[x]]=0;rank[x]=-1;}}
static int trig,mode,guard,chosen[100],saved[100],ans[83];
static long long calls,limit;
static int cut,done;
static int search(int i,Map a,Map b,Bits used,Bits banned){
 if(++calls>limit){cut=1;return 0;}
 if(i==33)b=mul(a,R);
 if(i==46){Map q=a;a=b;b=q;}
 if(i==58){
  if(a.m!=b.m||a.c!=b.c)return 0;
  a=rev(C);
 }
 if(i==91){done++;printf("hit %d %d %d %d ",label,F.m,F.c,trig);
      for(int j=0;j<91;j++)putchar('0'+chosen[j]);
      for(int j=0;j<83;j++)printf(" %d",rank[j]);
      puts("");return 0;}
 int x=i<46?west[66-i]:i<58?east[32-(i-46)]:west[68+i-58];
 int mark=sz;
 for(int k=0;k<2;k++){
  Map q=i>=58?a:mul(k==mode?C:F,a);
  if(k&&!place(x,val(rev(q),trig))){back(mark);continue;}
  Bits U=used,B=banned;
  if(rank[x]>=0){
   int h=val(q,rank[x]);
   if((h==trig)!=k){back(mark);continue;}
   if(guard>=0){
    U|=(Bits)1<<h;B|=(Bits)1<<val(k==mode?rev(C):G,h);
    if(guard==0?(U&B)!=0:__builtin_popcountll((uint64_t)(U&B))+__builtin_popcountll((uint64_t)((U&B)>>64))>guard){back(mark);continue;}
   }
  }
  chosen[i]=k;
  if(search(i+1,i<58?q:mul(k==mode?rev(C):G,a),b,U,B))return 1;
  back(mark);if(cut)return 0;
 }
 return 0;
}
static void add(int x,int y,Map g){int j=n[x]++;head[x][j]=y;edge[x][j]=g;}
int main(){
 for(int i=1;i<83;i++)for(int j=1;j<83;j++)if(i*j%83==1)inv[i]=j;
 if(scanf("%d%lld",&guard,&limit)!=2)return 1;
 for(int i=21;i<=100;i++)if(scanf("%d",west+i)!=1)return 2;
 for(int i=21;i<=98;i++)if(scanf("%d",east+i)!=1)return 3;
 int first,last,off;
 while(scanf("%d%d%d%d%d%d%d%d",&label,&R.m,&R.c,&T.m,&T.c,&first,&last,&off)==8){
  C=mul(T,rev(R));calls=0;cut=0;done=0;sz=0;
  memset(rank,-1,sizeof(rank));memset(occ,0,sizeof(occ));memset(n,0,sizeof(n));
  for(int i=0;i<66;i++){
   int x=east[33+i],y=west[34+i+(i>=33)];
   Map g=i<33?R:T;
   add(x,y,g);add(y,x,rev(g));
  }
  for(int i=0;i<83;i++){int v;if(scanf("%d",&v)!=1)return 4;if(v>=0&&!place(i,v))return 5;}
  p=rank[west[67]];if(p<0)return 6;
  int blocked=val(rev(C),p);
  int tried=0;
  for(int m=first;m<=last&&!cut;m++){
   int allow=0;
   for(int d=-12;d<=13;d++){
    int z=m,w=C.m*inv[m]%83;
    for(int k=0;k<(d<0?-d:d);k++)z=z*(d<0?inv[w]:w)%83;
    if(z==R.m)allow=1;
   }
   if(!allow)continue;
   for(int j=0;j<83&&!cut;j++){
    if(off>=0&&j!=off)continue;
    int mark=sz;
    F=(Map){m,j};G=rev(F);tried++;
    for(trig=0;trig<83&&!cut;trig++){
     mode=(trig==p);
     if((guard!=0||blocked!=p)&&search(0,(Map){1,0},(Map){1,0},(Bits)1<<p,(Bits)1<<blocked)){
      done++;printf("hit %d %d %d %d ",label,m,j,trig);
      for(int i=0;i<91;i++)putchar('0'+saved[i]);
      for(int i=0;i<83;i++)printf(" %d",ans[i]);
      puts("");
     }
     back(mark);
    }
   }
  }
  printf("end %d %d %d %d %lld\n",label,tried,done,cut,calls);fflush(stdout);
 }
}
