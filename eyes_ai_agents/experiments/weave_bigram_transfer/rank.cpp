#include <algorithm>
#include <array>
#include <cstdint>
#include <iostream>
#include <tuple>
#include <vector>

constexpr int P=83, B=P*P, KEEP=32, SHARDS=16;

struct Candidate {
    int score, route, chart;
    auto ordering() const {return std::tuple(-score,route,chart);}
};

int main() {
    int charts, routes;
    std::cin>>charts>>routes;
    std::vector<std::array<uint8_t,B>> delta(charts);
    for (auto& d:delta) {
        std::array<int,P> q;
        for (int& x:q) std::cin>>x;
        for (int x=0;x<P;++x) for (int y=0;y<P;++y) {
            d[x*P+y]=(P+q[y]-q[x])%P;
        }
    }
    std::vector<std::vector<int>> edges(routes);
    std::vector<int> forced(routes);
    for (int i=0;i<routes;++i) {
        int n;
        std::cin>>n>>forced[i];
        auto& e=edges[i];
        int prev;
        std::cin>>prev;
        e.reserve(n-1);
        for (int j=1;j<n;++j) {
            int next;
            std::cin>>next;
            e.push_back(prev*P+next);
            prev=next;
        }
    }
    std::array<std::vector<Candidate>,SHARDS> best;
    #pragma omp parallel for schedule(dynamic)
    for (int s=0;s<SHARDS;++s) {
        std::array<int,B> seen{}, counts{};
        int serial=0;
        auto& saved=best[s];
        auto better=[](const auto& a,const auto& b){return a.ordering()<b.ordering();};
        for (int i=s;i<routes;i+=SHARDS) {
            const auto& word=edges[i];
            for (int c=0;c<charts;++c) {
                const auto& shift=delta[c];
                ++serial;
                int previous=shift[word[0]], score=-forced[i];
                for (std::size_t j=1;j<word.size();++j) {
                    const int value=shift[word[j]], code=previous*P+value;
                    previous=value;
                    if (seen[code]!=serial) {
                        seen[code]=serial;
                        counts[code]=1;
                    } else score+=counts[code]++;
                }
                const Candidate fit{score,i,c};
                if (saved.size()<KEEP) {
                    saved.push_back(fit);
                    std::push_heap(saved.begin(),saved.end(),better);
                } else if (better(fit,saved.front())) {
                    std::pop_heap(saved.begin(),saved.end(),better);
                    saved.back()=fit;
                    std::push_heap(saved.begin(),saved.end(),better);
                }
            }
        }
    }
    std::vector<Candidate> finalists;
    for (const auto& block:best) finalists.insert(finalists.end(),block.begin(),block.end());
    std::sort(finalists.begin(),finalists.end(),[](const auto& a,const auto& b){
        return a.ordering()<b.ordering();
    });
    if (finalists.size()>KEEP) finalists.resize(KEEP);
    for (auto [score,route,chart]:finalists) std::cout<<score<<' '<<route<<' '<<chart<<'\n';
}
