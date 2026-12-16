#include <bits/stdc++.h>
using namespace std;
using Bits=__uint128_t;
struct Moves{
 int s,l,r,B[83],I[83],shift[83];
 void init(int step,int left,int right){
  s=step;l=left;r=right;
  for(int j=0;j<83;j++){
   shift[j]=j*s%83;
   B[j]=(j+(j<l?r:j<l+r?-l:0)+s)%83;I[B[j]]=j;
  }
 }
};
struct Op{int u,v,h,t;bool fresh;};
struct Plan{
 string m;vector<vector<int>> paths;vector<vector<Op>> groups;
 vector<int> children;
 void read(istream& in){
  int n,k;in>>m>>n>>k;
  paths={{}};
  for(int j=1;j<=n;j++){
   int a,t;in>>a>>t;
   paths.push_back(paths[a]);paths.back().push_back(t);
  }
  vector<Op>adj[170];
  while(k--){
   int c,h,p,t;in>>c>>h>>p>>t;c+=87;
   adj[c].push_back({c,h,p,t});adj[h].push_back({h,c,p,t});
  }
  group(adj);
 }
 void group(vector<Op>*adj){
  int seen[170]={};
  for(int i=0;i<170;i++)if(!seen[i]&&!adj[i].empty()){
   vector<int>q={i};seen[i]=1;vector<Op>g;
   for(int a=0;a<q.size();a++){
    int u=q[a];seen[u]=2;
    for(auto e:adj[u])if(seen[e.v]!=2){
      e.fresh=!seen[e.v];if(e.fresh){seen[e.v]=1;q.push_back(e.v);}
      g.push_back(e);
    }
   }
   if(!i||g.size()>=q.size())groups.push_back(g);
  }
 }
 bool pass(const Moves& p,int h,int idx,int start)const{
  int val[170];val[groups[idx][0].u]=start;
  Bits cards=0,on=Bits(1)<<h,off=Bits(1)<<p.B[h];
  if(idx){
   if(groups[idx][0].u>=87)cards=Bits(1)<<start;
   else{
    if(start==h)return false;
    on|=Bits(1)<<start;off|=Bits(1)<<((start+p.s)%83);if(on&off)return false;
   }
  }
  for(auto e:groups[idx]){
   int x=val[e.u];auto &path=paths[e.h];
   if(e.u>=87){
    for(int t:path)x=(p.B[(x+p.shift[t])%83]+166-p.shift[t]-p.s)%83;
    x=(x+p.shift[e.t])%83;
   }else{
    x=(x+83-p.shift[e.t])%83;
    for(int j=int(path.size())-1;j>=0;j--){
     int z=p.shift[path[j]];
     x=(p.I[(x+z+p.s)%83]+83-z)%83;
    }
   }
   if(!e.fresh){if(val[e.v]!=x)return false;continue;}
   val[e.v]=x;
   Bits b=Bits(1)<<x;
   if(e.v>=87){if(cards&b)return false;cards|=b;}
   else{
    if(x==h)return false;
    on|=b;off|=Bits(1)<<((x+p.s)%83);
    if(on&off)return false;
   }
  }
  return true;
 }
 bool check(const Moves&p,int h)const{
  if(!pass(p,h,0,h))return false;
  for(int i=1;i<groups.size();i++){
   int z=0;while(z<83&&!pass(p,h,i,z))z++;
   if(z==83)return false;
  }
  return true;
 }
 bool loop(const Moves&p,int h)const{
  int x=p.B[h];
  for(int i=28;i<=36;i++)x=m[i]=='1'?p.B[x]:(x+p.s)%83;
  return (p.B[x]+p.s)%83==h;
 }
};
vector<Plan> load(int t){
 ifstream f("tmp/orbit"+to_string(t)+".in");int n;f>>n;
 vector<Plan>a(n);for(auto& x:a)x.read(f);return a;
}
void join(vector<Plan>&a,vector<Plan>&b){
 map<string,int> ids;
 for(int i=0;i<a.size();i++)ids[a[i].m]=i;
 for(int i=0;i<b.size();i++){
  string x=b[i].m;for(int j=0;j<x.size();j++)if(a[0].m[j]=='?')x[j]='?';
  a.at(ids.at(x)).children.push_back(i);
 }
}
#ifndef EXTEND
int main(){
 auto a=load(31),b=load(36),c=load(41);
 join(a,b);join(b,c);
 long long n=0,f=0,g=0,r=0,d=0;
 vector<string>out(83);
 #pragma omp parallel for num_threads(8) schedule(dynamic) reduction(+:n,f,g,r,d)
 for(int s=1;s<83;s++){
  Moves p;ostringstream o;
  for(int l=1;l<83;l++)for(int v=1;v+l<=83;v++){
   p.init(s,l,v);
   for(int h=0;h<83;h++){
    if(p.B[h]==h)continue;
    for(auto &x:a){
     if(!x.loop(p,h))continue;
     n++;if(!x.check(p,h))continue;
     f++;
     for(int j:x.children){
      g++;if(!b[j].check(p,h))continue;
      r++;
      for(int k:b[j].children)if(c[k].check(p,h)){
       d++;o<<s<<" "<<l<<" "<<v<<" "<<h<<" "<<k<<"\n";
      }
     }
    }
   }
  }
  out[s]=o.str();
 }
 cerr<<n<<" "<<f<<" "<<g<<" "<<r<<" "<<d<<endl;
 for(auto& o:out)cout<<o;
}

#endif
