#include <algorithm>
#include <array>
#include <cmath>
#include <iostream>
#include <numeric>
#include <random>
#include <vector>

struct Event {int symbol,op,pos;};
struct Frame{
    int lo=0,hi=0;
    std::vector<Event> seq;
    std::array<int,15> left,right,label;
    std::array<int,256> card;
    Frame(){std::iota(left.begin(),left.end(),0);right=left;label.fill(-1);card.fill(-1);}
};
struct Local{
    int nodes=0,best=0,total=0,limit=700;
    std::vector<Frame> frames;
    std::array<int,512> ops;
    std::vector<int> chart;
    Local(){ops.fill(-1);}
    bool visit(int done){
        best=std::max(best,done);
        if(done==total)return true;
        if(++nodes>limit)return false;
        int packed=-1,mincost=9999,opts[7],nopt=0;
        for(int p=0;p<(int)frames.size();p++){
            Frame& f=frames[p];
            for(int back=0;back<=1;back++){
                if(back?f.lo==0:f.hi==(int)f.seq.size())continue;
                Event e=f.seq[back?f.lo-1:f.hi];
                auto &d=back?f.left:f.right;
                int candidates[7],n=0;
                for(int u=0;u<(int)chart.size();u++){
                    int v=d[2*u+(back?2:1)];
                    if((ops[e.op]<0 || ops[e.op]==u) && (f.card[e.symbol]<0||f.card[e.symbol]==v) &&
                       (f.label[v]<0||f.label[v]==e.symbol))candidates[n++]=u;
                }
                if(!n)return false;
                int cost=16*n+(ops[e.op]>=0?0:3)+(f.card[e.symbol]>=0?0:2);
                if(cost<mincost){packed=2*p+back;mincost=cost;nopt=n;std::copy(candidates,candidates+n,opts);}
            }
        }
        bool back=packed%2;Frame& f=frames[packed/2];auto &d=back?f.left:f.right;
        Event e=f.seq[back?--f.lo:f.hi++];
        for(int j=0;j<nopt && nodes<=limit;j++){
            int u=opts[j],h=2*u+(back?2:1),t=2*u+(back?1:2),z=chart[u],v=d[h];
            int oldop=ops[e.op],oldcard=f.card[e.symbol],oldlabel=f.label[v];
            ops[e.op]=u;f.card[e.symbol]=v;f.label[v]=e.symbol;
            std::swap(d[h],d[t]);std::swap(d[h],d[z]);
            if(visit(done+1))return true;
            std::swap(d[h],d[z]);std::swap(d[h],d[t]);
            ops[e.op]=oldop;f.card[e.symbol]=oldcard;f.label[v]=oldlabel;
        }
        if(back)++f.lo;else --f.hi;
        return false;
    }
};
struct Task{
    int np,ng,nc,seed,steps,margin=18;
    std::vector<int> begin,end;
    std::vector<std::vector<Event>> full;
    void crop(){
        panels=full;
        for(int p=0;p<np;p++){
            auto &v=panels[p];
            v.erase(std::remove_if(v.begin(),v.end(),[&](Event e){return e.pos<begin[p]-margin || e.pos>=end[p]+margin;}),v.end());
        }
    }
    std::vector<std::vector<Event>> panels;
    std::vector<int> cut,mask,owner;
    std::vector<std::vector<int>> charts,counts;
    std::mt19937 rng;
    int score(int g,std::vector<int>*answer=nullptr){
        Local l;l.chart=charts[g];l.frames.resize(np);
        int doubles=0;
        for(int p=0;p<np;p++){
            auto& f=l.frames[p];
            for(Event e:panels[p])if(owner[e.symbol]==g){
                if(!f.seq.empty()&&f.seq.back().symbol==e.symbol)doubles++;
                f.seq.push_back(e);
                if(e.pos<cut[p]){f.lo++;f.hi++;}
            }
            l.total+=f.seq.size();
        }
        if(l.visit(0)){
            if(answer)for(int i=0;i<512;i++)if(l.ops[i]>=0)(*answer)[i]=l.ops[i];
            return 0;
        }
        return 12+4*doubles+2*(l.total-l.best);
    }
    void solve(){
        rng.seed(seed);owner.resize(nc);
        counts.assign(np,std::vector<int>(ng,0));
        std::vector<int> shared,singles;
        for(int c=0;c<nc;c++)(__builtin_popcount((unsigned)mask[c])>1?shared:singles).push_back(c);
        std::vector<int> slots;
        for(int g=0;g<ng;g++)for(int i=0;i<int(2*charts[g].size()+1);i++)slots.push_back(g);
        std::shuffle(slots.begin(),slots.end(),rng);
        for(int i=0;i<(int)shared.size();i++){
            int c=shared[i],g=slots[i];owner[c]=g;
            for(int p=0;p<np;p++)if(mask[c]>>p&1)counts[p][g]++;
        }
        for(int p=0;p<np;p++){
            slots.clear();for(int g=0;g<ng;g++)
                for(int j=counts[p][g];j<int(2*charts[g].size()+1);j++)slots.push_back(g);
            std::shuffle(slots.begin(),slots.end(),rng);
            for(int c:singles)if(mask[c]>>p&1){owner[c]=slots.back();slots.pop_back();counts[p][owner[c]]++;}
        }
        full=panels;crop(); std::vector<int> scores(ng);for(int g=0;g<ng;g++)scores[g]=score(g);
        int best=999999;auto keep=owner;std::uniform_real_distribution<double> uniform(0,1);
        for(int it=0;it<=steps;it++){
            int energy=std::accumulate(scores.begin(),scores.end(),0);
            if(energy<best){best=energy;keep=owner;}
            if(!energy && margin<128){
                margin+=4;crop();for(int g=0;g<ng;g++)scores[g]=score(g);
                best=999999;keep=owner;continue;
            }
            if(!energy || it==steps)break;
            if(it && it%24000==0){owner=keep;for(int p=0;p<np;p++)std::fill(counts[p].begin(),counts[p].end(),0);
                for(int c=0;c<nc;c++)for(int p=0;p<np;p++)if(mask[c]>>p&1)counts[p][owner[c]]++;
                for(int g=0;g<ng;g++)scores[g]=score(g);}
            int a=rng()%nc,b=rng()%nc,g=owner[a],h=owner[b];
            if(g==h || (!scores[g]&&!scores[h] && rng()%10))continue;
            bool shift=rng()%4==0,ok=true;int delta[3];
            for(int p=0;p<np;p++){
                delta[p]=((mask[a]>>p)&1)-(shift?0:((mask[b]>>p)&1));
                if(counts[p][h]+delta[p]>int(2*charts[h].size()+1)||counts[p][g]-delta[p]>int(2*charts[g].size()+1))ok=false;
            }
            if(!ok)continue;
            owner[a]=h;if(!shift)owner[b]=g;
            int A=score(g),B=score(h),change=A+B-scores[g]-scores[h];
            double temp=.4+6*(1-(it%4000)/4000.0);
            if(change<=0||uniform(rng)<std::exp(-change/temp)){
                scores[g]=A;scores[h]=B;for(int p=0;p<np;p++){counts[p][h]+=delta[p];counts[p][g]-=delta[p];}
            }else{owner[a]=g;if(!shift)owner[b]=h;}
        }
        owner=keep;std::cout<<seed<<" "<<margin<<" "<<best;
        if(!best){
            std::vector<int> w(512,-1);
            for(int g=0;g<ng;g++)if(score(g,&w)!=0)std::exit(2);
            for(auto& panel:panels)for(auto e:panel)std::cout<<" "<<owner[e.symbol]<<" "<<w[e.op];
        }
        std::cout<<"\n";
    }
};
int main(){int np;while(std::cin>>np){
    Task t;t.np=np;std::cin>>t.ng>>t.nc>>t.seed>>t.steps;
    t.mask.assign(t.nc,0);t.panels.resize(np);t.cut.resize(np);
    for(int p=0;p<np;p++){
        int n,a,b;std::cin>>n>>t.cut[p]>>a>>b;t.begin.push_back(a);t.end.push_back(b);t.panels[p].resize(n);
        for(int i=0;i<n;i++){auto &e=t.panels[p][i];std::cin>>e.symbol>>e.op;e.pos=i;t.mask[e.symbol]|=1<<p;}
    }
    t.charts.resize(t.ng);
    for(auto &z:t.charts){int k;std::cin>>k;z.resize(k);for(int &s:z)std::cin>>s;}
    t.solve();
}}

