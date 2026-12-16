#include <bits/stdc++.h>
using namespace std;
constexpr int N=83;
struct Node{int p,size,type,edge[4];uint64_t t[6];};
struct Trial {
 vector<Node> a;
 vector<pair<int,Node>> undo;
 vector<pair<int,int>> q,obs;
 vector<int> order;
 int budget,nodes=0,depth=0;
 int root(int i){while(i!=a[i].p)i=a[i].p;return i;}
 bool link(int i,int j){
  q.clear();q.emplace_back(i,j);
  while(!q.empty()){
   auto [x,y]=q.back();q.pop_back();
   x=root(x);y=root(y);if(x==y)continue;
   if(a[x].size<a[y].size)swap(x,y);
   Node &u=a[x],&v=a[y];
   if(u.type&&v.type&&u.type!=v.type)return false;
   for(int b=0;b<6;b++)if(u.t[b]&v.t[b])return false;
   undo.emplace_back(x,u);undo.emplace_back(y,v);
   v.p=x;u.size+=v.size;u.type|=v.type;
   for(int b=0;b<6;b++)u.t[b]|=v.t[b];
   for(int b=0;b<4;b++)if(v.edge[b]){
    if(u.edge[b])q.emplace_back(u.edge[b]-1,v.edge[b]-1);
    else u.edge[b]=v.edge[b];
   }
  }
  return true;
 }
 bool init(const vector<vector<pair<int,int>>>& rows,uint64_t m){
  int t=0;map<int,int> first;
  for(auto &r:rows){
   int start=t;
   for(int i=0;i<=(int)r.size();i++,t++){
    int h=i<r.size()?r[i].first:0;
    int move=h<24?0:int(m>>(h-24)&1);
    for(int c=0;c<N;c++){
     int x=t*N+c;Node u={x,1};
     u.t[t/64]=1ULL<<(t%64);
     if(i<r.size())u.edge[move]=x+N+1;
     a.push_back(u);

     if(i){
      int g=r[i-1].first;int b=g<24?0:int(m>>(g-24)&1);
      a[x].edge[2+b]=x-N+1;
     }
    }
    if(i<r.size()){
     int x=t*N+r[i].second;
     obs.emplace_back(x,h);
     if(a[x].type)return false;
     a[x].type=1+move;
     first.emplace(h,x);
    }
    if(i)a[t*N+r[i-1].second].type=3;
   }
   if(start)for(int c=0;c<N;c++)if(!link(c,start*N+c))return false;
  }
  for(auto [x,h]:obs)if(!link(x,first[h]))return false;
  undo.clear();
  for(int x=0;x<a.size();x++)if(a[x].p==x)order.push_back(x);
  sort(order.begin(),order.end(),[&](int x,int y){return a[x].size>a[y].size;});
  return true;
 }
 int dfs(int d){
  if(nodes>=budget)return -1;
  nodes++;depth=max(depth,d);
  int x=-1,best=0;
  for(int i:order)if(a[i].p==i&&!(a[i].t[0]&1)&&a[i].size>best){best=a[i].size;x=i;}
  if(x==-1)return 1;
  auto checkpoint=undo.size();
  for(int c=0;c<N;c++){
   if(link(x,c)){int r=dfs(d+1);if(r)return r;}
   while(undo.size()>checkpoint){auto &e=undo.back();a[e.first]=e.second;undo.pop_back();}
  }
  return 0;
 }
};
int main(){
 int n;cin>>n;
 vector<string> ans(n);
 vector<vector<vector<pair<int,int>>>> data(n,vector<vector<pair<int,int>>>(3));
 vector<uint64_t> masks(n);vector<int> cap(n);vector<vector<int>> pin(n);
 for(int j=0;j<n;j++){
  cin>>masks[j]>>cap[j];if(cap[j]<0){cap[j]=-cap[j];pin[j].resize(2*N);for(auto &x:pin[j])cin>>x;}
  for(auto &r:data[j]){int k;cin>>k;r.resize(k);for(auto &[h,c]:r)cin>>h>>c;}
 }
 #pragma omp parallel for num_threads(8) schedule(dynamic)
 for(int j=0;j<n;j++){
  Trial s;s.budget=cap[j];bool ok=s.init(data[j],masks[j]);
  if(ok&&!pin[j].empty()){
   int t=0;
   for(auto &r:data[j]){
    vector<int> loc(N);iota(loc.begin(),loc.end(),0);
    for(auto [h,c]:r){
     int b=h<24?0:int(masks[j]>>(h-24)&1);
     for(auto &x:loc)x=pin[j][b*N+x];
     t++;
     for(int i=0;i<N&&ok;i++)ok=s.link(t*N+i,loc[i]);
    }
    t++;
   }
  }
  int v=ok?s.dfs(0):0;
  ostringstream o;o<<masks[j]<<" "<<v<<" "<<s.nodes<<" "<<s.depth;
  if(v==1){
   map<int,int> ids;
   for(int i=0;i<N;i++)ids[s.root(i)]=i;
   for(int b=0;b<2;b++)for(int i=0;i<N;i++){
    int x=s.a[s.root(i)].edge[b];o<<" "<<(x?ids.at(s.root(x-1)):-1);
   }
   for(auto [x,h]:s.obs)o<<" "<<ids.at(s.root(x));
  }
  ans[j]=o.str();
 }
 for(auto &v:ans)cout<<v<<"\n";
}
