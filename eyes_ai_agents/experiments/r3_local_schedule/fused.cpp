#define main old_driver
#include "../r3_trigger_domains/sweep.cpp"
#undef main
#include <map>
#include <numeric>
constexpr int L=7,S=1<<(L-1);
using Pattern=array<int,L>;
using Supports=array<array<bool,2>,S>;
struct Child{int node;int pattern;};
struct Node{vector<Child> next;int depth;};
int low(Mask m){
    auto x=(unsigned long long)m;
    return x?__builtin_ctzll(x):64+__builtin_ctzll((unsigned long long)(m>>64));
}
bool distinct(const array<Mask,L>& d,int count){
    array<int,N> own;own.fill(-1);
    for(int c=0;c<count;c++){
        Mask seen=0;
        auto assign=[&](auto&& find,int x)->bool{
            Mask todo=d[x]&~seen;
            while(todo){
                Mask bit=todo&-todo;todo-=bit;
                if(seen&bit)continue;
                seen|=bit;int p=low(bit);
                if(own[p]<0||find(find,own[p])){own[p]=x;return true;}
            }
            return false;
        };
        if(!assign(assign,c))return false;
    }
    return true;
}
Supports supported(Pattern shape,const Job& j){
    Supports enabled{};
    int labels=*max_element(shape.begin(),shape.end())+1;
    auto visit=[&](auto&& visit,int t,int word,Perm& origin,array<Mask,L> d)->void{
        if(t==L){
            if(distinct(d,labels))enabled[word>>1][word&1]=true;
            return;
        }
        for(int z:{0,1}){
            auto branch=d;
            Mask range=0;
            for(int h=(z?0:1);h<(z?1:j.k);h++)range|=Mask(1)<<origin[h];
            branch[shape[t]]&=range;if(!branch[shape[t]])continue;
            Perm step;
            for(int x=0;x<N;x++)step[x]=origin[z?j.perm[x]:(x+j.s)%N];
            visit(visit,t+1,(word<<1)|z,step,branch);
        }
    };
    Perm orig;iota(orig.begin(),orig.end(),0);
    array<Mask,L> d;d.fill(ALL);
    visit(visit,0,0,orig,d);
    return enabled;
}
int main(int argc,char**argv){
    string tag=argv[1];ifstream in(tag+".in");Rows rows(9);
    for(auto& r:rows){int n;in>>n;r.resize(n);for(int& x:r)in>>x;}
    vector<Node> trie{{{},0}};vector<map<int,int>> after(1);
    map<Pattern,int> index;vector<Pattern> patterns;vector<vector<int>> paths;
    for(auto& row:rows){
        int node=0;vector<int> ids;
        for(int t=0;t<int(row.size());t++){
            int c=row[t];int motif=-1;
            if(t>=L-1){
                Pattern shape;array<int,N> ids;ids.fill(-1);int seen=0;
                for(int j=0;j<L;j++){
                    int x=row[t-L+1+j];
                    if(ids[x]<0)ids[x]=seen++;
                    shape[j]=ids[x];
                }
                auto [it,add]=index.emplace(shape,patterns.size());
                if(add)patterns.push_back(shape);
                motif=it->second;
            }
            auto [it,added]=after[node].emplace(c,trie.size());
            int next=it->second;
            if(added){
                trie[node].next.push_back({next,motif});
                trie.push_back({{},t+1});after.emplace_back();
            }
            node=next;ids.push_back(node);
        }
        paths.push_back(ids);
    }
    vector<Job> jobs;ifstream f(tag+".jobs");Job j;
    while(f>>j.id>>j.s>>j.k){for(int& x:j.perm)f>>x;jobs.push_back(j);}
    map<tuple<int,int,int>,array<string,9>> constraints;
    ifstream mm(tag+".mask");int family,stride,width;
    while(mm>>family>>stride>>width){
        auto& r=constraints[{family,stride,width}];for(auto& m:r)mm>>m;
    }
    #pragma omp parallel for schedule(dynamic,1) num_threads(8)
    for(int i=0;i<int(jobs.size());i++){
        const Job& j=jobs[i];vector<Supports> compat;
        for(auto m:patterns)compat.push_back(supported(m,j));
        vector<array<bool,S>> reach(trie.size());vector<array<int,S>> least(trie.size()),most(trie.size());
        vector<int> extra(trie.size(),3);
        const auto& bits=constraints.at({j.id,j.s,j.k});
        for(int p=0;p<9;p++)for(int n=0;n<int(paths[p].size());n++)
            extra[paths[p][n]]&=bits[p][n]-'0';
        auto legal=[&](Child edge,int history,int z){
            return (extra[edge.node]>>z&1)&&(edge.pattern<0||compat[edge.pattern][history][z]);
        };
        for(int n=int(trie.size())-1;n>=0;n--)for(int h=0;h<S;h++){
            int low=0,high=0;bool fit=true;
            for(auto edge:trie[n].next){
                int c=edge.node,l=1e6,r=-1;
                for(int z:{0,1}){
                    int w=((h<<1)|z)&(S-1);
                    if(legal(edge,h,z)&&reach[c][w]){
                        l=min(l,z+least[c][w]);r=max(r,z+most[c][w]);
                    }
                }
                if(r<0){fit=false;break;}
                low+=l;high+=r;
            }
            reach[n][h]=fit;least[n][h]=low;most[n][h]=high;
        }
        vector<array<bool,S>> use(trie.size());use[0][0]=reach[0][0];vector<int> mask(trie.size());
        for(size_t n=0;n<trie.size();n++)for(int h=0;h<S;h++)if(use[n][h]){
            for(auto edge:trie[n].next)for(int z:{0,1}){
                int w=((h<<1)|z)&(S-1);
                if(legal(edge,h,z)&&reach[edge.node][w]){
                    use[edge.node][w]=true;mask[edge.node]|=1<<z;
                }
            }
        }
        #pragma omp critical
        {
            cout<<j.id<<" "<<j.s<<" "<<j.k<<" "<<int(reach[0][0])<<" "<<least[0][0]<<" "<<most[0][0]<<" "<<patterns.size();
            for(auto& path:paths){
                cout<<" ";for(int n:path)cout<<mask[n];
            }
            cout<<endl;
        }
    }
}
