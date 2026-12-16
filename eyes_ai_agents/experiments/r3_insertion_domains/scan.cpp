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
    int policy=0;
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
    bool ties(Data& state){
        const int spec[][5]={{7,33,8,32,33},{7,67,8,65,33},{6,68,7,71,33}};
        for(int t=0;t<3;t++){
            if(t==2 && policy!=2 && policy!=3)continue;
            if(t<2 && policy!=1 && policy!=2)continue;
            const auto* v=spec[t];
            int a=v[0],x=v[1],b=v[2],y=v[3],n=v[4];
            array<int,N> heads;heads.fill(-1);
            for(int i=0;i<n;i++){
                int u=rows[a][x+i],w=rows[b][y+i];
                if(heads[u]!=-1 && heads[u]!=w)return false;
                heads[u]=w;
            }
            for(int i=0;i<=n;i++)for(int u=0;u<N;u++)if(heads[u]>=0){
                auto& A=state[a][x+i][u];auto& B=state[b][y+i][heads[u]];
                A&=B;B=A;if(!A)return false;
            }
        }
        return true;
    }
    bool propagate(Data& state,Perm& chart){
        for(int round=0;round<16;round++){
            if(!ties(state))return false;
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
int main(int argc,char**argv){
    string tag=argv[1];int policy=stoi(argv[2]);bool backward=argc>3;int clip=argc>4?stoi(argv[4]):1000;int mask=511;
    Rows rows;ifstream in(tag+".in");
    for(int p=0;p<9;p++){
        int n;in>>n;vector<int> r(n);for(int& c:r)in>>c;
        if(!(mask>>p&1))continue;
        if(int(r.size())>clip)r.resize(clip);
        rows.push_back(move(r));
    }
    vector<Job> jobs;ifstream f(tag+".jobs");Job j;
    while(f>>j.id>>j.s>>j.k){
        for(int& x:j.perm)f>>x;jobs.push_back(j);
    }
    #pragma omp parallel for schedule(dynamic,1) num_threads(8)
    for(int i=0;i<int(jobs.size());i++){
        auto& j=jobs[i];Perm inv;for(int x=0;x<N;x++)inv[j.perm[x]]=x;
        Search solver{rows,j.s,j.k,1,0,0,policy,Move(j.perm),Move(inv),{},backward};
        State full;full.fill(ALL);Data state;
        for(auto& r:rows){
            state.emplace_back(r.size()+1,full);
            for(int t=0;t<int(r.size());t++)state.back()[t][r[t]]=(Mask(1)<<j.k)-1;
        }
        Perm chart;
        bool ok=solver.propagate(state,chart);
        #pragma omp critical
        cout<<j.id<<" "<<j.s<<" "<<j.k<<" "<<ok<<endl;
    }
}
