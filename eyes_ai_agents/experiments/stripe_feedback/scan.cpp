#include <algorithm>
#include <array>
#include <cstdint>
#include <iostream>
#include <tuple>
#include <vector>

constexpr int P=83, CORNER=P, MODES=6;
using Chart=std::array<int,P>;
using Triple=std::array<int,3>;

struct Key {
    int width=P+1, chart=0, mode=0, r=0, s=0;
    auto value() const {return std::tie(width,chart,mode,r,s);}
};

struct Set {
    uint64_t low=0, high=0;
    int size=0;
    void add(int i) {
        auto& part=i<64 ? low : high;
        uint64_t bit=uint64_t(1)<<(i%64);
        size+=(part&bit)==0;
        part|=bit;
    }
};

int diff(int a,int b) {
    const int d=a-b;
    return d<0 ? d+P : d;
}

using Modes=std::array<std::vector<Triple>,MODES>;

void fit(const Chart& q, int c, const Modes& modes, const std::vector<uint8_t>& rotate,
         Key& best) {
    std::array<std::vector<std::array<int,3>>,MODES> features;
    for (int m=0;m<MODES;++m) for (auto [current,upper,side]:modes[m]) {
        features[m].push_back({q[current],q[upper],side==CORNER ? 0 : q[side]});
    }
    for (int m=0;m<MODES;++m) {
        const auto& rows=features[m];
        std::vector<int> bases(rows.size());
        for (int r=1;r<P;++r) {
            for (size_t i=0;i<rows.size();++i) {
                const auto [a,b,d]=rows[i];
                bases[i] = rows[i][2]*P + diff(a,r*b%P);
            }
            for (int s=0;s<P;++s) {
                const auto* table=rotate.data()+s*P*P;
                Set codes;
                for (const int index:bases) {
                    codes.add(table[index]);
                    if (codes.size>=best.width) break;
                }
                if (codes.size<best.width) best={codes.size,c,m,r,s};
            }
        }
    }
}

int main() {
    int chart_count, cases;
    std::cin>>chart_count>>cases;
    std::vector<Chart> charts(chart_count);
    for (auto& chart:charts) for (int& rank:chart) std::cin>>rank;
    std::vector<Modes> input(cases);
    for (auto& item:input) for (auto& mode:item) {
        int count;
        std::cin>>count;
        mode.resize(count);
        for (auto& [current,upper,side]:mode) std::cin>>current>>upper>>side;
    }
    std::vector<uint8_t> rotate(P*P*P);
    for (int s=0;s<P;++s) for (int x=0;x<P;++x) for (int y=0;y<P;++y) {
        rotate[(s*P+x)*P+y]=diff(y,s*x%P);
    }
    std::vector<std::vector<Key>> best(chart_count,std::vector<Key>(cases));
    #pragma omp parallel for schedule(dynamic)
    for (int i=0;i<chart_count;++i) {
        for (int c=0;c<cases;++c) fit(charts[i],i,input[c],rotate,best[i][c]);
    }
    for (int c=0;c<cases;++c) {
        Key k;
        for (const auto& row:best) if (row[c].value()<k.value()) k=row[c];
        std::cout<<k.width<<' '<<k.chart<<' '<<k.mode<<' '<<k.r<<' '<<k.s<<'\n';
    }
}
