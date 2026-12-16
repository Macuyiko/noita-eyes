#define main original_rank_search
#include "cover.cpp"
#undef main
#include <random>

struct Construct {
    const Cards& cards;
    Mask anchor, universe;
    int anchor_label;
    int64_t attempts=0;
    std::mt19937 rng;
    explicit Construct(const Cards& c,int seed)
      : cards(c),anchor(c.placements[c.order[0]][0]),universe((Mask(1)<<c.n)-1),
        anchor_label(c.order[0]),rng(seed) {}

    bool link(int c,const std::vector<Mask>& domains,std::vector<int>& wrote,Mask& seen) const {
        for (Mask r=domains[c];r;r&=r-1) {
            int i=index_of(r);
            if (seen&bit(i)) continue;
            seen |= bit(i);
            if (wrote[i]<0 || link(wrote[i],domains,wrote,seen)) {
                wrote[i]=c;
                return true;
            }
        }
        return false;
    }

    bool possible(Mask heads,std::vector<int>& ranks) {
        ++attempts;
        std::vector<Mask> domains(cards.n);
        for (int c:cards.order) {
            if (c==anchor_label) continue;
            for (int r=1;r<cards.n;++r)
                if (!(cards.placements[c][r]&~heads)) domains[c] |= bit(r);
            if (!domains[c]) return false;
        }
        std::vector<int> wrote(cards.n,-1);
        wrote[0]=anchor_label;
        std::vector<int> pending;
        for (int c:cards.order)
            if (c!=anchor_label) pending.push_back(c);
        std::stable_sort(pending.begin(),pending.end(),[&](int a,int b) {
            return count(domains[a])<count(domains[b]);
        });
        for (int c:pending) {
            Mask seen=0;
            if (!link(c,domains,wrote,seen)) return false;
        }
        ranks.resize(cards.n);
        for (int rank=0;rank<cards.n;++rank) ranks[wrote[rank]]=rank;
        return true;
    }

    std::vector<int> members(Mask mask) const {
        std::vector<int> order;
        for (;mask;mask&=mask-1) order.push_back(index_of(mask));
        return order;
    }

    Mask reduce(Mask heads,std::vector<int>& ranks) {
        auto order=members(heads&~anchor);
        std::shuffle(order.begin(),order.end(),rng);
        for (int h:order) {
            Mask next=heads^bit(h);
            if (possible(next,ranks)) heads=next;
        }
        return heads;
    }

    void run(std::ostream& out) {
        Mask best=universe;
        std::vector<int> ranks,solution;
        for (int i=0;i<96;++i) {
            possible(universe,ranks);
            Mask trial=reduce(universe,ranks);
            if (solution.empty() || count(trial)<count(best)) {
                best=trial;
                solution=ranks;
            }
        }
        Mask current=best;
        int best_found=count(best);
        for (int trial=0;trial<12000;++trial) {
            auto excluded=members(universe^current);
            auto choices=members(current&~anchor);
            if (choices.empty() || excluded.empty()) break;
            Mask found=current^bit(excluded[rng()%excluded.size()])^bit(choices[rng()%choices.size()]);
            if (!possible(found,ranks)) continue;
            found=reduce(found,ranks);
            if (count(found)<count(current) || rng()%7==0) current=found;
            if (count(found)<count(best)) {
                best=found;
                solution=ranks;
                current=found;
            }
        }
        out<<best_found<<' '<<count(best)<<' '<<attempts;
        for (int x:solution) out<<' '<<x;
        out<<'\n';
    }
};

int main(int argc,char** argv) {
    if (argc!=4) return 1;
    std::ifstream in(argv[1]);
    std::ofstream out(argv[2]);
    int cases,seed=std::stoi(argv[3]);
    in>>cases;
    for (int i=0;i<cases;++i) {
        const Cards cards(in);
        if (!in) return 2;
        Construct(cards,seed+i).run(out);
    }
}
