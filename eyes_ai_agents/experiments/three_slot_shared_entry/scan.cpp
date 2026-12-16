#include <algorithm>
#include <array>
#include <iostream>
#include <numeric>
#include <random>
#include <vector>

using Chart=std::array<int,41>;
using Deck=std::array<int,83>;
using Scores=std::array<int,9>;
struct Scan {
    Chart chart,base,bestchart;Deck owner,binding,bestdeck;
    std::array<std::array<int,7>,9> prefixes;
    std::vector<int> w,x,used; Scores best;
    unsigned ties=0;int k=7;
    long long tested=0,valid=0,allheaders=0;
    std::mt19937 rng;
    int length(int panel,int slot){
        if(slot%2!=1)return 0;
        Deck positions=owner;
        int first=prefixes[panel][0];
        positions[first]=slot;
        int side=slot;
        for(int j=1;j<k;j++){
            int tail=side+1,z=chart[(side-1)/2];
            for(int q=j;q<k;q++){
                int label=prefixes[panel][q],p=positions[label];
                // No repeated suffix labels in these seven-cell panel prefixes.
                if(p==side)positions[label]=tail;
                else if(p==tail)positions[label]=z;
                else if(p==z)positions[label]=side;
            }
            side=positions[prefixes[panel][j]];
            if(side<0 || side%2!=1)return j;
        }
        return k;
    }
    bool tree(){
        for(int u:used){
            for(int n=0;chart[u];n++){
                if(n>=41)return false;
                u=(chart[u]-1)/2;
            }
        }
        return true;
    }
    void check(){
        tested++;binding.fill(-1);owner.fill(-1);Deck d;
        std::iota(d.begin(),d.end(),0);
        for(size_t j=0;j<w.size();j++){
            int u=w[j],h=2*u+1,t=h+1,z=chart[u],s=d[h],c=x[j];
            if((owner[c]>=0 && owner[c]!=s)||(binding[s]>=0 && binding[s]!=c))return;
            binding[s]=c;owner[c]=s;std::swap(d[h],d[t]);std::swap(d[h],d[z]);
        }
        if(!tree())return;
        valid++;
        Scores scores{};
        std::vector<int> missing;
        std::array<std::vector<std::pair<int,int>>,9> options;
        for(int p=0;p<9;p++){
            int slot=owner[prefixes[p][0]];
            if(slot>=0)scores[p]=length(p,slot);
            else missing.push_back(p);
        }
        for(int p:missing){
            for(int slot=1;slot<83;slot+=2)if(binding[slot]<0)
                options[p].push_back({length(p,slot),slot});
            std::sort(options[p].rbegin(),options[p].rend());
            if(options[p].size()>missing.size())options[p].resize(missing.size());
        }
        Scores local;local.fill(-1);
        std::array<int,9> selected{},localchoice{};
        auto visit=[&](auto&& self,size_t i)->void{
            if(i==missing.size()){
                Scores sorted=scores;std::sort(sorted.begin(),sorted.end());
                if(sorted>local){local=sorted;localchoice=selected;}return;
            }
            int p=missing[i];
            for(auto [len,s]:options[p]){
                bool dup=false;
                for(size_t j=0;j<i;j++)if(selected[missing[j]]==s)dup=true;
                if(dup)continue;
                scores[p]=len;selected[p]=s;self(self,i+1);
            }
        };
        visit(visit,0);
        if(local[0]>=1)allheaders++;
        if(local<best)return;
        if(local>best)ties=0;
        if(++ties>1 && rng()%ties!=0)return;
        best=local;bestchart=chart;bestdeck=binding;
        for(int p:missing)bestdeck[localchoice[p]]=prefixes[p][0];
        std::vector<int> rest;
        for(int c=0;c<83;c++)if(std::find(bestdeck.begin(),bestdeck.end(),c)==bestdeck.end())rest.push_back(c);
        for(int &c:bestdeck)if(c<0){c=rest.back();rest.pop_back();}
    }
    void run(){
        best.fill(-2);used=w;std::sort(used.begin(),used.end());used.erase(std::unique(used.begin(),used.end()),used.end());
        check();
        for(size_t i=0;i<used.size();i++){
            int u=used[i];
            for(int s=0;s<83;s++){
                if(s==base[u]||s==2*u+1||s==2*u+2)continue;
                chart[u]=s;check();
                for(size_t j=0;j<i;j++){int v=used[j];
                    for(int q=0;q<83;q++){
                        if(q==base[v]||q==2*v+1||q==2*v+2)continue;
                        chart[v]=q;check();
                    }chart[v]=base[v];
                }
            }chart[u]=base[u];
        }
    }
};
int main(){
    Scan s;int n,seed;std::cin>>n>>seed;s.rng.seed(seed);
    for(auto &row:s.prefixes)for(int &c:row)std::cin>>c;
    s.x.resize(n);s.w.resize(n);for(int &c:s.x)std::cin>>c;
    for(int &u:s.w)std::cin>>u;for(int &z:s.base)std::cin>>z;
    s.chart=s.base;s.run();
    std::cout<<s.tested<<" "<<s.valid<<" "<<s.allheaders<<"\n";
    for(int v:s.best)std::cout<<v<<" ";std::cout<<"\n";
    for(int v:s.bestchart)std::cout<<v<<" ";std::cout<<"\n";
    for(int v:s.bestdeck)std::cout<<v<<" ";std::cout<<"\n";
}
