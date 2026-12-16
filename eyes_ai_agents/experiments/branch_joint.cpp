#include <bits/stdc++.h>
using namespace std;
using B=__uint128_t;
struct Group{vector<array<int,3>> slots;vector<pair<int,int>> reads;};
int bit(B z){return uint64_t(z)?__builtin_ctzll((uint64_t)z):64+__builtin_ctzll(z>>64);}
int sizeb(B z){return __builtin_popcountll(z)+__builtin_popcountll(z>>64);}
struct Search{
 mt19937 gen;
 vector<Group> g;
 vector<int> blocks;
 int cut,base,A[83],H[83],loc[10][83]; B good[400][3],dom[900],seen,occ[10];int who[83];
 int dest(int j,int t){return j<base?(j+t+200*base)%base:base+(j-base+t+200*(83-base))%(83-base);}
 bool aug(int i){
  for(B z=dom[i]&~seen;z;z&=z-1){
   int j=bit(z);B mask=B(1)<<j;if(seen&mask)continue;
   seen|=mask;
   if(who[j]<0||aug(who[j])){who[j]=i;return true;}
  }return false;
 }
 int score(){
  for(int j=0;j<83;j++)A[j]=dest(j,1);
  for(int k=0;k<3;k++){
   B lo=(B(1)<<base)-1,hi=(B(1)<<(83-base))-1,x=0;
   for(int j=0;j<83;j++)if(H[dest(j,-180)]==k)x|=B(1)<<j;
   B a=x&lo,b=x>>base;
   for(int t=0;t<400;t++){
    good[t][k]=a|(b<<base);
    a=(a>>1)|((a&1)<<(base-1));b=(b>>1)|((b&1)<<(82-base));
   }
  }
  int bad=0;
  for(int i=0;i<g.size();i++){
   B ok=(B(1)<<83)-1;
   for(auto [t,b]:g[i].reads)ok&=good[180+t][b];
   dom[i]=ok;
   if(!ok)bad+=64;
   else if(sizeb(ok)<4)bad+=(4-sizeb(ok));
  }
  if(bad>0){
   int loss=0;
   for(int i=0;i<g.size();i++)loss+=!dom[i];
   if(loss)return bad+100;
  }
  fill(occ,occ+10,0);
  B used=0;vector<int> hard,soft[10];
  for(int i=0;i<g.size();i++){
   if(g[i].slots.size()>1||any_of(g[i].reads.begin(),g[i].reads.end(),[](auto p){return p.second==2;}))hard.push_back(i);
   else soft[g[i].slots[0][0]].push_back(i);
  }
  sort(hard.begin(),hard.end(),[&](int a,int b){return sizeb(dom[a])<sizeb(dom[b]);});
  for(int i:hard){
   bool pass=false;
   for(B z=dom[i];z;z&=z-1){
    int p=bit(z);B newuse=used;bool skip=false;
    for(auto [t,b]:g[i].reads)if(b==2){
     B m=B(1)<<dest(p,t);if(newuse&m)skip=true;newuse|=m;
    }
    for(auto [n,c,h]:g[i].slots){
     B m=B(1)<<dest(p,h);
     if(occ[n]&m)skip=true;
     for(auto [nn,cc,hh]:g[i].slots)if(nn==n&&cc!=c&&dest(p,hh)==dest(p,h))skip=true;
    }
    if(skip)continue;
    for(auto [n,c,h]:g[i].slots){loc[n][c]=dest(p,h);occ[n]|=B(1)<<loc[n][c];}
    used=newuse;pass=true;break;
   }
   if(!pass)return bad+1;
  }
  for(int n=0;n<10;n++){
   fill(who,who+83,-1);
   for(int j:soft[n]){
    dom[j]&=~occ[n];seen=0;if(!aug(j))return bad+1;
   }
   for(int j=0;j<83;j++)if(who[j]>=0)loc[n][g[who[j]].slots[0][1]]=j;
  }
  return 0;
 }
};
int main(){
 int k;cin>>k;vector<vector<Group>> data(k);
 for(auto &v:data){int n;cin>>n;v.resize(n);for(auto &u:v){
  int a,b;cin>>a>>b;u.slots.resize(a);u.reads.resize(b);
  for(auto &[x,y,z]:u.slots)cin>>x>>y>>z;
  for(auto &[t,z]:u.reads){cin>>t>>z;if(t< -180||t>=220)abort();}
 }}
 atomic<int> best(1000);
 #pragma omp parallel for num_threads(8) schedule(dynamic)
 for(int seed=0;seed<128;seed++){
  if(!best)continue;
  Search s;s.gen.seed(222500+seed);s.g=data[seed%k];auto &v=s.blocks;
  v.resize(55);fill(v.begin(),v.begin()+28,1);fill(v.begin()+28,v.begin()+37,2);
  shuffle(v.begin(),v.end(),s.gen);int cut=2+s.gen()%26;
  for(auto &row:s.loc)fill(row,row+83,-1);
  int j=0;
  for(int i=0;i<55;i++){if(i==cut)s.base=j;s.H[j++]=v[i];if(v[i]==1)s.H[j++]=0;}
  int score=s.score();
  for(int z=0;z<35000&&best;z++){
   int a,b;bool allowed=false;
   for(int rep=0;rep<200;rep++){
    a=s.gen()%83;b=s.gen()%83;
    if(s.H[a]==s.H[b])continue;
    swap(s.H[a],s.H[b]);
    auto valid=[&](int x){return (!s.H[x]||s.H[s.dest(x,-1)]!=1)&&(s.H[x]!=1||s.H[s.dest(x,1)]==0);};
    if(valid(a)&&valid(b)){allowed=true;break;}
    swap(s.H[a],s.H[b]);
   }
   if(!allowed)continue;
   int r=s.score();
   if(r<best){
    #pragma omp critical
    if(r<best){
     best=r;cerr<<seed<<" "<<z<<" "<<r<<endl;
     ofstream f("tmp/branch_joint_best.txt");f<<seed%k<<" "<<r<<endl;
     for(auto x:s.A)f<<x<<" ";f<<endl;
     for(auto x:s.H)f<<x<<" ";f<<endl;
     for(auto &row:s.loc){for(auto x:row)f<<x<<" ";f<<endl;}
    }
   }
   if(r<=score||s.gen()%10000<(r-score<32?3000:25))score=r;else swap(s.H[a],s.H[b]);
  }
 }
}
