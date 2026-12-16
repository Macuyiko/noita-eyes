#include <array>
#include <cstdint>
#include <iostream>
#include <vector>

constexpr int N=83, PANELS=9;
using Deck=std::array<uint8_t,N>;
using Word=std::vector<int>;
using Book=std::array<Word,PANELS>;

struct Root {Deck locations,contents;};
struct Setting {int d,s,k;};

int wrap(int value) {
    if (value>=N) return value-N;
    if (value<0) return value+N;
    return value;
}

bool opening(const Root& root,const Word& row,const Setting& key,int phase) {
    const int a=root.locations[row[0]], b=root.locations[row[1]];
    if (a>=key.k) return false;
    const int d=phase?-key.d:key.d, s=phase?-key.s:key.s;
    const int other=wrap(a+d);
    return wrap((b==other?a:b)+s)<key.k;
}

bool replay(const Root& root,const Word& row,const Setting& key,int phase) {
    auto [where,contents]=root;
    int rotation=0, f=phase;
    for (int eye:row) {
        const int head=where[eye];
        if (wrap(head+rotation)>=key.k) return false;
        const int j=wrap(head+(f?-key.d:key.d));
        int other=contents[j];
        where[eye]=j;
        where[other]=head;
        contents[head]=other;
        contents[j]=eye;
        rotation=wrap(rotation+(f?-key.s:key.s));
        f^=1;
    }
    return true;
}

int main() {
    int n;
    std::cin>>n;
    std::vector<Root> roots;
    for (int i=0;i<n;++i) {
        std::array<int,N> chart;
        for (int& v:chart) std::cin>>v;
        for (int cut=0;cut<N;++cut) {
            Root root;
            for (int x=0;x<N;++x) {
                const int slot=wrap(chart[x]+cut);
                root.locations[x]=slot;
                root.contents[slot]=x;
            }
            roots.push_back(root);
        }
    }
    int rows;
    std::cin>>rows;
    std::vector<Word> book(rows);
    for (auto& row:book) {
        int size;
        std::cin>>size;
        row.resize(size);
        for (int& x:row) std::cin>>x;
    }
    std::vector<Setting> keys;
    Setting settings;
    while (std::cin>>settings.d>>settings.s>>settings.k) keys.push_back(settings);
    struct Hit {std::uint64_t opening=0;std::vector<std::array<int,2>> full;};
    std::vector<Hit> results(keys.size());
    #pragma omp parallel for schedule(dynamic)
    for (std::size_t k=0;k<keys.size();++k) {
        auto& out=results[k];
        for (std::size_t r=0;r<roots.size();++r) {
            const auto& root=roots[r];
            const auto& key=keys[k];
            std::array<int,PANELS> possible{};
            bool open=true;
            for (int p=0;p<rows;++p) {
                if (opening(root,book[p],key,0)) possible[p]|=1;
                if (opening(root,book[p],key,1)) possible[p]|=2;
                if (!possible[p]) {open=false;break;}
            }
            if (!open) continue;
            ++out.opening;
            bool full=true;
            for (int p=0;p<rows;++p) {
                int options=0;
                for (int f=0;f<2;++f) if ((possible[p]&(1<<f))&&replay(root,book[p],key,f)) options|=1<<f;
                if (!options) {full=false;break;}
                possible[p]=options;
            }
            if (!full) continue;
            int phases=0;
            for (int p=0;p<rows;++p) phases|=possible[p]<<(2*p);
            out.full.push_back({int(r),phases});
        }
    }
    for (const auto& h:results) {
        std::cout<<h.opening;
        for (auto [i,mask]:h.full) std::cout<<' '<<i<<' '<<mask;
        std::cout<<'\n';
    }
}
