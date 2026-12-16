#include <array>
#include <bitset>
#include <iostream>
#include <vector>

constexpr int P=83;
using Table=std::array<int,P>;
using Word=std::vector<int>;

bool route(const Word& sequence,const Table& update) {
    std::vector<int> site{0};
    bool moving_right=true;
    Table previous;
    previous.fill(-1);
    previous[0]=0;
    Table state;
    state.fill(-1);
    state[0]=sequence[0];
    for (int i=1;i<int(sequence.size());++i) {
        if (i>1&&sequence[i]==update[sequence[i-2]]) moving_right=!moving_right;
        const int next=(site.back()+P+(moving_right?1:-1))%P;
        const int prior=previous[next];
        if (prior<0) state[next]=sequence[i];
        else if (update[sequence[prior]]!=sequence[i]) return false;
        previous[next]=i;
        site.push_back(next);
    }
    std::array<std::bitset<P>,P> exclusions;
    for (int i=1;i<int(sequence.size());++i) {
        const int last=site[i-1], unchosen=(2*last-site[i]+P)%P;
        if (state[unchosen]==sequence[i]) return false;
        if (state[unchosen]<0) {
            exclusions[unchosen].set(sequence[i]);
            if (exclusions[unchosen].all()) return false;
        }
        state[last]=update[sequence[i-1]];
    }
    return true;
}

int main() {
    int n,c;
    std::cin>>n>>c;
    std::vector<Table> charts(n);
    for (auto& q:charts) for (int& x:q) std::cin>>x;
    std::vector<std::vector<Word>> cases(c);
    for (auto& instance:cases) {
        int size;
        std::cin>>size;
        instance.resize(size);
        for (auto& sequence:instance) {
            std::cin>>size;
            sequence.resize(size);
            for (int& x:sequence) std::cin>>x;
        }
    }
    for (const auto& instance:cases) {
        long total=0;
        #pragma omp parallel for schedule(dynamic) reduction(+:total)
        for (int i=0;i<n;++i) {
            Table reverse;
            for (int j=0;j<P;++j) reverse[charts[i][j]]=j;
            for (int b=0;b<P;++b) for (int a=1;a<P;++a) {
                Table update;
                for (int j=0;j<P;++j) update[reverse[j]]=reverse[(a*j+b)%P];
                bool compatible=true;
                for (const auto& sequence:instance) {
                    if (!route(sequence,update)) {
                        compatible=false;
                        break;
                    }
                }
                if (compatible) ++total;
            }
        }
        std::cout<<total<<'\n';
    }
}
