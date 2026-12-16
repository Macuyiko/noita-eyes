#define main old_driver
#include "../r3_trigger_domains/sweep.cpp"
#undef main
#include <numeric>
using Data=vector<vector<State>>;
int low(Mask m){
    auto x=(unsigned long long)m;
    return x?__builtin_ctzll(x):64+__builtin_ctzll((unsigned long long)(m>>64));
}
int count(Mask m){return __builtin_popcountll((unsigned long long)m)+__builtin_popcountll((unsigned long long)(m>>64));}
struct Search{
    Rows rows;
    int s,width,limit,nodes=0;
    int probes=0;
    Move f,inv;
    Perm witness;
    bool backward;
    bool match(const State& root,Perm& chart)const{
        chart.fill(-1);array<int,83> order;iota(order.begin(),order.end(),0);
        sort(order.begin(),order.end(),[&](int a,int b){return count(root[a])<count(root[b]);});
        for(int c:order){
            Mask seen=0;
            auto augment=[&](auto&& visit,int a)->bool{
                Mask opt=root[a]&~seen;
                while(opt){
                    Mask bit=opt&-opt;opt^=bit;
                    if(seen&bit)continue;
                    seen|=bit;int p=low(bit);
                    if(chart[p]<0||visit(visit,chart[p])){chart[p]=a;return true;}
                }
                return false;
            };
            if(!augment(augment,c))return false;
        }
        return true;
    }
    void filterMatching(State& root,const Perm& chart)const{
        State reachable{};
        for(int p=0;p<N;p++){
            int label=chart[p];
            reachable[p]=root[label];
        }
        for(int k=0;k<N;k++)for(int p=0;p<N;p++)
            if(reachable[p]>>k&1)reachable[p]|=reachable[k];
        for(int p=0;p<N;p++){
            int label=chart[p];Mask allowed=0;
            for(int q=0;q<N;q++)if(reachable[q]>>p&1)allowed|=Mask(1)<<q;
            root[label]&=allowed;
        }
    }
    bool replay(Perm key)const{
        for(auto& r:rows){
            Perm deck=key;
            for(int c:r){
                int h=find(deck.begin(),deck.end(),c)-deck.begin();
                if(h>=width)return false;
                rotate(deck.begin(),deck.begin()+s,deck.end());
                if(h==0)reverse(deck.begin(),deck.begin()+27);
            }
        }
        return true;
    }
    bool propagate(Data& state,Perm& chart){
        for(int round=0;round<5;round++){
            // Identical state plus identical ciphertext gives the same update.
            // Distinct outputs also preserve common state if both are known
            // to choose the same update.
            for(int a=0;a<int(rows.size());a++)for(int b=0;b<a;b++){
                for(int t=0;t<int(min(rows[a].size(),rows[b].size()));t++){
                    auto& x=state[a][t];auto& y=state[b][t];
                    for(int c=0;c<N;c++){x[c]&=y[c];y[c]=x[c];if(!x[c])return false;}
                    int c=rows[a][t],d=rows[b][t];if(c==d)continue;
                    int za=(x[c]&1)?(one(x[c])?1:-1):0;
                    int zb=(y[d]&1)?(one(y[d])?1:-1):0;
                    if(za<0||za!=zb)break;
                }
            }

            State root;root.fill(ALL);
            for(auto& r:state)for(int c=0;c<N;c++)root[c]&=r[0][c];
            if(!match(root,chart))return false;
            filterMatching(root,chart);
            for(int p=0;p<int(rows.size());p++){
                auto& v=state[p];auto& r=rows[p];v[0]=root;
                for(auto& slots:v){
                    Mask used=0;
                    for(Mask d:slots){
                        if(!d)return false;
                        if(one(d)){if(used&d)return false;used|=d;}
                    }
                    for(Mask& d:slots)if(!one(d)){d&=~used;if(!d)return false;}
                }
                for(int pass:{backward?1:0,backward?0:1})for(int x=0;x<int(r.size());x++){
                    int t=pass?int(r.size())-1-x:x;
                    if(!step(v[t],v[t+1],r[t],s,f,inv))return false;
                }
            }
        }
        return true;
    }
    bool probe(Data& domains,int depth,Perm& chart){
        if(!propagate(domains,chart))return false;
        if(depth>2)return true;
        for(int pass=0;pass<2;pass++){
            auto size=[&](Mask m){return count(m);};
            vector<array<int,3>> schedule;
            for(int p=0;p<int(rows.size());p++){
                for(int t=0;t<int(min(rows[p].size(),size_t(30)));t++){
                    int c=rows[p][t];Mask d=domains[p][t][c];
                    if((d&1)&&!one(d))schedule.push_back({t,p,c});
                }
            }
            sort(schedule.begin(),schedule.end());
            int budget=depth==0?36:8;
            for(auto [t,p,c]:schedule){
                Mask d=domains[p][t][c];
                if(!(d&1)||one(d))continue;
                if(!budget--)break;
                auto normal=domains,trigger=domains;
                normal[p][t][c]&=ALL^1;trigger[p][t][c]&=1;
                probes+=2;
                Perm unused;
                bool x=propagate(normal,unused),y=propagate(trigger,unused);
                if(!x&&!y)return false;
                if(!x)domains=move(trigger);
                else if(!y)domains=move(normal);
                else for(int a=0;a<int(rows.size());a++)for(int b=0;b<int(domains[a].size());b++)
                    for(int m=0;m<N;m++)domains[a][b][m]=normal[a][b][m]|trigger[a][b][m];
            }
        }
        return propagate(domains,chart);
    }
    int visit(Data& domains,int depth=0){
        if(nodes>=limit)return -1;
        nodes++;
        Perm chart;
        if(!probe(domains,depth,chart))return 0;
        if(replay(chart)){witness=chart;return 1;}
        int panel=-1,where=-1,best=100000;
        for(int p=0;p<int(rows.size());p++){
            for(int t=0;t<int(rows[p].size());t++){
                Mask m=domains[p][t][rows[p][t]];
                if(!(m&1)||one(m))continue;
                int score=2*t+count(m);
                if(score<best){best=score;panel=p;where=t;}
                break;
            }
        }
        if(panel<0){
            State root;root.fill(ALL);
            for(int p=0;p<int(rows.size());p++){
                Perm state;iota(state.begin(),state.end(),0);
                for(int t=0;t<int(rows[p].size());t++){
                    int c=rows[p][t];bool z=domains[p][t][c]&1;
                    Mask allow=0;
                    for(int h=(z?0:1);h<(z?1:width);h++)allow|=Mask(1)<<state[h];
                    root[c]&=allow;
                    rotate(state.begin(),state.begin()+s,state.end());
                    if(z)reverse(state.begin(),state.begin()+27);
                }
            }
            if(!match(root,chart))return 0;
            if(!replay(chart))throw logic_error("exact trace disagrees with replay");
            witness=chart;return 1;
        }
        auto c=rows[panel][where];
        for(Mask allowed:{ALL^1,Mask(1)}){
            auto branch=domains;branch[panel][where][c]&=allowed;
            int res=visit(branch,depth+1);
            if(res)return res;
        }
        return 0;
    }
};
#include <map>
#include <tuple>

struct Node{
    map<int,int> next;
    int depth;
    vector<int> panels;
    State limits;
};
struct Active{
    int node,c;
    Perm origins;
};
struct Tree{
    vector<Node> trie;
    Job j;
    int nodes=0,limit,max_depth=0;
    Perm solution;
    bool matching(const State& dom,Perm& owner){
        owner.fill(-1);array<int,N> labels;iota(labels.begin(),labels.end(),0);
        sort(labels.begin(),labels.end(),[&](int x,int y){return count(dom[x])<count(dom[y]);});
        for(int c:labels){
            Mask seen=0;
            auto visit=[&](auto&& func,int u)->bool {
                Mask choices=dom[u]&~seen;
                while(choices){
                    Mask m=choices&-choices;choices-=m;
                    if(seen&m)continue;
                    seen|=m;int p=low(m);
                    if(owner[p]<0 || func(func,owner[p])){owner[p]=u;return true;}
                }
                return false;
            };
            if(!visit(visit,c))return false;
        }
        return true;
    }
    bool narrow(State& dom,int c,Mask allowed){
        dom[c]&=allowed;if(!dom[c])return false;
        Mask used=0;
        for(Mask m:dom)if(one(m)){
            if(used&m)return false;
            used|=m;
        }
        for(Mask& m:dom)if(!one(m)){m&=~used;if(!m)return false;}
        return true;
    }
    int walk(State root,vector<Active>& waiting){
        if(++nodes>limit)return -1;
        if(waiting.empty())return matching(root,solution)?1:0;
        // All frontier readings impose a necessary constraint on the same root.
        for(auto& a:waiting){
            Mask mask=0;for(int p=0;p<j.k;p++)mask|=Mask(1)<<a.origins[p];
            root[a.c]&=mask;if(!root[a.c])return 0;
        }
        int best=0,key=100000;
        for(int i=0;i<int(waiting.size());i++){
            auto& a=waiting[i];Mask z=Mask(1)<<a.origins[0];
            bool space=bool(root[a.c]&z),body=bool(root[a.c]&~z);
            int score=1000*(space&&body)+10*count(root[a.c])+trie[a.node].depth;
            if(score<key){key=score;best=i;}
        }
        auto a=waiting[best];swap(waiting[best],waiting.back());waiting.pop_back();
        max_depth=max(max_depth,trie[a.node].depth);
        for(int c=0;c<N;c++){
            Mask notallowed=ALL^trie[a.node].limits[c];
            while(notallowed){
                Mask bit=notallowed&-notallowed;notallowed^=bit;
                root[c]&=~(Mask(1)<<a.origins[low(bit)]);
            }
            if(!root[c])return 0;
        }
        Perm temp;
        if(!matching(root,temp))return 0;
        Mask z=Mask(1)<<a.origins[0];
        for(bool space:{false,true}){
            State updated=root;
            if(!narrow(updated,a.c,space?z:ALL^z))continue;
            Perm next;
            for(int i=0;i<N;i++)next[i]=a.origins[space?j.perm[i]:(i+j.s)%N];
            auto copy=waiting;
            for(auto [c,id]:trie[a.node].next)copy.push_back({id,c,next});
            int result=walk(updated,copy);
            if(result)return result;
        }
        return 0;
    }
};
int main(int argc,char**argv){
    string tag=argv[1];int clip=stoi(argv[2]),limit=stoi(argv[3]);
    ifstream in(tag+".in");vector<Node> nodes{{{},0}};
    Rows rows(9),body(9);
    int panel=0;
    for(auto& r:rows){
        int n;in>>n;
        for(int t=0;t<n;t++){int c;in>>c;body[panel].push_back(c);if(t<clip)r.push_back(c);}
        int p=0;
        for(int c:r){
            if(!nodes[p].next.count(c)){
                nodes[p].next[c]=nodes.size();nodes.push_back({{},nodes[p].depth+1});
            }
            p=nodes[p].next[c];nodes[p].panels.push_back(panel);
        }
        panel++;
    }
    vector<Job> jobs;ifstream f(tag+".jobs");Job j;
    while(f>>j.id>>j.s>>j.k){for(int& x:j.perm)f>>x;jobs.push_back(j);}
    map<tuple<int,int,int>,array<string,9>> forced;
    ifstream flags(tag+".out");int f1,f2,f3,status,lo,hi,m;
    while(flags>>f1>>f2>>f3>>status>>lo>>hi>>m){
        auto& row=forced[{f1,f2,f3}];
        for(auto& bits:row)flags>>bits;
    }
    #pragma omp parallel for schedule(dynamic,1) num_threads(8)
    for(int i=0;i<int(jobs.size());i++){
        Tree search{nodes,jobs[i],0,limit};
        auto j=jobs[i];Perm inv;for(int x=0;x<N;x++)inv[j.perm[x]]=x;
        Search sweep{body,j.s,j.k,1,0,0,Move(j.perm),Move(inv),{},false};
        State state;state.fill(ALL);
        Data domains;
        for(auto& r:body){
            auto panel=domains.size();
            const string& flags=forced.at({j.id,j.s,j.k})[panel];
            domains.emplace_back(r.size()+1,state);
            for(int t=0;t<int(r.size());t++){
                Mask width=(Mask(1)<<j.k)-1;
                domains.back()[t][r[t]]=flags[t]=='1'?(width&~Mask(1)):flags[t]=='2'?Mask(1):width;
            }
        }
        Perm temp;bool pass=sweep.propagate(domains,temp);
        for(auto& node:search.trie){
            node.limits=state;
            if(!node.depth)continue;
            for(int panel:node.panels)for(int c=0;c<N;c++)node.limits[c]&=domains[panel][node.depth-1][c];
        }
        for(auto& v:domains)for(int c=0;c<N;c++)state[c]&=v[0][c];
        Perm id;iota(id.begin(),id.end(),0);
        vector<Active> todo;for(auto [c,x]:nodes[0].next)todo.push_back({x,c,id});
        int status=pass?search.walk(state,todo):0;
        #pragma omp critical
        {
            cout<<j.id<<" "<<j.s<<" "<<j.k<<" "<<status<<" "<<search.nodes<<" "<<search.max_depth;
            if(status==1)for(int x:search.solution)cout<<" "<<x;
            cout<<endl;
        }
    }
}
