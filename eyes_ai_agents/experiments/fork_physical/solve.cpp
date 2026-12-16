#include <algorithm>
#include <array>
#include <vector>
#include <chrono>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <atomic>
#include <omp.h>
using namespace std;
using M=__uint128_t;using P=array<unsigned char,83>;using Domains=array<M,83>;
constexpr int N=83;constexpr M ALL=(M(1)<<83)-1; M bit(int x){return M(1)<<x;}int low(M m){return (uint64_t)m?__builtin_ctzll((uint64_t)m):64+__builtin_ctzll((uint64_t)(m>>64));}int pop(M m){return __builtin_popcountll((uint64_t)m)+__builtin_popcountll((uint64_t)(m>>64));}
P I,G,A;int L[2][33],pr[2][13],ins,post[33];bool full;vector<uint32_t> masks;using Clock=chrono::steady_clock;
struct Arm{P f;Domains d;};vector<Arm> arms[2];
P move(const P& f,const P& u){P v;for(int i=0;i<N;i++)v[i]=f[u[i]];return v;}
struct Search{
    int group[83],n=0; vector<int> members[83];P slot[83],base[83];M footprint[83][83]{};P fw,fe,h;Domains start;long long nodes=0,cap;int peak=0,cut;bool capped=false;int privateW,privateE;uint64_t leftFlags=0;P deck{};int first=-1;int reject=-1;bool probe=false;
    // base[c][s] is the component start needed to put card c at fork slot s.
    bool setup(uint32_t code){privateW=code>>12;privateE=code&4095;const Arm& w=arms[0][privateW];const Arm& e=arms[1][privateE];fw=w.f;fe=e.f;int nxt[83],pre[83];fill(nxt,nxt+83,-1);fill(pre,pre+83,-1);fill(group,group+83,-1);bool live[83]{};
        for(int i=0;i<33;i++){int x=L[1][i],y=L[0][i];nxt[x]=y;pre[y]=x;live[x]=live[y]=true;}for(int i=0;i<83;i++)h[fe[i]]=fw[i];for(int k=0;k<2;k++)for(int i=0;i<13-k;i++)live[pr[k][i]]=true;if(full){live[ins]=true;for(int x:post)live[x]=true;}
        for(int pass=0;pass<2;pass++)for(int i=0;i<83;i++)if(live[i]&&group[i]<0&&(pass||pre[i]<0)){
            int c=i;while(c>=0&&group[c]<0){group[c]=n;members[n].push_back(c);c=nxt[c];}bool cyc=c==i;M starts=0;
            for(int s=0;s<83;s++){int p=s;M occ=0;bool ok=true;for(int v:members[n]){slot[v][s]=p;base[v][p]=s;M b=bit(p);if((occ&b)||!(w.d[v]&e.d[v]&b))ok=false;occ|=b;p=h[p];}footprint[n][s]=occ;if(ok&&(!cyc||p==s))starts|=bit(s);}if(!starts)return false;start[n++]=starts;
        }return true;}
    bool narrow(Domains& d,int c,M slots){M m=0;int g=group[c];if(pop(d[g])<pop(slots)){for(M u=d[g];u;u&=u-1){int k=low(u);if(slots&bit(slot[c][k]))m|=bit(k);}}else while(slots){int p=low(slots);slots&=slots-1;m|=bit(base[c][p]);}return (d[g]&=m)!=0;}
    bool prune(Domains& d){M taken=0;for(int g=0;g<n;g++){M v=d[g];if(!v)return false;if(!(v&(v-1))){M occ=footprint[g][low(v)];if(taken&occ)return false;taken|=occ;}}
        for(int g=0;g<n;g++)if(d[g]&(d[g]-1)){M keep=0;for(M u=d[g];u;u&=u-1){int k=low(u);if(!(taken&footprint[g][k]))keep|=bit(k);}if(!keep)return false;d[g]=keep;}return true;}
    bool pack(Domains& d){if(++nodes>cap){capped=true;return false;}if(!prune(d))return false;int pick=-1,sz=84;for(int g=0;g<n;g++){int k=pop(d[g]);if(k>1&&k<sz){sz=k;pick=g;}}
        if(pick<0){deck.fill(83);M used=0;for(int g=0;g<n;g++)for(int c:members[g]){deck[slot[c][low(d[g])]]=c;used|=bit(c);}M free=ALL&~used;for(auto& c:deck)if(c==83){c=low(free);free&=free-1;}return true;}
        auto copy=d;for(M u=d[pick];u&&!capped;u&=u-1){copy=d;copy[pick]=bit(low(u));if(pack(copy))return true;}return false;}
    // Search flags on shared left, then W-only insertion, then E5 right.
    // W4 right follows the exact same heads; only its first output is queried.
    bool dfs(int t,const P& f,const P& w,Domains& d,int qslot=-1){peak=max(peak,t);if(++nodes>cap){capped=true;return false;}if(!prune(d))return false;
        if(t==cut){if(probe)return true;return pack(d);}
        int c=t<33?L[1][t]:(t==33?ins:post[t-34]);auto &active=t==33?w:f;M ord=0;for(int j=1;j<37;j++)ord|=bit(active[j]);
        for(int z=0;z<2&&!capped;z++){Domains sub=d;if(!narrow(sub,c,z?bit(active[0]):ord))continue;const P& u=z?G:A;
            if(t<33){if(dfs(t+1,move(f,u),move(w,u),sub)){leftFlags|=uint64_t(z)<<t;return true;}}
            else if(t==33){if(dfs(t+1,f,move(w,u),sub))return true;}
            else if(t==34 && reject>=0){ // test a specified partner, via common read head
                for(int p=z?0:1;p<(z?1:37)&&!capped;p++){auto sub2=sub;if(narrow(sub2,c,bit(f[p]))&&narrow(sub2,reject,bit(w[p]))&&dfs(t+1,move(f,u),w,sub2))return true;}}
            else if(dfs(t+1,move(f,u),w,sub))return true;
        }return false;}
};
int main(int argc,char**argv){if(argc!=7)return 2;int depth=atoi(argv[1]);long long cap=atoll(argv[2]);full=depth>33;int sec=atoi(argv[3]),nth=atoi(argv[4]);bool probe=atoi(argv[5]);int reject=atoi(argv[6]);for(int i=0;i<83;i++){I[i]=i;G[i]=i<=41?82-2*i:2*i-83;A[i]=(i+37)%83;}
    ifstream in("input");for(int k=0;k<2;k++)for(int i=0;i<13-k;i++)in>>pr[k][i];for(auto& r:L)for(int& v:r)in>>v;in>>ins;for(int& v:post)in>>v;if(!in)return 3;
    for(int k=0;k<2;k++){arms[k].resize(1<<(13-k));for(int m=0;m<(int)arms[k].size();m++){auto& a=arms[k][m];a.d.fill(ALL);a.f=I;for(int i=0;i<13-k;i++){int z=m>>i&1;M opts=0;for(int j=z?0:1;j<(z?1:37);j++)opts|=bit(a.f[j]);a.d[pr[k][i]]&=opts;a.f=move(a.f,z?G:A);}}}
    ifstream mi("masks",ios::binary);uint32_t code;while(mi.read((char*)&code,4))masks.push_back(code);vector<unsigned char> status(masks.size(),3),peaks(masks.size());vector<long long> counts(masks.size());ofstream hits("hits");auto begin=Clock::now();
    #pragma omp parallel for schedule(dynamic,8) num_threads(nth)
    for(int i=0;i<(int)masks.size();i++){if(chrono::duration<double>(Clock::now()-begin).count()>sec)continue;Search s{};s.cap=cap;s.cut=depth;s.probe=probe;s.reject=reject;if(s.setup(masks[i])){if(reject>=0&&s.group[reject]<0){int g=s.n++;s.group[reject]=g;s.members[g].push_back(reject);s.start[g]=ALL;for(int j=0;j<83;j++){s.base[reject][j]=s.slot[reject][j]=j;s.footprint[g][j]=bit(j);}}
        bool ok=s.dfs(0,s.fe,s.fw,s.start);status[i]=ok?1:s.capped?2:0;if(ok&&!probe){
            #pragma omp critical
            {hits<<masks[i];for(int c:s.deck)hits<<' '<<c;hits<<'\n';}}}else status[i]=0;peaks[i]=s.peak;counts[i]=s.nodes;}
    ofstream st("status",ios::binary);st.write((char*)status.data(),status.size());int n[4]{};long long total=0;int peak=0;for(int i=0;i<(int)status.size();i++){n[status[i]]++;total+=counts[i];peak=max(peak,int(peaks[i]));}cout<<n[0]<<' '<<n[1]<<' '<<n[2]<<' '<<n[3]<<' '<<total<<' '<<peak<<endl;}
