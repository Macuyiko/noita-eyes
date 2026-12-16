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
 bool run(bool guard,const string& mask,const vector<vector<pair<int,int>>>& rows){
  ++stamp;cnt=0;pending.clear();
  auto act=[&](int h){return mask[h]=='?'?-1:mask[h]-'0';};
  for(auto &r:rows){
   int last=-1;
   for(auto [h,c]:r){prev[cnt]=last;nextt[cnt++]=last=act(h);}prev[cnt]=last;nextt[cnt++]=-1;
  }
  for(auto [a,h]:heads){d[f(a)].head=act(h)==1?3:act(h)==0?1:4;if(guard)d[f(a+N)].head=2;}
  int h0=-1;for(auto [a,h]:heads)if(act(h)==1){if(h0>=0)pending.emplace_back(a,h0);h0=a;}
  if(mask.size()>87){
   int rep[256];fill(rep,rep+256,-1);
   for(auto [v,h]:heads){
    int g=mask[87+h];if(g==45)continue;
    if(rep[g]>=0)pending.emplace_back(v,rep[g]);else rep[g]=v;
   }
  }
  for(auto e:eq){
   pending.push_back(e);
   while(!pending.empty()){
    auto [x,y]=pending.back();pending.pop_back();x=f(x);y=f(y);
    if(x==y)continue;
    if(d[x].sz<d[y].sz)swap(x,y);
    Node &u=d[x],&v=d[y];
    if(u.head&&v.head&&u.head!=v.head){if(u.head==2||v.head==2||max(u.head,v.head)!=4)return false;}
    for(int i=0;i<6;i++){
      if(u.times[i]&v.times[i])return false;
      u.times[i]|=v.times[i];
    }
    v.par=x;u.sz+=v.sz;if(!u.head||u.head==4&&v.head)u.head=v.head;
    for(int i=0;i<4;i++)if(v.arc[i]){
     if(u.arc[i])pending.emplace_back(u.arc[i]-1,v.arc[i]-1);
     else u.arc[i]=v.arc[i];
    }
   }
  }
  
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
   t++;
  }
 }
};



int main(){
 int k;cin>>k;
 vector<vector<pair<int,int>>> rows(k);
 for(auto &r:rows){int z;cin>>z;r.resize(z);for(auto &[h,c]:r)cin>>h>>c;}
 int n;cin>>n;
 vector<string>a(n),out(n);for(auto& x:a)cin>>x;
 #pragma omp parallel num_threads(8)
 {
  auto s=make_unique<Trial>();s->init(rows);
  vector<int> tag(N*M,-1);
  #pragma omp for schedule(dynamic,32)
  for(int i=0;i<n;i++){
   if(!s->run(true,a[i],rows))continue;
   string r(87,'!');
   for(auto [v,h]:s->heads){
    int &j=tag[s->f(v)];
    if(j==-1)j=h;
    r[h]=char(35+j);
   }
   for(auto [v,h]:s->heads)tag[s->f(v)]=-1;
   out[i]=r;
  }
 }
 for(auto &s:out)cout<<s<<"\n";
}
