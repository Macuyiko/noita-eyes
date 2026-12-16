#include <algorithm>
#include <array>
#include <fstream>
#include <iostream>
#include <map>
#include <numeric>
#include <set>
#include <stdexcept>
#include <vector>
using namespace std;
using P=array<int,9>;
P product(P a,P b){for(int &v:a)v=b[v]; return a;}
P inverse(P p){P q;for(int i=0;i<9;i++)q[p[i]]=i;return q;}
int applybits(P p,int x){int y=0;for(int i=0;i<9;i++)if(x&(1<<i))y|=1<<p[i];return y;}
struct Edge{int a,k,b;};
struct Rule{Edge e;bool fresh;};
struct State{
    array<unsigned char,83> image{};
    array<bool,83> used{};
};
using Action=array<array<unsigned char,83>,2>;
bool extend(State &state,const vector<Rule>& rules,const array<const Action*,3>& moves){
    for(auto r:rules){
        auto e=r.e;
        int w=(*moves[e.k/2])[e.k%2][state.image[e.a]];
        if(r.fresh){
            if(state.used[w])return false;
            state.used[w]=true; state.image[e.b]=w;
        }else if(state.image[e.b]!=w)return false;
    }
    return true;
}
int main(int argc,char** argv){
    ifstream in(argv[1]);int id,n,ng,width,ne;
    while(in>>id>>n>>ng>>width>>ne){
        vector<P> gens(ng);
        for(auto &p:gens)for(int &v:p)in>>v;
        vector<int> orbit(width);map<int,int> encoding;
        for(int i=0;i<width;i++){in>>orbit[i];encoding[orbit[i]]=i;}
        vector<Edge> edges(ne);
        for(auto &e:edges)in>>e.a>>e.k>>e.b;
        P identity; iota(identity.begin(),identity.end(),0);
        vector<P> group={identity};
        map<P,int> ids={{identity,0}};
        for(size_t i=0;i<group.size();i++)for(auto g:gens){
            P p=product(group[i],g);
            if(ids.emplace(p,int(group.size())).second)group.push_back(p);
        }
        if(int(group.size())!=n)throw runtime_error("order");
        vector<Action> actions(n);
        vector<vector<vector<int>>> lookup(width,vector<vector<int>>(width));
        vector<int> stab;
        for(int g=0;g<n;g++){
            for(int i=0;i<width;i++){
                int j=encoding.at(applybits(group[g],orbit[i]));
                actions[g][0][i]=j;actions[g][1][j]=i;lookup[i][j].push_back(g);
            }
            if(actions[g][0][0]==0)stab.push_back(g);
        }
        if(int(stab.size())*width!=n)throw runtime_error("stabilizer");
        // Choose a label reaching the largest component under the first two partial maps.
        int root=-1,maxSize=0;
        for(auto seed:edges){
            set<int> seen={seed.a};
            size_t prev;
            do{prev=seen.size();for(auto e:edges)if(e.k<2 && (seen.count(e.a)||seen.count(e.b))){seen.insert(e.a);seen.insert(e.b);}}while(prev!=seen.size());
            if(int(seen.size())>maxSize){maxSize=seen.size();root=seed.a;}
        }
        array<vector<Rule>,3> stages;
        set<int> known={root};
        for(int stage=0;stage<3;stage++){
            while(true){
                int best=-1,highest=0;
                for(int j=0;j<int(edges.size());j++){
                    auto e=edges[j];if(e.k>stage)continue;
                    int score=known.count(e.a)+known.count(e.b);
                    if(score>highest){highest=score;best=j;}
                }
                if(best<0)break;
                auto e=edges[best];edges.erase(edges.begin()+best);
                int dir=0;
                if(!known.count(e.a)){swap(e.a,e.b);dir=1;}
                e.k=e.k*2+dir;
                bool fresh=known.insert(e.b).second;
                stages[stage].push_back({e,fresh});
            }
        }
        if(!edges.empty() || stages[2].empty() || stages[2][0].fresh || stages[2][0].e.k!=4)throw runtime_error("bridge");
        auto bridge=stages[2][0].e;
        State initial;initial.used[0]=true;
        array<const Action*,3> moves{};
        vector<bool> done(n);
        int reps=0; long long tested=0;
        bool hit=false;
        for(int a=0;a<n&&!hit;a++){
            if(done[a])continue;
            for(int h:stab)done[ids.at(product(product(inverse(group[h]),group[a]),group[h]))]=true;
            reps++;
            State single=initial;moves[0]=&actions[a];
            if(!extend(single,stages[0],moves))continue;
            for(int b=0;b<n&&!hit;b++){
                State pair=single;moves[1]=&actions[b];
                if(!extend(pair,stages[1],moves))continue;
                for(int c:lookup[pair.image[bridge.a]][pair.image[bridge.b]]){
                    State full=pair;moves[2]=&actions[c];tested++;
                    if(extend(full,stages[2],moves)){
                        hit=true;
                        cout<<"WITNESS "<<id<<" "<<orbit[0]<<" "<<a<<" "<<b<<" "<<c<<"\n";
                        for(int v:known)cout<<v<<"="<<int(full.image[v])<<" ";
                        cout<<"\n";break;
                    }
                }
            }
        }
        cout<<(hit?"OPEN":"EXHAUSTED")<<" "<<id<<" "<<orbit[0]<<" "<<width<<" "<<n<<" "<<reps<<" "<<tested<<endl;
    }
}
