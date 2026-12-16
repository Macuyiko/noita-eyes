#include <algorithm>
#include <array>
#include <fstream>
#include <iostream>
#include <numeric>
#include <random>
#include <set>
#include <vector>
using namespace std;
using Mask=__uint128_t; constexpr int N=83; using Deck=array<int,N>;
constexpr Mask ALL=(Mask(1)<<N)-1;
Mask bit(int i){return Mask(1)<<i;}
int low(Mask v){return (uint64_t)v?__builtin_ctzll((uint64_t)v):64+__builtin_ctzll((uint64_t)(v>>64));}
int size(Mask v){return __builtin_popcountll((uint64_t)v)+__builtin_popcountll((uint64_t)(v>>64));}
struct Assignment{
    array<Mask,N> domain;Deck owner;Mask visited;
    bool bind(int c){Mask m=domain[c]&~visited;
        while(m){int s=low(m);visited|=bit(s);if(owner[s]<0||bind(owner[s])){owner[s]=c;return true;}m&=~visited;}return false;}
};
int main(int argc,char** argv){
    ifstream in(argv[1]);ofstream out(argv[2]);mt19937 rng(118861);int e[66],w[34],e4[19];for(int& v:e)in>>v;for(int& v:w)in>>v;for(int& v:e4)in>>v;if(!in)return 2;
    Deck partner,extra;partner.fill(-1);extra.fill(-1);Mask used=0;for(int i=0;i<33;i++){if((partner[e[i]]!=-1 && partner[e[i]]!=w[i])|| (partner[e[i]]==-1 && (used&bit(w[i]))))return 3;partner[e[i]]=w[i];used|=bit(w[i]);}
    for(int i=0;i<19;i++){int c=e[14+i];if(extra[c]!=-1 && extra[c]!=e4[i])return 4;extra[c]=e4[i];}
    set<int> labels(e,e+66),query(e+33,e+66);vector<int> cards(labels.begin(),labels.end());Deck G,I;iota(I.begin(),I.end(),0);for(int i=0;i<N;i++)G[i]=i<=41?82-2*i:2*i-83;
    Mask support[2][N]{},upper[N]{};for(int c:query){upper[c]=ALL;if(partner[c]>=0)upper[c]&=~bit(partner[c]);if(c==e[33])upper[c]&=~bit(w[33]);}
    int tried=0,matched=0,witness=0; const int rates[]={1,3,5,8,12,16};
    for(;tried<500000;tried++){
        int rate=rates[tried%6];Assignment M;M.domain.fill(ALL);Deck frame=I,seam;array<int,66> z{};bool feasible=true;int r=0;
        for(int t=0;t<66;t++){
            if(t==33)for(int i=0;i<N;i++)seam[i]=frame[(i+r)%N];
            int c=e[t];z[t]=int(rng()%100)<rate;Mask valid=0;
            if(z[t])valid=bit(frame[r]);else for(int h=1;h<37;h++)valid|=bit(frame[(r+h)%N]);
            if(!(M.domain[c]&=valid)){feasible=false;break;}
            if(z[t]){Deck next;for(int i=0;i<N;i++)next[i]=frame[(r+G[i])%N];frame=next;r=0;}else r=(r+37)%N;
        }if(!feasible)continue;
        // Random slot coordinate cut and direction affect matching preference,
        // not feasibility. Undo relabeling before physical replay.
        int cut=rng()%83;bool reverse=rng()%2;for(int c:cards){Mask u=M.domain[c],v=0;while(u){int i=low(u);u&=u-1;v|=bit((cut+(reverse?83-i:i))%83);}M.domain[c]=v;}
        shuffle(cards.begin(),cards.end(),rng);stable_sort(cards.begin(),cards.end(),[&](int a,int b){return size(M.domain[a])<size(M.domain[b]);});M.owner.fill(-1);
        for(int c:cards){M.visited=0;if(!M.bind(c)){feasible=false;break;}}if(!feasible)continue;matched++;
        Deck orig,seamDeck,pos,old;old.fill(-1);for(int i=0;i<N;i++)orig[i]=M.owner[(cut+(reverse?83-i:i))%83];vector<int> spare;for(int i=0;i<N;i++)if(!labels.count(i))spare.push_back(i);shuffle(spare.begin(),spare.end(),rng);
        for(int& v:orig)if(v<0){v=spare.back();spare.pop_back();}
        for(int i=0;i<N;i++){int c=seamDeck[i]=orig[seam[i]];pos[c]=i;old[i]=partner[c];}
        bool saved=false;for(int j=0;j<37;j++){
            int mode=(j==0);if(old[j]!=w[33] && (old[j]!=-1 || (used&bit(w[33]))))continue;
            Mask free=ALL&~(used|bit(w[33]));for(int c:query){int s=mode?G[pos[c]]:(pos[c]+37)%N;Mask v=s==j?bit(w[33]):old[s]<0?free:bit(old[s]);
                if(v&~upper[c])return 5;Mask fresh=v&~support[mode][c];if(!fresh)continue;support[mode][c]|=v;
                if(!saved){out<<"D "<<++witness<<' ';for(int k:z)out<<k;for(int k:seamDeck)out<<' '<<k;out<<'\n';saved=true;}
                out<<"Q "<<j<<' '<<c;while(fresh){out<<' '<<low(fresh);fresh&=fresh-1;}out<<'\n';
            }
        }
        bool done=true;for(int c:query)if((support[0][c]|support[1][c])!=upper[c])done=false;if(done){tried++;break;}
    }out<<"END "<<tried<<' '<<matched<<' '<<witness<<'\n';
}
