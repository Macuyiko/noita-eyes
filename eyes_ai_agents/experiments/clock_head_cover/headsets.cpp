#define main original_rank_solver
#include "cover.cpp"
#undef main
#include <unordered_set>

struct Hash {
    size_t operator()(Mask value) const {
        uint64_t upper = value >> 64, lower = value;
        return lower ^ (upper * 0x9e3779b97f4a7c15ULL);
    }
};

struct HeadSearch {
    const Cards& cards;
    int width,anchor;
    int64_t nodes=0,max_nodes;
    Clock::time_point stop;
    std::vector<int> answer;
    std::unordered_set<Mask,Hash> closed;
    HeadSearch(const Cards& c,int64_t max_n,int seconds)
        : cards(c),width(c.given),anchor(c.order[0]),max_nodes(max_n),
          stop(Clock::now()+std::chrono::seconds(seconds)),answer(c.n,-1) {}

    bool augment(int c,const std::vector<Mask>& domains,
                 std::vector<int>& owners,Mask& seen,Mask& reached) {
        reached |= bit(c);
        for (Mask rem=domains[c];rem;rem&=rem-1) {
            int rank=index_of(rem);
            if (seen&bit(rank)) continue;
            seen |= bit(rank);
            if (owners[rank]<0 || augment(owners[rank],domains,owners,seen,reached)) {
                owners[rank]=c;
                return true;
            }
        }
        return false;
    }

    void options_for(int c,Mask heads,Mask skip, std::vector<Mask>& possible) const {
        for (int r=1;r<cards.n;++r) {
            if (skip&bit(r)) continue;
            Mask next=heads|cards.placements[c][r];
            if (next!=heads && count(next)<=width) possible.push_back(next);
        }
    }

    static void unique(std::vector<Mask>& options) {
        std::sort(options.begin(),options.end());
        options.erase(std::unique(options.begin(),options.end()),options.end());
    }

    Status search(Mask heads) {
        if (nodes>=max_nodes || (!(nodes&1023) && Clock::now()>=stop)) return cap;
        if (closed.count(heads)) return no;
        ++nodes;
        std::vector<Mask> domains(cards.n), branch;
        domains[anchor]=bit(0);
        bool candidate=false;
        for (int c:cards.order) {
            if (c==anchor) continue;
            for (int r=1;r<cards.n;++r)
                if (!(cards.placements[c][r]&~heads)) domains[c] |= bit(r);
            if (domains[c]) continue;
            std::vector<Mask> options;
            options_for(c,heads,0,options);
            if (options.empty()) {
                closed.insert(heads);
                return no;
            }
            unique(options);
            if (!candidate || options.size()<branch.size()) {
                candidate=true;
                branch=std::move(options);
            }
        }
        if (!candidate) {
            std::vector<int> owners(cards.n,-1);
            owners[0]=anchor;
            for (int c:cards.order) {
                if (c==anchor) continue;
                Mask seen=0,reached=0;
                if (augment(c,domains,owners,seen,reached)) continue;
                for (Mask rem=reached;rem;rem&=rem-1)
                    options_for(index_of(rem),heads,seen,branch);
                unique(branch);
                candidate=true;
                break;
            }
            if (!candidate) {
                for (int r=0;r<cards.n;++r) answer[owners[r]]=r;
                return fit;
            }
        }
        std::sort(branch.begin(),branch.end(),[](Mask a,Mask b) {
            if (count(a)!=count(b)) return count(a)<count(b);
            return a<b;
        });
        for (Mask next:branch) {
            Status result=search(next);
            if (result!=no) return result;
        }
        closed.insert(heads);
        return no;
    }

    void run(std::ostream& out) {
        Mask base=cards.placements[anchor][0];
        Status status=count(base)>width ? no : search(base);
        out << width << ' ' << status << ' ' << nodes << ' ' << closed.size();
        if (status==fit) for (int v:answer) out<<' '<<v;
        out << '\n';
    }
};

int main(int argc,char** argv) {
    if (argc!=5) return 1;
    std::ifstream in(argv[1]);
    std::ofstream out(argv[2]);
    int cases;
    in>>cases;
    for (int i=0;i<cases;++i) {
        const Cards cards(in);
        HeadSearch(cards,std::stoll(argv[3]),std::stoi(argv[4])).run(out);
        out.flush();
    }
}
