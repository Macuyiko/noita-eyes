#include <bits/stdc++.h>
using namespace std;
constexpr int N=83,M=330;
struct Node {int par,sz,head,arc[4]; uint64_t times[6];};
struct Trial {
 Node d[N*M];
 int mark[N*M]={},stamp=0,prev[M],nextt[M],cnt;
 vector<pair<int,int>> eq,pending;
 vector<pair<int,int>> heads;
 int f(int a){
  if(mark[a]!=stamp){
   mark[a]=stamp;auto &u=d[a];u={};u.par=a;u.sz=1;
   int t=a/N;u.times[t/64]=1ULL<<(t%64);
   if(prev[t]>=0)u.arc[prev[t]+2]=a-N+1;
   if(nextt[t]>=0)u.arc[nextt[t]]=a+N+1;
  }
  while(a!=d[a].par)a=d[a].par;
  return a;
 }
 bool run(bool guard,const array<int,4>& mask,const vector<vector<pair<int,int>>>& rows){
  ++stamp;cnt=0;pending.clear();
  auto act=[&](int h){return int(find(mask.begin(),mask.end(),h)!=mask.end());};
  for(auto &r:rows){
   int last=-1;
   for(auto [h,c]:r){prev[cnt]=last;nextt[cnt++]=last=act(h);}nextt[cnt-1]=-1;
  }
  for(auto [a,h]:heads)d[f(a)].head=1+act(h);
  for(auto e:eq){
   pending.push_back(e);
   while(!pending.empty()){
    auto [x,y]=pending.back();pending.pop_back();x=f(x);y=f(y);
    if(x==y)continue;
    if(d[x].sz<d[y].sz)swap(x,y);
    Node &u=d[x],&v=d[y];
    if(u.head&&v.head&&u.head!=v.head)return false;
    for(int i=0;i<6;i++){
      if(u.times[i]&v.times[i])return false;
      u.times[i]|=v.times[i];
    }
    v.par=x;u.sz+=v.sz;u.head|=v.head;
    for(int i=0;i<4;i++)if(v.arc[i]){
     if(u.arc[i])pending.emplace_back(u.arc[i]-1,v.arc[i]-1);
     else u.arc[i]=v.arc[i];
    }
   }
  }
  if(guard)for(auto [a,h]:heads)
    if(nextt[a/N]>=0 && d[f(a+N)].head)return false;
  return true;
 }
 void init(const vector<vector<pair<int,int>>>& rows){
  int t=0;map<int,int> first;
  for(auto &r:rows){
   if(t)for(int c=0;c<N;c++)eq.emplace_back(c,t*N+c);
   for(auto [h,c]:r){
    int a=t++*N+c;heads.emplace_back(a,h);
    if(first.count(h))eq.emplace_back(a,first[h]);else first[h]=a;
   }
  }
 }
};

int main(){
 vector<vector<pair<int,int>>> rows(3);
 int n=0,limit;cin>>limit;
 for(auto &r:rows){int z;cin>>z;r.resize(z);for(auto &[h,c]:r){cin>>h>>c;n=max(n,h+1);}}
 vector<array<int,4>> masks;array<int,4> v={-1,-1,-1,-1};
 function<void(int,int)> gen=[&](int start,int depth){
  masks.push_back(v);
  if(depth<limit)for(int j=start;j<n;j++){
   v[depth]=j;gen(j+1,depth+1);v[depth]=-1;
  }
 };
 if(limit<0){while(cin>>v[0]>>v[1]>>v[2]>>v[3])masks.push_back(v);}
 else gen(24,0);
 vector<int> ok(masks.size());
 #pragma omp parallel num_threads(8)
 {
  auto s=make_unique<Trial>();s->init(rows);
  #pragma omp for schedule(dynamic,64)
  for(int i=0;i<(int)masks.size();i++)ok[i]=s->run(true,masks[i],rows);
 }
 cout<<masks.size()<<endl;
 for(int i=0;i<(int)masks.size();i++)if(ok[i]){
   for(int x:masks[i])cout<<x<<" ";
   cout<<endl;
 }
}
