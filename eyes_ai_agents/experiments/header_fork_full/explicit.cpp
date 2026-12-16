#define main previous_driver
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
    for(int h=0;h<37;h++)if(left[emitted]&bit(h)){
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
int main(int argc,char**argv){
    string tag=argv[1]; Input in; ifstream src(tag+".in");
    for(int j=0;j<9;j++){int n;if(!(src>>n))return 2;in.start[j]=in.states;in.states+=n+1;in.c[j].resize(n);for(int& c:in.c[j])src>>c;}
    vector<array<int,4>> jobs;ifstream js(tag+".jobs");int d,s,p,c;
    while(js>>d>>s>>p>>c)jobs.push_back({d,s,p,c});
    #pragma omp parallel for schedule(dynamic,1) num_threads(8)
    for(int j=0;j<int(jobs.size());j++){
        auto [D,S,pos,pre]=jobs[j];State full;full.fill(ALL);vector<State> v(in.states,full);
        for(int i=0;i<9;i++)for(int t=0;t<int(in.c[i].size());t++)v[in.start[i]+t][in.c[i][t]]=(Mask(1)<<37)-1;
        for(int start:in.start){
            v[start][77]=Mask(1)<<pos;v[start][pre]=Mask(1)<<((pos+83-D)%83);
            if(pre==27)v[start][33]=Mask(1)<<((pos+166-2*D)%83);
        }
        set<pair<int,int>> pairs;
        for(int t=1;t<=21;t++)pairs.emplace(in.c[6][t],in.c[8][t]);
        if(pre==27){
            for(int a=0;a<83;a++){
                int x=(a==27?77:a==77?27:a);
                int b=(x==27?33:x==33?27:x);
                pairs.emplace(a,b);
            }
        }
        vector<Link> locks;
        for(auto [a,b]:pairs)for(int t=1;t<=22;t++)locks.push_back({in.start[6]+t,in.start[8]+t,a,b});
        int passes=0;bool ok=solve(in,locks,v,D,S,passes,8);
        #pragma omp critical
        cout<<D<<" "<<S<<" "<<pos<<" "<<pre<<" "<<ok<<" "<<passes<<endl;
    }
}
