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
        for(int round=0;round<8;round++){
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
    int visit(Data& domains){
        if(nodes>=limit)return -1;
        nodes++;
        Perm chart;
        if(!propagate(domains,chart))return 0;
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
            int res=visit(branch);
            if(res)return res;
        }
        return 0;
    }
};
int main(int argc,char**argv){
    string tag=argv[1];int s=stoi(argv[2]);int limit=stoi(argv[3]);int width=argc>4?stoi(argv[4]):27;bool backward=argc>5;
    Rows rows(9);ifstream in(tag+".in");
    for(auto& r:rows){int n;in>>n;r.resize(n);for(int& x:r)in>>x;}
    Perm G,P;
    for(int i=0;i<N;i++){G[i]=((i<27?26-i:i)+s)%N;P[G[i]]=i;}
    Search solver{rows,s,width,limit,0,Move(G),Move(P),{},backward};
    State full;full.fill(ALL);Data state;
    for(auto& r:rows){
        state.emplace_back(r.size()+1,full);
        for(int t=0;t<int(r.size());t++)state.back()[t][r[t]]=(Mask(1)<<width)-1;
    }
    int result=solver.visit(state);
    cout<<s<<" "<<result<<" "<<solver.nodes<<"\n";
    if(result==1){for(int x:solver.witness)cout<<x<<" ";cout<<"\n";}
}

