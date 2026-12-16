#include <algorithm>
#include <array>
#include <iostream>
#include <vector>

constexpr int P=83;
using Map=std::array<int,P>;
using Word=std::vector<int>;

int step(int position,int direction) {
    const int next=position+direction;
    return next==P ? 0 : next<0 ? P-1 : next;
}

bool fits(const Word& row,const Map& update) {
    Map expected,initial;
    expected.fill(-1);
    initial.fill(-1);
    int pos=0,dir=1;
    for (int t=0;t<int(row.size());++t) {
        if (t>0) {
            if (t>1 && update[row[t-2]]==row[t]) dir=-dir;
            pos=step(pos,dir);
        }
        const int x=row[t];
        if (expected[pos]==-1) initial[pos]=x;
        else if (expected[pos]!=x) return false;
        expected[pos]=update[x];
    }
    // The other neighbor must emit a different value. For any never-visited
    // position, constrain its unknown initial value instead of guessing it.
    std::array<std::array<bool,P>,P> forbidden{};
    std::array<int,P> blocked{};
    pos=0;
    dir=1;
    for (int t=1;t<int(row.size());++t) {
        if (t>1 && update[row[t-2]]==row[t]) dir=-dir;
        const int other=step(pos,-dir), x=row[t];
        if (initial[other]==x) return false;
        if (initial[other]==-1&&!forbidden[other][x]) {
            forbidden[other][x]=true;
            if (++blocked[other]==P) return false;
        }
        initial[pos]=update[row[t-1]];
        pos=step(pos,dir);
    }
    return true;
}

int main() {
    int charts_n,cases_n;
    std::cin>>charts_n>>cases_n;
    std::vector<Map> charts(charts_n);
    for (auto& chart:charts) for (int& rank:chart) std::cin>>rank;
    std::vector<std::vector<Word>> cases(cases_n);
    for (auto& block:cases) {
        int n;
        std::cin>>n;
        block.resize(n);
        for (auto& row:block) {
            int length;
            std::cin>>length;
            row.resize(length);
            for (int& x:row) std::cin>>x;
        }
    }
    using Key=std::array<int,3>;
    std::vector<std::vector<std::vector<Key>>> results(charts_n);
    #pragma omp parallel for schedule(dynamic)
    for (int q=0;q<charts_n;++q) {
        auto& output=results[q];
        output.resize(cases_n);
        const auto& chart=charts[q];
        Map inverse;
        for (int x=0;x<P;++x) inverse[chart[x]]=x;
        for (int a=1;a<P;++a) for (int b=0;b<P;++b) {
            Map update;
            for (int x=0;x<P;++x) update[x]=inverse[(a*chart[x]+b)%P];
            for (int i=0;i<cases_n;++i) {
                const auto& words=cases[i];
                if (std::all_of(words.begin(),words.end(),[&](const auto& word){
                    return fits(word,update);
                })) output[i].push_back({q,a,b});
            }
        }
    }
    for (int i=0;i<cases_n;++i) {
        std::size_t count=0;
        for (const auto& by_chart:results) count+=by_chart[i].size();
        std::cout<<count;
        for (const auto& by_chart:results) for (auto [a,b,c]:by_chart[i]) std::cout<<' '<<a<<' '<<b<<' '<<c;
        std::cout<<'\n';
    }
}
