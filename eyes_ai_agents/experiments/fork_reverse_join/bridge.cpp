#include "seam.hpp"
#include <atomic>
#include <omp.h>
#include <limits>
using Clock=chrono::steady_clock;
using U64=uint64_t;
int words; vector<U64> pairIndex,uniIndex; vector<pair<int,int>> rightEdges;P openinv;
Dom openD;vector<int> active;
U64* pairbits(int x,int y){return pairIndex.data()+(x*83+y)*words;}
U64* unibits(int side,int c,int p){return uniIndex.data()+((side*83+c)*83+p)*words;}
void indices(){words=(int(recs.size())+63)/64;pairIndex.resize(83*83*words);uniIndex.resize(2*83*83*words);
    #pragma omp parallel for schedule(dynamic) num_threads(10)
    for(int k=0;k<words;k++){for(int r=k*64;r<min(int(recs.size()),64*k+64);r++){auto& v=recs[r];U64 b=U64(1)<<(r%64);for(int x=0;x<N;x++)pairbits(x,v.D[x])[k]|=b;
        for(int side=0;side<2;side++)for(int c:active){M m=(side?v.W:v.E)[c];for(;m;m&=m-1)unibits(side,c,low(m))[k]|=b;}}}
}
atomic<bool> found{false};Clock::time_point deadline;bool limited;int numThreads;
struct Fit{
    Charts c;P fork;long long nodes=0;bool capped=false;
    bool tick(){if(++nodes%1024==0 && (Clock::now()>deadline||found.load()))capped=true;return !capped;}
    bool pack(Charts::D d){if(!tick()||!c.singles(d))return false;int k=-1,count=84;for(int i=0;i<c.n;i++){int p=pop(d[i]);if(p>1&&p<count){count=p;k=i;}}
        if(k<0){fork.fill(83);M free=ALL;for(int j=0;j<c.n;j++)for(int x:c.vars[j]){fork[c.pos[x][low(d[j])]]=x;free^=bit(x);}for(auto&x:fork)if(x==83){x=low(free);free&=free-1;}return true;}
        for(M m=d[k];m&&!capped;m&=m-1){auto a=d;a[k]=bit(low(m));if(pack(a))return true;}return false;}
    bool finish(int o,int t,P back,P right,Charts::D d){if(!tick()||!c.singles(d))return false;if(o==20&&t==33)return pack(d);
        int who=-1,least=3;double tight=2.;M opts[2];for(int side=0;side<2;side++){if((!side&&o==20)||(side&&t==33))continue;int x=side?rgt[1][t]:op[19-o],k=c.group[x];const P&fr=side?right:back;
            M a0=side?img(fr,ORD):img(fr,img(V[0],ORD)),a1=bit(fr[side?0:V[1][0]]);M b0=d[k]&img(c.base[x],a0),b1=d[k]&img(c.base[x],a1);int n=bool(b0)+bool(b1);if(!n)return false;double ratio=double(pop(b0|b1))/pop(d[k]);if(n<least||(least==n&&ratio<tight)){least=n;tight=ratio;who=side;opts[0]=b0;opts[1]=b1;}}
        int k=c.group[who?rgt[1][t]:op[19-o]];for(int z=0;z<2&&!capped;z++)if(opts[z]){auto a=d;a[k]=opts[z];if(who?finish(o,t+1,back,mul(right,U[z]),a):finish(o+1,t,mul(back,V[z]),right,a))return true;}return false;}
};
struct MaskSearch{
 Charts chart;P fw,fe,H;long long nodes=0,leaves=0,joins=0,graphs=0,fnodes=0;bool capped=false;P key;int winSuffix=-1,winP=-1;vector<U64> buf;
 bool setup(uint32_t tape){array<M,166> a;a.fill(ALL);for(int x:active)a[x]=openD[x];for(int side=0;side<2;side++){P f=I;int m=side?tape&4095:tape>>12;for(int i=0;i<13-side;i++){int z=(m>>i)&1;a[priv[side][i]]&=z?bit(f[0]):img(f,ORD);f=mul(f,U[z]);}(side?fe:fw)=f;}
    H=mul(fw,inv(fe));Graph g;for(int t=0;t<33;t++)edge(g,lft[1][t],lft[0][t],H);buf.resize(words);return chart.init(g,a,active);}
 bool join(const P&fE,const P&fW,const Charts::D&d,int pm){leaves++;P ie=inv(fE),iw=inv(fW);Dom dom;vector<pair<int,int>> pins;int epos[83],wpos[83];fill(epos,epos+83,-1);fill(wpos,wpos+83,-1);
    for(int c:active){int k=chart.group[c];dom[c]=img(chart.pos[c],d[k]);if(!(dom[c]&(dom[c]-1))){int p=low(dom[c]);epos[c]=ie[p];wpos[c]=iw[p];}}
    vector<const U64*> bits;for(auto [x,y]:rightEdges)if(epos[x]>=0&&wpos[y]>=0)bits.push_back(pairbits(epos[x],wpos[y]));
    for(int c:active)if(epos[c]>=0){if(recs[0].E[c]!=ALL || any_of(lft[1],lft[1]+33,[&](int k){return k==c;})||any_of(rgt[1],rgt[1]+33,[&](int k){return k==c;}))bits.push_back(unibits(0,c,epos[c]));if(c==inserted||any_of(lft[0],lft[0]+33,[&](int k){return k==c;})||any_of(rgt[0],rgt[0]+33,[&](int k){return k==c;}))bits.push_back(unibits(1,c,wpos[c]));}
    for(int w=0;w<words;w++){U64 m=~U64(0);for(auto b:bits)if(!(m&=b[w]))break;while(m){int j=w*64+__builtin_ctzll(m);m&=m-1;if(j>=(int)recs.size())break;auto& v=recs[j];joins++;
        if((joins&1023)==0 && (Clock::now()>deadline||found.load())){capped=true;return false;}
        // Local endpoint compatibility before constructing the joint graph.
        bool ok=true;for(auto [x,y]:rightEdges){int a=chart.group[x],b=chart.group[y];M support=d[a];bool hit=false;while(support){int s=low(support);support&=support-1;int py=fW[v.D[ie[chart.pos[x][s]]]],sy=chart.base[y][py];if((d[b]&bit(sy))&&(a!=b||s==sy)){hit=true;break;}}if(!hit){ok=false;break;}}if(!ok)continue;
        array<M,166> allow;allow.fill(ALL);for(int c:active){M v0=dom[c],keep=0;while(v0){int p=low(v0);v0&=v0-1;if((v.E[c]&bit(ie[p]))&&(v.W[c]&bit(iw[p])))keep|=bit(p);}if(!(allow[c]=keep)){ok=false;break;}}if(!ok)continue;
        P hr=mul(fW,mul(v.D,ie));Graph g;for(int t=0;t<33;t++)edge(g,lft[1][t],lft[0][t],H);for(auto [x,y]:rightEdges)edge(g,x,y,hr);Fit fit;graphs++;if(!fit.c.init(g,allow,active))continue;
        auto starts=fit.c.starts;bool sat=fit.finish(0,0,I,mul(fE,inv(v.R)),starts);fnodes+=fit.nodes;if(fit.capped){capped=true;return false;}if(sat){key=fit.fork;winSuffix=j;winP=pm;return true;}
    }}return false;}
 bool dfs(int t,P e,P w,Charts::D d,int mask){if(++nodes%256==0 && (Clock::now()>deadline||found.load())){capped=true;return false;}if(!chart.singles(d))return false;if(t==SPLIT)return join(e,w,d,mask);
    for(int z=0;z<2&&!capped;z++){auto a=d;if(chart.narrow(a,lft[1][t],z?bit(e[0]):img(e,ORD))&&dfs(t+1,mul(e,U[z]),mul(w,U[z]),a,mask|(z<<t)))return true;}return false;}
};
int main(int argc,char**argv){if(argc!=3)return 2;iota(I.begin(),I.end(),0);for(int i=0;i<N;i++){A[i]=(i+37)%83;G[i]=i<=41?82-2*i:2*i-83;}U[0]=A;U[1]=G;V[0]=inv(A);V[1]=inv(G);
    ifstream in("data");for(auto&v:op)in>>v;for(int k=0;k<2;k++)for(int j=0;j<13-k;j++)in>>priv[k][j];for(auto&r:lft)for(auto&v:r)in>>v;in>>inserted;for(auto&r:rgt)for(auto&v:r)in>>v;if(!in)return 3;
    bool used[83]{};for(int c:op)used[c]=true;for(int i=0;i<2;i++){for(int j=0;j<13-i;j++)used[priv[i][j]]=true;for(int c:lft[i])used[c]=true;for(int c:rgt[i])used[c]=true;}used[inserted]=true;for(int c=0;c<N;c++)if(used[c]){active.push_back(c);M a=ALL;for(int x:op)a=forward(a,x,c);openD[c]=a;}
    for(int i=0;i<33;i++)rightEdges.emplace_back(rgt[1][i],rgt[0][i]);sort(rightEdges.begin(),rightEdges.end());rightEdges.erase(unique(rightEdges.begin(),rightEdges.end()),rightEdges.end());
    for(int z=0;z<2;z++){auto r=new Reverse;r->run(z);delete r;}
    ofstream lib("library");for(auto&r:recs)lib<<r.mode<<' '<<r.mask<<'\n';lib.close();cout<<"reverse "<<recs.size()<<endl;
    ifstream mi("masks",ios::binary);vector<uint32_t> ids;uint32_t id;while(mi.read((char*)&id,4))ids.push_back(id);vector<int> st(ids.size(),3);vector<array<long long,5>> stats(ids.size());ofstream hit("hits");if(!recs.empty())indices();deadline=Clock::now()+chrono::seconds(atoi(argv[1]));
    #pragma omp parallel for schedule(dynamic,1) num_threads(12)
    for(int i=0;i<(int)ids.size();i++){if(found.load()||Clock::now()>deadline)continue;MaskSearch s;bool yes=false;if(!recs.empty()&&s.setup(ids[i]))yes=s.dfs(0,s.fe,s.fw,s.chart.starts,0);st[i]=yes?1:s.capped?2:0;stats[i]={s.nodes,s.leaves,s.joins,s.graphs,s.fnodes};if(yes){
        #pragma omp critical
        {hit<<ids[i]<<' '<<s.winP<<' '<<recs[s.winSuffix].mode<<' '<<recs[s.winSuffix].mask;for(int x:s.key)hit<<' '<<x;hit<<'\n';}found=true;}}
    ofstream o("status");for(int i=0;i<(int)ids.size();i++){o<<ids[i]<<' '<<st[i];for(auto v:stats[i])o<<' '<<v;o<<'\n';}return 0;}
