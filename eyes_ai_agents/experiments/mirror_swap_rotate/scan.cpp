#include <algorithm>
#include <array>
#include <cstdint>
#include <iostream>
#include <vector>

using Mask = unsigned __int128;
constexpr int N = 83;
constexpr Mask all = (Mask(1) << N) - 1;
using Rows = std::array<std::vector<int>,9>;
using Domains = std::array<Mask,N>;

int mod(int i) { return (i+N)%N; }
Mask rotate(Mask x,int s) { return ((x<<s)&all)|(x>>(N-s)); }

uint64_t reverse64(uint64_t x) {
    x=((x>>1)&0x5555555555555555ULL)|((x&0x5555555555555555ULL)<<1);
    x=((x>>2)&0x3333333333333333ULL)|((x&0x3333333333333333ULL)<<2);
    x=((x>>4)&0x0f0f0f0f0f0f0f0fULL)|((x&0x0f0f0f0f0f0f0f0fULL)<<4);
    return __builtin_bswap64(x);
}

Mask reflect(Mask x, int offset) {
    Mask reversed=(Mask(reverse64(uint64_t(x)))<<64)|reverse64(uint64_t(x>>64));
    return rotate(reversed>>(128-N),mod(offset+1));
}

int low(Mask x) {
    uint64_t a=uint64_t(x);
    return a ? __builtin_ctzll(a) : 64+__builtin_ctzll(uint64_t(x>>64));
}

int size(Mask x) {
    return __builtin_popcountll(uint64_t(x))+__builtin_popcountll(uint64_t(x>>64));
}

bool match(const Domains& roots) {
    std::array<int,N> current, order;
    current.fill(-1);
    for (int i=0;i<N;++i) order[i]=i;
    std::sort(order.begin(),order.end(),[&](int a,int b){return size(roots[a])<size(roots[b]);});
    for (int label:order) {
        Mask seen=0;
        auto add=[&](auto&& recur,int c)->bool {
            while (Mask available=roots[c]&~seen) {
                int bit=low(available);
                seen|=Mask(1)<<bit;
                if (current[bit]==-1||recur(recur,current[bit])) {
                    current[bit]=c;
                    return true;
                }
            }
            return false;
        };
        if (!add(add,label)) return false;
    }
    return true;
}

struct Track {
    int panel, card;
    std::vector<int> occurrences;
};

std::vector<Track> tracks(const Rows& rows) {
    std::vector<Track> result;
    for (int p=0;p<9;++p) {
        for (int c=0;c<N;++c) {
            Track t{p,c,{}};
            for (int i=0;i<int(rows[p].size());++i) if (rows[p][i]==c) t.occurrences.push_back(i);
            if (!t.occurrences.empty()) result.push_back(t);
        }
    }
    std::stable_sort(result.begin(),result.end(),[](auto& a,auto& b){
        return a.occurrences.size()>b.occurrences.size();
    });
    return result;
}

int evaluate(const std::vector<Track>& data, int a, int s, int k) {
    const Mask read=(Mask(1)<<k)-1;
    const int offset=mod(a+s);
    int fixed=mod(42*a % N);
    Mask passive=reflect(read,a)&~(Mask(1)<<fixed);
    Domains shared;
    shared.fill(all);
    int first_empty=0;
    for (const auto& t:data) {
        auto& o=t.occurrences;
        Mask allowable=read;
        int i=int(o.size())-2;
        for (int tick=o.back()-1;tick>=0;--tick) {
            bool emitted=i>=0&&o[i]==tick;
            if (!emitted&&allowable==all) continue;
            Mask hit=reflect(allowable,offset);
            if (emitted) {
                allowable=hit&read;
                --i;
            } else {
                allowable=rotate(allowable,N-s)|(hit&passive);
            }
            if (!allowable) return 0;
        }
        if (!(shared[t.card]&=allowable)) first_empty=1;
    }
    if (first_empty) return 1;
    return match(shared) ? 3 : 2;
}

int main() {
    Rows rows;
    for (auto& row:rows) {
        int n;
        std::cin>>n;
        row.resize(n);
        for (int& c:row) std::cin>>c;
    }
    int query;
    std::cin>>query;
    auto data=tracks(rows);
    if (query==-1) {
        int a,s,k;
        std::cin>>a>>s>>k;
        std::cout<<evaluate(data,a,s,k)<<'\n';
        return 0;
    }
    std::array<std::array<int,N>,N> result, widths;
    #pragma omp parallel for schedule(dynamic)
    for (int s=1;s<N;++s) {
        for (int a=0;a<N;++a) {
            int maximal=(mod(a+s)+1)/2;
            int width=query ? query : maximal;
            widths[s][a]=width;
            result[s][a]=width<3||width>maximal ? -1 : evaluate(data,a,s,width);
        }
    }
    for (int s=1;s<N;++s) for (int a=0;a<N;++a)
        if (result[s][a]>=0) std::cout<<a<<' '<<s<<' '<<widths[s][a]<<' '<<result[s][a]<<'\n';
}
