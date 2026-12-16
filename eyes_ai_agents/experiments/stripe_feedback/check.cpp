#include <array>
#include <bitset>
#include <cstdint>
#include <iostream>
#include <vector>

constexpr int P=83;
using Chart=std::array<unsigned char,P+1>;
using Triple=std::array<int,3>;

struct Case {
    int minimum;
    std::array<std::vector<Triple>,6> triples;
};

int main() {
    int nk, nc;
    std::cin>>nk>>nc;
    std::vector<Chart> charts(nk);
    for (auto& q:charts) for (int i=0;i<P;++i) {
        unsigned n;
        std::cin>>n;
        q[i]=n;
    }
    std::vector<Case> input(nc);
    for (auto& instance:input) {
        std::cin>>instance.minimum;
        for (auto& triples:instance.triples) {
            int size;
            std::cin>>size;
            triples.resize(size);
            for (auto& row:triples) for (int& x:row) std::cin>>x;
        }
    }
    std::array<std::array<unsigned char,P>,P> negative;
    for (int a=0;a<P;++a) for (int x=0;x<P;++x) negative[a][x]=(P-a*x%P)%P;
    for (const auto& instance:input) {
        int64_t failures=0;
        int last=0;
        #pragma omp parallel for schedule(dynamic) reduction(+:failures) reduction(max:last)
        for (int ci=0;ci<nk;++ci) {
            const auto& q=charts[ci];
            for (const auto& triples:instance.triples) {
                std::vector<Triple> ranks;
                for (const auto& x:triples) ranks.push_back({q[x[0]],q[x[1]],q[x[2]]});
                for (int s=0;s<P;++s) for (int r=1;r<P;++r) {
                    std::bitset<P> seen;
                    int counted=0, cursor=0;
                    for (const auto& x:ranks) {
                        int value=(x[0]+negative[s][x[2]]+negative[r][x[1]])%P;
                        ++cursor;
                        if (!seen[value]) {
                            seen.set(value);
                            if (++counted==instance.minimum) break;
                        }
                    }
                    if (counted<instance.minimum) ++failures;
                    if (cursor>last) last=cursor;
                }
            }
        }
        std::cout<<failures<<' '<<last<<'\n';
    }
}
