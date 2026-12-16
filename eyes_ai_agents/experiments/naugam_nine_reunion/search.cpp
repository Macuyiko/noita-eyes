#include <algorithm>
#include <array>
#include <atomic>
#include <cmath>
#include <fstream>
#include <iostream>
#include <random>
#include <thread>
#include <vector>

using Deck = std::array<int,83>;
using Rows = std::vector<std::vector<int>>;
int wrap(int x) { return x >= 83 ? x-83 : x; }
int cost(const Deck& deck,const Rows& rows,bool different) {
    Deck initial;
    for(int j=0;j<83;j++) initial[deck[j]]=j;
    int loss=0, mismatches=0;
    std::array<int,13> reference;
    for(int i=0;i<(int)rows.size();i++) {
        Deck pos=initial,at=deck;
        int shift=0;
        for(int t=0;t<(int)rows[i].size();t++) {
            int x=rows[i][t],p=pos[x],h=wrap(p+shift),q=wrap(p+33);
            loss+=(h>=41);
            if(t>=37 && t<50 && i<2) {
                if(i==0) reference[t-37]=h;
                else mismatches+=(h!=reference[t-37]);
            }
            int y=at[q];
            at[p]=y; at[q]=x; pos[y]=p; pos[x]=q;
            shift=wrap(shift+8);
        }
    }
    return loss+(different ? (mismatches==0) : mismatches);
}
int main(int argc,char** argv) {
    std::ifstream in(argv[1]);
    Deck seed;
    for(int& x:seed) in>>x;
    Rows rows(9);
    for(auto& row:rows) {
        int len; in>>len; row.resize(len);
        for(int& x:row) in>>x;
    }
    if(!in) return 1;
    bool different=std::stoi(argv[2]);
    constexpr int workers=16,limit=1000000;
    std::array<Deck,workers> best;
    std::array<int,workers> score,count{};
    std::vector<std::thread> threads;
    std::atomic<bool> done(false);
    for(int w=0;w<workers;w++) threads.emplace_back([&,w]{
        std::mt19937 rng(1009000+w);
        std::uniform_real_distribution<double> real;
        best[w]=seed; score[w]=cost(seed,rows,different);
        Deck current=seed;
        int value=score[w];
        for(int t=0;t<limit && !done;t++) {
            if(t%10000==0) {current=best[w];value=score[w];}
            int a=rng()%83,b=rng()%82;
            if(b>=a) b++;
            std::swap(current[a],current[b]);
            int v=cost(current,rows,different);
            double temp=(0.06+0.16*(w%5))*(1.-(t%10000)/12000.);
            if(v<=value || real(rng)<std::exp((value-v)/temp)) value=v;
            else std::swap(current[a],current[b]);
            if(value<score[w]) {score[w]=value;best[w]=current;}
            count[w]++;
            if(!score[w]) done=true;
        }
    });
    for(auto& th:threads) th.join();
    int w=std::min_element(score.begin(),score.end())-score.begin();
    std::cout<<score[w]<<" "<<cost(seed,rows,different)<<" ";
    for(int x:best[w]) std::cout<<x<<" ";
    std::cout<<"\n"; for(int n:count) std::cout<<n<<" ";std::cout<<"\n";
}
