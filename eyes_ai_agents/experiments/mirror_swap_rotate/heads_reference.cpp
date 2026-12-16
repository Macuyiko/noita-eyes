#define SHARED_HEADS_LIBRARY
#include "shared_heads.cpp"

Mask swap_sites(Mask mask,int h,int j) {
    if (((mask>>h)&1)!=((mask>>j)&1)) mask^=(Mask(1)<<h)|(Mask(1)<<j);
    return mask;
}

bool literal_step(Domains& before,Domains& after,int c,int a,int s,Mask read,bool& changed) {
    Domains in{},out{},back;
    for (int i=0;i<N;++i) back[i]=rotate(after[i],N-s);
    for (Mask candidates=before[c]&read;candidates;candidates&=candidates-1) {
        int i=low(candidates),j=mod(a-i);
        Domains witness;
        bool legal=true;
        for (int x=0;x<N;++x) {
            witness[x]=before[x]&swap_sites(back[x],i,j);
            if (x==c) witness[x]&=Mask(1)<<i;
            else witness[x]&=~(Mask(1)<<i);
            if (!witness[x]) {legal=false;break;}
        }
        if (!legal) continue;
        for (int x=0;x<N;++x) {
            in[x]|=witness[x];
            out[x]|=rotate(swap_sites(witness[x],i,j),s);
        }
    }
    if (!in[c]) return false;
    changed|=in!=before||out!=after;
    before=in;
    after=out;
    return true;
}

int check_literal(std::vector<Domains>& positions,const Trie& tree,int a,int s,int k,int passes) {
    const Mask read=(Mask(1)<<k)-1;
    Mask arrival=0;
    for (int h=0;h<k;++h) arrival|=Mask(1)<<mod(mod(a-h)+s);
    positions.resize(tree.heads.size());
    for (auto& p:positions) p.fill(all);
    for (auto [u,v,c]:tree.edges) {
        positions[u][c]&=read;
        positions[v][c]&=arrival;
    }
    for (int p=1;p<=passes;++p) {
        bool changed=false;
        for (auto e=tree.edges.rbegin();e!=tree.edges.rend();++e) {
            auto [u,v,c]=*e;
            if (!literal_step(positions[u],positions[v],c,a,s,read,changed)) return -p;
        }
        for (int i=0;i<int(positions.size());++i) {
            if (!remove_collisions(positions[i],changed)) return -p;
            if (tree.heads[i].size()>1&&!fork_filter(positions[i],tree.heads[i],changed)) return -p;
        }
        if (!match(positions[0])) return -p;
        for (auto [u,v,c]:tree.edges)
            if (!literal_step(positions[u],positions[v],c,a,s,read,changed)) return -p;
        if (!changed) return p;
    }
    return passes+1;
}

int main() {
    Rows rows;
    for (auto& row:rows) {
        int n;
        std::cin>>n;
        row.resize(n);
        for (int& c:row) std::cin>>c;
    }
    int passes,mode;
    std::cin>>passes>>mode;
    Trie trie(rows);
    std::vector<std::array<int,3>> jobs;
    int a,s,k;
    while (std::cin>>a>>s>>k) jobs.push_back({a,s,k});
    if (!mode) {
        std::vector<int> out(jobs.size());
        #pragma omp parallel for schedule(dynamic)
        for (int i=0;i<int(jobs.size());++i) {
            auto [a,s,k]=jobs[i];
            std::vector<Domains> p;
            out[i]=check_literal(p,trie,a,s,k,passes);
        }
        for (int q:out) std::cout<<q<<'\n';
    } else {
        for (auto [a,s,k]:jobs) {
            std::vector<Domains> p;
            int q=check_literal(p,trie,a,s,k,passes);
            std::cout<<q<<'\n';
            for (auto& row:rows) {
                int node=0;
                for (int label:row) {
                    for (Mask t:p[node]) std::cout<<uint64_t(t)<<' '<<uint64_t(t>>64)<<' ';
                    std::cout<<'\n';
                    node=trie.heads[node].at(label);
                }
            }
        }
    }
}
