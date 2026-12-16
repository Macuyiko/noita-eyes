#include <algorithm>
#include <array>
#include <cassert>
#include <bitset>
#include <fstream>
#include <iostream>
#include <map>
#include <numeric>
#include <queue>
#include <set>
#include <vector>
using namespace std;
using Perm=array<int,8>;using Row=array<int,256>;using Mask=bitset<256>;
struct Edge{int a,k,b;};struct Component{vector<int> nodes;vector<Edge> tree,edges;};
Row table(Perm p){Row r{};for(int x=1;x<256;++x){int i=__builtin_ctz(x);r[x]=r[x&(x-1)]|(1<<p[i]);}return r;}
Perm inv(Perm p){Perm q;for(int j=0;j<8;++j)q[p[j]]=j;return q;}
Perm type(Perm p){Perm t{};bool seen[8]={};for(int i=0;i<8;++i)if(!seen[i]){int n=0,j=i;do{seen[j]=true;++n;j=p[j];}while(j!=i);++t[n-1];}return t;}
vector<Component> graph(const vector<Edge>& edges){
    vector<Component> out;bool seen[83]={};
    for(auto seed:edges)if(!seen[seed.a]){
        Component c;c.nodes.push_back(seed.a);seen[seed.a]=true;
        for(size_t i=0;i<c.nodes.size();++i){int x=c.nodes[i];for(auto e:edges)if(x==e.a){
            c.edges.push_back(e);if(!seen[e.b]){seen[e.b]=true;c.tree.push_back(e);c.nodes.push_back(e.b);}
        }}
        out.push_back(c);
    }
    sort(out.begin(),out.end(),[](const auto&a,const auto&b){return a.nodes.size()>b.nodes.size();});return out;
}
struct Option{Mask used;int orb,root;};
int block; bool strict; long long tried=0,orbit_ok=0,options_ok=0,capped=0; const int cap=1200;
bool fit(Perm a,Perm b,const vector<Component>& cs,ofstream& result){
    ++tried;array<Row,4> F={table(a),table(inv(a)),table(b),table(inv(b))};
    int orbit[256];fill(orbit,orbit+256,-1);vector<Mask> blocks;
    for(int x=0;x<256;++x)if(orbit[x]<0){int id=blocks.size();Mask m;vector<int> nodes{x};orbit[x]=id;
        for(size_t j=0;j<nodes.size();++j){int v=nodes[j];m.set(v);for(int k:{0,2}){int w=F[k][v];if(orbit[w]<0){orbit[w]=id;nodes.push_back(w);}}}blocks.push_back(m);
    }
    bool forbidden[256]={};int firstmask=(1<<block)-1;
    for(int x=0;x<256;++x)forbidden[x]=strict?blocks[orbit[x]].count()==1:(x==0||x==255||x==firstmask||x==(255^firstmask));
    bitset<84> ways;ways.set(0);size_t maxsize=0;
    for(auto &m:blocks){if(forbidden[m._Find_first()])continue;ways|=ways<<m.count();if(m.count()<=83)maxsize=max(maxsize,m.count());}
    if(!ways[83]||maxsize<cs.front().nodes.size())return false;
    ++orbit_ok;
    vector<vector<Option>> opts;
    for(auto &c:cs){vector<Option> choices;
        for(int x=0;x<256;++x){if(forbidden[x]||blocks[orbit[x]].count()<c.nodes.size()||blocks[orbit[x]].count()>83)continue;
            int chart[83];chart[c.nodes[0]]=x;Mask m;m.set(x);bool ok=true;
            for(auto e:c.tree){int y=F[e.k][chart[e.a]];if(m[y]){ok=false;break;}m.set(y);chart[e.b]=y;}
            if(!ok)continue;
            for(auto e:c.edges)if(F[e.k][chart[e.a]]!=chart[e.b]){ok=false;break;}
            if(ok)choices.push_back({m,orbit[x],x});
        }
        if(choices.empty())return false;opts.push_back(choices);
    }
    ++options_ok;int visits=0;vector<int> roots(cs.size());Mask solution;
    auto search=[&](auto&& self,size_t level,Mask used,Mask required)->bool{
        if(++visits>cap)return false;
        int size=required.count();if(size>83)return false;
        array<Mask,84> fill{};bitset<84> can;can.set(size);fill[size]=required;
        for(const auto&m:blocks)if(!forbidden[m._Find_first()]&&(m&required).none()&&m.count()+size<=83){
            int add=m.count();for(int v=83;v>=size+add;--v)if(!can[v]&&can[v-add]){can.set(v);fill[v]=fill[v-add]|m;}
        }
        if(!can[83])return false;
        if(level==cs.size()){solution=fill[83];return true;}
        for(auto& o:opts[level])if((o.used&used).none()){
            roots[level]=o.root;
            if(self(self,level+1,used|o.used,required|blocks[o.orb]))return true;
            if(visits>cap)break;
        }
        return false;
    };
    if(!search(search,0,Mask{},Mask{})){if(visits>cap)++capped;return false;}
    array<int,83> chart;chart.fill(-1);Mask used;
    for(size_t i=0;i<cs.size();++i){auto& c=cs[i];chart[c.nodes[0]]=roots[i];for(auto e:c.tree)chart[e.b]=F[e.k][chart[e.a]];for(int v:c.nodes)used.set(chart[v]);}
    for(int& v:chart)if(v<0){for(int x=0;x<256;++x)if(solution[x]&&!used[x]){v=x;used.set(x);break;}}
    for(auto p:{a,b}){for(int v:p)result<<v<<" ";result<<"\n";}
    for(int v:chart)result<<v<<" ";result<<"\n";return true;
}

int main(int argc,char**argv){
    assert(argc==5);ifstream fin(argv[1]);ofstream out(argv[2]);block=atoi(argv[3]);strict=atoi(argv[4]);
    vector<Edge> edges;for(int k,a,b;fin>>k>>a>>b;){edges.push_back({a,2*k,b});edges.push_back({b,2*k+1,a});}
    auto cs=graph(edges);Perm p={0,1,2,3,4,5,6,7};map<pair<Perm,Perm>,Perm> reps;vector<Perm> all;
    do{
        bool ok=true;for(int i=0;i<block;++i)if(p[i]>=block)ok=false;if(!ok)continue;
        all.push_back(p);auto l=p,r=p;for(int i=block;i<8;++i)l[i]=i;for(int i=0;i<block;++i)r[i]=i;
        reps.emplace(make_pair(type(l),type(r)),p);
    }while(next_permutation(p.begin(),p.end()));
    vector<Edge> first;for(auto e:edges)if(e.k<2)first.push_back(e);
    int need=graph(first).front().nodes.size();
    for(auto &kv:reps){auto a=kv.second;auto t=table(a);int longest=0;
        for(int v=0;v<256;++v){int x=v,j=0;do{x=t[x];++j;}while(x!=v);longest=max(longest,j);}
        if(longest<need)continue;
        for(auto b:all)if(fit(a,b,cs,out))goto done;
    }
    done:cout<<tried<<" "<<orbit_ok<<" "<<options_ok<<" "<<capped<<"\n";
}
