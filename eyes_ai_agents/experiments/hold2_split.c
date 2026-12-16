#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
typedef unsigned __int128 U;
static const U all=(((U)1)<<82)-1;
int a,b,K,L,n,ls[130],prev[1500],token[1500],heads[83],maxround;
U mask[130],reach[1100],x[83],first;
long long tested,lagpass,passed,branches;
static inline U rot(U h,int y){return ((h<<y)&all)|(h>>(82-y));}
static inline U step(U h){return rot(h,a)|rot(h,b);}
static inline U back(U h){return rot(h,82-a)|rot(h,82-b);}
static inline U possible(U h,U Y){
 U f=0;for(int i=0;i<K;i++)f|=rot(Y,heads[i]);return f&h;
}
static inline U phase(U Y,U h){
 U f=0;for(int i=0;i<K;i++)f|=rot(h,82-heads[i]);return f&Y;
}

int nt,tl[83],tt[83],lt[83][128];
U init[83],even;

int edge[1100],leftnode[1500],rightnode[1500],id[1500],nr,limit;
int owner[82];U seen;
int augment(int t){
 U z=x[t]&~seen;
 while(z){
  int i=(unsigned long long)z?__builtin_ctzll(z):64+__builtin_ctzll(z>>64);
  seen|=(U)1<<i;
  if(owner[i]<0||augment(owner[i])){owner[i]=t;return 1;}
  z&=~seen;
 }
 return 0;
}
int matching(){
 for(int i=0;i<82;i++)owner[i]=-1;
 for(int i=0;i<nt;i++){seen=0;if(!augment(tt[i]))return 0;}
 return 1;
}
int fit(U H,int code,int depth){

 U used=0,un=0;
 int count=0;
 if(nt==82 && !((a|b)&1)){
    U d[2]={0,0};
    for(int i=0;i<K;i++)d[heads[i]%2]|=rot(H,82-heads[i])&even;
    int c[2]={0,0};
    for(int j=0;j<nt;j++){
      int t=tt[j];U v=0;
      for(int p=0;p<2;p++){
        int i=0;while(i<tl[t]&&(mask[lt[t][i]]&d[p]))i++;
        if(i==tl[t]){c[p]++;v|=even<<p;}
      }
      if(!v)return 0;init[t]=v;
    }
    if(c[0]<41||c[1]<41)return 0;
 }

 for(int i=0;i<83;i++)x[i]=init[i];
 for(int i=0;i<n;i++){
   
   int p=prev[i];
   U r=p<0?1:edge[p]==3?step(reach[p]):rot(reach[p],edge[p]==1?a:b);
   if(p>=0 && p<depth)r&=rot(reach[p],(code>>p)&1?b:a);

   U q=x[token[i]];
   
   if(q!=all)r=phase(r,q);

   if(!r)return 0;
   reach[i]=r;
   
   U v=possible(q,r);
   if(q==init[token[i]] && i<100){
     int t=token[i];
     if(!((used>>t)&1)){
       used|=(U)1<<t;count++;un|=v;
       if(__builtin_popcountll(un)+__builtin_popcountll(un>>64)<count)return 0;
     }
   }
   x[token[i]]=v;

 }

 if(!matching())return 0;
 for(int z=0;z<maxround;z++){
   U singles=0,cover=0;
   for(int j=0;j<nt;j++){
     U v=x[tt[j]];cover|=v;
     if(!(v&(v-1))){if(v&singles)return 0;singles|=v;}
   }
   if(nt==82 && cover!=all)return 0;
   for(int j=0;j<nt;j++){int t=tt[j];if(x[t]&(x[t]-1))x[t]&=~singles;}

   int changed=0;
   for(int i=n-1;i>=0;i--){
      int t=token[i],p=prev[i];
      U y=phase(reach[i],x[t]);if(!y)return 0;
      U v=possible(x[t],y);
      if(v!=x[t]||y!=reach[i])changed=1;
      x[t]=v;reach[i]=y;
      if(p>=0){U h=reach[p]&back(y);if(!h)return 0;if(h!=reach[p])changed=1;reach[p]=h;}
   }
   for(int i=0;i<n;i++){
      int p=prev[i],t=token[i];
      U r=reach[i];if(p>=0)r&=step(reach[p]);
      r=phase(r,x[t]);if(!r)return 0;
      U v=possible(x[t],r);
      if(v!=x[t]||r!=reach[i])changed=1;
      x[t]=v;reach[i]=r;
   }
   if(!changed)break;
 }
 return matching();
}
void check(U H){
 tested++;
 U d=rot(H,82-heads[0]);
 for(int i=1;i<K;i++)d|=rot(H,82-heads[i]);
 for(int j=0;j<L;j++)if(!(d&mask[j]))return;
 lagpass++;

 for(int j=0;j<n;j++)edge[j]=3;
 for(int j=0;j<nr;j++){
    int i=id[j],l=ls[i];U v=d&mask[i];
    int e=v==((U)1<<(a*l%82))?1:v==((U)1<<(b*l%82))?2:3;
    if(e!=3)for(int r=rightnode[j];r!=leftnode[j];){r=prev[r];if(!(edge[r]&=e))return;}
 }
 if(!fit(H,0,0))return;
 for(int code=0;code<(1<<limit);code++){
    if(fit(H,code,limit)){passed++;if(!first)first=H;return;}
 }

}
// Enumerate a representative with the largest cyclic gap at the wrap.
void visit(int i,int last,int mx,U H){
 if(i==K){check(H);return;}
 int rem=K-i;
 int low=last+1,high=82-mx-(rem-1);
 if(high>last+(82-last-rem+1)/2)high=last+(82-last-rem+1)/2;
 for(int j=low;j<=high;j++){heads[i]=j;visit(i+1,j,mx>j-last?mx:j-last,H|((U)1<<j));}
}

// Canonicalize two head subsets under separate translations by even offsets.
// May duplicate tied maximal gaps and mirrored cardinalities.
int left;
void side(int i,int last,int mx,U H,int odd){
 int rem=(odd?K:left)-i;
 if(!rem){
  if(odd)check(H);
  else {heads[i]=1;side(i+1,0,1,H|2,1);}
  return;
 }
 int high=41-mx-rem+1;
 if(high>last+(41-last-rem+1)/2)high=last+(41-last-rem+1)/2;
 for(int j=last+1;j<=high;j++){heads[i]=2*j+odd;side(i+1,j,mx>j-last?mx:j-last,H|((U)1<<heads[i]),odd);}
}
int main(int argc,char**argv){
 a=atoi(argv[1]);b=atoi(argv[2]);K=atoi(argv[3]);maxround=atoi(argv[4]);
 if(scanf("%d",&L)!=1)return 1;
 for(int i=0;i<L;i++){scanf("%d",&ls[i]);U v=1;for(int j=0;j<ls[i];j++)v=step(v);mask[i]=v;}
 scanf("%d",&n);for(int i=0;i<n;i++)scanf("%d%d",&prev[i],&token[i]);

 for(int i=0;i<82;i+=2)even|=(U)1<<i;
 scanf("%d",&nt);
 for(int j=0;j<nt;j++){
    int t;scanf("%d",&t);tt[j]=t;init[t]=all;
    scanf("%d",&tl[t]);for(int i=0;i<tl[t];i++)scanf("%d",&lt[t][i]);
 }

 scanf("%d%d",&limit,&nr);
 for(int j=0;j<nr;j++)scanf("%d%d%d",&leftnode[j],&rightnode[j],&id[j]);
 heads[0]=0;
 if(argc>5){U h=0;for(int i=0;i<K;i++){heads[i]=atoi(argv[5+i]);h|=(U)1<<heads[i];}check(h);}
 else if((a|b)&1)visit(1,0,1,1);else for(left=1;left<=K/2;left++)side(1,0,1,1,0);
 printf("%d %d %d %lld %lld %lld",a,b,K,tested,lagpass,passed);
 for(int j=0;j<82;j++)if((first>>j)&1)printf(" %d",j);
 puts("");
}

