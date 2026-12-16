#include <bits/stdc++.h>
using namespace std;
struct Edge {int i,j,p,q;bool inv;};
struct Case {
 int n; vector<Edge> edges; vector<pair<int,int>> pairs;int start;
 void read(){
  int ne,np;cin>>n>>ne>>np;
  vector<vector<Edge>> adj(n);
  for(int z=0;z<ne;z++){
   int i,j,p,q;cin>>i>>j>>p>>q;
   adj[i].push_back({i,j,p,q,false});adj[j].push_back({j,i,q,p,true});
  }
  for(int i=0;i<np;i++){int a,b;cin>>a>>b;pairs.emplace_back(a,b);}
  // One highly constrained connected component suffices for rejection.
  start=max_element(adj.begin(),adj.end(),[](auto &a,auto &b){return a.size()<b.size();})-adj.begin();
  vector<int> seen(n);seen[start]=1;vector<int> queue={start};
  for(int z=0;z<queue.size();z++){
   int x=queue[z];seen[x]=2;
   for(auto e:adj[x]){
    if(e.i!=e.j&&seen[e.j]==2)continue;
    if(!seen[e.j]){seen[e.j]=1;queue.push_back(e.j);}
    edges.push_back(e);
   }
  }
 }
 bool pass(int s,int l,int r){
  int value[2048],seen[2048]={};
  if(n>=2048)abort();
  for(int x=0;x<83;x++){
   value[start]=x;seen[start]=x+1;bool ok=true;
   for(auto e:edges){
    int u=(value[e.i]+s*e.p)%83;
    int a=e.inv?r:l,b=e.inv?l:r;
    int y=u+(u<a?b:u<a+b?-a:0);
    int v=(y+83*83-s*e.q)%83;
    if(seen[e.j]==x+1&&value[e.j]!=v){ok=false;break;}
    value[e.j]=v;seen[e.j]=x+1;
   }
   if(ok)return true;
  }
  return false;
 }
 string run(){
  ostringstream o;set<int> single;
  for(auto [a,b]:pairs){
   single.insert(a);single.insert(b);
   for(int s=1;s<83;s++){
    int u=s*a%83,v=s*b%83;
    if(pass(s,83-max(u,v),min(u,v)))o<<s<<","<<83-max(u,v)<<","<<min(u,v)<<" ";
   }
  }
  for(int a:single)if(pass(1,83-a,a))o<<1<<","<<83-a<<","<<a<<" ";
  return o.str();
 }
};
int main(){
 int k;cin>>k;vector<Case> t(k);for(auto &x:t)x.read();vector<string> r(k);
 #pragma omp parallel for num_threads(8) schedule(dynamic)
 for(int i=0;i<k;i++)r[i]=t[i].run();
 for(auto &s:r)cout<<s<<"\n";
}
