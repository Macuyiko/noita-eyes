#include <algorithm>
#include <array>
#include <chrono>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <numeric>
#include <vector>

using Mask = __uint128_t;
using Clock = std::chrono::steady_clock;
constexpr int limit = 83;
int count(Mask x) { return __builtin_popcountll(uint64_t(x)) + __builtin_popcountll(uint64_t(x>>64)); }
Mask bit(int t) { return Mask(1)<<t; }
int index_of(Mask x) {
    return uint64_t(x) ? __builtin_ctzll(uint64_t(x)) : 64+__builtin_ctzll(uint64_t(x>>64));
}

struct Cards {
    int n,given;
    std::vector<std::vector<Mask>> placements;
    std::vector<int> order;
    explicit Cards(std::istream& in) {
        in>>n>>given;
        placements.resize(n,std::vector<Mask>(n));
        order.resize(n);
        std::iota(order.begin(),order.end(),0);
        for (auto& shape : placements) {
            int size;
            in>>size;
            for (int i=0; i<size; ++i) {
                int t;
                in>>t;
                for (int rank=0; rank<n; ++rank)
                    shape[rank] |= bit((rank-t+n)%n);
            }
        }
        std::stable_sort(order.begin(),order.end(),[&](int a,int b) {
            return count(placements[a][0])>count(placements[b][0]);
        });
    }
};

struct DenseCover {
    const Cards& cards;
    int stop = 0, best = limit;
    int64_t complete = 0;
    std::vector<int> trial,witness;
    explicit DenseCover(const Cards& c) : cards(c), stop(std::min(c.n,5)), trial(stop), witness(stop) {}
    void scan(int i,Mask used,Mask cover) {
        if (i==stop) {
            ++complete;
            int value = count(cover);
            if (value<best || complete==1) {
                best = value;
                witness=trial;
            }
            return;
        }
        int label = cards.order[i];
        for (int rank=0;rank<cards.n;++rank) {
            if (used&bit(rank)) continue;
            trial[i] = rank;
            scan(i+1,used|bit(rank),cover|cards.placements[label][rank]);
        }
    }
    void run(std::ostream& out) {
        scan(1,bit(0),cards.placements[cards.order[0]][0]);
        out << best << ' ' << complete;
        for (int r : witness) out << ' ' << r;
        out << '\n';
    }
};

enum Status { no, fit, cap };
struct FullCover {
    const Cards& cards;
    const int width;
    const int64_t max_tests;
    const Clock::time_point stop;
    int64_t tests=0,nodes=0;
    std::vector<int> assigned;
    Mask full;
    FullCover(const Cards& c,int w,int64_t budget,int seconds)
      : cards(c),width(w),max_tests(budget),stop(Clock::now()+std::chrono::seconds(seconds)),
        assigned(c.n,-1),full((Mask(1)<<c.n)-1) {}

    bool open() const { return tests<max_tests && Clock::now()<stop; }
    bool extend(int label,Mask& visited,const std::vector<Mask>& domains,std::vector<int>& owners) const {
        Mask options = domains[label]&~visited;
        while (options) {
            int rank = index_of(options);
            Mask here=bit(rank);
            options ^= here;
            if (visited&here) continue;
            visited |= here;
            if (owners[rank]<0 || extend(owners[rank],visited,domains,owners)) {
                owners[rank]=label;
                return true;
            }
        }
        return false;
    }

    Status match(const std::vector<int>& pending,Mask used,Mask heads) {
        std::vector<Mask> domains(cards.n);
        Mask free_ranks = full^used;
        for (int label:pending) {
            for (Mask remaining=free_ranks; remaining; remaining &= remaining-1) {
                int r=index_of(remaining);
                ++tests;
                if (!(cards.placements[label][r]&~heads)) domains[label] |= bit(r);
            }
            if (!domains[label]) return no;
        }
        if (!open()) return cap;
        std::vector<int> owners(cards.n,-1);
        for (int label:pending) {
            Mask seen=0;
            if (!extend(label,seen,domains,owners)) return no;
        }
        for (int r=0;r<cards.n;++r)
            if (owners[r]>=0) assigned[owners[r]] = r;
        return fit;
    }

    Status visit(std::vector<int> pending,Mask used,Mask cover) {
        if (tests>=max_tests || (!(nodes&255) && !open())) return cap;
        ++nodes;
        if (pending.empty()) return fit;
        int slack = width-count(cover);
        if (slack<0) return no;
        if (slack<=1) {
            if (!slack || cover==full) return match(pending,used,cover);
            // Any allowance of <=1 head can be extended to one available extra.
            for (Mask options = full^cover; options; options&=options-1) {
                Status status=match(pending,used,cover|bit(index_of(options)));
                if (status!=no) return status;
                if (!open()) return cap;
            }
            return no;
        }
        int first=-1;
        using Move=std::pair<int,int>;
        std::vector<Move> selected;
        Mask free = full^used;
        for (int label : pending) {
            std::vector<Move> candidates;
            for (Mask options=free;options;options&=options-1) {
                int rank=index_of(options);
                int added=count(cards.placements[label][rank]&~cover);
                ++tests;
                if (added<=slack) candidates.emplace_back(added,rank);
            }
            if (candidates.empty()) return no;
            if (first<0 || candidates.size()<selected.size()) {
                first=label;
                selected=std::move(candidates);
            }
            if (cards.n-int(pending.size())<5 || selected.size()==1) break;
        }
        pending.erase(std::find(pending.begin(),pending.end(),first));
        std::sort(selected.begin(),selected.end());
        for (auto [added,rank]:selected) {
            assigned[first]=rank;
            Status result=visit(pending,used|bit(rank),cover|cards.placements[first][rank]);
            if (result!=no) return result;
        }
        assigned[first]=-1;
        return no;
    }

    void run(std::ostream& out) {
        assigned[cards.order[0]]=0;
        auto pending=cards.order;
        pending.erase(pending.begin());
        auto status=visit(pending,bit(0),cards.placements[cards.order[0]][0]);
        out << width << ' ' << status << ' ' << nodes << ' ' << tests;
        if (status==fit) for (int rank:assigned) out<<' '<<rank;
        out << '\n';
    }
};

int main(int argc,char** argv) {
    if (argc!=6) return 1;
    std::ifstream in(argv[1]);
    std::ofstream out(argv[2]);
    int cases;
    int64_t budget=std::stoll(argv[3]);
    int seconds=std::stoi(argv[4]), mode=std::stoi(argv[5]);
    in>>cases;
    for (int i=0;i<cases;++i) {
        const Cards cards(in);
        if (!in) return 2;
        if (mode==0) {
            DenseCover dense(cards);
            dense.run(out);
            if (cards.given>=0) FullCover(cards,cards.given,budget,seconds).run(out);
        } else {
            FullCover(cards,cards.given,budget,seconds).run(out);
        }
        out.flush();
    }
}
