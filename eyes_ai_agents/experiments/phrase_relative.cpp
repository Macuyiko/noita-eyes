#define main oldmain
#include "phrase_finite.cpp"
#undef main
using Perm=array<int,N>;
struct Check:Trial {
 vector<int> t;
 vector<Perm> f;
 int base;
 vector<int> supp(int i){
  vector<int> a;
  for(int x=0;x<N;x++)if(f[i][x]>x){a.push_back(x);a.push_back(f[i][x]);}
  return a;
 }
 int id(int i,int x){return (base+t[i])*N+x;}
 bool saturate(){
  size_t prev;
  do{
   prev=undo.size();
   for(int i=0;i<3;i++)for(int x=0;x<N;x++){
    int u=root(id(i,x)),v=root(id(i,f[i][x]));
    int p=a[u].edge[0],q=a[v].edge[1];
    if(p&&q&&!link(p-1,q-1))return false;
    for(int j=0;j<i;j++)if(a[u].t[(base+t[j])/64]&(1ULL<<((base+t[j])%64))){
     for(int y=0;y<N;y++)if(root(id(j,y))==root(u)){
      if(!link(v,id(j,f[j][y])))return false;
      break;
     }
    }
   }
  }while(undo.size()!=prev);
  return true;
 }
 bool rec(int i){
  if(i==3)return true;
  auto s=supp(0),v=supp(i);
  array<int,3> idx={0,1,2};
  auto checkpoint=undo.size();
  do{
   for(int mask=0;mask<8;mask++){
    bool ok=true;
    for(int z=0;z<6&&ok;z++)
     ok=link(id(0,s[z]),id(i,v[2*idx[z/2]+((z&1)^(mask>>(z/2)&1))]));
    if(ok&&saturate()&&rec(i+1))return true;
    while(undo.size()>checkpoint){auto &e=undo.back();a[e.first]=e.second;undo.pop_back();}
   }
  }while(next_permutation(idx.begin(),idx.end()));
  return false;
 }
 int test(const vector<vector<pair<int,int>>>& rows,uint64_t m,const vector<Perm>& p){
  if(!init(rows,m))return 0;
  base=rows[0].size()+rows[1].size()+2;f=p;
  auto act=[&](int h){return h<24?0:int(m>>(h-24)&1);};
  for(int i=0;i<56;i++)if(act(rows[0][i].first)!=act(rows[2][i].first))t.push_back(i);
  if(p[0][0]<0){
   for(int at:{28,50})for(int x=0;x<N;x++)if(p[0][x]<0&&!link(at*N+x,(base+at)*N+x))return 0;
   return 3;
  }
  if(t.size()!=3)abort();
  Perm map; iota(map.begin(),map.end(),0);
  for(int i=0;i<3;i++)for(int x=0;x<N;x++){
   map[x]=f[i][map[x]];
   if(!link((t[i]+1)*N+x,id(i,map[x])+N))return 0;
  }
  if(!saturate())return 1;
  return rec(1)?3:2;
 }
};
int main(){
 int n;cin>>n;
 while(n--){
  vector<vector<pair<int,int>>> rows(3);
  for(auto &r:rows){int z;cin>>z;r.resize(z);for(auto &[h,c]:r)cin>>h>>c;}
  int k,l;cin>>k>>l;vector<uint64_t> masks(k);for(auto &m:masks)cin>>m;
  vector<vector<Perm>> F(l,vector<Perm>(3));for(auto &v:F)for(auto &p:v)for(auto &x:p)cin>>x;
  vector<int> res(k*l);
  #pragma omp parallel for num_threads(8) schedule(dynamic)
  for(int i=0;i<k*l;i++){Check c;res[i]=c.test(rows,masks[i/l],F[i%l]);}
  for(int x:res)cout<<x;cout<<endl;
 }
}
