#include <algorithm>
#include <array>
#include <cmath>
#include <iostream>
#include <numeric>
#include <random>
#include <vector>
struct Probe {
    int k,n,limit,nodes,best;
    std::array<int,15> deck,bind;
    std::array<int,83> assigned;
    int z[7],seq[150],word[150];
    bool dfs(int j,bool back){
        best=std::max(best,j);if(j==n)return true;
        if(++nodes>limit)return false;
        int c=seq[back?n-1-j:j];
        for(int u=0;u<k;u++){
            int h=2*u+(back?2:1),t=2*u+(back?1:2),s=z[u],v=deck[h];
            if((assigned[c]>=0 && assigned[c]!=v)||(bind[v]>=0 && bind[v]!=c))continue;
            bool fresh=assigned[c]<0;assigned[c]=v;bind[v]=c;word[j]=u;
            std::swap(deck[h],deck[t]);std::swap(deck[h],deck[s]);
            if(dfs(j+1,back))return true;
            std::swap(deck[h],deck[s]);std::swap(deck[h],deck[t]);
            if(fresh){assigned[c]=-1;bind[v]=-1;}
            if(nodes>=limit)break;
        }
        return false;
    }
    int reach(bool back){
        std::iota(deck.begin(),deck.end(),0);bind.fill(-1);assigned.fill(-1);nodes=best=0;
        dfs(0,back);return best;
    }
};
struct Run{
    int n,ng,seed,steps;
    std::vector<int> ct,symbols;
    std::vector<std::vector<int>> charts;
    std::array<int,83> owner;
    std::mt19937 rng;
    int score(int g){
        Probe p;p.k=charts[g].size();p.n=0;p.limit=1200;
        std::copy(charts[g].begin(),charts[g].end(),p.z);
        int repeats=0,unique=0;
        for(int c:symbols)unique+=owner[c]==g;
        if(unique>2*p.k+1)return 1000;
        for(int c:ct)if(owner[c]==g){
            if(p.n && p.seq[p.n-1]==c)repeats++;
            p.seq[p.n++]=c;
        }
        int a=p.reach(false);if(a==p.n)return 0;
        int b=p.reach(true);if(b==p.n)return 0;
        return 10+4*repeats+2*(p.n-std::max(a,b))+(p.n-std::min(a,b))/3;
    }
    void solve(){
        rng.seed(seed);int best=999999;
        std::vector<int> pool;
        for(int g=0;g<ng;g++)for(size_t i=0;i<2*charts[g].size()+1;i++)pool.push_back(g);
        std::shuffle(pool.begin(),pool.end(),rng);
        for(size_t i=0;i<symbols.size();i++)owner[symbols[i]]=pool[i];
        std::vector<int> scores(ng),counts(ng);
        for(int c:symbols)counts[owner[c]]++;
        for(int g=0;g<ng;g++)scores[g]=score(g);
        auto best_owner=owner;std::uniform_real_distribution<double> uniform(0,1);
        for(int iter=0;iter<=steps;iter++){
            int energy=std::accumulate(scores.begin(),scores.end(),0);
            if(energy<best){best=energy;best_owner=owner;}
            if(!energy || iter==steps)break;
            int a=symbols[rng()%symbols.size()],b=symbols[rng()%symbols.size()];
            int g=owner[a],h=owner[b];if(g==h)continue;
            if(!scores[g]&&!scores[h] && rng()%10)continue;
            bool shift=(rng()%4==0 && counts[h]<int(2*charts[h].size()+1));
            owner[a]=h;if(!shift)owner[b]=g;
            int l=score(g),r=score(h),diff=l+r-scores[g]-scores[h];
            double temp=0.45+5.0*(1.0-(iter%3000)/3000.0);
            if(diff<=0 || uniform(rng)<std::exp(-diff/temp)){
                scores[g]=l;scores[h]=r;if(shift){counts[h]++;counts[g]--;}
            }else{owner[a]=g;if(!shift)owner[b]=h;}
        }
        std::cout<<seed<<" "<<best;
        for(int c:symbols)std::cout<<" "<<c<<" "<<best_owner[c];
        std::cout<<"\n";
    }
};
int main(){
    int n;while(std::cin>>n){
        Run r;r.n=n;std::cin>>r.ng>>r.seed>>r.steps;r.ct.resize(n);
        for(int &v:r.ct)std::cin>>v;
        r.charts.resize(r.ng);for(auto& z:r.charts){int k;std::cin>>k;z.resize(k);for(int& v:z)std::cin>>v;}
        r.symbols=r.ct;std::sort(r.symbols.begin(),r.symbols.end());
        r.symbols.erase(std::unique(r.symbols.begin(),r.symbols.end()),r.symbols.end());
        r.owner.fill(-1);r.solve();
    }
}
