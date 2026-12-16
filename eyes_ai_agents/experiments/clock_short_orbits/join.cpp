#define main original_clock_entry
#include "orbit.cpp"
#undef main
#include <array>
#include <numeric>

struct Pile {
    int length,width,copies;
    std::vector<std::pair<Mask,std::vector<Labels>>> layouts;
};

struct Join {
    int64_t budget,nodes=0;
    const int64_t layout_cap=40000000;
    Clock::time_point deadline;
    std::vector<std::vector<int>> observed;
    std::vector<Pile> types;
    std::vector<Labels> slots;
    std::vector<int> history;
    std::array<int,83> witness{};
    std::vector<int> picked;
    int n=83;

    Join(std::istream& in,int64_t max_nodes,int seconds) : budget(max_nodes) {
        int kind;
        in>>kind;
        types.resize(kind);
        for (auto& type:types)
            in>>type.length>>type.width>>type.copies;
        observed.resize(n);
        for (auto& times : observed) {
            int count;
            in>>count;
            times.resize(count);
            for (int& t : times) in>>t;
        }
        deadline=Clock::now()+std::chrono::seconds(seconds);
    }

    bool attach(int position,std::array<int,83>& matched,Labels& used) const {
        for (Labels left=slots[position]&~used;left;left&=left-1) {
            int c=first(left);
            if (used&lbit(c)) continue;
            used|=lbit(c);
            if (matched[c]<0 || attach(matched[c],matched,used)) {
                matched[c]=position;
                return true;
            }
        }
        return false;
    }

    bool enumerate(Pile& type) {
        int l=type.length;
        Mask full=bit(l)-1;
        std::vector<std::vector<Mask>> masks(n,std::vector<Mask>(l,0));
        for (int c=0;c<n;++c)
            for (int rank=0;rank<l;++rank)
                for (int t:observed[c]) masks[c][rank] |= bit((rank+l-t%l)%l);
        auto old=Clock::now()+std::chrono::seconds(35);
        int64_t count=0;
        auto visit = [&](auto&& self,int begin,int left,Mask heads)->bool {
            if (!left) {
                ++count;
                if (count>layout_cap || (!(count&1023)&&Clock::now()>=old)) return false;
                for (int d=1;d<l;++d)
                    if ((((heads<<d)|(heads>>(l-d)))&full)<heads) return true;
                slots.assign(l,0);
                Labels appeared=0;
                for (int c=0;c<n;++c) {
                    if (pop(masks[c][0])>type.width) continue;
                    for (int rank=0;rank<l;++rank) {
                        if (!(masks[c][rank]&~heads)) {
                            slots[rank]|=lbit(c);
                            appeared|=lbit(c);
                        }
                    }
                }
                if (pop(uint64_t(appeared))+pop(uint64_t(appeared>>64))<l) return true;
                std::array<int,83> owners;
                owners.fill(-1);
                for (int rank=0;rank<l;++rank) {
                    Labels seen=0;
                    if (!attach(rank,owners,seen)) return true;
                }
                type.layouts.push_back({heads,slots});
                return true;
            }
            for (int i=begin;i+left<=l;++i)
                if (!self(self,i+1,left-1,heads|bit(i))) return false;
            return true;
        };
        return visit(visit,1,type.width-1,1);
    }

    int visit(int which,int copies,int first_mask,const std::array<int,83>& old_match) {
        if (nodes>=budget || (!(nodes&511)&&Clock::now()>=deadline)) return 2;
        ++nodes;
        if (which==int(types.size())) {
            witness=old_match;
            picked=history;
            return 1;
        }
        auto& p=types[which];
        int before=slots.size();
        for (int m=first_mask;m<int(p.layouts.size());++m) {
            auto& layout=p.layouts[m];
            auto matching=old_match;
            slots.insert(slots.end(),layout.second.begin(),layout.second.end());
            bool valid=true;
            for (int rank=before;rank<int(slots.size());++rank) {
                Labels seen=0;
                if (!attach(rank,matching,seen)) {
                    valid=false;
                    break;
                }
            }
            if (valid) {
                history.push_back(m);
                int next=copies+1==p.copies
                    ? visit(which+1,0,0,matching)
                    : visit(which,copies+1,m,matching);
                history.pop_back();
                if (next) return next;
            }
            slots.resize(before);
        }
        return 0;
    }

    void run(std::ostream& out,int seconds) {
        bool complete=true;
        for (auto& type:types) {
            if (!enumerate(type)) complete=false;
        }
        std::stable_sort(types.begin(),types.end(),[](const Pile& a,const Pile& b) {
            return a.layouts.size()<b.layouts.size();
        });
        slots.clear();
        deadline=Clock::now()+std::chrono::seconds(seconds);
        std::array<int,83> owners;
        owners.fill(-1);
        int status=visit(0,0,0,owners);
        if (status==0 && !complete) status=2;
        out<<status<<' '<<nodes<<' '<<complete<<' '<<types.size()<<'\n';
        int ii=0;
        for (auto& p:types) {
            out<<p.length<<' '<<p.width<<' '<<p.copies<<' '<<p.layouts.size();
            if (status==1)
                for (int i=0;i<p.copies;++i)
                    out<<' '<<p.layouts[picked[ii++]].first;
            out<<'\n';
        }
        if (status==1) {
            for (int x:witness) out<<x<<' ';
            out<<'\n';
        }
    }
};

int main(int argc,char** argv) {
    if (argc!=5) return 1;
    std::ifstream in(argv[1]);
    std::ofstream out(argv[2]);
    int cases,seconds=std::stoi(argv[4]);
    in>>cases;
    for (int i=0;i<cases;++i) {
        Join item(in,std::stoll(argv[3]),seconds);
        if (!in) return 2;
        item.run(out,seconds);
        out.flush();
    }
    return 0;
}
