#include <array>
#include <algorithm>
#include <iostream>
#include <vector>
#include <numeric>
#include <random>

struct Scan{
    std::array<int,41> z,original;
    std::array<int,83> mapping,owner;
    std::vector<int> x,word,active,bestword;
    std::array<int,41> bestchart;
    int start,lo,best; std::mt19937 rng; unsigned equalbest=0;
    long long fits=0, extendable=0, tests=0;
    bool tree(){
        for(int i:active){
            int u=i;
            for(int n=0;n<=41;n++){
                if(z[u]==0)break;
                u=(z[u]-1)/2;
                if(n==41)return false;
            }
        }
        return true;
    }
    void backward(int j,std::array<int,83>& deck,std::vector<int>& prefix,int& nodes){
        if(j<best || (j==best && (++equalbest==1 || rng()%equalbest==0))){
            if(j<best)equalbest=0;
            best=j;bestchart=z;bestword=prefix;std::reverse(bestword.begin(),bestword.end());
            bestword.insert(bestword.end(),word.begin(),word.end());
        }
        if(j<=lo || ++nodes>4000)return;
        int c=x[j-1];
        for(int u=0;u<41 && nodes<=4000;u++){
            int h=2*u+1,t=h+1,s=z[u],v=deck[t];
            if((owner[c]>=0 && owner[c]!=v)||(mapping[v]>=0 && mapping[v]!=c))continue;
            bool fresh=owner[c]<0;owner[c]=v;mapping[v]=c;
            std::swap(deck[h],deck[t]);std::swap(deck[t],deck[s]);
            prefix.push_back(u);backward(j-1,deck,prefix,nodes);prefix.pop_back();
            std::swap(deck[t],deck[s]);std::swap(deck[h],deck[t]);
            if(fresh){mapping[v]=-1;owner[c]=-1;}
            if(best==lo)return;
        }
    }
    void check(){
        tests++;
        std::array<int,83> deck;std::iota(deck.begin(),deck.end(),0);
        mapping.fill(-1);owner.fill(-1);
        for(int j=0;j<(int)word.size();j++){
            int u=word[j],h=2*u+1,t=h+1,s=z[u],v=deck[h],c=x[start+j];
            if((owner[c]>=0 && owner[c]!=v)||(mapping[v]>=0 && mapping[v]!=c))return;
            owner[c]=v;mapping[v]=c;
            std::swap(deck[h],deck[t]);std::swap(deck[h],deck[s]);
        }
        if(!tree())return;
        fits++;
        if(best==start && (fits==1 || rng()%fits==0))bestchart=z;
        int v=owner[x[start-1]];
        if(v>=0 && (v==0 || v%2==1))return;
        extendable++;
        std::iota(deck.begin(),deck.end(),0);
        int nodes=0;std::vector<int> prefix;
        backward(start,deck,prefix,nodes);
    }
    void scan(){
        best=start;bestword=word;bestchart=z;check();
        for(int i=0;i<(int)active.size() && best>lo;i++){
            int u=active[i];for(int s=0;s<83 && best>lo;s++){
                if(s==original[u]||s==2*u+1||s==2*u+2)continue;
                z[u]=s;check();
                for(int l=0;l<i && best>lo;l++){
                    int v=active[l];
                    for(int q=0;q<83 && best>lo;q++){
                        if(q==original[v]||q==2*v+1||q==2*v+2)continue;
                        z[v]=q;check();
                    }
                    z[v]=original[v];
                }
            }
            z[u]=original[u];
        }
    }
};
int main(){
    Scan s;int n;std::cin>>n>>s.start>>s.lo;s.x.resize(n);
    for(int& v:s.x)std::cin>>v;
    s.word.resize(n-s.start);for(int& u:s.word)std::cin>>u;
    for(int& v:s.z)std::cin>>v;s.original=s.z;s.active=s.word;
    std::sort(s.active.begin(),s.active.end());s.active.erase(std::unique(s.active.begin(),s.active.end()),s.active.end());
    unsigned seed;std::cin>>seed;s.rng.seed(seed);std::shuffle(s.active.begin(),s.active.end(),s.rng);s.scan();
    std::cout<<s.best<<" "<<s.tests<<" "<<s.fits<<" "<<s.extendable<<"\n";
    for(int v:s.bestchart)std::cout<<v<<" ";std::cout<<"\n";
    for(int v:s.bestword)std::cout<<v<<" ";std::cout<<"\n";
}

