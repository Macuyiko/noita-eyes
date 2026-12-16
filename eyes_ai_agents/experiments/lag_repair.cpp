#include <bits/stdc++.h>
using namespace std;
int r[2][170];
int mod(int x){return (x+8300)%83;}
struct Tape{
 int s,h[2][110],both;
 int score(){
  int cost=0;
  for(int k=0;k<=both;k++){
   int a=k?34:29,b=k?97:87,mid=k?37:32,j=k?72:62;
   int *q=h[k];copy(h[0]+32,h[0]+57,q+j);
   if(k)copy(h[0]+32,h[0]+57,q+mid);
   q[mid-1]=mod(q[mid-3]+2*s);
   if(!k)q[61]=mod(q[58]+3*s);
   int pos[83],card[83],seen[83];iota(pos,pos+83,0);
   fill(card,card+83,-1);fill(seen,seen+83,-1);
   for(int t=a;t<b;t++){
    int p=mod(q[t-1]-(t-a)*s),l=mod(q[t]-(t-a)*s),x=pos[l],c=r[k][t];
    if(card[x]>=0&&card[x]!=c)cost+=2;
    if(seen[c]>=0&&seen[c]!=x)cost+=4;
    card[x]=c;seen[c]=x;
    swap(pos[l],pos[p]);
   }
  }
  return cost;
 }
};
int main(int argc,char**argv){
 for(auto&row:r){int n;cin>>n;for(int i=0;i<n;i++)cin>>row[i];}
 int both=atoi(argv[1]);int best[3]={999,999,999};
 #pragma omp parallel for schedule(dynamic) num_threads(9)
 for(int rep=0;rep<18000;rep++){
  int s=37+rep%3,b=rep%3;
  mt19937 gen(223600+rep);Tape T{};T.s=s;T.both=both;
  vector<array<int,4>> vars;
  for(int i=28;i<=61;i++){
    if(i==31||i==61||i==45)continue;
    int lo=i==29?83-2*s:0,hi=(i==41||i==58)?120-3*s:37;
    vars.push_back({0,i,lo,hi});
  }
  if(both)for(int i=33;i<=71;i++){
    if(i==36||(i>=37&&i<=61))continue;
    vars.push_back({1,i,i==34?83-2*s:0,37});
  }
  for(auto [k,i,l,u]:vars)T.h[k][i]=l+gen()%(u-l);
  T.h[0][45]=mod(T.h[0][41]+3*s);
  int c=T.score();
  for(int t=0;t<40000;t++){
   int lowest;
   #pragma omp atomic read
   lowest=best[b];
   if(lowest==0)break;
   auto [k,i,l,u]=vars[gen()%vars.size()];
   int prev=T.h[k][i];
   T.h[k][i]=l+gen()%(u-l);
   T.h[0][45]=mod(T.h[0][41]+3*s);
   int d=T.score();
   double temp=0.15+1.3*pow(1-t/40000.,2);
   if(d<=c||gen()*2.3283064365386963e-10<exp((c-d)/temp)){
     c=d;
     if(c<lowest){
      #pragma omp critical
      if(c<best[b]){
       best[b]=c;
       if(c<7){
        cout<<s<<" "<<rep<<" "<<t<<" "<<c;
        for(int h=0;h<=both;h++)for(int j=h?33:28;j<(h?97:87);j++)cout<<" "<<T.h[h][j];
        cout<<endl;
       }
      }
     }
   }else T.h[k][i]=prev;
  }
 }
 for(int i:best)cerr<<i<<" ";
}

