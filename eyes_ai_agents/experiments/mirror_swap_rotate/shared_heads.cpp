#define main standalone_scan
#include "scan.cpp"
#undef main
#include <map>

struct Edge { int from,to,card; };
struct Trie {
    std::vector<std::map<int,int>> heads;
    std::vector<Edge> edges;
    explicit Trie(const Rows& rows):heads(1) {
        for (auto& row:rows) {
            int node=0;
            for (int v:row) {
                auto it=heads[node].find(v);
                if (it==heads[node].end()) {
                    int next=int(heads.size());
                    heads[node][v]=next;
                    heads.emplace_back();
                    edges.push_back({node,next,v});
                    node=next;
                } else node=it->second;
            }
        }
    }
};

bool filter_step(Domains& from,Domains& to,int c,int a,int s,Mask readable,bool& changed) {
    const Mask fixed=Mask(1) << mod(42*a%N);
    std::array<Mask,N> stay,switches;
    Mask heads=readable&from[c]&reflect(rotate(to[c],N-s),a);
    for (int label=0;label<N&&heads;++label) {
        if (label==c) continue;
        Mask destination=rotate(to[label],N-s);
        Mask normal=from[label]&destination;
        Mask swap=reflect(from[label],a)&destination&~fixed;
        stay[label]=normal;
        switches[label]=swap;
        const int options=size(normal);
        if (options==0) heads&=swap;
        else if (options==1) heads&=~(normal|reflect(normal,a))|swap;
        else if (options==2&&normal==reflect(normal,a)) heads&=~normal|swap;
    }
    if (!heads) return false;
    Mask normal_ban=0;
    if (size(heads)<=2) {
        normal_ban=all;
        for (Mask live=heads;live;live&=live-1) {
            int h=low(live);
            normal_ban&=(Mask(1)<<h)|(Mask(1)<<mod(a-h));
        }
    }
    for (int label=0;label<N;++label) {
        Mask p,q;
        if (label==c) {
            p=heads;
            q=rotate(reflect(heads,a),s);
        } else {
            Mask normal=stay[label]&~normal_ban;
            Mask swap=switches[label]&heads;
            p=normal|reflect(swap,a);
            q=rotate(normal|swap,s);
        }
        if (!p||!q) return false;
        changed|=p!=from[label]||q!=to[label];
        from[label]=p;
        to[label]=q;
    }
    return true;
}

bool remove_collisions(Domains& a,bool& changed) {
    Mask used=0;
    for (Mask opts:a) {
        if (!opts) return false;
        if ((opts&(opts-1))==0) {
            if (opts&used) return false;
            used|=opts;
        }
    }
    for (Mask& opts:a) if (opts&(opts-1)) {
        Mask n=opts&~used;
        if (!n) return false;
        changed|=n!=opts;
        opts=n;
    }
    return true;
}

bool fork_filter(Domains& a,const std::map<int,int>& branch,bool& changed) {
    std::vector<int> labels;
    for (const auto& [label,node]:branch) labels.push_back(label);
    for (int subset=1;subset<(1<<labels.size());++subset) {
        Mask union_=0;
        for (int i=0;i<int(labels.size());++i) if ((subset>>i)&1) union_|=a[labels[i]];
        if (size(union_)<__builtin_popcount(subset)) return false;
        if (size(union_)!=__builtin_popcount(subset)) continue;
        for (int i=0;i<int(labels.size());++i) if (!(subset>>i&1)) {
            auto& d=a[labels[i]];
            Mask n=d&~union_;
            if (!n) return false;
            changed|=d!=n;
            d=n;
        }
    }
    return true;
}

int solve_tree(const Trie& t,int a,int s,int k,int iterations,std::vector<Domains>* final=nullptr) {
    Mask read=(Mask(1)<<k)-1;
    Domains free;
    free.fill(all);
    std::vector<Domains> positions(t.heads.size(),free);
    for (auto [from,to,c]:t.edges) {
        positions[from][c]&=read;
        positions[to][c]&=rotate(reflect(read,a),s);
    }
    for (int pass=1;pass<=iterations;++pass) {
        bool changed=false;
        for (auto i=t.edges.rbegin();i!=t.edges.rend();++i) {
            const auto [u,v,c]=*i;
            if (!filter_step(positions[u],positions[v],c,a,s,read,changed)) return -pass;
        }
        for (int i=0;i<int(positions.size());++i) {
            if (!remove_collisions(positions[i],changed)) return -pass;
            if (t.heads[i].size()>1&&!fork_filter(positions[i],t.heads[i],changed)) return -pass;
        }
        if (!match(positions[0])) return -pass;
        for (auto [u,v,c]:t.edges) {
            if (!filter_step(positions[u],positions[v],c,a,s,read,changed)) return -pass;
        }
        if (!changed) {
            if (final) *final=std::move(positions);
            return pass;
        }
    }
    if (final) *final=std::move(positions);
    return iterations+1;
}

#ifndef SHARED_HEADS_LIBRARY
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
    Trie tree(rows);
    std::vector<int> out(jobs.size());
    #pragma omp parallel for schedule(dynamic)
    for (int i=0;i<int(jobs.size());++i) {
        auto [a,s,k]=jobs[i];
        out[i]=solve_tree(tree,a,s,k,passes);
    }
    for (int status:out) std::cout<<status<<'\n';
}
#endif
