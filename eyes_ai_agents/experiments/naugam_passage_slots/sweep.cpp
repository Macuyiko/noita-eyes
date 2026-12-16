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
bool step(State& a,State& b,int x,int D,int S){
    Mask h=a[x]&rot(b[x],(166-D-S)%83);
    if(!h)return false;
    // In the pre-rotation frame a nonemitter stays or moves from h+D to h.
    // If it must be the passive card, intersect its allowed heads immediately.
    Mask stay[83],pass[83],after[83];
    for(int y=0;y<83;y++)if(y!=x){
        after[y]=rot(b[y],(83-S)%83);
        stay[y]=a[y]&after[y];
        pass[y]=rot(a[y],83-D)&after[y]; // possible emitting heads
        Mask u=stay[y];
        if(!u)h&=pass[y];
        else if(one(u))h&=~((u|rot(u,83-D))&~pass[y]);
        else{
            Mask first=u&-u,second=u^first;
            if(one(second))h&=~((first|rot(first,83-D))&(second|rot(second,83-D))&~pass[y]);
        }
        if(!h)return false;
    }
    a[x]=h;b[x]=rot(h,(D+S)%83);
    // Multiple forced passive cards cannot share the one swap.
    int forced=0;Mask blocked=0;
    if(one(h))blocked=h|rot(h,D);
    else{
        Mask i=h&-h,j=h^i;
        if(one(j))blocked=(i|rot(i,D))&(j|rot(j,D));
    }
    for(int y=0;y<83;y++)if(y!=x){
        Mask st=stay[y]&~blocked,pa=pass[y]&h;
        if(!st && ++forced>1)return false;
        a[y]=st|rot(pa,D);b[y]=rot(st|pa,S);
        if(!a[y])return false;
    }
    return true;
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
            for(int k=0;k<int(row.size());k++)if(!step(v[s+k],v[s+k+1],row[k],D,S))return false;
            for(int k=int(row.size())-1;k>=0;k--)if(!step(v[s+k],v[s+k+1],row[k],D,S))return false;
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
