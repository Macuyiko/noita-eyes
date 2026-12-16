#include <algorithm>
#include <array>
#include <bitset>
#include <cstdint>
#include <iostream>
#include <vector>

constexpr int P=83, LEAVES=16;
using Domain=std::bitset<P>;
using Word=std::vector<int>;
using Key=std::array<int,P>;

struct Literal {int x,y; bool equal;};
using Clause=std::array<Literal,4>;

struct Problem {
    std::vector<Word> panels;
    std::vector<Clause> clauses;
    std::array<std::vector<int>,P> index;

    explicit Problem(std::vector<Word> words): panels(std::move(words)) {
        std::stable_sort(panels.begin(),panels.end(),[](const auto& a,const auto& b){
            return a.size()>b.size();
        });
        for (const auto& w:panels) for (int t=4;t<int(w.size());++t) {
            int a=w[t-4],b=w[t-3],c=w[t-2],d=w[t-1],e=w[t];
            const int id=int(clauses.size());
            clauses.push_back({Literal{b,d,false},{a,c,true},{c,e,true},{a,e,true}});
            std::bitset<P> used;
            for (auto item:clauses.back()) if (!used[item.x]) {
                index[item.x].push_back(id);
                used.set(item.x);
            }
        }
    }
};

struct Tape {
    Key last;
    std::array<Domain,P> forbidden;
    explicit Tape(int first) {
        last.fill(-1);
        last[0]=first;
    }
};

struct Search {
    const Problem& pb;
    int shard;
    uint64_t cap,nodes=0;
    bool limited=false;
    Key answer{};
    std::array<Domain,P> domains;
    std::vector<std::pair<int,Domain>> trail;
    std::vector<int> dirty;
    std::vector<Tape> tapes;

    Search(const Problem& p,int id,uint64_t budget):pb(p),shard(id),cap(budget) {
        for (const auto& row:pb.panels) tapes.emplace_back(row[0]);
        for (auto& d:domains) d.set();
        trail.reserve(P*P);
        dirty.reserve(P*P);
    }

    void undo(std::size_t n) {
        while (trail.size()>n) {
            const auto& [i,previous]=trail.back();
            domains[i]=previous;
            trail.pop_back();
        }
    }

    bool restrict(Literal item) {
        const auto [x,y,equal]=item;
        auto& old=domains[x];
        if (!old[y]) return !equal;
        if (old.count()==1) return equal;
        trail.push_back({x,old});
        if (equal) old.reset().set(y);
        else old.reset(y);
        dirty.push_back(x);
        return true;
    }

    int truth(Literal l) const {
        const auto [x,y,equal]=l;
        const auto& d=domains[x];
        if (!d[y]) return equal ? -1 : 1;
        if (d.count()==1) return equal ? 1 : -1;
        return 0;
    }

    bool propagate() {
        for (std::size_t cursor=0;cursor<dirty.size();++cursor) {
            const int x=dirty[cursor];
            if (domains[x].count()==1) {
                int y=0;
                while (!domains[x][y]) ++y;
                for (int j=0;j<P;++j) if (j!=x&&!restrict({j,y,false})) return false;
            }
            for (int id:pb.index[x]) {
                const auto& clause=pb.clauses[id];
                int unknown=0, last=0;
                for (int j=0;j<4;++j) {
                    const int result=truth(clause[j]);
                    if (result==1) {unknown=2;break;}
                    if (result==0) {++unknown;last=j;}
                }
                if (!unknown || (unknown==1&&!restrict(clause[last]))) return false;
            }
        }
        return true;
    }

    bool bind_key() {
        Key owned;
        owned.fill(-1);
        auto place=[&](auto&& self,int x,Domain& visited) -> bool {
            for (int y=0;y<P;++y) if (domains[x][y]&&!visited[y]) {
                visited.set(y);
                if (owned[y]<0||self(self,owned[y],visited)) {owned[y]=x;return true;}
            }
            return false;
        };
        for (int x=0;x<P;++x) {
            Domain visited;
            if (!place(place,x,visited)) return false;
        }
        for (int y=0;y<P;++y) answer[owned[y]]=y;
        return true;
    }

    bool solve(int panel=0,int t=1,int pos=0,int direction=1) {
        if (++nodes>cap) {limited=true;return false;}
        if (panel==int(pb.panels.size())) return bind_key();
        const auto& row=pb.panels[panel];
        if (t==int(row.size())) return solve(panel+1);
        Tape& tape=tapes[panel];
        const int eye=row[t];
        for (int rev=0;rev<(t==1 ? 1 : 2);++rev) {
            if (panel==0&&t>=2&&t<=5&&rev!=((shard>>(t-2))&1)) continue;
            const int move=rev ? -direction : direction;
            const int next=(pos+move+P)%P, other=(pos-move+P)%P;
            const int prior=tape.last[next], alternate=tape.last[other];
            if (prior<0&&tape.forbidden[next][eye]) continue;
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
            tape.last[next]=eye;
            if (solve(panel,t+1,next,move)) return true;
            tape.last[next]=prior;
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
    std::array<int,LEAVES> statuses;
    std::array<uint64_t,LEAVES> nodes;
    #pragma omp parallel for schedule(dynamic)
    for (int i=0;i<LEAVES;++i) {
        Search fit(problem,i,cap);
        const bool sat=fit.solve();
        statuses[i]=sat ? 1 : fit.limited ? -1 : 0;
        solutions[i]=fit.answer;
        nodes[i]=fit.nodes;
    }
    for (int i=0;i<LEAVES;++i) {
        std::cout<<i<<' '<<statuses[i]<<' '<<nodes[i];
        if (statuses[i]==1) for (int x:solutions[i]) std::cout<<' '<<x;
        std::cout<<'\n';
    }
}
