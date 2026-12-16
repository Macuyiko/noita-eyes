#define main old_main
#include "../packet_commutator/extend.cpp"
#undef main
#include <set>
struct Edge{int op,x,y;};
using Ops=array<Perm,6>;
Ops moves(int a,int b){
    Ops p{};
    for(int i=0;i<83;i++){
        p[0][i]=(i+1)%83;p[1][i]=i<a?i+b:i<a+b?i-a:i;
        p[3][p[0][i]]=i;p[4][p[1][i]]=i;
    }
    return p;
}
vector<Component> components(const vector<Edge>& E){
    vector<pair<int,int>> adj[83];
    for(auto [op,x,y]:E){adj[x].push_back({y,op});adj[y].push_back({x,op+3});}
    vector<Component> out;array<bool,83> seen{};
    for(int i=0;i<83;i++)if(!adj[i].empty()&&!seen[i]){
        Component c{i,{}};vector<int> nodes{i};seen[i]=true;
        for(size_t j=0;j<nodes.size();j++){
            int v=nodes[j];
            for(auto [u,k]:adj[v]){
                c.steps.push_back({v,u,k});
                if(!seen[u]){seen[u]=true;nodes.push_back(u);}
            }
        }
        out.push_back(move(c));
    }
    sort(out.begin(),out.end(),[](auto& a,auto& b){return a.steps.size()>b.steps.size();});return out;
}
int main(){
    array<vector<Edge>,33> cases;int tag,k,x,y;ifstream f("cases.in");while(f>>tag>>k>>x>>y)cases[tag].push_back({k,x,y});
    #pragma omp parallel for schedule(dynamic,1) num_threads(8)
    for(int z=0;z<33;z++)for(int drop=0;drop<int(cases[z].size());drop++){
        auto E=cases[z];auto target=E[drop];E.erase(E.begin()+drop);
        auto comps=components(E);vector<Ops> optimal;int width=2;Perm chart;
        for(;width<83;width++){
            for(int a=1;a<width;a++){
                auto ops=moves(a,width-a);if(fit(comps,ops,chart))optimal.push_back(ops);
            }
            if(!optimal.empty())break;
        }
        set<int> named{target.x};
        for(auto e:E){named.insert(e.x);named.insert(e.y);}
        int rep=0;while(rep<83&&named.count(rep))rep++;
        string answers(83,'0');
        for(int yy=0;yy<83;yy++)if(named.count(yy)||yy==rep){
            E.push_back({target.op,target.x,yy});auto C=components(E);E.pop_back();
            for(auto& ops:optimal)if(fit(C,ops,chart)){
                if(yy==rep){for(int i=0;i<83;i++)if(!named.count(i))answers[i]='1';}
                else answers[yy]='1';
                break;
            }
        }
        #pragma omp critical
        cout<<z<<" "<<target.op<<" "<<target.x<<" "<<target.y<<" "<<width<<" "<<optimal.size()<<" "<<answers<<endl;
    }
}
