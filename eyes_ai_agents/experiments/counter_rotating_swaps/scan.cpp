#include <algorithm>
#include <array>
#include <cstdint>
#include <iostream>
#include <numeric>
#include <tuple>
#include <vector>

constexpr int P=83, N=9;
using Bits=unsigned __int128;
constexpr Bits ALL=(Bits(1)<<P)-1;
using Domains=std::array<Bits,P>;
using Families=std::array<std::array<Domains,2>,N>;
using Book=std::array<std::vector<int>,N>;

Bits bit(int i) {return Bits(1)<<i;}
int card(Bits x) {
    return __builtin_popcountll(uint64_t(x))+__builtin_popcountll(uint64_t(x>>64));
}
int first(Bits x) {
    return uint64_t(x) ? __builtin_ctzll(uint64_t(x)) : 64+__builtin_ctzll(uint64_t(x>>64));
}
int mod(int n) {return (n%P+P)%P;}
Bits rot(Bits x,int offset) {
    const int i=mod(offset);
    return i ? ((x<<i)|(x>>(P-i)))&ALL : x;
}

struct Design {int d,s,k,sign;};
struct Hit {bool geometry=false,leaves=false; int uniform=0,mixed=-1;};

bool matching(const Domains& domains) {
    std::array<int,P> labels,home;
    home.fill(-1);
    std::iota(labels.begin(),labels.end(),0);
    std::sort(labels.begin(),labels.end(),[&](int a,int b){return card(domains[a])<card(domains[b]);});
    auto augment=[&](auto&& add,int x,Bits& seen) -> bool {
        Bits choices=domains[x]&~seen;
        while (choices) {
            const int i=first(choices);
            seen|=bit(i);
            if (home[i]<0 || add(add,home[i],seen)) {
                home[i]=x;
                return true;
            }
            choices&=~seen;
        }
        return false;
    };
    for (int x:labels) {
        Bits seen=0;
        if (!augment(augment,x,seen)) return false;
    }
    return true;
}

bool intersect(Domains& a,const Domains& b) {
    for (int i=0;i<P;++i) if (!(a[i]&=b[i])) return false;
    return true;
}

Hit screen(const Book& book,const Design& key) {
    Hit result;
    const auto [d,s,k,sign]=key;
    const std::array<int,2> swaps{d,sign*d}, shifts{s,-s};
    const Bits heads=(Bits(1)<<k)-1;
    std::array<Bits,2> touched;
    for (int p=0;p<2;++p) {
        const Bits other=rot(heads,-shifts[p]);
        touched[p]=heads|rot(heads,swaps[p])|other|rot(other,swaps[1-p]);
    }
    Bits observed=0;
    std::array<Bits,N> label_mask{};
    for (int p=0;p<N;++p) for (int x:book[p]) label_mask[p]|=bit(x);
    for (Bits m:label_mask) observed|=m;
    if (card(touched[0]|touched[1])<card(observed)) return result;
    result.geometry=true;
    Families where;
    std::array<std::array<bool,2>,N> alive{};
    for (int p=0;p<N;++p) {
        for (int phase=0;phase<2;++phase) {
            if (card(label_mask[p])>card(touched[phase])) continue;
            auto& f=where[p][phase];
            f.fill(ALL);
            bool possible=true;
            Bits labels=label_mask[p];
            while (labels) {
                const int x=first(labels);
                labels&=labels-1;
                Bits path=ALL;
                for (int t=int(book[p].size())-1;t>=0&&path;--t) {
                    const int h=(t+phase)%2;
                    const Bits old=rot(path,-shifts[h]);
                    if (book[p][t]==x) path=heads&rot(old,-swaps[h]);
                    else path=old|rot(old&heads,swaps[h]);
                }
                f[x]=path&touched[phase];
                if (!f[x]) {possible=false;break;}
            }
            alive[p][phase]=possible;
        }
        if (!alive[p][0]&&!alive[p][1]) return result;
    }
    result.leaves=true;
    Domains empty;
    empty.fill(ALL);
    for (int phase=0;phase<2;++phase) {
        Domains root=empty;
        bool good=true;
        for (int p=0;p<N;++p) if (!alive[p][phase]||!intersect(root,where[p][phase])) {
            good=false;break;
        }
        if (good&&matching(root)) result.uniform|=1<<phase;
    }
    std::array<int,N> order;
    std::iota(order.begin(),order.end(),0);
    std::sort(order.begin(),order.end(),[&](int a,int b) {
        return std::tuple(alive[a][0]+alive[a][1],-card(label_mask[a]),a)<
               std::tuple(alive[b][0]+alive[b][1],-card(label_mask[b]),b);
    });
    auto assign=[&](auto&& next,int i,int mask,const Domains& state) -> bool {
        if (i==N) {
            if (!mask||mask==511||!matching(state)) return false;
            result.mixed=mask;
            return true;
        }
        const int p=order[i];
        for (int phase=0;phase<2;++phase) if (alive[p][phase]) {
            Domains child=state;
            if (intersect(child,where[p][phase]) && next(next,i+1,mask+(phase<<p),child)) return true;
        }
        return false;
    };
    assign(assign,0,0,empty);
    return result;
}

int main() {
    Book book;
    for (auto& row:book) {
        int size;
        std::cin>>size;
        row.resize(size);
        for (int& x:row) std::cin>>x;
    }
    std::vector<Design> keys;
    Design k;
    while (std::cin>>k.d>>k.s>>k.k>>k.sign) keys.push_back(k);
    std::vector<Hit> results(keys.size());
    #pragma omp parallel for schedule(dynamic)
    for (std::size_t i=0;i<keys.size();++i) results[i]=screen(book,keys[i]);
    for (const auto& h:results) std::cout<<h.geometry<<' '<<h.leaves<<' '<<h.uniform<<' '<<h.mixed<<'\n';
}
