#define main earlier_driver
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
struct Fork{
    Rows rows;
    int k,s,limit=200000,nodes=0;
    Perm trigger;
    bool observe(State& domains,const Perm& deck,int c,bool space) const{
        if(space)domains[c]&=Mask(1)<<deck[0];
        else{
            Mask q=0;for(int h=1;h<k;h++)q|=Mask(1)<<deck[h];
            domains[c]&=q;
        }
        if(!domains[c])return false;
        Mask used=0;
        for(int a=0;a<N;a++)if(one(domains[a])){
            if(used&domains[a])return false;
            used|=domains[a];
        }
        for(int a=0;a<N;a++)if(!one(domains[a])){
            domains[a]&=~used;if(!domains[a])return false;
        }
        return true;
    }
    bool match(const State& dom)const{
        Perm owner;owner.fill(-1);
        array<int,N> labels;iota(labels.begin(),labels.end(),0);
        sort(labels.begin(),labels.end(),[&](int a,int b){return count(dom[a])<count(dom[b]);});
        for(int x:labels){
            Mask used=0;
            auto visit=[&](auto&& visit,int label)->bool{
                Mask choices=dom[label]&~used;
                while(choices){
                    Mask m=choices&-choices;choices-=m;
                    if(used&m)continue;
                    used|=m;int slot=low(m);
                    if(owner[slot]<0||visit(visit,owner[slot])){owner[slot]=label;return true;}
                }
                return false;
            };
            if(!visit(visit,x))return false;
        }
        return true;
    }
    array<string,2> permission;
    array<array<int,16>,2> support{};
    array<array<int,16>,2> decision{};
    bool saturated() const{
        for(int j=0;j<2;j++)for(int t=0;t<int(rows[j].size());t++)
            if(support[j][t]!=3)return false;
        return true;
    }
    void scan(int panel,int tick,const State& state,const Perm& deck){
        if(++nodes>limit)return;
        if(tick==int(rows[panel].size())){
            if(!match(state))return;
            if(panel){
                for(int j=0;j<2;j++)for(int t=0;t<int(rows[j].size());t++)
                    support[j][t]|=1<<decision[j][t];
                return;
            }
            Perm root;iota(root.begin(),root.end(),0);
            scan(1,0,state,root);return;
        }
        int c=rows[panel][tick];
        for(bool space:{false,true}){
            if(!((permission[panel][tick]-'0')>>space&1))continue;
            auto newstate=state;
            if(!observe(newstate,deck,c,space))continue;
            decision[panel][tick]=space;
            Perm next;
            for(int a=0;a<N;a++)next[a]=deck[space?trigger[a]:(a+s)%N];
            scan(panel,tick+1,newstate,next);
            if(nodes>limit||saturated())return;
        }
    }

};
int main(int argc,char**argv){
    string tag=argv[1];int clip=stoi(argv[2]);
    ifstream in(tag+".in");Rows rows(9);
    for(auto& r:rows){int n;in>>n;r.resize(n);for(int& x:r)in>>x;}
    vector<Job> jobs;ifstream f(tag+".jobs");Job j;
    while(f>>j.id>>j.s>>j.k){for(int& x:j.perm)f>>x;jobs.push_back(j);}
    map<tuple<int,int,int>,array<string,9>> limits;
    ifstream known(argc>3?argv[3]:tag+".out");
    int i,s,k,state,lo,hi,patterns;
    while(known>>i>>s>>k>>state>>lo>>hi>>patterns){
        auto& r=limits[{i,s,k}];for(auto& flags:r)known>>flags;
    }
    #pragma omp parallel for schedule(dynamic,1) num_threads(8)
    for(int q=0;q<int(jobs.size());q++){
        auto& j=jobs[q];
        for(int a=0;a<9;a++)for(int b=a+1;b<9;b++){
            int common=0;
            while(common<int(min(rows[a].size(),rows[b].size()))&&rows[a][common]==rows[b][common])common++;
            int n=min(clip,int(min(rows[a].size(),rows[b].size()))-common);
            if(n<2)continue;
            Rows fork{vector<int>(rows[a].begin()+common,rows[a].begin()+common+n),
                vector<int>(rows[b].begin()+common,rows[b].begin()+common+n)};
            Fork solver{fork,j.k,j.s,200000,0,j.perm};
            Perm deck;iota(deck.begin(),deck.end(),0);State state;state.fill(ALL);
            auto& masks=limits.at({j.id,j.s,j.k});
            solver.permission={masks[a].substr(common,n),masks[b].substr(common,n)};
            solver.scan(0,0,state,deck);
            #pragma omp critical
            {
                cout<<j.id<<" "<<j.s<<" "<<j.k<<" "<<a<<" "<<b<<" "<<common<<" "<<n<<" "<<solver.nodes;
                for(int p=0;p<2;p++){cout<<" ";for(int t=0;t<n;t++)cout<<(solver.nodes>solver.limit?3:solver.support[p][t]);}
                cout<<endl;
            }
        }
    }
}
