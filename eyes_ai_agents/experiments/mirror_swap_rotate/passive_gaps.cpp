#define SHARED_HEADS_LIBRARY
#include "shared_heads.cpp"

struct Demand {
    int count;
    std::vector<int> eligible;
};

bool match_demands(const std::vector<Demand>& all,int n) {
    std::vector<int> assignment(n,-1);
    for (int item=0;item<int(all.size());++item) for (int copy=0;copy<all[item].count;++copy) {
        std::vector<bool> seen(n);
        auto augment=[&](auto&& rec,int x)->bool {
            for (int t:all[x].eligible) {
                if (seen[t]) continue;
                seen[t]=true;
                if (assignment[t]<0||rec(rec,assignment[t])) {
                    assignment[t]=x;
                    return true;
                }
            }
            return false;
        };
        if (!augment(augment,item)) return false;
    }
    return true;
}

std::array<int,3> check(const Rows& rows,const Trie& tree,int a,int s,int k,int passes) {
    std::vector<Domains> domain;
    const int prior=solve_tree(tree,a,s,k,passes,&domain);
    if (prior<0) return {prior,0,0};
    int total=0, mandatory=0;
    for (auto& row:rows) {
        std::vector<int> nodes{0};
        std::vector<Mask> heads;
        for (int c:row) {
            heads.push_back(domain[nodes.back()][c]);
            nodes.push_back(tree.heads[nodes.back()].at(c));
        }
        std::array<int,N> last;
        last.fill(-1);
        std::vector<Demand> demands;
        for (int end=0;end<int(row.size());++end) {
            int c=row[end], start=last[c];
            last[c]=end;
            if (start < 0) continue;
            std::vector<Mask> normal(end-start+1), passive(normal.size()), future(normal.size());
            future.back()=heads[end];
            for (int t=end-1;t>start;--t) {
                auto j=t-start;
                Mask possible=domain[nodes[t]][c];
                Mask forbidden=0;
                if (size(heads[t])<=2) {
                    forbidden=all;
                    for (Mask h=heads[t];h;h&=h-1) {
                        int slot=low(h);
                        forbidden&=(Mask(1)<<slot)|(Mask(1)<<mod(a-slot));
                    }
                }
                normal[j]=possible&~forbidden;
                passive[j]=possible&reflect(heads[t],a)&~(Mask(1)<<mod(42*a%N));
                Mask pre=rotate(future[j+1],N-s);
                future[j]=(pre&normal[j])|(reflect(pre,a)&passive[j]);
            }
            constexpr int inf=1000;
            const Mask entry=domain[nodes[start+1]][c]&rotate(reflect(heads[start],a),s);
            Mask no_hits=entry;
            for (int j=1;j<end-start&&no_hits;++j)
                no_hits=rotate(no_hits&normal[j],s)&future[j+1];
            if (no_hits&heads[end]) continue;

            std::array<int,N> costs;
            costs.fill(inf);
            for (Mask x=entry&future[1];x;x&=x-1) costs[low(x)]=0;
            std::vector<int> eligible;
            for (int j=1;j<end-start;++j) {
                std::array<int,N> next;
                next.fill(inf);
                int can_hit=0;
                for (int i=0;i<N;++i) {
                    if (costs[i]==inf) continue;
                    Mask b=Mask(1)<<i;
                    int n=mod(i+s);
                    if ((normal[j]&b)&&(future[j+1]&(Mask(1)<<n)))
                        next[n]=std::min(next[n],costs[i]);
                    int p=mod(mod(a-i)+s);
                    if ((passive[j]&b)&&(future[j+1]&(Mask(1)<<p))) {
                        next[p]=std::min(next[p],costs[i]+1);
                        can_hit=1;
                    }
                }
                if (can_hit) eligible.push_back(start+j);
                costs=next;
            }
            const int minimum=*std::min_element(costs.begin(),costs.end());
            if (minimum==inf) return {0,total,mandatory};
            if (minimum>0) {
                total+=minimum;
                mandatory+=int(eligible.size())==minimum ? minimum : 0;
                demands.push_back({minimum,std::move(eligible)});
            }
        }
        if (!match_demands(demands,int(row.size()))) return {-100,total,mandatory};
    }
    return {1,total,mandatory};
}

int main() {
    Rows rows;
    for (auto& row:rows) {
        int n;
        std::cin>>n;
        row.resize(n);
        for (int& c:row) std::cin>>c;
    }
    int passes;
    std::cin>>passes;
    std::vector<std::array<int,3>> jobs;
    int a,s,k;
    while (std::cin>>a>>s>>k) jobs.push_back({a,s,k});
    Trie trie(rows);
    std::vector<std::array<int,3>> out(jobs.size());
    #pragma omp parallel for schedule(dynamic)
    for (int j=0;j<int(jobs.size());++j) {
        auto [a,s,k]=jobs[j];
        out[j]=check(rows,trie,a,s,k,passes);
    }
    for (auto [status,count,fixed]:out) std::cout<<status<<' '<<count<<' '<<fixed<<'\n';
}
