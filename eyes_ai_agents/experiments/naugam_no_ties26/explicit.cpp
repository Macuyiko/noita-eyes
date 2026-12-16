#define REPLAY_INCLUDE
#define main older_driver
#include <algorithm>
#include <array>
#include <fstream>
#include <iostream>
#include <set>
#include <vector>
#include <omp.h>
using namespace std;
using Mask=unsigned __int128;
constexpr Mask ALL=(Mask(1)<<83)-1;
inline Mask rot(Mask x,int s){return ((x<<s)&ALL)|(x>>(83-s));}
inline bool one(Mask a){return a && !(a&(a-1));}
using State=array<Mask,83>;
struct Input{array<vector<int>,9> c;array<int,9> start;int states=0;};
const int regions[][5]={{6,68,7,71,34},{1,29,2,34,28},{2,39,2,74,32}};
struct Link{int l,r,a,b;};
vector<Link> links(const Input& in,int n){
    vector<Link> ret;
    for(int j=0;j<n;j++){
        auto p=regions[j];set<pair<int,int>> map;
        for(int k=0;k<p[4];k++)map.emplace(in.c[p[0]][p[1]+k],in.c[p[2]][p[3]+k]);
        for(auto [a,b]:map)for(int k=0;k<=p[4];k++)
            ret.push_back({in.start[p[0]]+p[1]+k,in.start[p[2]]+p[3]+k,a,b});
    }
    return ret;
}
struct Case{int d,s;array<int,3> ok{},passes{};int rootoptions=-1,control=-1;};
using M=Mask;using S=State;
M bit(int j){return M(1)<<j;}
M roll(M a,int j){return ((a<<j)&(bit(83)-1)) | (a>>(83-j));}
// For each concrete head the complete permutation of every slot is known.
M trans(M a,int i,int j){
    if(bool(a&bit(i))!=bool(a&bit(j)))a^=bit(i)|bit(j);
    return a;
}
bool filter(S& left,S& right,int emitted,int d,int s){
    S old{},next{},unturned;for(int c=0;c<83;c++)unturned[c]=roll(right[c],(83-s)%83);
    for(int h=0;h<83;h++)if(left[emitted]&bit(h)){
        int j=(h+d)%83;S candidates;bool feasible=true;
        for(int c=0;c<83;c++){
            M choices=(c==emitted?bit(h):~bit(h))&left[c]&trans(unturned[c],h,j);
            if(!choices){feasible=false;break;}
            candidates[c]=choices;
        }
        if(!feasible)continue;
        for(int c=0;c<83;c++){
            old[c]|=candidates[c];next[c]|=roll(trans(candidates[c],h,j),s);
        }
    }
    left=old;right=next;return old[emitted]!=0;
}
bool solve(const Input& in,const vector<Link>& locks,vector<State>& v,int D,int S,int& passes,int limit=8){
    for(int iter=0;iter<limit;iter++){
        ++passes; vector<State> previous=v;
        for(auto l:locks){
            Mask a=v[l.l][l.a]&v[l.r][l.b];if(!a)return false;v[l.l][l.a]=v[l.r][l.b]=a;
        }
        for(int c=0;c<83;c++){
            Mask h=ALL;for(int s:in.start)h&=v[s][c];if(!h)return false;
            for(int s:in.start)v[s][c]=h;
        }
        for(auto& state:v){
            Mask used=0;
            for(auto x:state)if(one(x)){if(used&x)return false;used|=x;}
            if(used)for(auto& x:state)if(!one(x)){x&=~used;if(!x)return false;}
        }
        for(int i=0;i<9;i++){
            auto& row=in.c[i];int s=in.start[i];
            for(int k=0;k<int(row.size());k++)if(!filter(v[s+k],v[s+k+1],row[k],D,S))return false;
            for(int k=int(row.size())-1;k>=0;k--)if(!filter(v[s+k],v[s+k+1],row[k],D,S))return false;
        }
        if(v==previous)break;
    }
    return true;
}
int main(int argc,char** argv){
    string tag=argv[1];Input in;ifstream fin(tag+".in");
    for(int i=0;i<9;i++){int n;if(!(fin>>n))return 2;in.start[i]=in.states;in.states+=n+1;
        in.c[i].resize(n);for(int& x:in.c[i])fin>>x;}
    array<vector<Link>,3> ties={links(in,0),links(in,2),links(in,3)};
    vector<Case> cases;
    for(int d=1;d<83;d++)for(int delta=37;delta<=46;delta++){
        int s=(delta+83-d)%83;
        if(tag=="plant"&&(d!=33||s!=8))continue;
        if(tag=="other"&&(d!=8||s!=31))continue;
        cases.push_back({d,s});
    }
    #pragma omp parallel for schedule(dynamic,1) num_threads(8)
    for(int i=0;i<int(cases.size());i++){
        auto& c=cases[i];State full;full.fill(ALL);vector<State> v(in.states,full);
        int delta=(c.d+c.s)%83,k=min(delta,83-delta);
        for(int j=0;j<9;j++)for(int t=0;t<int(in.c[j].size());t++)
            v[in.start[j]+t][in.c[j][t]]=(Mask(1)<<k)-1;
        for(int mode=0;mode<3;mode++){
            c.ok[mode]=solve(in,ties[mode],v,c.d,c.s,c.passes[mode]);
            if(!c.ok[mode])break;
        }
        if(argc>2 && c.ok[2]){
            // Choose one root position of label 77 and enforce it in every panel.
            Mask options=ALL;for(int start:in.start)options&=v[start][77];
            c.rootoptions=0;
            for(int pos=0;pos<83;pos++)if((options>>pos)&1){
                vector<State> branch=v;for(int start:in.start)branch[start][77]=Mask(1)<<pos;
                int passes=0;
                if(solve(in,ties[2],branch,c.d,c.s,passes,5))c.rootoptions++;
            }
        }
    }
    for(auto c:cases)cout<<c.d<<" "<<c.s<<" "<<c.ok[0]<<" "<<c.ok[1]<<" "<<c.ok[2]<<" "<<c.passes[0]<<" "<<c.passes[1]<<" "<<c.passes[2]<<" "<<c.rootoptions<<"\n";
    return 0;
}

#undef main
#include <numeric>
#include <string>
using V=vector<State>;
int pop(Mask m){return __builtin_popcountll((unsigned long long)m)+__builtin_popcountll((unsigned long long)(m>>64));}
int low(Mask m){return (unsigned long long)m?__builtin_ctzll((unsigned long long)m):64+__builtin_ctzll((unsigned long long)(m>>64));}
bool augment(int c,const State& dom,array<int,83>& owner,Mask& seen){
    Mask options=dom[c]&~seen;
    while(options){Mask z=options&-options;options-=z;if(seen&z)continue;seen|=z;
        int p=low(z);if(owner[p]<0||augment(owner[p],dom,owner,seen)){owner[p]=c;return true;}}
    return false;
}
// Every alternative perfect matching differs by alternating cycles.
bool filter_matching(State& dom){
    array<int,83> idx,owner,home;owner.fill(-1);iota(idx.begin(),idx.end(),0);
    sort(idx.begin(),idx.end(),[&](int a,int b){return pop(dom[a])<pop(dom[b]);});
    for(int c:idx){Mask seen=0;if(!augment(c,dom,owner,seen))return false;}
    State reach;
    for(int p=0;p<83;p++){home[owner[p]]=p;reach[p]=dom[owner[p]];}
    for(int k=0;k<83;k++)for(int p=0;p<83;p++)if((reach[p]>>k)&1)reach[p]|=reach[k];
    for(int c=0;c<83;c++){
        Mask keep=0,options=dom[c];int start=home[c];
        while(options){Mask z=options&-options;options-=z;if((reach[low(z)]>>start)&1)keep|=z;}
        dom[c]=keep;
    }
    return true;
}
Mask swapbits(Mask x,int a,int b){return (((x>>a)^(x>>b))&1)?x^(Mask(1)<<a)^(Mask(1)<<b):x;}
// Enumerate the emitted card's possible locations. For each such location,
// propagate the actual slot permutation and retain only edges in a perfect matching.
bool exact_tick(State& left,State& right,int c,int d,int s){
    State inverse,prev{},next{};
    for(int y=0;y<83;y++)inverse[y]=rot(right[y],(83-s)%83);
    Mask choices=left[c]&rot(right[c],(166-d-s)%83);
    while(choices){
        Mask bit=choices&-choices;choices-=bit;int a=low(bit),b=(a+d)%83;State dom;
        bool open=true;
        for(int y=0;y<83;y++){
            dom[y]=left[y]&swapbits(inverse[y],a,b)&(y==c?bit:~bit);
            if(!dom[y]){open=false;break;}
        }
        if(!open||!filter_matching(dom))continue;
        for(int y=0;y<83;y++){prev[y]|=dom[y];next[y]|=rot(swapbits(dom[y],a,b),s);}
    }
    left=prev;right=next;return left[c]!=0;
}
using Partial=array<int,83>;
bool compare_prefixes(const Input& in,V& domains,int distance,bool& changed){
    // Follow the known part of the same-slot label correspondence. Each side
    // changes two labels at a swap, and a shared head preserves the entire map.
    for(int a=0;a<9;a++)for(int b=a+1;b<9;b++){
        Partial phi;iota(phi.begin(),phi.end(),0);
        for(int t=0;t<26;t++){
            State &u=domains[in.start[a]+t],&v=domains[in.start[b]+t];
            bool any=false;
            for(int c=0;c<83;c++)if(phi[c]>=0){
                any=true;int e=phi[c];Mask common=u[c]&v[e];if(!common)return false;
                changed|=(common!=u[c]||common!=v[e]);u[c]=v[e]=common;
            }
            if(!any)break;
            int x=in.c[a][t],y=in.c[b][t];
            if(phi[x]==y)continue;
            Mask hu=u[x],hv=v[y];
            if(one(hu)&&hu==hv){phi[x]=y;continue;}
            Mask lu=rot(hu,distance),lv=rot(hv,distance);
            array<bool,83> au{},av{};int pu=-1,pv=-1,nu=0,nv=0;
            for(int c=0;c<83;c++){
                if(c!=x&&(u[c]&lu)){au[c]=true;pu=c;nu++;}
                if(c!=y&&(v[c]&lv)){av[c]=true;pv=c;nv++;}
            }
            if(!nu||!nv)return false;
            Partial next;next.fill(-1);
            for(int c=0;c<83;c++)if(phi[c]>=0){
                int e=phi[c],i=c,j=e;
                if(nu==1){if(c==x)i=pu;else if(c==pu)i=x;}
                else if(c==x||au[c])continue;
                if(nv==1){if(e==y)j=pv;else if(e==pv)j=y;}
                else if(e==y||av[e])continue;
                next[i]=j;
            }
            phi=next;
        }
    }
    return true;
}
struct Search{
    const Input& in;int d,s,budget,nodes=0; bool strong=false,local=false,compare=false;array<int,83> key{};
    int visit(V& v){
        if(nodes>=budget)return -1;nodes++;
        State common;
        for(int round=0;round<5;round++){
            int passes=0;if(!solve(in,{},v,d,s,passes,16))return 0;
            common.fill(ALL);
            for(int h:in.start)for(int c=0;c<83;c++)common[c]&=v[h][c];
            auto old=common;if(!filter_matching(common))return 0;
            for(int h:in.start)v[h]=common;
            bool changed=(old!=common);
            if(strong){
                for(auto& state:v){
                    Mask available=0,repeated=0;
                    for(Mask z:state){repeated|=available&z;available|=z;}
                    if(available!=ALL)return 0;
                    Mask single=ALL^repeated;
                    for(Mask& z:state)if((z&single)&&!one(z)){
                        z&=single;if(!one(z))return 0;changed=true;
                    }
                }
                for(int j=0;j<9;j++){
                    int chosen=-1,minmass=83*83+1;
                    for(int t=1;t<int(in.c[j].size());t+=4){
                        int mass=0;for(Mask z:v[in.start[j]+t])mass+=pop(z);
                        if(mass<minmass){minmass=mass;chosen=in.start[j]+t;}
                    }
                    auto& snap=v[chosen];auto before=snap;
                    if(!filter_matching(snap))return 0;
                    changed|=(snap!=before);
                    if(local){
                        int t=chosen-in.start[j];auto& other=v[chosen+1];auto oldnext=other;before=snap;
                        if(!exact_tick(snap,other,in.c[j][t],d,s))return 0;
                        changed|=(snap!=before||other!=oldnext);
                    }
                }
            }
            if(compare && !compare_prefixes(in,v,d,changed))return 0;
            if(!changed)break;
        }
        int label=-1,size=84,tick=-1;Mask choices=0;
        for(int c=0;c<83;c++){
            int count=pop(common[c]);if(count>1&&count<size){size=count;choices=common[c];label=c;}
        }
        if(label<0){
            array<int,83> deck;for(int c=0;c<83;c++)deck[low(common[c])]=c;key=deck;
            for(auto& r:in.c){deck=key;for(int c:r){
                int h=find(deck.begin(),deck.end(),c)-deck.begin();if(h>=26)return 0;
                swap(deck[h],deck[(h+d)%83]);rotate(deck.begin(),deck.end()-s,deck.end());}}
            return 1;
        }
        // A fixed head determines the entire position permutation of that step.
        for(int j=0;j<9;j++)for(int t=0;t<int(in.c[j].size());t++){
            int z=in.start[j]+t,c=in.c[j][t];if(t==0)continue;
            Mask m=v[z][c];int count=pop(m);if(count>1 && count<size){size=count;choices=m;label=c;tick=z;}
        }
        while(choices){
            Mask z=choices&-choices;choices-=z;V branch=v;
            if(tick>=0)branch[tick][label]=z;else for(int h:in.start)branch[h][label]=z;
            int r=visit(branch);if(r!=0)return r;
        }
        return 0;
    }
};
#ifndef REPLAY_INCLUDE
int main(int argc,char**argv){
    Input in;string tag=argv[1];ifstream fin(tag+".in");int budget=stoi(argv[3]);
    for(int j=0;j<9;j++){int n;if(!(fin>>n))return 2;in.start[j]=in.states;in.states+=n+1;in.c[j].resize(n);for(int& c:in.c[j])fin>>c;}
    vector<array<int,3>> jobs;ifstream js(argv[2]);int d,s,p;while(js>>d>>s>>p)jobs.push_back({d,s,p});
    #pragma omp parallel for schedule(dynamic,1) num_threads(8)
    for(int job=0;job<int(jobs.size());job++){
        auto [D,S,pos]=jobs[job];State full;full.fill(ALL);V v(in.states,full);
        for(int j=0;j<9;j++)for(int t=0;t<int(in.c[j].size());t++)v[in.start[j]+t][in.c[j][t]]=(Mask(1)<<26)-1;
        for(int h:in.start)v[h][77]=Mask(1)<<pos;
        Search search{in,D,S,budget};search.strong=argc>4;search.local=argc>5 && string(argv[5])=="local";search.compare=argc>5 && string(argv[5])=="compare";int r=search.visit(v);
        #pragma omp critical
        {
            cout<<D<<" "<<S<<" "<<pos<<" "<<r<<" "<<search.nodes<<endl;
            if(r==1){ofstream key(tag+"."+to_string(D)+"."+to_string(S)+"."+to_string(pos)+".key");for(int c:search.key)key<<c<<" ";key<<"\n";}
        }
    }
}




#endif

#include <tuple>
struct Shave{
    const Input& in;int d,s;
    bool prune(V& v){
        for(int it=0;it<3;it++){
            int passes=0;if(!solve(in,{},v,d,s,passes,24))return false;
            State r;r.fill(ALL);for(int h:in.start)for(int c=0;c<83;c++)r[c]&=v[h][c];
            auto old=r;if(!filter_matching(r))return false;
            bool changed=old!=r;for(int h:in.start)v[h]=r;
            if(!compare_prefixes(in,v,d,changed))return false;
            if(!changed)break;
        }
        return true;
    }
    long long mass(const V& v){long long m=0;for(auto& st:v)for(auto x:st)m+=pop(x);return m;}
    int work(V& v,int budget,int& count){
        if(!prune(v))return 0;
        for(int round=0;round<3;round++){
            bool improved=false;vector<tuple<int,int,int>> vars;
            for(int c=0;c<83;c++){int n=pop(v[0][c]);if(n>1)vars.emplace_back(n,-1,c);}
            for(int j=0;j<9;j++)for(int t=1;t<int(in.c[j].size());t++){
                int i=in.start[j]+t,c=in.c[j][t],n=pop(v[i][c]);
                if(n>1&&n<=5)vars.emplace_back(n+2,i,c);
            }
            sort(vars.begin(),vars.end());
            for(auto [rank,i,c]:vars){
                Mask vals=v[max(0,i)][c];if(one(vals))continue;
                if(count+pop(vals)>budget)return -1;
                V united(in.states);int live=0;
                while(vals){
                    Mask b=vals&-vals;vals-=b;auto child=v;
                    if(i<0){for(int h:in.start)child[h][c]=b;}else child[i][c]=b;
                    count++;if(!prune(child))continue;
                    if(!live)united=move(child);
                    else for(int t=0;t<in.states;t++)for(int j=0;j<83;j++)united[t][j]|=child[t][j];
                    ++live;
                }
                if(!live)return 0;
                if(v!=united){v.swap(united);improved=true;if(!prune(v))return 0;}
            }
            if(!improved)break;
        }
        return -1;
    }
};
int main(int argc,char**argv){
    string tag=argv[1];Input in;ifstream fin(tag+".in");
    for(int j=0;j<9;j++){int n;fin>>n;in.start[j]=in.states;in.states+=n+1;in.c[j].resize(n);for(int& c:in.c[j])fin>>c;}
    vector<array<int,3>> jobs;ifstream js(argv[2]);int d,s,p;while(js>>d>>s>>p)jobs.push_back({d,s,p});
    #pragma omp parallel for schedule(dynamic,1) num_threads(8)
    for(int j=0;j<int(jobs.size());j++){
        auto [D,S,pos]=jobs[j];State full;full.fill(ALL);V v(in.states,full);
        for(int i=0;i<9;i++)for(int t=0;t<int(in.c[i].size());t++)v[in.start[i]+t][in.c[i][t]]=(Mask(1)<<26)-1;
        for(int h:in.start)v[h][77]=Mask(1)<<pos;
        Shave sh{in,D,S};int count=0;int res=sh.work(v,stoi(argv[3]),count);
        if(res){
            Search tree{in,D,S,stoi(argv[4])};tree.strong=true;tree.compare=true;
            res=tree.visit(v);count+=tree.nodes;
            if(res==1){ofstream k(tag+"."+to_string(D)+"."+to_string(S)+"."+to_string(pos)+".shavekey");for(int x:tree.key)k<<x<<" ";k<<"\n";}
        }
        #pragma omp critical
        cout<<D<<" "<<S<<" "<<pos<<" "<<res<<" "<<count<<endl;
    }
}
