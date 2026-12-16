#include <bits/stdc++.h>
using namespace std;
using B=__uint128_t;
constexpr B full=(B(1)<<83)-1;
B rot(B x,int d){return ((x<<d)&full)|(x>>(83-d));}
struct Edge{int y,d,sign;};
struct Test{
 int n,lo,hi,third;vector<vector<Edge>> a;vector<int> order;
 void read(){
  int l;cin>>n>>l>>lo>>hi>>third;if(n<0)return;
  a.resize(n);
  while(l--){
   int x,y,d;cin>>x>>y>>d;
   a[x].push_back({y,d,1});a[y].push_back({x,(83-d)%83,-1});
  }
  for(int i=0;i<n;i++)order.push_back(i);
  sort(order.begin(),order.end(),[&](int i,int j){return a[i].size()>a[j].size();});
 }
 bool pass(int w,int u,int v,int root){
  vector<B> dom(n,full);vector<int> q;vector<char> in(n);
  dom[root]=1;q.push_back(root);
  for(int i=0;i<q.size();i++){
   int x=q[i];in[x]=0;B b=dom[x];
   B p=rot(b,w)|rot(b,u)|rot(b,v),m=rot(b,83-w)|rot(b,83-u)|rot(b,83-v);
   for(auto [y,d,s]:a[x]){
    B z=dom[y]&rot(s>0?p:m,d);
    if(!z)return false;
    if(z!=dom[y]){
     dom[y]=z;
     if(!in[y]){q.push_back(y);in[y]=1;}
    }
   }
  }
  return true;
 }
 string run(){
  ostringstream o;if(n>0)for(int w=0;w<=(third==-1?80:third);w++)for(int u=w+1;u<82;u++)for(int v=u+1;v<83;v++){
   if(lo&&(w!=third||u!=lo||v!=hi))continue;
   bool ok=true;
   for(int x:order){
    if(a[x].size()<3)break;
    if(!pass(w,u,v,x)){ok=false;break;}
   }
   if(ok)o<<w<<","<<u<<","<<v<<" ";
  }
  return o.str();
 }
};
int main(){
 int k;cin>>k;vector<Test> t(k);for(auto &x:t)x.read();vector<string> r(k);
 #pragma omp parallel for num_threads(8) schedule(dynamic)
 for(int i=0;i<k;i++)r[i]=t[i].run();
 for(auto &s:r)cout<<s<<"\n";
}
