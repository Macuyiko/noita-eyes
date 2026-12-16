#define main standalone_scan
#include "scan.cpp"
#undef main
#include <atomic>

using Order=std::array<int,N>;

struct Params {
    Order position, deck;
};

Params order(const Order& hits) {
    Params c;
    c.position=hits;
    for (int i=0;i<N;++i) c.deck[hits[i]]=i;
    return c;
}

std::vector<Params> charts(int mode) {
    std::vector<Params> result;
    if (mode==0) {
        for (int a=1;a<N;++a) {
            Order q;
            for (int i=0;i<N;++i) q[i]=a*i%N;
            result.push_back(order(q));
        }
    } else {
        std::array<int,3> axes{0,1,2};
        do {
            std::array<int,5> glyphs{0,1,2,3,4};
            do {
                Order q, ranks;
                for (int i=0;i<N;++i) {
                    std::array<int,3> d{i/25,i/5%5,i%5};
                    ranks[i]=25*glyphs[d[axes[0]]]+5*glyphs[d[axes[1]]]+glyphs[d[axes[2]]];
                    q[i]=i;
                }
                std::sort(q.begin(),q.end(),[&](int a,int b){return ranks[a]<ranks[b];});
                for (int i=0;i<N;++i) ranks[q[i]]=i;
                result.push_back(order(ranks));
            } while (std::next_permutation(glyphs.begin(),glyphs.end()));
        } while (std::next_permutation(axes.begin(),axes.end()));
    }
    return result;
}

int execute(const std::vector<std::vector<int>>& rows,const Params& key,int a,int s,int cut,int k) {
    for (const auto& row:rows) {
        int phase=cut, t=0;
        Order position=key.position, labels=key.deck;
        for (int c:row) {
            int ix=position[c], head=mod(ix+phase);
            if (head>=k) return t;
            int peer=mod(mod(a-head)-phase);
            int chosen=labels[peer];
            std::swap(position[c],position[chosen]);
            std::swap(labels[ix],labels[peer]);
            phase=mod(phase+s);
            ++t;
        }
    }
    return N*2;
}

int main() {
    int mode,n;
    std::cin>>mode>>n;
    std::vector<std::vector<int>> rows(n);
    for (auto& row:rows) {
        int size;
        std::cin>>size;
        row.resize(size);
        for (int& x:row) std::cin>>x;
    }
    auto orderings=charts(mode);
    std::vector<std::array<int,5>> result;
    std::array<bool,N> start{};
    for (auto& row:rows) start[row[0]]=true;
    int frontier=0;
    long long screened=0;
    #pragma omp parallel for schedule(dynamic) reduction(+:screened) reduction(max:frontier)
    for (int chart=0;chart<int(orderings.size());++chart) {
        const auto& table=orderings[chart];
        for (int cut=0;cut<N;++cut) {
            int initial=1;
            for (int c=0;c<N;++c) if (start[c]) initial=std::max(initial,mod(table.position[c]+cut)+1);
            if (initial>41) continue;
            for (int s=1;s<N;++s) {
                for (int t=2*std::max(initial,3)-1;t<N;++t) {
                    int a=mod(t-s), k=(t+1)/2;
                    ++screened;
                    int fit=execute(rows,table,a,s,cut,k);
                    if (fit==2*N) {
                        #pragma omp critical
                        result.push_back({chart,a,s,cut,k});
                    } else {
                        frontier=std::max(frontier,fit);
                    }
                }
            }
        }
    }
    std::sort(result.begin(),result.end());
    for (auto& r:result) {
        for (int v:r) std::cout<<v<<' ';
        std::cout<<'\n';
    }
    std::cout<<"TOTAL "<<orderings.size()<<' '<<screened<<' '<<frontier<<'\n';
}
