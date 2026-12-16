#include <bits/stdc++.h>
using namespace std;
using B=__uint128_t;
using V=array<int,83>;
int bit(B m){return (uint64_t)m?__builtin_ctzll((uint64_t)m):64+__builtin_ctzll(m>>64);}
struct Chart{
 struct Req{int label,t,kind;};
 vector<Req> req;
 vector<int> labels;
 int entry;
};
struct Trial {
 mt19937 gen;
 vector<Chart> charts;
 V A,H;vector<V> key;
 B ok[3][150],domain[83],seen;
 int who[83];
 bool aug(int x){
  for(B z=domain[x]&~seen;z;z&=z-1){
   int j=bit(z);B mask=B(1)<<j;if(seen&mask)continue;
   seen|=mask;
   if(who[j]<0||aug(who[j])){who[j]=x;return true;}
  }
  return false;
 }
 int dest(int j,int t){while(t--)j=A[j];return j;}
 int evaluate(const vector<int>& blocks,int cut){
  int i=0,base=0;
  for(int z=0;z<blocks.size();z++){
   if(z==cut){A[i-1]=base;base=i;}
   H[i]=blocks[z];A[i]=i+1;i++;
   if(blocks[z]==1){H[i]=0;A[i]=i+1;i++;}
  }
  A[82]=base;
  for(int k=0;k<3;k++)ok[k][0]=0;
  for(int j=0;j<83;j++)ok[H[j]][0]|=B(1)<<j;
  for(int k=0;k<3;k++){
   B lo=(B(1)<<base)-1,hi=(B(1)<<(83-base))-1;
   B a=ok[k][0]&lo,b=ok[k][0]>>base;
   for(int t=1;t<150;t++){
    a=(a>>1)|((a&1)<<(base-1));b=(b>>1)|((b&1)<<(82-base));
    ok[k][t]=a|(b<<base);
   }
  }
  int bad=0;B used=0;key.clear();
  for(auto &c:charts){
   B allow[150];for(int t=0;t<150;t++)allow[t]=ok[2][t];
   if(used){
    for(B f=used;f;f&=f-1){
     int h=bit(f);
     for(auto q:c.req)if(q.kind==2){
      int j=h<base?(h+150*base-q.t)%base:base+(h-base+150*(83-base)-q.t)%(83-base);
      allow[q.t]&=~(B(1)<<j);
     }
    }
   }
   for(int x:c.labels)domain[x]=(B(1)<<83)-1;
   for(auto [x,t,k]:c.req)domain[x]&=k==2?allow[t]:ok[k][t];
   auto order=c.labels;
   sort(order.begin(),order.end(),[&](int a,int b){return __builtin_popcountll(domain[a])<__builtin_popcountll(domain[b]);});
   fill(who,who+83,-1);
   int missing=0;
   for(int x:order){seen=0;if(!aug(x))missing++;}
   bad+=missing;
   if(!missing){
    V loc;loc.fill(-1);
    for(int j=0;j<83;j++)if(who[j]>=0)loc[who[j]]=j;
    for(auto [x,t,k]:c.req)if(k==2){
     int h=dest(loc[x],t);if(used>>h&1)bad++;used|=B(1)<<h;
    }
    for(int x=0,j=0;x<83;x++)if(loc[x]<0){while(who[j]>=0)j++;loc[x]=j++;}
    key.push_back(loc);
   }
  }
  return bad;
 }
};
int main(){
 int k;cin>>k;vector<Chart> charts(k);
 for(auto &c:charts){int n;cin>>n;set<int> labels;
  while(n--){int x,t,b;cin>>x>>t>>b;c.req.push_back({x,t,b});labels.insert(x);}
  c.labels.assign(labels.begin(),labels.end());
 }
 atomic<int> best(500);
 #pragma omp parallel for num_threads(8) schedule(dynamic)
 for(int seed=0;seed<60;seed++){
  if(!best)continue;
  Trial s;s.gen.seed(222100+seed);s.charts=charts;
  vector<int> v(54);fill(v.begin(),v.begin()+29,1);fill(v.begin()+29,v.begin()+37,2);
  shuffle(v.begin(),v.end(),s.gen);
  int cut=2+s.gen()%26;int score=s.evaluate(v,cut);
  for(int i=0;i<10000&&best;i++){
   int a=s.gen()%54,b=s.gen()%54;
   if(v[a]==v[b])continue;
   swap(v[a],v[b]);int r=s.evaluate(v,cut);
   if(r<best){
    #pragma omp critical
    if(r<best){best=r;cerr<<seed<<" "<<i<<" "<<r<<endl;
     if(!r){
      auto dump=[](V u){for(int x:u)cout<<x<<" ";cout<<endl;};
      dump(s.A);dump(s.H);for(auto u:s.key)dump(u);
     }
    }
   }
   if(r<=score||s.gen()%1000<25)score=r;else swap(v[a],v[b]);
  }
 }
}
