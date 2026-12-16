#include <algorithm>
#include <chrono>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <vector>

using Mask=__uint128_t;
using Clock=std::chrono::steady_clock;
int pop(Mask x) { return __builtin_popcountll(uint64_t(x))+__builtin_popcountll(uint64_t(x>>64)); }
Mask bit(int i) { return Mask(1)<<i; }
int first(Mask x) {
    return uint64_t(x)?__builtin_ctzll(uint64_t(x)):64+__builtin_ctzll(uint64_t(x>>64));
}
enum Status { no,fit,cap };

struct Group {
    std::vector<std::pair<int,int>> labels;
    std::vector<Mask> used,heads;
};

struct Search {
    int n,width;
    int64_t limit,nodes=0,tests=0;
    Clock::time_point stop;
    std::vector<Group> groups;
    std::vector<int> range,choice;
    bool stopped() const { return tests>=limit || Clock::now()>=stop; }

    Search(std::istream& in,int64_t budget,int seconds)
      : limit(budget),stop(Clock::now()+std::chrono::seconds(seconds)) {
        in>>n>>width;
        int count;
        in>>count;
        std::vector<std::vector<int>> letters(n);
        for (auto& occurrence:letters) {
            int size;
            in>>size;
            occurrence.resize(size);
            for (int& t:occurrence) in>>t;
        }
        groups.resize(count);
        for (auto& g:groups) {
            int size;
            in>>size;
            g.labels.resize(size);
            g.used.assign(n,0);
            g.heads.assign(n,0);
            for (auto& [label,rank]:g.labels) in>>label>>rank;
            for (int shift=0;shift<n;++shift) {
                for (auto& [label,rank]:g.labels) {
                    int loc=(rank+shift)%n;
                    g.used[shift]|=bit(loc);
                    for (int t:letters[label])
                        g.heads[shift]|=bit((loc+n-t)%n);
                }
            }
        }
        std::stable_sort(groups.begin(),groups.end(),[](const Group& a,const Group& b) {
            if (pop(a.heads[0])!=pop(b.heads[0])) return pop(a.heads[0])>pop(b.heads[0]);
            return a.labels.size()>b.labels.size();
        });
        choice.assign(groups.size(),-1);
    }

    bool augment(int i,Mask& seen,const std::vector<Mask>& domains,std::vector<int>& occupied) {
        for (Mask options=domains[i]&~seen;options;options&=options-1) {
            int k=first(options);
            if (seen&bit(k)) continue;
            seen|=bit(k);
            if (occupied[k]<0 || augment(occupied[k],seen,domains,occupied)) {
                occupied[k]=i;
                return true;
            }
        }
        return false;
    }

    Status visit(const std::vector<int>& pending,Mask spots,Mask used) {
        if (tests>=limit || (!(nodes&63)&&stopped())) return cap;
        ++nodes;
        if (pending.empty()) return fit;
        std::vector<std::pair<int,int>> best;
        std::vector<Mask> options(groups.size());
        int picked=-1;
        bool single=true;
        for (int i:pending) single&=groups[i].labels.size()==1;
        const bool matchable = single && pop(used)==width;
        for (int i:pending) {
            std::vector<std::pair<int,int>> available;
            auto& g=groups[i];
            for (int step=0;step<n;++step) {
                ++tests;
                if (g.used[step]&spots) continue;
                int result=pop(used|g.heads[step]);
                if (result<=width) {
                    available.emplace_back(result,step);
                    if (matchable) options[i]|=bit(step);
                }
            }
            if (available.empty()) return no;
            if (picked<0 || available.size()<best.size()) {
                picked=i;
                best=std::move(available);
            }
        }
        if (matchable) {
            // Each singleton's input relative rank is zero, so shift is rank.
            std::vector<int> filled(n,-1);
            for (int i:pending) {
                Mask seen=0;
                if (!augment(i,seen,options,filled)) return no;
            }
            for (int r=0;r<n;++r)
                if (filled[r]>=0) choice[filled[r]]=r;
            return fit;
        }
        auto rest=pending;
        rest.erase(std::find(rest.begin(),rest.end(),picked));
        std::sort(best.begin(),best.end());
        for (auto& [_,d]:best) {
            choice[picked]=d;
            auto& g=groups[picked];
            Status status=visit(rest,spots|g.used[d],used|g.heads[d]);
            if (status!=no) return status;
        }
        choice[picked]=-1;
        return no;
    }

    void run(std::ostream& out) {
        for (int i=1;i<int(groups.size());++i) range.push_back(i);
        choice[0]=0;
        Status status=pop(groups[0].heads[0])>width ? no :
            visit(range,groups[0].used[0],groups[0].heads[0]);
        out<<width<<' '<<status<<' '<<nodes<<' '<<tests;
        if (status==fit) {
            std::vector<int> ranks(n,-1);
            for (int i=0;i<int(groups.size());++i)
                for (auto [label,rank]:groups[i].labels)
                    ranks[label]=(rank+choice[i])%n;
            for (int v:ranks) out<<' '<<v;
        }
        out<<'\n';
    }
};

int main(int argc,char** argv) {
    if (argc!=5) return 1;
    std::ifstream in(argv[1]);
    std::ofstream out(argv[2]);
    int count;
    in>>count;
    for (int i=0;i<count;++i) {
        Search item(in,std::stoll(argv[3]),std::stoi(argv[4]));
        if (!in) return 2;
        item.run(out);
        out.flush();
    }
    return 0;
}
