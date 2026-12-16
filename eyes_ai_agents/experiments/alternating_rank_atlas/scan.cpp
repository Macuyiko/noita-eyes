#include <algorithm>
#include <array>
#include <cstdint>
#include <iostream>
#include <tuple>
#include <utility>
#include <vector>

constexpr int P=83, PANELS=9;

struct Set {
    uint64_t left=0, right=0;
    void add(int v) {
        if (v<64) left|=uint64_t(1)<<v;
        else right|=uint64_t(1)<<(v-64);
    }
    bool has(int v) const {
        return v<64 ? ((left>>v)&1) : ((right>>(v-64))&1);
    }
    int size() const {return __builtin_popcountll(left)+__builtin_popcountll(right);}
    Set join(Set b) const {return {left|b.left,right|b.right};}
};

using Chart=std::array<int,P>;
using Edges=std::vector<std::pair<int,int>>;
using Corpus=std::array<std::array<Edges,2>,PANELS>;

struct Winner {
    int width=P+1, a=0, b=0, r=0, parity=0;
    int64_t passing=0;
    auto value() const {return std::tie(width,a,b,r,parity);}
};

struct Choice {
    std::array<Set,2> members{};
    std::array<bool,2> valid{};
};

void minimize(const std::array<Choice,PANELS>& choice, int i, Set used,
              int parity, Winner& result) {
    const int n=used.size();
    if (n>result.width) return;
    if (i==PANELS) {
        if (std::tie(n,parity)<std::tie(result.width,result.parity)) {
            result.width=n;
            result.parity=parity;
        }
        return;
    }
    for (int j=0;j<2;++j) if (choice[i].valid[j]) {
        minimize(choice,i+1,used.join(choice[i].members[j]),parity+(j<<i),result);
    }
}

int difference(int a, int b) {
    int d=a-b;
    return d>=0 ? d : d+P;
}

void screen(const Corpus& corpus, const Chart& output, const Chart& source, Set forbidden,
            int a,int b,int r, Winner& best) {
    std::array<Choice,PANELS> choice;
    for (int i=0;i<PANELS;++i) {
        for (int parity=0;parity<(i==0?1:2);++parity) {
            Set seen;
            bool good=true;
            for (const auto [x,y]:corpus[i][parity]) {
                const int u=difference(output[y],source[x]);
                if (forbidden.has(u)) {
                    good=false;
                    break;
                }
                seen.add(u);
            }
            if (good) {
                choice[i].members[parity]=seen;
                choice[i].valid[parity]=true;
            }
        }
        if (!choice[i].valid[0]&&!choice[i].valid[1]) return;
    }
    ++best.passing;
    Winner candidate{best.width,a,b,r,1<<PANELS,0};
    minimize(choice,0,{},0,candidate);
    if (candidate.value()<best.value()) {
        const auto total=best.passing;
        best=candidate;
        best.passing=total;
    }
}

int main() {
    int chart_count,batch;
    std::cin>>chart_count>>batch;
    std::vector<Chart> charts(chart_count);
    for (auto& chart:charts) for (auto& v:chart) std::cin>>v;
    std::vector<Corpus> cases(batch);
    for (auto& corpus:cases) for (auto& panel:corpus) for (auto& parity:panel) {
        int sz;
        std::cin>>sz;
        parity.resize(sz);
        for (auto& [x,y]:parity) std::cin>>x>>y;
    }
    std::vector<Chart> scaled(chart_count*(P-1));
    for (int b=0;b<chart_count;++b) for (int r=1;r<P;++r) {
        for (int x=0;x<P;++x) scaled[b*(P-1)+r-1][x]=r*charts[b][x]%P;
    }
    std::vector<std::vector<Winner>> by_output(chart_count,std::vector<Winner>(batch));
    #pragma omp parallel for schedule(dynamic)
    for (int a=0;a<chart_count;++a) {
        const auto& output=charts[a];
        auto& bounds=by_output[a];
        for (int b=0;b<chart_count;++b) for (int r=1;r<P;++r) {
            const auto& source=scaled[b*(P-1)+r-1];
            Set forbidden;
            for (int x=0;x<P;++x) forbidden.add(difference(output[x],source[x]));
            for (int i=0;i<batch;++i) screen(cases[i],output,source,forbidden,a,b,r,bounds[i]);
        }
    }
    for (int i=0;i<batch;++i) {
        Winner best;
        int64_t count=0;
        for (const auto& row:by_output) {
            count+=row[i].passing;
            if (row[i].value()<best.value()) best=row[i];
        }
        std::cout<<best.width<<' '<<best.a<<' '<<best.b<<' '<<best.r<<' '
                 <<best.parity<<' '<<count<<'\n';
    }
}
