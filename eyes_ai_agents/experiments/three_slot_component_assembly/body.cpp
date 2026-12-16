#include <algorithm>
#include <array>
#include <cstdlib>
#include <iostream>
#include <vector>

struct Search {
    std::vector<int> cells, labels;
    int k, nodes=0, cap;
    std::array<int,41> chart{}; std::array<int,128> word{};
    std::array<int,83> deck{}, name{}, inverse{};
    bool visit(int j) {
        if (++nodes>cap) return false;
        if(j==(int)cells.size()) return true;
        int i=cells[j], c=labels[j], old=word[i];
        for(int u=0;u<k;u++){
            if(old>=0 && old!=u) continue;
            int h=2*u+1,t=h+1,z=chart[u],a=deck[h],b=deck[t],d=deck[z];
            if((name[a]>=0 && name[a]!=c)||(inverse[c]>=0 && inverse[c]!=a)) continue;
            bool fresh=name[a]<0;
            name[a]=c; inverse[c]=a; word[i]=u;
            deck[h]=d; deck[t]=a; deck[z]=b;
            if(visit(j+1)) return true;
            deck[h]=a; deck[t]=b; deck[z]=d; word[i]=old;
            if(fresh){name[a]=-1;inverse[c]=-1;}
            if(nodes>=cap) return false;
        }
        return false;
    }
    bool charts(int u){
        if(u==k) return visit(0);
        for(int v=0;v<2*u+1 && nodes<cap;v++){
            chart[u]=v;
            if(charts(u+1)) return true;
        }
        return false;
    }
};
int main(){
    int id,n,limit,cap;
    while(std::cin>>id>>n>>limit>>cap){
        Search s; s.cap=cap;
        for(int j=0;j<n;j++){int i,c;std::cin>>i>>c;s.cells.push_back(i);s.labels.push_back(c);}
        s.name.fill(-1);s.inverse.fill(-1);s.word.fill(-1);
        for(int q=0;q<83;q++)s.deck[q]=q;
        bool fit=false;
        bool adjacent=std::adjacent_find(s.labels.begin(),s.labels.end())!=s.labels.end();
        if(!adjacent) for(s.k=1;s.k<=limit && s.nodes<cap;s.k++){
            if(s.charts(0)){fit=true;break;}
        }
        std::cout<<id<<" "<<s.nodes<<" "<<(fit?s.k:0);
        if(fit){
            for(int i=0;i<s.k;i++)std::cout<<" "<<s.chart[i];
            for(int i=0;i<128;i++)std::cout<<" "<<s.word[i];
        }
        std::cout<<"\n";
    }
}

