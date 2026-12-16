#include <array>
#include <bitset>
#include <iostream>
#include <vector>

constexpr int P=83,N=9;
using Mask=std::bitset<P>;
using Chart=std::array<Mask,P>;
using Panels=std::array<std::vector<int>,N>;

struct Entry {int d,s,k,sign,g,panels,common,mixed;};

Mask shift(const Mask& a,int d) {
    d=(d%P+P)%P;
    return (a<<d)|(a>>(P-d));
}

bool assignment(const Chart& choices) {
    std::array<int,P> slots;
    slots.fill(-1);
    auto place=[&](auto&& visit,int x,Mask& seen) -> bool {
        for (int j=0;j<P;++j) if (choices[x][j]&&!seen[j]) {
            seen.set(j);
            if (slots[j]<0||visit(visit,slots[j],seen)) {
                slots[j]=x;
                return true;
            }
        }
        return false;
    };
    for (int c=0;c<P;++c) {
        Mask seen;
        if (!place(place,c,seen)) return false;
    }
    return true;
}

bool verify(const Panels& book,const Entry& ref) {
    Mask head;
    for (int i=0;i<ref.k;++i) head.set(i);
    std::array<int,2> delta{ref.d,ref.d*ref.sign};
    std::array<std::array<Mask,2>,2> fixed_heads{};
    std::array<Mask,2> support{};
    Mask all;
    all.set();
    for (int phase=0;phase<2;++phase) {
        fixed_heads[phase][phase]=head;
        fixed_heads[phase][1-phase]=shift(head,phase==0?-ref.s:ref.s);
        for (int j=0;j<2;++j) {
            const auto& a=fixed_heads[phase][j];
            support[phase]|=a|shift(a,delta[j]);
        }
    }
    if (bool(ref.g)!=((support[0]|support[1])==all)) return false;
    if (!ref.g) return !ref.panels&&!ref.common&&ref.mixed<0;
    std::array<std::array<Chart,2>,N> domains;
    for (int panel=0;panel<N;++panel) {
        const auto& row=book[panel];
        Mask seen;
        for (int x:row) seen.set(x);
        for (int start=0;start<2;++start) {
            for (int x=0;x<P;++x) {
                Mask next=all;
                if (seen.count()>support[start].count()) {
                    domains[panel][start][x]={};
                    continue;
                }
                if (seen[x]) {
                    for (int t=int(row.size())-1;t>=0;--t) {
                        const int phase=(t+start)&1;
                        auto allowed=fixed_heads[start][phase];
                        if (row[t]==x) {
                            const auto back=shift(next,-delta[phase]);
                            next=back&allowed;
                        } else {
                            auto choices=allowed&next;
                            next|=shift(choices,delta[phase]);
                        }
                    }
                    next&=support[start];
                }
                domains[panel][start][x]=next;
            }
        }
        auto live=[](const Chart& d) {
            for (const auto& m:d) if (m.none()) return false;
            return true;
        };
        if (!live(domains[panel][0])&&!live(domains[panel][1])) {
            return !ref.panels&&!ref.common&&ref.mixed<0;
        }
    }
    if (!ref.panels) return false;
    auto compatible=[&](int pattern) {
        Chart intersection;
        for (int x=0;x<P;++x) {
            Mask slots=all;
            for (int i=0;i<N&&slots.any();++i) slots&=domains[i][(pattern>>i)&1][x];
            intersection[x]=slots;
            if (slots.none()) return false;
        }
        return assignment(intersection);
    };
    if ((int(compatible(0))+2*int(compatible(511)))!=ref.common) return false;
    if (ref.mixed>=0) {
        return ref.mixed>0&&ref.mixed<511&&compatible(ref.mixed);
    }
    for (int mask=1;mask<511;++mask) if (compatible(mask)) return false;
    return true;
}

int main() {
    Panels rows;
    for (auto& row:rows) {
        int n;
        std::cin>>n;
        row.resize(n);
        for (int& x:row) std::cin>>x;
    }
    Entry actual;
    std::vector<Entry> cases;
    while (std::cin>>actual.d>>actual.s>>actual.k>>actual.sign>>actual.g>>actual.panels
                  >>actual.common>>actual.mixed) cases.push_back(actual);
    int failures=0;
    #pragma omp parallel for schedule(dynamic) reduction(+:failures)
    for (std::size_t i=0;i<cases.size();++i) {
        if (!verify(rows,cases[i])) ++failures;
    }
    std::cout<<cases.size()<<' '<<failures<<'\n';
}
