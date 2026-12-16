#include <algorithm>
#include <array>
#include <fstream>
#include <iostream>
#include <set>
#include <stdexcept>
#include <vector>
using namespace std;
struct Edge { int a,k,b; };
struct Rule { Edge e; bool fresh; };
int main(int argc,char** argv) {
    ifstream in(argv[1]);
    int order,width,nedges;
    if (!(in>>order>>width>>nedges)) return 2;
    vector<array<vector<int>,2>> moves(order);
    for(auto& g:moves) {
        for(auto& t:g)t.resize(width);
        for(int i=0;i<width;i++){in>>g[0][i];g[1][g[0][i]]=i;}
    }
    vector<Edge> edges(nedges);
    set<int> vertices;
    for(auto& e:edges){in>>e.a>>e.k>>e.b; vertices.insert(e.a);vertices.insert(e.b);}
    // Test forced edges before extending the tree, and prefer the first two moves.
    int root=edges[0].a;
    set<int> known={root};
    vector<Rule> rules;
    while(!edges.empty()) {
        int best=-1,score=-1;
        for(int j=0;j<(int)edges.size();j++) {
            auto e=edges[j];
            int endpoints=known.count(e.a)+known.count(e.b);
            if(endpoints && 4*endpoints-e.k>score){score=4*endpoints-e.k;best=j;}
        }
        if(best<0)throw runtime_error("disconnected input");
        auto e=edges[best]; edges.erase(edges.begin()+best);
        int direction=0;
        if(!known.count(e.a)){swap(e.a,e.b);direction=1;}
        e.k=2*e.k+direction;
        bool fresh=known.insert(e.b).second;
        rules.push_back({e,fresh});
    }
    unsigned long long tried=0;
    for(int a=0;a<order;a++)for(int b=0;b<order;b++)for(int c=0;c<order;c++){
        tried++;
        const int* table[]={moves[a][0].data(),moves[a][1].data(),moves[b][0].data(),moves[b][1].data(),moves[c][0].data(),moves[c][1].data()};
        array<int,83> image;
        array<bool,512> used{};
        image[root]=0;used[0]=true;
        bool ok=true;
        for(auto rule:rules){
            auto e=rule.e; int w=table[e.k][image[e.a]];
            if(rule.fresh){
                if(used[w]){ok=false;break;}
                image[e.b]=w;used[w]=true;
            } else if(image[e.b]!=w){ok=false;break;}
        }
        if(ok){
            cout<<"FOUND "<<tried<<" "<<a<<" "<<b<<" "<<c<<"\n";
            for(int v:vertices)cout<<v<<" "<<image[v]<<"\n";
            return 0;
        }
    }
    cout<<"EXHAUSTED "<<tried<<"\n";
}
