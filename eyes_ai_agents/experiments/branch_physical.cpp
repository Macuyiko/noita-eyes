#include <bits/stdc++.h>
using namespace std;
using B=__uint128_t;
struct Read{int h,t,b;};
struct Edge{int x,y,h,t,g,u;bool fresh;};
struct Case{
 vector<Read> R[83];vector<Edge> edges;vector<pair<int,int>> pairs,history;
 int root,fw[4][83],bw[4][83],jump[83],val[83];B bits[83];
 void read(){
  int n,m,k,p;cin>>n>>m>>k>>p;
  while(n--){int c,h,t,b;cin>>c>>h>>t>>b;R[c].push_back({h,t,b});}
  vector<Edge> adj[83];
  while(m--){int x,h,t,y,g,u;cin>>x>>h>>t>>y>>g>>u;
   adj[x].push_back({x,y,h,t,g,u});adj[y].push_back({y,x,g,u,h,t});}
  while(k--){int a,b;cin>>a>>b;history.emplace_back(a,b);}
  while(p--){int a,b;cin>>a>>b;pairs.emplace_back(a,b);}
  root=0;
  for(int i=0;i<83;i++){
   fw[0][i]=bw[0][i]=i;bits[i]=B(1)<<i;
   if(adj[i].size()>adj[root].size())root=i;
  }
  int state[83]={};vector<int> q={root};state[root]=1;
  for(int i=0;i<q.size();i++){
   int c=q[i];state[c]=2;
   for(auto e:adj[c]){
    if(e.y!=c&&state[e.y]==2)continue;
    e.fresh=!state[e.y];if(e.fresh){q.push_back(e.y);state[e.y]=1;}
    edges.push_back(e);
   }
  }
 }
 inline bool check(int c,int z,B &a,B &b,B &off){
  val[c]=z;
  for(auto [h,t,e]:R[c]){
   int x=(fw[h][z]+t)%83;
   if(e){b|=bits[x];off|=bits[(jump[x]+1)%83];}
   else{a|=bits[x];off|=bits[(x+1)%83];}
   if((a&b)|((a|b)&off))return false;
  }
  return true;
 }
 bool pass(int s,int l,int r){
  for(int j=0;j<83;j++){
   int x=j*s%83;
   jump[j]=(83*83+j+(x<l?r:x<l+r?-l:0)*inv[s])%83;
  }
  int i=0;
  for(auto [par,t]:history){
   ++i;
   for(int z=0;z<83;z++){
    int y=(jump[(fw[par][z]+t)%83]+83-t)%83;
    fw[i][z]=y;bw[i][y]=z;
   }
  }
  for(int z=0;z<83;z++){
   B a=0,b=0,off=0,used=bits[z];
   if(!check(root,z,a,b,off))continue;
   bool ok=true;
   for(auto e:edges){
    int u=(fw[e.h][val[e.x]]+e.t+83-e.u)%83,y=bw[e.g][u];
    if(e.fresh){
     if((used&bits[y])||!check(e.y,y,a,b,off)){ok=false;break;}
     used|=bits[y];
    }else if(val[e.y]!=y){ok=false;break;}
   }
   if(ok)return true;
  }
  return false;
 }
 int inv[83];
 string run(){
  ostringstream o;set<int> single;
  for(int i=1;i<83;i++)for(int j=1;j<83;j++)if(i*j%83==1)inv[i]=j;
  for(auto [a,b]:pairs){
   single.insert(a);single.insert(b);
   for(int s=1;s<83;s++){
    int u=s*a%83,v=s*b%83,l=83-max(u,v),r=min(u,v);
    if(pass(s,l,r))o<<s<<","<<l<<","<<r<<" ";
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
