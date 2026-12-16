#define main single_orbit_entry
#include "orbit.cpp"
#undef main

struct Eligible : Orbit {
    const int width;
    Labels union_labels = 0;
    int64_t matching_sets = 0;
    Eligible(std::istream& in,int64_t cap,int seconds)
      : Orbit(in,cap,seconds),width(read_width(in)) {}
    static int read_width(std::istream& in) { int k; in>>k; return k; }

    void use(Mask heads) {
        Labels listed = 0;
        std::vector<Labels> possible(l,0);
        for (int c:labels) {
            for (int rank=0;rank<l;++rank) {
                if (!(placements[c][rank]&~heads)) {
                    possible[rank]|=lbit(c);
                    listed|=lbit(c);
                }
            }
        }
        if (!(listed&~union_labels)) return;
        if (pop(uint64_t(listed))+pop(uint64_t(listed>>64))<l) return;
        std::vector<int> owner(n,-1);
        for (int rank=0;rank<l;++rank) {
            Labels visited=0;
            if (!match(rank,possible,owner,visited)) return;
        }
        union_labels|=listed;
        ++matching_sets;
    }

    bool enumerate(int next,int extra,Mask set,Labels possible) {
        if (union_labels==possible) return true;
        if (tested>=budget || (!(tested&1023) && Clock::now()>=end)) return false;
        if (!extra) {
            ++tested;
            if (canonical(set)) {
                ++canonical_count;
                use(set);
            }
            return true;
        }
        for (int i=next;i+extra<=l;++i)
            if (!enumerate(i+1,extra-1,set|bit(i),possible)) return false;
        return true;
    }

    void census(std::ostream& out) {
        Labels possible=0;
        for (int c=0;c<n;++c) {
            if (pop(placements[c][0])<=width) {
                labels.push_back(c);
                possible|=lbit(c);
            }
        }
        bool complete=labels.size()<size_t(l) || enumerate(1,width-1,1,possible);
        out<<l<<' '<<width<<' '<<complete<<' '<<tested<<' '<<canonical_count<<' '
           <<matching_sets<<' '<<uint64_t(union_labels)<<' '<<uint64_t(union_labels>>64)<<'\n';
    }
};

int main(int argc,char** argv) {
    if (argc!=5) return 1;
    std::ifstream in(argv[1]);
    std::ofstream out(argv[2]);
    int cases;
    in>>cases;
    for (int i=0;i<cases;++i) {
        Eligible check(in,std::stoll(argv[3]),std::stoi(argv[4]));
        if (!in) return 2;
        check.census(out);
        out.flush();
    }
    return 0;
}
