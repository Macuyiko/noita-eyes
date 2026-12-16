// All slot domains here are positions of *named* W (suffix) or common-root
// (prefix) cards. No two-deck placement objects or data from the first join.
#include <algorithm>
#include <array>
#include <chrono>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <numeric>
#include <vector>
#include <omp.h>
using namespace std;
using U=uint64_t;using B=__uint128_t;constexpr int n=83,kcut=18;
constexpr B whole=(B(1)<<83)-1,nonzero=(B(1)<<37)-2;
int sz(B a){return __builtin_popcountll(U(a))+__builtin_popcountll(U(a>>64));}int first(B a){return U(a)?__builtin_ctzll(U(a)):64+__builtin_ctzll(U(a>>64));}
B one(int i){return B(1)<<i;}using Perm=array<uint8_t,83>;using Doms=array<B,83>;
Perm perm[2],undo[2],zeroId;Perm compose(const Perm&a,const Perm&b){Perm o;for(int j=0;j<n;j++)o[j]=a[b[j]];return o;}Perm inverse(const Perm&a){Perm b;for(int j=0;j<n;j++)b[a[j]]=j;return b;}
B convert(B a,const Perm&b){B v=0;while(a){int i=first(a);a&=a-1;v|=one(b[i]);}return v;}
int lefts[2][33],rights[2][33],arms[2][13],opening[20],ins;array<int,83> oldp,newp;vector<pair<int,int>> late;vector<int> active;Doms einit,wfuture;
struct Arcs{
    // A partial injective map of observed labels allows at most one edge in
    // each direction. All arcs in this object have the same slot map.
    int to[83],from[83];Perm f,b;B lut[2][11][256];
    Arcs(){fill(to,to+n,-1);fill(from,from+n,-1);}
    void init(const Perm&p,bool table){f=p;b=inverse(p);if(table)for(int dir=0;dir<2;dir++)for(int block=0;block<11;block++)for(int v=0;v<256;v++){
        B s=0;for(int t=v;t;t&=t-1){int i=block*8+__builtin_ctz(t);if(i<n)s|=one((dir?b:f)[i]);}lut[dir][block][v]=s;}}
    B image(B a,int dir,bool table)const{if(!table||sz(a)<7)return convert(a,dir?b:f);B s=0;int j=0;while(a){s|=lut[dir][j++][int(a&255)];a>>=8;}return s;}
    bool fix(Doms&d,B todo,bool table)const{while(todo){int x=first(todo);todo&=todo-1;B m=d[x];if(!m)return false;
        for(int dir=0;dir<2;dir++){int y=dir?from[x]:to[x];if(y<0)continue;B v=d[y]&image(m,dir,table);if(!v)return false;if(v!=d[y]){d[y]=v;todo|=one(y);}}
        if(!(m&(m-1)))for(int y:active)if(x!=y&&(m&d[y])){if(!(d[y]&=~m))return false;todo|=one(y);}
    }return true;}
    void add(int x,int y){if((to[x]>=0&&to[x]!=y)||(from[y]>=0&&from[y]!=x))abort();to[x]=y;from[y]=x;}
};
struct Suffix{Perm change;Doms e,w;unsigned code;};vector<Suffix> suffix;
void build_suffix(){Arcs arrows;for(int x:active)if(oldp[x]>=0&&newp[x]>=0)arrows.add(oldp[x],newp[x]);
    for(int flags=0;flags<(1<<(33-kcut));flags++){
        Perm at=zeroId;Doms dom;dom.fill(whole);bool ok=true;
        for(int t=kcut;t<33;t++){int z=(flags>>(t-kcut))&1;if(!(dom[lefts[0][t]]&=convert(z?1:nonzero,at))){ok=false;break;}at=compose(at,perm[z]);}if(!ok)continue;
        for(int z=0;z<2;z++){Doms d=dom;auto wframe=compose(at,perm[z]),ch=compose(wframe,inverse(at));arrows.init(ch,false);B todo=0;
            d[ins]&=convert(z?1:nonzero,at);for(int y:active){d[y]&=convert(wfuture[y],wframe);todo|=one(y);}if(!arrows.fix(d,todo,false))continue;
            Suffix s;s.code=(flags<<1)|z;s.change=ch;s.w=d;s.e.fill(whole);auto back=inverse(ch);
            for(int x:active){if(oldp[x]>=0)s.e[x]=d[oldp[x]];else if(newp[x]>=0)s.e[x]=convert(d[newp[x]],back);}suffix.push_back(s);
        }
    }
}
vector<U> idx,uni;int nw;int forced=-1;U* u(int k,int x,int s){return uni.data()+((k*83+x)*83+s)*nw;}U* i2(int s,int t){return idx.data()+(s*83+t)*nw;}
void index_lib(){nw=(suffix.size()+63)/64;idx.resize(83*83*nw);uni.resize(2*83*83*nw);
    #pragma omp parallel for num_threads(10) schedule(dynamic)
    for(int b=0;b<nw;b++)for(int j=64*b;j<min(int(suffix.size()),64*b+64);j++){U flag=U(1)<<(j%64);auto&s=suffix[j];for(int p=0;p<n;p++)i2(p,s.change[p])[b]|=flag;for(int x:active)for(int side=0;side<2;side++)for(B m=(side?s.w:s.e)[x];m;m&=m-1)u(side,x,first(m))[b]|=flag;}}
using Time=chrono::steady_clock;Time::time_point endtime;
struct Checker{Arcs l;Perm start[2];long long nodes=0,joins=0,graphs=0;bool cap=false;unsigned hit1=0,hit2=0;
    // BFS for a single proposed image of an anchor. Independent of how
    // the partial word was obtained; cycles and within-orbit collisions
    // are checked on literal labels, not permutation signatures.
    bool consistent(const Doms&d,const Perm& r){Perm rb=inverse(r);array<int,83> to,fr;to.fill(-1);fr.fill(-1);for(auto [x,y]:late){to[x]=y;fr[y]=x;}bool done[83]{};
        vector<int> order=active;sort(order.begin(),order.end(),[&](auto x,auto y){return sz(d[x])<sz(d[y]);});for(int root:order)if(!done[root]){
            bool success=false;for(B m=d[root];m;m&=m-1){int val[83],stack[83],num=1;fill(val,val+n,-1);val[root]=first(m);B used=m&-m;stack[0]=root;bool fits=true;
                for(int k=0;k<num&&fits;k++){int x=stack[k],s=val[x];int edges[4]={l.to[x],l.from[x],to[x],fr[x]};int images[4]={l.f[s],l.b[s],r[s],rb[s]};for(int j=0;j<4;j++){int y=edges[j],v=images[j];if(y<0)continue;if(val[y]>=0){if(val[y]!=v)fits=false;}else if(!(d[y]&one(v))||(used&one(v)))fits=false;else{stack[num++]=y;used|=one(v);val[y]=v;}}}
                if(fits){for(int k=0;k<num;k++)done[stack[k]]=true;success=true;break;}}
            if(!success)return false;}return true;}
    bool mid(const Perm& w,const Perm& e,const Doms&d,unsigned flags){Perm iw=inverse(w),ie=inverse(e);vector<const U*> strict;struct Choice{const U* a[4];int n;};vector<Choice> extra;
        for(int c:active)if(!(d[c]&(d[c]-1))){int p=first(d[c]);strict.push_back(u(0,c,ie[p]));strict.push_back(u(1,c,iw[p]));}
        for(auto [x,y]:late){int k=sz(d[x])*sz(d[y]);if(k>4)continue;Choice t{};for(B a=d[x];a;a&=a-1)for(B b=d[y];b;b&=b-1)t.a[t.n++]=i2(ie[first(a)],iw[first(b)]);if(k==1)strict.push_back(t.a[0]);else extra.push_back(t);}
        for(int b=0;b<nw;b++){U live=~U(0);for(auto s:strict)if(!(live&=s[b]))break;if(live)for(auto& p:extra){U mask=0;for(int j=0;j<p.n;j++)mask|=p.a[j][b];if(!(live&=mask))break;}
            while(live){int j=b*64+__builtin_ctzll(live);live&=live-1;if(j>=(int)suffix.size())break;joins++;if((joins&2047)==0&&Time::now()>=endtime){cap=true;return false;}auto& v=suffix[j];bool ok=true;
                for(auto [x,y]:late){bool possible=false;for(B m=d[x];m;m&=m-1){int s=first(m),py=w[v.change[ie[s]]];if(d[y]&one(py)){possible=true;break;}}if(!possible){ok=false;break;}}if(!ok)continue;
                Doms allowed=d;for(int c:active){B good=0;for(B m=d[c];m;m&=m-1){int s=first(m);if((v.e[c]&one(ie[s]))&&(v.w[c]&one(iw[s])))good|=one(s);}if(!(allowed[c]=good)){ok=false;break;}}if(!ok)continue;
                graphs++;if(consistent(allowed,compose(w,compose(v.change,ie)))){hit1=flags;hit2=v.code;return true;}
        }}return false;}
    bool dfs(const Perm&w,const Perm&e,const Doms&dom,int t,unsigned flags){if((++nodes&255)==0&&Time::now()>endtime){cap=true;return false;}if(t==kcut)return mid(w,e,dom,flags);
        int x=lefts[1][t];for(int z=0;z<2&&!cap;z++){if(forced>=0&&((forced>>t)&1)!=z)continue;Doms d=dom;d[x]&=convert(z?1:nonzero,e);if(d[x]&&l.fix(d,one(x),true)&&dfs(compose(w,perm[z]),compose(e,perm[z]),d,t+1,flags|(z<<t)))return true;}return false;}
    bool check(unsigned mask){Doms d=einit;for(int i=0;i<2;i++){Perm f=zeroId;int m=i?mask&4095:mask>>12;for(int j=0;j<13-i;j++){int z=m>>j&1;d[arms[i][j]]&=convert(z?1:nonzero,f);f=compose(f,perm[z]);}start[i]=f;}
        l.init(compose(start[0],inverse(start[1])),true);for(int i=0;i<33;i++)l.add(lefts[1][i],lefts[0][i]);B all=0;for(int x:active)all|=one(x);return l.fix(d,all,true)&&dfs(start[0],start[1],d,0,0);}
};
int main(int argc,char**argv){iota(zeroId.begin(),zeroId.end(),0);for(int i=0;i<n;i++){perm[0][i]=(i+37)%83;perm[1][i]=i<=41?82-2*i:2*i-83;}for(int k=0;k<2;k++)undo[k]=inverse(perm[k]);
    ifstream f("data");bool used[83]{};auto get=[&](int&v){f>>v;used[v]=true;};for(auto&v:opening)get(v);for(int i=0;i<2;i++)for(int j=0;j<13-i;j++)get(arms[i][j]);for(auto& row:lefts)for(auto&v:row)get(v);get(ins);for(auto& row:rights)for(auto&v:row)get(v);if(!f)return 2;oldp.fill(-1);newp.fill(-1);
    for(int j=0;j<33;j++){oldp[lefts[1][j]]=lefts[0][j];newp[rights[1][j]]=rights[0][j];}for(int x=0;x<n;x++)if(used[x]){active.push_back(x);if(newp[x]>=0)late.emplace_back(x,newp[x]);B o=whole,v=whole;for(int read:opening)o=convert(o&(read==x?nonzero:whole),undo[0])|convert(o&(read==x?1:whole^1),undo[1]);for(int j=32;j>=0;j--)v=(convert(v,perm[0])&(rights[0][j]==x?nonzero:whole))|(convert(v,perm[1])&(rights[0][j]==x?1:whole^1));einit[x]=o;wfuture[x]=v;}
    build_suffix();if(argc==4){forced=atoi(argv[2]);unsigned tail=atoi(argv[3]);suffix.erase(remove_if(suffix.begin(),suffix.end(),[&](auto&r){return r.code!=tail;}),suffix.end());}index_lib();ofstream lib("checklib");for(auto&s:suffix)lib<<s.code<<'\n';lib.close();ifstream fin("masks",ios::binary);vector<uint32_t> ids;uint32_t id;while(fin.read((char*)&id,4))ids.push_back(id);endtime=Time::now()+chrono::seconds(atoi(argv[1]));vector<array<long long,6>> ans(ids.size());
    #pragma omp parallel for num_threads(12) schedule(dynamic,1)
    for(int i=0;i<(int)ids.size();i++){if(Time::now()>=endtime){ans[i][0]=3;continue;}Checker c;bool hit=c.check(ids[i]);ans[i]={hit?1:c.cap?2:0,c.nodes,c.joins,c.graphs,c.hit1,c.hit2};}
    ofstream out("checkout");for(int i=0;i<(int)ids.size();i++){out<<ids[i];for(auto x:ans[i])out<<' '<<x;out<<'\n';}cout<<"checked "<<ids.size()<<" library "<<suffix.size()<<endl;}
