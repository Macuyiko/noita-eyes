#define main old_driver
#include "../r3_trigger_domains/sweep.cpp"
#undef main
#include <numeric>
#include <map>
#include <tuple>

int low(Mask m){
    auto x=(unsigned long long)m;
    return x?__builtin_ctzll(x):64+__builtin_ctzll((unsigned long long)(m>>64));
}
int count(Mask m){return __builtin_popcountll((unsigned long long)m)+__builtin_popcountll((unsigned long long)(m>>64));}
struct Node{
    map<int,int> next;
    int depth;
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
            int score=1000*(space&&body)+10*count(root[a.c])+(3*trie[a.node].depth);
            if(score<key){key=score;best=i;}
        }
        auto a=waiting[best];swap(waiting[best],waiting.back());waiting.pop_back();
        max_depth=max(max_depth,trie[a.node].depth);
        Mask z=Mask(1)<<a.origins[0];
        for(bool space:{true,false}){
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
    Rows rows(9);
    for(auto& r:rows){
        int n;in>>n;
        for(int t=0;t<n;t++){int c;in>>c;if(t<clip)r.push_back(c);}
        int p=0;
        for(int c:r){
            if(!nodes[p].next.count(c)){
                nodes[p].next[c]=nodes.size();nodes.push_back({{},nodes[p].depth+1});
            }
            p=nodes[p].next[c];
        }
    }
    vector<Job> jobs;ifstream f(tag+".jobs");Job j;
    while(f>>j.id>>j.s>>j.k){for(int& x:j.perm)f>>x;jobs.push_back(j);}
    #pragma omp parallel for schedule(dynamic,1) num_threads(8)
    for(int i=0;i<int(jobs.size());i++){
        Tree search{nodes,jobs[i],0,limit};
        State state;state.fill(ALL);Perm id;iota(id.begin(),id.end(),0);
        vector<Active> todo;for(auto [c,x]:nodes[0].next)todo.push_back({x,c,id});
        int status=search.walk(state,todo);auto j=jobs[i];
        #pragma omp critical
        {
            cout<<j.id<<" "<<j.s<<" "<<j.k<<" "<<status<<" "<<search.nodes<<" "<<search.max_depth;
            if(status==1)for(int x:search.solution)cout<<" "<<x;
            cout<<endl;
        }
    }
}
