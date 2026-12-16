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
    bool literal(State& A,State& B,int c) const {
        State u{},v{};
        for(int mode:{0,1}){
            State x{},y{};
            for(int label=0;label<N;label++)for(int p=0;p<N;p++){
                int q=(p+N-s)%N;
                if(mode&&q<27)q=26-q;
                if(label==c && (p==0)!=bool(mode))continue;
                if((A[label]>>p&1)&&(B[label]>>q&1)){x[label]|=Mask(1)<<p;y[label]|=Mask(1)<<q;}
            }
            bool valid=true;
            for(auto m:x)if(!m)valid=false;
            if(valid)for(int label=0;label<N;label++){u[label]|=x[label];v[label]|=y[label];}
        }
        if(!u[c])return false;
        A=u;B=v;return true;
    }
    bool propagate(Data& state,Perm& chart){
        for(int round=0;round<5;round++){
            // Identical state plus identical ciphertext gives the same update.
            // Distinct outputs also preserve common state if both are known
            // to choose the same update.
            for(int a=0;a<int(rows.size());a++)for(int b=0;b<a;b++){
                for(int t=0;t<int(min(rows[a].size(),rows[b].size()));t++){
                    auto& x=state[a][t];auto& y=state[b][t];
                    for(int c=0;c<N;c++){Mask u=x[c],v=y[c]; x[c]&=y[c];y[c]=x[c];if(!x[c]){cout<<"common "<<round<<" "<<a<<" "<<b<<" "<<t<<" "<<c<<" |";for(int k=0;k<N;k++)if(u>>k&1)cout<<" "<<k;cout<<" |";for(int k=0;k<N;k++)if(v>>k&1)cout<<" "<<k;cout<<endl;return false;}}
                    int c=rows[a][t],d=rows[b][t];if(c==d)continue;
                    int za=(x[c]&1)?(one(x[c])?1:-1):0;
                    int zb=(y[d]&1)?(one(y[d])?1:-1):0;
                    if(za<0||za!=zb)break;
                }
            }

            State root;root.fill(ALL);
            for(auto& r:state)for(int c=0;c<N;c++)root[c]&=r[0][c];
            if(!match(root,chart)){cerr<<"matching "<<round<<endl;return false;}
            filterMatching(root,chart);
            for(int p=0;p<int(rows.size());p++){
                auto& v=state[p];auto& r=rows[p];v[0]=root;
                for(auto& slots:v){
                    Mask used=0;
                    for(Mask d:slots){
                        if(!d)return false;
                        if(one(d)){if(used&d){cerr<<"singleton collision "<<round<<" "<<p<<endl;return false;}used|=d;}
                    }
                    for(Mask& d:slots)if(!one(d)){d&=~used;if(!d)return false;}
                }
                for(int pass:{backward?1:0,backward?0:1})for(int x=0;x<int(r.size());x++){
                    int t=pass?int(r.size())-1-x:x;
                    if(!literal(v[t],v[t+1],r[t])){cerr<<"edge "<<round<<" "<<p<<" "<<t<<" "<<r[t]<<endl;return false;}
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
int main(int argc,char**argv){
    string tag=argv[1];int s=stoi(argv[2]);int limit=stoi(argv[3]);int width=argc>4?stoi(argv[4]):27;bool backward=argc>5;
    Rows rows(9);ifstream in(tag+".in");
    for(auto& r:rows){int n;in>>n;r.resize(n);for(int& x:r)in>>x;}
    if(argc>6){
        int cut=stoi(argv[6]);int mask=argc>7?stoi(argv[7]):511;
        for(int i=8;i>=0;i--)if(!(mask>>i&1))rows.erase(rows.begin()+i);
        for(auto& r:rows)if(int(r.size())>cut)r.resize(cut);
    }
    Perm G,P;
    for(int i=0;i<N;i++){G[i]=((i<27?26-i:i)+s)%N;P[G[i]]=i;}
    Search solver{rows,s,width,limit,0,0,Move(G),Move(P),{},backward};
    State full;full.fill(ALL);Data state;
    for(auto& r:rows){
        state.emplace_back(r.size()+1,full);
        for(int t=0;t<int(r.size());t++)state.back()[t][r[t]]=(Mask(1)<<width)-1;
    }
    Perm chart;
    int result=solver.propagate(state,chart)?1:0;
    cout<<s<<" "<<result<<"\n";
}


