#define main serial_search_entry
#include "search.cpp"
#undef main

struct Frontiers:Search {
    struct Cursor {int time=1, site=0, direction=1;};
    std::vector<Cursor> cursor;
    int depth=0,best_depth=0;

    Frontiers(const Problem& p,int id,uint64_t budget)
        :Search(p,id,budget),cursor(p.panels.size()) {}

    bool walk() {
        if (++nodes>cap) {limited=true;return false;}
        best_depth=std::max(best_depth,depth);
        int panel=-1;
        for (int i=0;i<int(cursor.size());++i) {
            const int t=cursor[i].time;
            if (t<int(pb.panels[i].size())&&(panel<0||t<cursor[panel].time)) panel=i;
        }
        if (panel<0) return bind_key();
        auto& next=cursor[panel];
        const Cursor saved=next;
        const auto [t,pos,direction]=saved;
        const auto& row=pb.panels[panel];
        Tape& tape=tapes[panel];
        const int eye=row[t];
        for (int rev=0;rev<(t==1 ? 1 : 2);++rev) {
            if (panel==0&&t>=2&&t<=5&&rev!=((shard>>(t-2))&1)) continue;
            const int move=rev ? -direction : direction;
            const int site=(pos+move+P)%P, other=(pos-move+P)%P;
            const int prior=tape.last[site], alternate=tape.last[other];
            if (prior<0&&tape.forbidden[site][eye]) continue;
            const auto checkpoint=trail.size();
            dirty.clear();
            if ((t>1&&!restrict({row[t-2],eye,rev!=0}))
                ||(prior>=0&&!restrict({prior,eye,true}))
                ||(alternate>=0&&!restrict({alternate,eye,false}))
                ||!propagate()) {
                undo(checkpoint);
                continue;
            }
            const bool newly=alternate<0&&!tape.forbidden[other][eye];
            if (newly) {
                tape.forbidden[other].set(eye);
                if (tape.forbidden[other].all()) {
                    tape.forbidden[other].reset(eye);
                    undo(checkpoint);
                    continue;
                }
            }
            tape.last[site]=eye;
            next={t+1,site,move};
            ++depth;
            if (walk()) return true;
            --depth;
            next=saved;
            tape.last[site]=prior;
            if (newly) tape.forbidden[other].reset(eye);
            undo(checkpoint);
            if (limited) return false;
        }
        return false;
    }
};

int main() {
    int n;
    uint64_t cap;
    std::cin>>n>>cap;
    std::vector<Word> words(n);
    for (auto& row:words) {
        int size;
        std::cin>>size;
        row.resize(size);
        for (int& x:row) std::cin>>x;
    }
    Problem problem(std::move(words));
    std::array<Key,LEAVES> solutions;
    std::array<int,LEAVES> status,depth;
    std::array<uint64_t,LEAVES> nodes;
    #pragma omp parallel for schedule(dynamic)
    for (int i=0;i<LEAVES;++i) {
        Frontiers fit(problem,i,cap);
        const bool present=fit.walk();
        status[i]=present ? 1 : fit.limited ? -1 : 0;
        depth[i]=fit.best_depth;
        solutions[i]=fit.answer;
        nodes[i]=fit.nodes;
    }
    for (int i=0;i<LEAVES;++i) {
        std::cout<<i<<' '<<status[i]<<' '<<nodes[i]<<' '<<depth[i];
        if (status[i]==1) for (int x:solutions[i]) std::cout<<' '<<x;
        std::cout<<'\n';
    }
}
