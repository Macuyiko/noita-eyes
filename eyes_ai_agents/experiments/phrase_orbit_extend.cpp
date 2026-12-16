#define EXTEND
#include "phrase_orbit.cpp"
struct Item{int s,l,r,h;};
int main(int argc,char **argv){
 int start=atoi(argv[1]),last=atoi(argv[2]);
 vector<Plan>a;string key;ifstream prev("tmp/orbit_mask"+to_string(start)+".txt");while(prev>>key){a.emplace_back();a.back().m=key;}
 vector<vector<Item>>todo(a.size());
 ifstream f("tmp/orbit_result"+to_string(start)+".txt");
 int s,l,r,h,k;
 if(!f)abort();
 while(f>>s>>l>>r>>h>>k)todo.at(k).push_back({s,l,r,h});
 vector<array<int,3>>obs;
 int c,t,u;
 while(cin>>c>>u>>t)obs.push_back({c,u,t});
 if(obs.empty())abort();
 ifstream ms("tmp/orbit_mask"+to_string(last)+".txt");if(!ms)abort();
 vector<Plan>b;string x;
 while(ms>>x){b.emplace_back();b.back().m=x;}
 join(a,b);
 long long n=0,v=0;
 vector<string>out(a.size());
 #pragma omp parallel for num_threads(8) schedule(dynamic) reduction(+:n,v)
 for(int i=0;i<a.size();i++){
  if(todo[i].empty())continue;
  ostringstream o;Moves p;
  for(int j:a[i].children){
   Plan &plan=b[j];vector<Op>adj[170];plan.paths={{}};
   int curr=0;
   for(auto [c,u,t]:obs){
    if(!t)curr=0;
    int h=plan.m[u]=='1'?0:u;
    if(plan.m[u]=='?')abort();
    adj[c+87].push_back({c+87,h,curr,t});adj[h].push_back({h,c+87,curr,t});
    if(h==0){auto path=plan.paths[curr];path.push_back(t);curr=plan.paths.size();plan.paths.push_back(path);}
   }
   plan.group(adj);
   for(auto [s,l,r,h]:todo[i]){
    n++;p.init(s,l,r);
    if(plan.check(p,h)){v++;o<<s<<" "<<l<<" "<<r<<" "<<h<<" "<<j<<"\n";}
   }
   vector<vector<Op>>().swap(plan.groups);vector<vector<int>>().swap(plan.paths);
  }
  out[i]=o.str();
 }
 cerr<<last<<" "<<n<<" "<<v<<endl;
 for(auto &o:out)cout<<o;
}
