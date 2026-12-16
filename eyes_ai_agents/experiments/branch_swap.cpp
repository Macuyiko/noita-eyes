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
  auto act=[&](int h){return mask[h]=='1'?0:1;};
  for(auto &r:rows){
   int last=-1;
   for(auto [h,c]:r){prev[cnt]=last;nextt[cnt++]=last=act(h);}prev[cnt]=last;nextt[cnt++]=-1;
  }
  for(auto [a,h]:heads){d[f(a)].head=act(h)?3:1;if(guard)d[f(a+N)].head=2;}
  if(mask.back()=='2'){int z=-1;for(auto [a,h]:heads)if(act(h)){if(z>=0)pending.emplace_back(z,a);z=a;}if(!close(false))return false;}
  for(auto e:eq){pending.push_back(e);if(!close(false))return false;}
  return true;
 }
 vector<pair<int,Node>> undo;
 bool close(bool save){
   while(!pending.empty()){
    auto [x,y]=pending.back();pending.pop_back();x=f(x);y=f(y);
    if(x==y)continue;
    if(d[x].sz<d[y].sz)swap(x,y);
    Node &u=d[x],&v=d[y];
    if(u.head&&v.head&&u.head!=v.head)return false;
    if(save){undo.emplace_back(x,u);undo.emplace_back(y,v);}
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

  return true;
 }
 void rollback(int n){
  while(undo.size()>n){auto [i,node]=undo.back();d[i]=node;undo.pop_back();}
  pending.clear();
 }
 bool same(int a){
  int x=f(a),y=f(a+N);
  if(d[x].arc[0])pending.emplace_back(d[x].arc[0]-1,y);
  else{undo.emplace_back(x,d[x]);d[x].arc[0]=y+1;}
  if(d[y].arc[2])pending.emplace_back(d[y].arc[2]-1,x);
  else{undo.emplace_back(y,d[y]);d[y].arc[2]=x+1;}
  return close(true);
 }

 int pack(vector<int>& target){
  vector<int> a=target;target.clear();int n=0;vector<int>b;
  for(int x:a){if(!same(x)){n++;target.push_back(x);}else b.push_back(x);rollback(0);}
  for(;;){
   vector<int>c;
   for(int x:b){
    c.push_back(x);
    if(!same(x))break;
   }
   rollback(0);
   bool failed=false;
   for(int x:c)if(!same(x)){failed=true;break;}
   rollback(0);
   if(!failed){int z=target.size();target.insert(target.end(),b.begin(),b.end());return n*100-z;}
   n++;
   for(int i=0;i<int(c.size());i++){
    bool ok=true;
    for(int j=0;j<int(c.size());j++)if(i!=j&&c[j]>=0&&!same(c[j])){ok=false;break;}
    rollback(0);
    if(!ok)c[i]=-1;
   }
   for(int x:c)if(x>=0){target.push_back(x);b.erase(find(b.begin(),b.end(),x));}
  }
 }
 int calls,initial[2],chosen[3][2];
 vector<vector<int>> events;
 bool dfs(int depth,int start,int used){
  if(++calls>1500000)return true;
  if(depth==events.size())return true;
  auto &a=events[depth];
  int snap=undo.size();
  for(int j=start;j<N;j++){
   if(used<2){
    int n=undo.size();
    int x=a[j];
    chosen[depth][used]=x;
    if(!depth)initial[used]=x;
    for(int dir=0;dir<(depth&&!used?2:1);dir++){
     if(depth){
      int ord=used?1-(f(chosen[depth][0])==f(initial[1])):dir;
      pending.emplace_back(x,initial[ord]);
     }
     if(used){
      int y=chosen[depth][0];
      // A(y) = B(x), A(x) = B(y)
      for(auto [b,c]:{pair{x,y+N},pair{y,x+N}}){
       b=f(b);c=f(c);
       if(d[b].arc[0])pending.emplace_back(d[b].arc[0]-1,c);
       else{undo.emplace_back(b,d[b]);d[b].arc[0]=c+1;}
       if(d[c].arc[2])pending.emplace_back(d[c].arc[2]-1,b);
       else{undo.emplace_back(c,d[c]);d[c].arc[2]=b+1;}
      }
     }
     if(close(true)&&dfs(depth,j+1,used+1))return true;
     rollback(n);
    }
   }
   if(!same(a[j])){rollback(snap);return false;}
  }
  bool ok=used==2&&dfs(depth+1,0,0);
  rollback(snap);
  return ok;
 }
 int bound(){
  calls=0;events.clear();
  for(int i=0;i<cnt;i++)if(nextt[i]==1){
   vector<int>a;
   for(int j=0;j<N;j++)a.push_back(i*N+j);
   events.push_back(a);
  }
  if(events.size()!=3)abort();
  vector<pair<int,vector<int>>> order;for(auto &a:events){int k=pack(a);order.emplace_back(k,a);}sort(order.rbegin(),order.rend());for(int j=0;j<3;j++)events[j]=order[j].second;
  bool ok=dfs(0,0,0);
  rollback(0);
  return calls>1500000?2:int(ok);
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
 int k;
 while(cin>>k){
  vector<vector<pair<int,int>>> rows(k);
  for(auto &r:rows){int z;cin>>z;r.resize(z);for(auto &[h,c]:r)cin>>h>>c;}
  auto s=make_unique<Trial>();s->init(rows);
  string m;
  while(cin>>m&&m!="end")cout<<(s->run(true,m,rows)?s->bound():-1)<<endl;
 }
}



