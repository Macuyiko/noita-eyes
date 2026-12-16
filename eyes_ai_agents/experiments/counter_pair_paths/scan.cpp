#include <array>
#include <cstdint>
#include <iostream>
#include <map>
#include <vector>

constexpr int P=83,D=33,S=8,K=41,PAIR_COUNT=P*(P-1)/2;
using Bits=unsigned __int128;
constexpr Bits ALL=(Bits(1)<<P)-1;
using Marks=std::array<Bits,P>;

Bits bit(int i) {return Bits(1)<<i;}
int count(Bits b) {
    return __builtin_popcountll(uint64_t(b))+__builtin_popcountll(uint64_t(b>>64));
}
int low(Bits b) {
    return uint64_t(b) ? __builtin_ctzll(uint64_t(b)) : 64+__builtin_ctzll(uint64_t(b>>64));
}
Bits translate(Bits b,int sigma) {return sigma>0 ? (b<<1)&ALL : b>>1;}
int mod(int value) {return (value%P+P)%P;}

struct Node {
    int depth;
    std::map<int,int> next;
};

std::array<Bits,2> legal() {
    Bits used=0;
    for (int h=0;h<K;++h) used|=bit(h)|bit(mod(h-S-D));
    int tail=low(ALL^used);
    std::array<int,P> position{};
    for (int k=0;k<P;++k) position[mod(tail+(k+1)*D)]=k;
    std::array<Bits,2> result{};
    for (int h=0;h<K;++h) {
        result[0]|=bit(position[h]);
        result[1]|=bit(position[mod(h-S)]);
    }
    return result;
}

Marks alone(const std::vector<Node>& nodes,const std::array<Bits,2>& heads) {
    std::vector<Marks> positions(nodes.size());
    for (auto i=nodes.size();i>0;) {
        --i;
        auto& result=positions[i];
        result.fill(ALL);
        const auto& node=nodes[i];
        const int phase=node.depth%2,sign=phase?-1:1;
        for (auto [eye,j]:node.next) for (int x=0;x<P;++x) {
            const Bits next=positions[j][x];
            result[x]&=x==eye ? heads[phase]&translate(next,-sign)
                              : next|translate(next&heads[phase],sign);
        }
    }
    return positions[0];
}

Marks pair_root(const std::vector<Node>& nodes,const std::array<Bits,2>& heads,int x,int y) {
    std::vector<Marks> positions(nodes.size());
    for (auto i=nodes.size();i>0;) {
        --i;
        const auto& node=nodes[i];
        const int phase=node.depth%2,sign=phase?-1:1;
        const Bits read=heads[phase];
        auto& result=positions[i];
        for (int r=0;r<P;++r) result[r]=ALL^bit(r);
        for (auto [eye,j]:node.next) {
            const auto& after=positions[j];
            for (int r=0;r<P;++r) {
                Bits before=0;
                if (eye==x) {
                    if (read&bit(r)) {
                        const int to=r+sign;
                        before=after[to]&~bit(to);
                        if (after[to]&bit(r)) before|=bit(to);
                    }
                } else {
                    const int from=r-sign;
                    const bool passive=from>=0&&from<P&&(read&bit(from));
                    if (eye==y) {
                        before=translate(after[r],-sign)&read;
                        if (passive&&(after[from]&bit(r))) before|=bit(from);
                    } else {
                        before=after[r]|translate(after[r]&read,sign);
                        if (passive) before|=after[from];
                    }
                }
                result[r]&=before;
            }
        }
    }
    return positions[0];
}

int main() {
    int p;
    std::cin>>p;
    std::vector<Node> nodes{{0,{}}};
    for (int panel=0;panel<p;++panel) {
        int n,k=0;
        std::cin>>n;
        for (int i=0;i<n;++i) {
            int x;
            std::cin>>x;
            auto it=nodes[k].next.find(x);
            if (it==nodes[k].next.end()) {
                int depth=nodes[k].depth+1;
                nodes[k].next.emplace(x,int(nodes.size()));
                k=nodes.size();
                nodes.push_back({depth,{}});
            } else k=it->second;
        }
    }
    const auto heads=legal();
    const auto singles=alone(nodes,heads);
    std::vector<std::array<int,2>> order;
    for (int x=0;x<P;++x) for (int y=x+1;y<P;++y) order.push_back({x,y});
    std::vector<Marks> relations(PAIR_COUNT);
    #pragma omp parallel for schedule(dynamic)
    for (int i=0;i<PAIR_COUNT;++i) {
        auto [x,y]=order[i];
        relations[i]=pair_root(nodes,heads,x,y);
    }
    auto support=singles;
    int shared=0,empty_pairs=0;
    uint64_t independent=0, exact=0;
    for (int idx=0;idx<PAIR_COUNT;++idx) {
        auto [x,y]=order[idx];
        const auto& table=relations[idx];
        uint64_t valid=0;
        for (Bits open=singles[x];open;open&=open-1) {
            const int p=low(open);
            independent+=count(singles[y]&~bit(p));
            valid+=count(table[p]&singles[y]);
        }
        exact+=valid;
        if (!valid) ++empty_pairs;
    }
    bool changed=true;
    int passes=0;
    while (changed) {
        changed=false;
        ++passes;
        for (int idx=0;idx<PAIR_COUNT;++idx) {
            auto [x,y]=order[idx];
            Bits for_x=0,for_y=0;
            for (Bits open=support[x];open;open&=open-1) {
                int r=low(open);
                const Bits choices=relations[idx][r]&support[y];
                if (choices) for_x|=bit(r);
                for_y|=choices;
            }
            if (support[x]!=for_x||support[y]!=for_y) changed=true;
            support[x]=for_x;
            support[y]=for_y;
        }
    }
    int naked=0;
    for (int x=0;x<P;++x) {
        naked+=count(singles[x]);
        shared+=count(support[x]);
    }
    std::cout<<nodes.size()<<' '<<independent<<' '<<exact<<' '<<empty_pairs<<' '<<naked<<' '<<shared<<' '<<passes<<'\n';
    for (int i=0;i<P;++i) std::cout<<uint64_t(support[i])<<' '<<uint64_t(support[i]>>64)<<'\n';
    for (int idx : {0,40,300,1800,PAIR_COUNT-1}) {
        const auto [x,y]=order[idx];
        std::cout<<x<<' '<<y;
        for (const auto b:relations[idx]) std::cout<<' '<<uint64_t(b)<<' '<<uint64_t(b>>64);
        std::cout<<'\n';
    }
}
