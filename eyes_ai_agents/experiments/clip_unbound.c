#include <stdint.h>
#include <stdio.h>
#include <string.h>
typedef unsigned __int128 Bits;
#define N 83
#define ALL ((((Bits)1)<<N)-1)
static inline int mod(int d){return (d+8300)%83;}
static inline Bits rotate(Bits x,int k){return ((x<<k)&ALL)|(x>>(83-k));}
typedef struct {int p,d,n;Bits used;} Node;
typedef struct {int a,b;Node old;} Undo;
static Node nodes[N];
static Undo stack[N];
static int sp;
static inline int root(int v,int *d){
 *d=0;
 while(nodes[v].p!=v){*d+=nodes[v].d;v=nodes[v].p;}
 return v;
}
static inline int diff(int a,int b){
 int x,y,ra=root(a,&x),rb=root(b,&y);
 return ra==rb?mod(y-x):-1;
}
static int linkedge(int a,int b,int w){
 int x,y,u=root(a,&x),v=root(b,&y);
 int k=mod(w+x-y);
 if(u==v)return k==0;
 if(nodes[u].n<nodes[v].n){int z=u;u=v;v=z;k=mod(-k);}
 Bits mask=rotate(nodes[v].used,k);
 if(mask&nodes[u].used)return 0;
 stack[sp++]=(Undo){u,v,nodes[u]};
 nodes[u].used|=mask;nodes[u].n+=nodes[v].n;
 nodes[v].p=u;nodes[v].d=k;
 return 1;
}
static void back(int mark){
 while(sp>mark){Undo z=stack[--sp];nodes[z.a]=z.old;nodes[z.b].p=z.b;nodes[z.b].d=0;}
}
static int a[66],b[66],phase[66],e[66],t,d,s,u,cap,first,last;
static int turns[5]={0,1,16,67,82};
static int allowed[34][83];
static long long calls,hits,limit;
static int adjacent(int i){return i>=0&&i<65&&i!=32&&i!=t&&i+1!=t;}
static int valid(void){
 int anchors[66],n=0;
 for(int i=0;i<65;i++)if(adjacent(i)&&e[i]!=2&&e[i+1]!=2){
  if(e[i]==0&&e[i+1]!=0)return 0;
  if(e[i]&&e[i]==-e[i+1]&&!linkedge(a[i],a[i+1],e[i]))return 0;
 }
 for(int i=0;i<65;i++){
  if(!adjacent(i)){n=0;continue;}
  if(!e[i]||e[i]==2||e[i]!=e[i+1])continue;
  for(int j=n-1;j>=0;j--){
   int l=anchors[j],len=i-l;
   if(len>12)break;
   int w=diff(a[l],a[i]);
   if(w>=0&&!allowed[len][mod(w+(e[i]>0)-(e[l]>0))])return 0;
  }
  anchors[n++]=i;
 }
 return 1;
}
static void dfs(void){
 if(++calls>limit||hits>=2000)return;
 int best=-1,bscore=-1;
 for(int i=first;i<last;i++)if(i!=t&&e[i]==2){
  int w=diff(a[i],b[i]);
  if(w>=0&&mod(w-phase[i])!=1&&mod(w-phase[i])!=82)return;
  int score=(w>=0)*1000;
  if(adjacent(i-1))score+=16*(e[i-1]!=2)+8*(diff(a[i-1],a[i])>=0);
  if(adjacent(i))score+=16*(e[i+1]!=2)+8*(diff(a[i],a[i+1])>=0);
  int x,y;
  score+=nodes[root(a[i],&x)].n+nodes[root(b[i],&y)].n;
  if(score>bscore){best=i;bscore=score;}
 }
 if(best==-1){
  hits++;printf("%d %d %d %d ",t,d,s,u);
  for(int i=0;i<66;i++)putchar(i==t?'x':e[i]==1?'+':e[i]==-1?'-':'0');
  puts("");return;
 }
 int mark=sp;
 for(int h=-1;h<=1;h+=2){
  e[best]=h;
  if(linkedge(a[best],b[best],phase[best]+h)&&valid())dfs();
  back(mark);
 }
 e[best]=2;
}
int main(void){
 allowed[0][0]=1;
 for(int i=1;i<=33;i++)for(int j=0;j<83;j++)if(allowed[i-1][j])
  for(int k=0;k<5;k++)allowed[i][mod(j+turns[k])]=1;
 for(int i=0;i<N;i++)nodes[i]=(Node){i,0,1,1};
 int lo,hi,pin,dd,ss,uu;
 if(scanf("%d%d%d%d%d%d%d%lld",&lo,&hi,&cap,&pin,&dd,&ss,&uu,&limit)!=8)return 1;
 for(int i=0;i<66;i++)if(scanf("%d%d",a+i,b+i)!=2)return 2;
 int jumps[83]={0};for(int i=0;i<5;i++)for(int j=0;j<5;j++)jumps[mod(turns[i]-turns[j])]=1;
 for(t=lo;t<=hi;t++){
  first=t<33?0:33;last=first+33;
  int other=33-first;
  calls=hits=0;
  for(d=0;d<=41;d++)for(int si=0;si<5;si++)for(u=0;u<83;u++){
   s=turns[si];if(!jumps[u]||(pin&&(d!=dd||s!=ss||u!=uu)))continue;
   if(calls>limit||hits>=2000)break;
   for(int i=0;i<66;i++){phase[i]=mod(d+s*(i>=33)+u*(i>t));e[i]=0;}
   int max=other==0?2:3;
   int ok=1;
   for(int i=other+max;i<other+33;i++)if(!linkedge(a[i],b[i],phase[i])){ok=0;break;}
   if(ok)for(int k=0;k<=max;k++)for(int mask=0;mask<(1<<k);mask++){
    int mark=sp;int good=1;
    for(int q=0;q<max;q++){
     int i=other+q;e[i]=q<k?((mask>>q&1)?1:-1):0;
     if(!linkedge(a[i],b[i],phase[i]+e[i])){good=0;break;}
    }
    for(int i=first;i<last;i++)e[i]=2;
    if(good&&valid()){
     int start=sp;
     for(int l=first;l<=t&&l-first<=cap;l++){
      int yes=1;
      for(int i=first;i<t;i++){
       e[i]=i<l?2:0;
       if(i>=l&&!linkedge(a[i],b[i],phase[i])){yes=0;break;}
      }
      if(yes){
       int ml=sp;
       for(int r=t+1;r<=last&&r-t-1<=cap;r++){
        int pass=1;
        for(int i=t+1;i<last;i++){
         e[i]=i<r?2:0;
         if(i>=r&&!linkedge(a[i],b[i],phase[i])){pass=0;break;}
        }
        if(pass&&valid())dfs();
        back(ml);
       }
      }
      back(start);
     }
    }
    back(mark);
   }
   back(0);
  }
  fprintf(stderr,"%d %lld %lld\n",t,calls,hits);fflush(stdout);
 }
}

