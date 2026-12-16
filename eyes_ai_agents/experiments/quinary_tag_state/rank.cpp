#include <algorithm>
#include <array>
#include <cstdint>
#include <iostream>
#include <string>
#include <tuple>
#include <vector>

constexpr int Q=25, KEEP=32, SHARDS=16;
using Vector=std::array<uint8_t,Q>;

struct Table {
    std::array<Vector,Q> plus{},minus{},mul{};
    Table() {
        for (int a=0;a<Q;++a) for (int b=0;b<Q;++b) {
            plus[a][b]=(a/5+b/5)%5*5+(a%5+b%5)%5;
            minus[a][b]=(a/5-b/5+5)%5*5+(a%5-b%5+5)%5;
            mul[a][b]=(a/5*b)%5*5+(a%5*b)%5;
        }
    }
};

struct Candidate {
    int score, axis, matrix, tag, drift;
    auto order() const {return std::tuple(-score,axis,matrix,tag,drift);}
};

struct Step {
    uint8_t digit, payload;
    bool scored;
};

int main() {
    int n;
    std::cin>>n;
    std::array<std::vector<std::vector<Step>>,3> frames;
    for (auto& f:frames) f.resize(n);
    for (int panel=0;panel<n;++panel) {
        int length;
        std::cin>>length;
        for (int i=0;i<length;++i) {
            int x, flag;
            std::cin>>x>>flag;
            std::array<int,3> q{x/25,x/5%5,x%5};
            for (int axis=0;axis<3;++axis) {
                int payload=0;
                for (int j=0;j<3;++j) if (j!=axis) payload=5*payload+q[j];
                frames[axis][panel].push_back({uint8_t(q[axis]),uint8_t(payload),flag!=0});
            }
        }
    }
    std::vector<Vector> matrices;
    for (int a=0;a<5;++a) for (int b=0;b<5;++b) for (int c=0;c<5;++c) for (int d=0;d<5;++d) {
        if ((a*d-b*c)%5==0) continue;
        Vector line;
        for (int s=0;s<Q;++s) line[s]=(a*(s/5)+b*(s%5))%5*5+(c*(s/5)+d*(s%5))%5;
        matrices.push_back(line);
    }
    const Table q;
    std::vector<std::string> enabled(matrices.size());
    for (auto& mask:enabled) std::cin>>mask;
    std::array<std::vector<Candidate>,SHARDS> retained;
    #pragma omp parallel for schedule(dynamic)
    for (int s=0;s<SHARDS;++s) {
        auto& heap=retained[s];
        std::array<int,Q*Q> seen{},freq{};
        int serial=0;
        auto better=[](const auto& a,const auto& b){return a.order()<b.order();};
        for (int task=s;task<int(3*matrices.size());task+=SHARDS) {
            const int a=task/matrices.size(),m=task%matrices.size();
            const auto& linear=matrices[m];
            for (int tag=0;tag<Q;++tag) for (int drift=0;drift<Q;++drift) {
                if (enabled[m][tag*Q+drift]=='0') continue;
                std::array<std::array<uint8_t,Q>,5> update;
                for (int d=0;d<5;++d) {
                    const int bias=q.plus[q.mul[tag][d]][drift];
                    for (int state=0;state<Q;++state) update[d][state]=q.plus[linear[state]][bias];
                }
                ++serial;
                int score=0;
                for (const auto& row:frames[a]) {
                    int current=0, previous=0;
                    for (auto [digit,payload,scored]:row) {
                        const int p=q.minus[payload][current];
                        if (scored) {
                            const int edge=Q*previous+p;
                            if (seen[edge]!=serial) {
                                seen[edge]=serial;
                                freq[edge]=1;
                            } else score+=freq[edge]++;
                        }
                        previous=p;
                        current=update[digit][current];
                    }
                }
                const Candidate item{score,a,m,tag,drift};
                if (heap.size()<KEEP) {
                    heap.push_back(item);
                    std::push_heap(heap.begin(),heap.end(),better);
                } else if (better(item,heap.front())) {
                    std::pop_heap(heap.begin(),heap.end(),better);
                    heap.back()=item;
                    std::push_heap(heap.begin(),heap.end(),better);
                }
            }
        }
    }
    std::vector<Candidate> result;
    for (const auto& block:retained) result.insert(result.end(),block.begin(),block.end());
    std::sort(result.begin(),result.end(),[](const auto& a,const auto& b){return a.order()<b.order();});
    result.resize(KEEP);
    for (const auto& v:result) std::cout<<v.score<<' '<<v.axis<<' '<<v.matrix<<' '<<v.tag<<' '<<v.drift<<'\n';
}
