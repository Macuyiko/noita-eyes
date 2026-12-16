#include <algorithm>
#include <array>
#include <cstdint>
#include <iostream>
#include <vector>

constexpr int P=83;
using Deck=std::array<uint8_t,P>;
using Word=std::vector<int>;

struct Root {
    Deck cards,positions;
};

struct Setting {int d,s,k;};

int modulo(int n) {
    if (n>=P) return n-P;
    if (n<0) return n+P;
    return n;
}

bool can_open(const Root& root,const Word& row,Setting k,int phase) {
    int x=root.positions[row[0]], y=root.positions[row[1]];
    if (x>=k.k) return false;
    if (phase) {k.s=-k.s;k.d=-k.d;}
    if (root.cards[modulo(x+k.d)]==row[1]) y=x;
    return modulo(y+k.s)<k.k;
}

bool literal(Deck current,const Word& ciphertext,Setting k,int phase) {
    int direction=phase?-1:1;
    for (int value:ciphertext) {
        auto end=current.begin()+k.k;
        const auto h=std::find(current.begin(),end,value);
        if (h==end) return false;
        const auto other=current.begin()+modulo(int(h-current.begin())+direction*k.d);
        std::iter_swap(h,other);
        if (k.s) std::rotate(current.begin(),current.begin()+modulo(-direction*k.s),current.end());
        direction=-direction;
    }
    return true;
}

int main() {
    int charts, rows;
    std::cin>>charts;
    std::vector<Root> roots;
    for (int i=0;i<charts;++i) {
        std::array<int,P> q;
        for (auto& x:q) std::cin>>x;
        for (int shift=0;shift<P;++shift) {
            Root plan;
            for (int i=0;i<P;++i) plan.cards[modulo(q[i]+shift)]=i;
            for (int i=0;i<P;++i) plan.positions[plan.cards[i]]=i;
            roots.push_back(plan);
        }
    }
    std::cin>>rows;
    std::vector<Word> book(rows);
    for (auto& row:book) {
        int n;
        std::cin>>n;
        row.resize(n);
        for (int& x:row) std::cin>>x;
    }
    std::vector<Setting> keys;
    Setting k;
    while (std::cin>>k.d>>k.s>>k.k) keys.push_back(k);
    struct Counts {uint64_t opening=0,full=0;};
    std::vector<Counts> totals(keys.size());
    #pragma omp parallel for schedule(dynamic)
    for (std::size_t j=0;j<keys.size();++j) for (const auto& root:roots) {
        const auto k=keys[j];
        bool open=true;
        for (const auto& row:book) if (!can_open(root,row,k,0)&&!can_open(root,row,k,1)) {
            open=false;break;
        }
        if (!open) continue;
        ++totals[j].opening;
        bool all=true;
        for (const auto& row:book) {
            if (!(can_open(root,row,k,0)&&literal(root.cards,row,k,0))
                && !(can_open(root,row,k,1)&&literal(root.cards,row,k,1))) {
                all=false;break;
            }
        }
        totals[j].full+=all;
    }
    for (const auto& result:totals) std::cout<<result.opening<<' '<<result.full<<'\n';
}
