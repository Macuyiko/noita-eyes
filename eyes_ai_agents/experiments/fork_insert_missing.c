#include <stdint.h>
#include <string.h>
#define M 834
#define A 831
#define Z 832
#define Q 833
static int n[9],rows[9][140],ties[100][4],L,ts[9],sg[9],order[9],D;
static int par[M],d[M],size[M],changed;
static int seen[M][83],heads[M][83],stamp;static int64_t rev[M][83],back[M][83];
static int ctr[10][12];static int *out,cap,count;
static int find(int a){
 if(par[a]==a)return a;
 int b=par[a];par[a]=find(b);d[a]=(d[a]+d[b])%83;return par[a];
}
static int join(int a,int b,int delta){
 int x=find(a),y=find(b);
 int v=(delta+d[a]-d[b]+249)%83;
 if(x==y)return v==0;
 if(size[x]<size[y]){int t=x;x=y;y=t;v=(83-v)%83;}
 par[y]=x;size[x]+=size[y];d[y]=v;changed=1;return 1;
}
static int loc(int k,int i){return (i>ts[k]?sg[k]*83:0)+rows[k][i];}
static int shift(int k,int i){return i-1-(i>ts[k]?ts[k]:0);}
static int same(int a,int i,int b,int j){
 if((ts[a]==i)!=(ts[b]==j))return 0;
 return join(loc(a,i),loc(b,j),shift(b,j)-shift(a,i));
}
typedef unsigned __int128 B;
#define BIT(i) (((B)1)<<(i))
#define ALL (BIT(83)-1)
static B occ[M][10],readmask[M];static int usepack,stutter;
static inline B rot(B a,int i){return ((a<<i)&ALL)|(a>>(83-i));}
static int pack(int tot,int m,int depth){
 int list[M],len=0;
 for(int j=0;j<tot;j++)if(par[j]==j)list[len++]=j;
 for(int j=A;j<=Q;j++)if(par[j]==j)list[len++]=j;
 for(int j=0;j<len;j++){
  int x=list[j];readmask[x]=0;
  for(int s=0;s<=m;s++)occ[x][s]=0;
 }
 for(int j=0;j<tot;j++)occ[par[j]][j/83]|=BIT(d[j]);
 for(int u=0;u<depth;u++){
  int k=order[u];
  for(int i=1;i<n[k];i++)if(i!=ts[k]){
   int j=loc(k,i);
   readmask[par[j]]|=BIT((d[j]-shift(k,i)+166)%83);
  }
 }
 int z=find(Z),q=find(Q),a=find(A);
 B hz=readmask[z]|BIT(d[Z]);
 for(int k=0;k<83;k++){
  if(z==a&&k!=0)continue;
  B h=hz|rot(readmask[a],k),bad=BIT((d[A]+k)%83);
  if((rot(readmask[a],k)&BIT(d[Z]))||((h&rot(h,1))&~(bad|BIT(d[Z]))))continue;
  if((q==a || q==z) && (h&BIT((d[Q]+(q==z?0:k))%83)))continue;
  B taken[10],forbid=(rot(h,1)&~bad)|rot(h&~(BIT(d[Z])|bad),82)|BIT(d[Z]);
  if(q==a||q==z)forbid|=BIT((d[Q]+(q==z?0:k))%83);
  int ok=1;
  for(int s=0;s<=m;s++){
   B x=occ[z][s],y=rot(occ[a][s],k);
   if(a!=z && (x&y)){ok=0;break;}taken[s]=x|y;
  }
  if(!ok)continue;
  for(int l=0;l<len;l++){
   int u=list[l];if(u==a||u==z||(!readmask[u]&&u!=q))continue;
   int fit=0;
   for(int i=0;i<83;i++){
    B r=rot(readmask[u],i);
    if((r&forbid)||(u==q && ((r|h)&BIT((d[Q]+i)%83))))continue;
    int s=0;while(s<=m&&!(rot(occ[u][s],i)&taken[s]))s++;
    if(s>m){fit=1;break;}
   }
   if(!fit){ok=0;break;}
  }
  if(ok)return 1;
 }
 return 0;
}
static int fit(int depth){
 int tlist[10]={0},m=0;
 for(int u=0;u<depth;u++){
  int k=order[u],t=ts[k];
  if(stutter&&ts[2]&&ts[8]&&ts[2]!=ts[8]&&(ts[2]<50||ts[8]<50))return 10;
  for(int v=0;v<u;v++){
   int l=order[v],s=ts[l],w=t<s?t:s;
   if(w<n[k]&&w<n[l]&&((t==s)!=(rows[k][w]==rows[l][w])))return 1;
  }
  if(t==n[k])continue;
  int i=1;while(i<=m&&tlist[i]!=t)i++;
  if(i>m)tlist[++m]=t;
  sg[k]=i;
 }
 int tot=83*(m+1);
 for(int i=0;i<tot;i++){par[i]=i;d[i]=0;size[i]=1;}
 for(int i=A;i<=Q;i++){par[i]=i;d[i]=0;size[i]=1;}
 if(!join(A,loc(0,28),shift(0,28))||!join(A,loc(1,30),shift(1,30)-1))return 2;
 for(int i=0;i<L;i++){
  int *e=ties[i];
  if(ts[e[0]]&&ts[e[2]]&&!same(e[0],e[1],e[2],e[3]))return 2;
 }
 for(int u=0;u<depth;u++){
  int k=order[u],t=ts[k];
  if(stutter&&ts[2]&&ts[8]&&ts[2]!=ts[8]&&(ts[2]<50||ts[8]<50))return 10;if(t==n[k])continue;
  if(!join(Z,rows[k][t],t-1)||!join(Q,sg[k]*83+rows[k][t],0))return 3;
 }
 do{
  changed=0;
  if(++stamp>150000000)return 11;
  for(int i=0;i<tot;i++){
   int x=find(i),w=stamp*0+1;
   if(seen[x][d[i]]==stamp*12+i/83)return 4;
   seen[x][d[i]]=stamp*12+i/83;
  }
  int z=find(Z),q=find(Q),a=find(A);
  heads[z][d[Z]]=stamp;
  for(int u=0;u<depth;u++){
   int k=order[u];
   for(int i=1;i<n[k];i++)if(i!=ts[k]){
    int j=loc(k,i),x=par[j],v=(d[j]-shift(k,i)+166)%83;
    if((x==z&&v==d[Z])||(x==q&&v==d[Q]))return 5;
    heads[x][v]=stamp;
   }
  }
  if(q==z&&d[Q]==d[Z])return 5;
  for(int u=0;u<depth&&!changed;u++){
   int k=order[u];
   for(int i=1;i<n[k];i++)if(i!=ts[k]){
    int j=loc(k,i),x=par[j],v=(d[j]-shift(k,i)+166)%83;
    if(heads[x][(v+82)%83]==stamp){
      if(!join(x,A,v))return 6;
      if(changed)break;
    }
   }
  }
  if(changed)continue;
  for(int s=1;s<=m&&!changed;s++)for(int i=0;i<83;i++){
   int j=83*s+i,pre=par[i],post=par[j],u=(d[i]+167-tlist[s])%83,v=d[j];
   int64_t *r=&rev[pre][u],*b=&back[post][v];
   if(*r/1000==stamp){if(!join(*r%1000,j,0))return 7;}else *r=(int64_t)stamp*1000+j;
   if(changed)break;
   if(*b/1000==stamp){
    int l=*b%1000;
    if(!join(l%83,i,tlist[s]-tlist[l/83]))return 8;
   }else *b=(int64_t)stamp*1000+j;
   if(changed)break;
  }
 }while(changed);
 if(usepack&&depth>=4&&!pack(tot,m,depth))return 9;
 return 0;
}
static void search(int depth){
 if(count>=cap)return;
 int why=fit(depth);ctr[depth][why]++;
 if(why==11){count=cap;return;}
 if(why)return;
 if(depth==D){memcpy(out+count*9,ts,sizeof(ts));count++;return;}
 int k=order[depth];
 for(int i=1;i<=n[k]&&count<cap;i++){ts[k]=i;search(depth+1);}ts[k]=0;
}
__declspec(dllexport) int scan(int *rr,int *nn,int *ee,int len,int *ord,int dim,int *result,int max,int *counts,int packing,int sync){
 usepack=packing;stutter=sync;
 memcpy(n,nn,sizeof(n));memcpy(rows,rr,sizeof(rows));memcpy(ties,ee,len*4*sizeof(int));L=len;
 memcpy(order,ord,sizeof(order));D=dim;out=result;cap=max;count=0;
 memset(ctr,0,sizeof(ctr));memset(ts,0,sizeof(ts));
 for(int i=21;i<=n[0]&&count<cap;i++)if(i!=28&&i!=29&&i!=108&&i!=109){
  ts[0]=i;ts[1]=i+1<n[1]?i+1:n[1];search(2);
 }
 memcpy(counts,ctr,sizeof(ctr));return count;
}


__declspec(dllexport) int probe(int *rr,int *nn,int *ee,int len,int *ord,int dim,int *times){
 memcpy(n,nn,sizeof(n));memcpy(rows,rr,sizeof(rows));memcpy(ties,ee,len*4*sizeof(int));L=len;
 memcpy(order,ord,sizeof(order));memcpy(ts,times,sizeof(ts));usepack=1;stutter=0;return fit(dim);
}
