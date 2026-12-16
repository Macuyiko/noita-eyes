#include <bits/stdc++.h>
using namespace std;
int r[120],n;
int mod(int x){return (x+83)%83;}
int sw(int u,int a,int b){return u==a?b:u==b?a:u;}
struct Run{
 int h[100],s,idx[83],card[83],z[25];
 mt19937 rng;
 int draw(int m=37){return rng()%m;}
 bool generate(){
  for(int i=0;i<83;i++)idx[i]=card[i]=i;
  bool seen[83]={};int loc[83];fill(loc,loc+83,-1);
  h[32]=draw();seen[h[32]]=true;loc[r[38]]=h[32];
  for(int t=1;t<=24;t++){
   int u=r[32+t],x=loc[u],a;
   if(x>=0){
    a=mod(idx[x]+t*s);
    if(a>=37)return false;
   }else{
    a=draw(t==9?120-3*s:37);
    x=card[mod(a-t*s)];
    if(seen[x])return false;
    seen[x]=true;loc[u]=x;
   }
   z[t]=x;h[32+t]=a;
   int p=mod(h[31+t]-t*s),q=mod(a-t*s);
   swap(idx[card[p]],idx[card[q]]);swap(card[p],card[q]);
  }
  h[30]=mod(z[12]-s);
  return h[30]<37;
 }
 bool check(){
  int d[83],label[83];bool used[83]={};fill(label,label+83,-1);
  iota(d,d+83,0);
  for(int t=29;t<87;t++){
   int off=(t-29)*s,p=mod(h[t-1]-off),q=mod(h[t]-off),x=d[q];
   if(label[x]!=r[t]){
    if(used[r[t]]||label[x]!=-1)return false;
    used[r[t]]=true;label[x]=r[t];
   }
   swap(d[p],d[q]);
  }
  return true;
 }
 bool bridge(long long& tries,long long& partial){
  int from[4]={1,6,14,22},to[3]={5,14,12};
  int x[4];for(int i=0;i<4;i++)x[i]=mod(idx[z[from[i]]]+25*s);
  for(int b=0;b<120-3*s;b++){
   int e=b+3*s-83;
   if(e==h[32]||find(z+1,z+25,e)!=z+25)continue;
   int target[3];for(int j=0;j<3;j++)target[j]=mod(sw(z[to[j]],e,h[32])-s);
   for(int a=0;a<37;a++){
    int y[4];for(int i=0;i<4;i++)y[i]=mod(sw(mod(sw(x[i],a,h[56])+s),a,b)+s);
    int c=y[3];if(c>=37)continue;
    int pre[3];for(int i=0;i<3;i++)pre[i]=mod(sw(y[i],b,c)+s);
    for(int d=0;d<37;d++){
     tries++;bool ok=true;
     for(int i=0;i<3;i++)if(sw(mod(sw(pre[i],c,d)+s),d,e)!=target[i]){ok=false;break;}
     if(!ok)continue;
     partial++;
     h[57]=a;h[58]=b;h[59]=c;h[60]=d;h[61]=e;
     copy(h+32,h+57,h+62);
     for(int g=83-2*s;g<37;g++){
      h[29]=g;h[31]=mod(g+2*s);
      if(h[31]==h[32]||h[31]==e||find(z+1,z+25,h[31])!=z+25)continue;
      for(int p=0;p<37;p++){h[28]=p;if(check())return true;}
     }
    }
   }
  }
  return false;
 }
};
int main(){
 cin>>n;for(int i=0;i<n;i++)cin>>r[i];
 #pragma omp parallel for num_threads(3)
 for(int s=37;s<=39;s++){
  Run R;R.s=s;R.rng.seed(2236+s);int good=0,t;long long tries=0,partial=0;
  for(t=1;t<=2000000;t++)if(R.generate()){
   good++;if(R.bridge(tries,partial))break;
  }
  #pragma omp critical
  {cout<<s<<" "<<min(t,2000000)<<" "<<good<<" "<<tries<<" "<<partial;
  if(t<=2000000)for(int i=28;i<87;i++)cout<<" "<<R.h[i];
  cout<<endl;}
 }
}
