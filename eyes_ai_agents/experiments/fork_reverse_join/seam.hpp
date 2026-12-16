#pragma once
#include <algorithm>
#include <array>
#include <chrono>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <numeric>
#include <vector>
using namespace std;
constexpr int N=83,SPLIT=17; using M=__uint128_t;using P=array<unsigned char,N>;using Dom=array<M,N>;
M bit(int i){return M(1)<<i;}const M ALL=bit(N)-1,ORD=bit(37)-2;
int low(M m){return uint64_t(m)?__builtin_ctzll(uint64_t(m)):64+__builtin_ctzll(uint64_t(m>>64));}
int pop(M m){return __builtin_popcountll(uint64_t(m))+__builtin_popcountll(uint64_t(m>>64));}
P I,A,G,U[2],V[2];P inv(const P&a){P b;for(int i=0;i<N;i++)b[a[i]]=i;return b;}P mul(const P&a,const P&b){P c;for(int i=0;i<N;i++)c[i]=a[b[i]];return c;}
M img(const P&a,M u){M v=0;while(u){int j=low(u);u&=u-1;v|=bit(a[j]);}return v;}
int priv[2][13],lft[2][33],rgt[2][33],op[20],inserted;
// Exact positions for one marked card, ignoring all other card identities.
M forward(M m,int read,int card){M u=m&(read==card?ORD:ALL),v=m&(read==card?1:ALL^1);return img(V[0],u)|img(V[1],v);}
M backward(M m,int read,int card){return (img(A,m)&(read==card?ORD:ALL))|(img(G,m)&(read==card?1:ALL^1));}
struct Edge{int other;P map;};using Graph=array<vector<Edge>,2*N>;
void edge(Graph&g,int x,int y,const P&map){g[x].push_back({y,map});g[y].push_back({x,inv(map)});}
// Domains are over an anchor position in each component. The underlying
// card variables may inhabit one chart (fork) or two separate charts (seam).
struct Charts{
 int n=0,group[2*N];vector<int> vars[N*2];P pos[2*N],base[2*N];M occ[2*N][N][2];array<M,2*N> starts{};
 bool init(const Graph&g,const array<M,2*N>&allowed,const vector<int>&order){
    fill(group,group+2*N,-1);for(int root:order){if(group[root]>=0)continue;int k=n++;auto&vs=vars[k];vs.push_back(root);pos[root]=I;group[root]=k;M ok=allowed[root];
        for(int t=0;t<(int)vs.size();t++){int x=vs[t];for(auto &e:g[x]){int y=e.other;if(group[y]<0){group[y]=k;vs.push_back(y);pos[y]=mul(e.map,pos[x]);}else if(y!=x||e.map!=I){M use=0;for(M m=ok;m;m&=m-1){int s=low(m);if(pos[y][s]==e.map[pos[x][s]])use|=bit(s);}ok=use;}if(!ok)return false;}}
        for(int s=0;s<N;s++)occ[k][s][0]=occ[k][s][1]=0;for(int x:vs){base[x]=inv(pos[x]);M keep=0;for(M m=ok;m;m&=m-1){int s=low(m);M b=bit(pos[x][s]);if((allowed[x]&b)&&!(occ[k][s][x/N]&b)){keep|=bit(s);occ[k][s][x/N]|=b;}}if(!(ok=keep))return false;}
        starts[k]=ok;
    }return true;}
 using D=array<M,N*2>;
 bool narrow(D&d,int c,M slots)const{int k=group[c];if(pop(d[k])>pop(slots))return bool(d[k]&=img(base[c],slots));M ok=0;for(M m=d[k];m;m&=m-1){int s=low(m);if(slots&bit(pos[c][s]))ok|=bit(s);}return bool(d[k]=ok);}
 bool singles(D&d)const{M taken[2]{};bool again=true;while(again){again=false;taken[0]=taken[1]=0;for(int k=0;k<n;k++){auto v=d[k];if(!v)return false;if(!(v&(v-1))){auto f=occ[k][low(v)];for(int j=0;j<2;j++){if(taken[j]&f[j])return false;taken[j]|=f[j];}}}
       for(int k=0;k<n;k++)if(d[k]&(d[k]-1)){M keep=0;for(M m=d[k];m;m&=m-1){int s=low(m);auto f=occ[k][s];if(!(taken[0]&f[0])&&!(taken[1]&f[1]))keep|=bit(s);}if(!keep)return false;if(!(keep&(keep-1)))again=true;d[k]=keep;}}
    return true;}
};
struct Record{int mask,mode;P R,D;Dom E,W;};vector<Record> recs;
struct Reverse{
 Charts c;int mode;vector<int> order;
 bool go(int t,P rev,Charts::D d,int mask){if(!c.singles(d))return false;if(t<SPLIT){Record r;r.mask=mask;r.mode=mode;r.R=rev;auto ri=inv(rev);r.D=mul(ri,mul(U[mode],rev));r.E.fill(ALL);r.W.fill(ALL);
        for(int x:order){M v=img(ri,img(c.pos[x],d[c.group[x]]));(x<N?r.E[x]:r.W[x-N])=v;}recs.push_back(r);return true;}
    bool any=false;for(int z=0;z<2;z++){auto next=d;P prev=mul(rev,V[z]);if(!c.narrow(next,lft[1][t],z?bit(prev[0]):img(prev,ORD)))continue;any|=go(t-1,prev,next,mask|(z<<(t-SPLIT)));}return any;}
 void run(int z){mode=z;Graph g;array<M,166> allow;allow.fill(ALL);bool active[166]{};
    for(int t=0;t<33;t++){edge(g,lft[1][t],83+lft[0][t],I);edge(g,rgt[1][t],83+rgt[0][t],U[z]);}
    for(int x=0;x<166;x++)if(!g[x].empty()||x==83+inserted){M a=ALL;for(int i=32;i>=0;i--)a=backward(a,rgt[x<N?1:0][i],x%N);allow[x]=x<N?a:img(U[z],a);order.push_back(x);}allow[83+inserted]&=z?1:ORD;
    if(c.init(g,allow,order))go(32,I,c.starts,0);}
};
