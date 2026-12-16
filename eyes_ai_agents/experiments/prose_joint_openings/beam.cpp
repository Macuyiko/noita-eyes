// Rows/constraints in input are produced without access to the truth, except
// mode 2, which explicitly supplies oracle pins. Truth is a sidecar used for
// measurement and stopping, not for generating, pruning or ordering paths.
#include <algorithm>
#include <array>
#include <chrono>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <vector>
#include <map>
#include <cassert>
using namespace std;
using Map=array<uint8_t,83>;
using U=uint64_t;
struct S {Map cs,sc; int f[2]{}, r[2]{},ctx[2]{}, score=0;};
struct Edge{int s,id; bool operator<(const Edge& b)const{return s!=b.s?s>b.s:id<b.id;}};
struct F{Map g;array<int,83> nxt;F(Map m):g(m){nxt.fill(-1);}};
int lm[19683][27];int ct[2][80],pt[2][80];Map B;
struct Domain{
    int n,W; vector<U> masks; vector<U> init;
    const U* allowed(int c,int s)const{return &masks[(c*83+s)*W];}
    void read(ifstream& in){
        in>>n; W=(n+63)/64;assert(W>0);masks.assign(83*83*W,0);init.assign(W,~U(0));
        if(n%64)init.back()=(U(1)<<(n%64))-1;
        vector<U> usedC(83*W),usedS(83*W);
        for(int i=0;i<n;i++){int k,c,s;in>>k;U bit=U(1)<<(i%64);int j=i/64;
            while(k--){in>>c>>s;usedC[c*W+j]|=bit;usedS[s*W+j]|=bit;masks[(c*83+s)*W+j]|=bit;}}
        for(int c=0;c<83;c++)for(int s=0;s<83;s++)for(int j=0;j<W;j++)
            masks[(c*83+s)*W+j]|=init[j]&~(usedC[c*W+j]|usedS[s*W+j]);
    }
};
vector<Domain> domains;
// A sparse list of live 64-word blocks per parent, shared by all its children.
using Live=vector<pair<int,U>>;
void project(const S& a,const vector<int>& cards,const Domain& d,Live& v){
    v.clear();for(int k=0;k<d.W;k++)v.emplace_back(k,d.init[k]);
    for(int c:cards){auto m=d.allowed(c,a.cs[c]);int j=0;
        for(auto e:v)if(U u=e.second&m[e.first])v[j++]={e.first,u};
        v.resize(j);if(v.empty())return;}
}
int main(int argc,char**argv){
    assert(argc==6);int width=stoi(argv[2]),mode=stoi(argv[3]),steps=stoi(argv[4]);
    bool trace=stoi(argv[5]);ifstream in(argv[1]),model("lm.bin",ios::binary);
    if(!model.read((char*)lm,sizeof lm))return 3;
    for(auto& row:ct)for(auto& c:row)in>>c;
    for(auto& row:pt)for(auto& c:row)in>>c;
    for(auto& x:B){int i;in>>i;x=i;}
    int ng;in>>ng;domains.resize(ng);for(auto& d:domains)d.read(in);
    S start;start.cs.fill(83);start.sc.fill(83);vector<int> bound;
    int np;in>>np;while(np--){int c,s;in>>c>>s;if(mode==2){assert(start.cs[c]==83&&start.sc[s]==83);start.cs[c]=s;start.sc[s]=c;bound.push_back(c);}}
    assert(in);Map I;for(int i=0;i<83;i++)I[i]=i;vector<F> frames{F(I)};
    vector<S> beam{start},next;vector<Edge> edges;edges.reserve(2*width+30); bool seen[83]{};for(int c:bound)seen[c]=true;
    int tr=0;long long tests=0;vector<Live> lives(ng);
    for(int t=0;t<steps;t++){
        int side=t%2,c=ct[side][t/2],truth=pt[side][t/2],tid=tr*27+truth;
        Edge target{beam[tr].score+lm[beam[tr].ctx[side]][truth],tid};
        long long legal=0,pass=0,rank=0;bool truthPass=false;
        edges.clear();
        for(int i=0;i<(int)beam.size();i++){
            const S& a=beam[i];const auto& f=frames[a.f[side]].g; int r=a.r[side];
            bool projected=false;
            for(int p=0;p<27;p++){
                tests++;int s=f[(r+p)%83];if((a.cs[c]!=83&&a.cs[c]!=s)||(a.sc[s]!=83&&a.sc[s]!=c))continue;
                legal++;
                if(mode==1 && !seen[c]){
                    if(!projected){for(int j=0;j<ng;j++)project(a,bound,domains[j],lives[j]);projected=true;}
                    bool ok=true;for(int j=0;j<ng && ok;j++){auto m=domains[j].allowed(c,s);ok=false;
                        for(auto [k,u]:lives[j])if(u&m[k]){ok=true;break;}}
                    if(!ok)continue;
                }
                pass++;Edge e{a.score+lm[a.ctx[side]][p],i*27+p};rank+=(e<target);truthPass|=e.id==tid;edges.push_back(e);
            }
            if(edges.size()>size_t(2*width)){nth_element(edges.begin(),edges.begin()+width,edges.end());edges.resize(width);}
        }
        sort(edges.begin(),edges.end());if((int)edges.size()>width)edges.resize(width);
        cout<<t+1<<' '<<legal<<' '<<pass<<' '<<edges.size()<<' '<<(truthPass?rank+1:0)<<' '<<tests<<'\n';
        if(trace){cout<<"edges";for(auto e:edges)cout<<' '<<e.id<<':'<<e.s;cout<<'\n';}
        if(!truthPass||rank>=width||tests>=1000000000)break;
        assert(edges[rank].id==tid); tr=rank;
        if(!seen[c]){seen[c]=true;bound.push_back(c);}next.clear();next.reserve(edges.size());
        for(auto e:edges){int idx=e.id/27,p=e.id%27;S a=beam[idx];int fid=a.f[side],r=a.r[side];int s=frames[fid].g[(r+p)%83];a.cs[c]=s;a.sc[s]=c;
            if(p)a.r[side]=(r+37)%83;else{int kid=frames[fid].nxt[r];if(kid<0){Map m;for(int k=0;k<83;k++)m[k]=frames[fid].g[(r+B[k])%83];kid=frames.size();frames[fid].nxt[r]=kid;frames.emplace_back(m);}a.f[side]=kid;a.r[side]=0;}
            a.ctx[side]=(a.ctx[side]*27+p)%19683;a.score=e.s;next.push_back(a);
        }beam.swap(next);
    }
}
