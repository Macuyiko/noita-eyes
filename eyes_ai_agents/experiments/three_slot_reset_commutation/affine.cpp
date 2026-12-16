#include <algorithm>
#include <array>
#include <iostream>
#include <numeric>
#include <vector>
struct Search{
    std::array<int,41> chart;
    std::array<int,83> deck,pos,bind,owner;
    std::vector<int> ct;int calls=0,best=0,cap=0,horizon=0;bool stopped=false;
    bool visit(int t){
        best=std::max(best,t);
        if(t==horizon)return true;
        if(++calls>cap){stopped=true;return false;}
        int c=ct[t],v=owner[c];
        int first=1,last=81;
        if(v>=0){
            int h=pos[v];
            if(h%2==0)return false;
            first=last=h;
        }
        for(int h=first;h<=last;h+=2){
            int card=deck[h];if(v<0 && bind[card]>=0)continue;
            int tail=h+1,z=chart[(h-1)/2],oldtail=deck[tail],oldz=deck[z];
            if(v<0){bind[card]=c;owner[c]=card;}
            deck[h]=oldz;deck[tail]=card;deck[z]=oldtail;
            pos[card]=tail;pos[oldtail]=z;pos[oldz]=h;
            if(visit(t+1))return true;
            deck[h]=card;deck[tail]=oldtail;deck[z]=oldz;
            pos[card]=h;pos[oldtail]=tail;pos[oldz]=z;
            if(v<0){bind[card]=-1;owner[c]=-1;}
            if(stopped)break;
        }
        return false;
    }
};
int main(){
    int id;
    while(std::cin>>id){
        Search s;std::cin>>s.cap>>s.horizon;
        for(int &z:s.chart)std::cin>>z;
        s.owner.fill(-1);for(int j=0;j<83;j++){
            std::cin>>s.bind[j];if(s.bind[j]>=0)s.owner[s.bind[j]]=j;
        }
        std::iota(s.deck.begin(),s.deck.end(),0);s.pos=s.deck;
        s.ct.resize(s.horizon);for(int &c:s.ct)std::cin>>c;
        bool success=s.visit(0);
        std::cout<<id<<" "<<s.best<<" "<<s.calls<<" "<<s.stopped<<" "<<success<<"\n";
    }
}
