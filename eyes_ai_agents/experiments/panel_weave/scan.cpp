#include <array>
#include <cstdint>
#include <iostream>
#include <tuple>
#include <vector>

constexpr int P=83;

struct Hit {
    int width=P+1, route=0, chart=0;
    auto key() const {return std::tie(width,route,chart);}
};

int main() {
    int charts_n,routes_n;
    std::cin>>charts_n>>routes_n;
    std::vector<std::array<uint8_t,P*P>> transitions(charts_n);
    for (auto& table:transitions) {
        std::array<int,P> permutation;
        for (int& x:permutation) std::cin>>x;
        for (int x=0;x<P;++x) for (int y=0;y<P;++y) {
            table[x*P+y]=(permutation[y]-permutation[x]+P)%P;
        }
    }
    std::vector<std::vector<int>> routes(routes_n);
    for (auto& edges:routes) {
        int n,prev;
        std::cin>>n>>prev;
        edges.reserve(n-1);
        for (int i=1;i<n;++i) {
            int cur;
            std::cin>>cur;
            edges.push_back(prev*P+cur);
            prev=cur;
        }
    }
    constexpr int shards=32;
    std::array<Hit,shards> answers{};
    #pragma omp parallel for schedule(dynamic)
    for (int s=0;s<shards;++s) {
        auto& best=answers[s];
        for (int route=s;route<routes_n;route+=shards) {
            for (int chart=0;chart<charts_n;++chart) {
                int n=0;
                std::array<uint64_t,2> bit{};
                const auto& table=transitions[chart];
                for (int edge:routes[route]) {
                    const int code=table[edge];
                    const uint64_t mask=uint64_t(1)<<(code%64);
                    auto& found=bit[code/64];
                    n+=(found&mask)==0;
                    found|=mask;
                    if (n>=best.width) break;
                }
                if (n<best.width) best={n,route,chart};
            }
        }
    }
    Hit top;
    for (const auto& item:answers) if (item.key()<top.key()) top=item;
    std::cout<<top.width<<' '<<top.route<<' '<<top.chart<<'\n';
}
