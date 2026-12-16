#include <algorithm>
#include <chrono>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <vector>

using Mask=uint64_t;
using Labels=__uint128_t;
using Clock=std::chrono::steady_clock;
Mask bit(int i) { return Mask(1)<<i; }
Labels lbit(int i) { return Labels(1)<<i; }
int first(Labels a) {
    return uint64_t(a) ? __builtin_ctzll(uint64_t(a)) : 64+__builtin_ctzll(uint64_t(a>>64));
}
int pop(Mask n) { return __builtin_popcountll(n); }

struct Orbit {
    int n,l;
    Mask full;
    std::vector<std::vector<Mask>> placements;
    std::vector<int> labels;
    int64_t tested=0,canonical_count=0,budget;
    Clock::time_point end;
    std::vector<int> answer;
    Mask chosen=0;

    Orbit(std::istream& in,int64_t nodes,int seconds)
        : budget(nodes),end(Clock::now()+std::chrono::seconds(seconds)) {
        in>>n>>l;
        full=bit(l)-1;
        placements.resize(n,std::vector<Mask>(l));
        for (int c=0;c<n;++c) {
            int size;
            in>>size;
            for (int i=0;i<size;++i) {
                int time;
                in>>time;
                for (int rank=0;rank<l;++rank)
                    placements[c][rank]|=bit((rank+l-time)%l);
            }
        }
    }

    bool canonical(Mask heads) const {
        for (int d=1;d<l;++d) {
            Mask rotated=((heads<<d)|(heads>>(l-d)))&full;
            if (rotated<heads) return false;
        }
        return true;
    }

    bool match(int r,const std::vector<Labels>& options,std::vector<int>& owned,Labels& seen) {
        for (Labels possibilities=options[r]&~seen;possibilities;possibilities&=possibilities-1) {
            int c=first(possibilities);
            if (seen&lbit(c)) continue;
            seen|=lbit(c);
            if (owned[c]==-1 || match(owned[c],options,owned,seen)) {
                owned[c]=r;
                return true;
            }
        }
        return false;
    }

    bool feasible(Mask heads) {
        Labels used=0;
        std::vector<Labels> possible(l,0);
        for (int c:labels) {
            for (int rank=0;rank<l;++rank) {
                if (!(placements[c][rank]&~heads)) {
                    possible[rank]|=lbit(c);
                    used|=lbit(c);
                }
            }
        }
        if (pop(uint64_t(used))+pop(uint64_t(used>>64))<l) return false;
        std::vector<int> owners(n,-1);
        for (int r=0;r<l;++r) {
            Labels seen=0;
            if (!match(r,possible,owners,seen)) return false;
        }
        answer.resize(l);
        for (int c=0;c<n;++c)
            if (owners[c]>=0) answer[owners[c]]=c;
        return true;
    }

    int candidates(int pos,int extra,Mask mask) {
        if (!extra) {
            if (tested>=budget || (!(tested&1023) && Clock::now()>=end)) return 2;
            ++tested;
            if (!canonical(mask)) return 0;
            ++canonical_count;
            if (!feasible(mask)) return 0;
            chosen=mask;
            return 1;
        }
        for (int rank=pos;rank+extra<=l;++rank) {
            int result=candidates(rank+1,extra-1,mask|bit(rank));
            if (result) return result;
        }
        return 0;
    }

    void run(std::ostream& out) {
        for (int k=1;k<=l;++k) {
            labels.clear();
            for (int c=0;c<n;++c) {
                if (pop(placements[c][0])<=k) labels.push_back(c);
            }
            int status=labels.size()<size_t(l) ? 0 : candidates(1,k-1,1);
            if (status) {
                out<<l<<' '<<k<<' '<<status<<' '<<tested<<' '<<canonical_count<<' '<<chosen;
                for (int c:answer) out<<' '<<c;
                out<<'\n';
                return;
            }
        }
        out<<l<<' '<<l+1<<" 0 "<<tested<<' '<<canonical_count<<" 0\n";
    }
};

int main(int argc,char** argv) {
    if (argc!=5) return 1;
    std::ifstream in(argv[1]);
    std::ofstream out(argv[2]);
    int cases;
    in>>cases;
    for (int i=0;i<cases;++i) {
        Orbit orbit(in,std::stoll(argv[3]),std::stoi(argv[4]));
        if (!in) return 2;
        orbit.run(out);
        out.flush();
    }
    return 0;
}
