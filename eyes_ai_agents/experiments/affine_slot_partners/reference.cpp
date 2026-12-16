#define AFFINE_SLOT_LIBRARY
#include "scan.cpp"

Mask exchange(Mask x,int a,int b) {
    if (((x>>a)&1)!=((x>>b)&1)) x^=(Mask(1)<<a)|(Mask(1)<<b);
    return x;
}

bool primitive_step(Domains& l,Domains& r,int c,int a,int u,int s,Mask initial,bool& modified) {
    Domains left{},right{},b;
    for (int i=0;i<N;++i) b[i]=rotate(r[i],N-s);
    for (Mask eligible=l[c]&initial;eligible;eligible&=eligible-1) {
        int h=low(eligible), p=(a+u*h)%N;
        Domains one;
        bool compatible=true;
        for (int d=0;d<N;++d) {
            one[d]=l[d]&exchange(b[d],h,p);
            if (d==c) one[d]&=Mask(1)<<h;
            else one[d]&=~(Mask(1)<<h);
            if (!one[d]) {compatible=false;break;}
        }
        if (compatible) for (int d=0;d<N;++d) {
            left[d]|=one[d];
            right[d]|=rotate(exchange(one[d],h,p),s);
        }
    }
    if (!left[c]) return false;
    modified|=left!=l||right!=r;
    l=left;
    r=right;
    return true;
}

int verify(const Trie& tree,int a,int u,int s,int k,int passes) {
    Mask read=0;
    if (!k) {
        for (int i=1;i<N;++i) read|=Mask(1)<<((i*i)%N);
    } else read=(Mask(1)<<k)-1;
    Mask dest=0;
    for (int i=0;i<N;++i) if ((read>>i)&1) dest|=Mask(1)<<((a+u*i+s)%N);
    Domains free;
    free.fill(all);
    std::vector<Domains> d(tree.heads.size(),free);
    for (auto [i,j,c]:tree.edges) {
        d[i][c]&=read;
        d[j][c]&=dest;
    }
    for (int n=1;n<=passes;++n) {
        bool modified=false;
        for (auto e=tree.edges.rbegin();e!=tree.edges.rend();++e)
            if (!primitive_step(d[e->from],d[e->to],e->card,a,u,s,read,modified)) return -n;
        for (int i=0;i<int(d.size());++i) {
            if (!remove_collisions(d[i],modified)) return -n;
            if (tree.heads[i].size()>1&&!fork_filter(d[i],tree.heads[i],modified)) return -n;
        }
        if (!match(d[0])) return -n;
        for (auto [i,j,c]:tree.edges)
            if (!primitive_step(d[i],d[j],c,a,u,s,read,modified)) return -n;
        if (!modified) return n;
    }
    return passes+1;
}

int main() {
    Rows rows;
    for (auto& r:rows) {
        int n;
        std::cin>>n;
        r.resize(n);
        for (int& c:r) std::cin>>c;
    }
    int passes;
    std::cin>>passes;
    Trie tree(rows);
    std::vector<std::array<int,4>> keys;
    int a,u,s,k;
    while (std::cin>>a>>u>>s>>k) keys.push_back({a,u,s,k});
    std::vector<int> results(keys.size());
    #pragma omp parallel for schedule(dynamic)
    for (int i=0;i<int(keys.size());++i) {
        auto [a,u,s,k]=keys[i];
        results[i]=verify(tree,a,u,s,k,passes);
    }
    for (int v:results) std::cout<<v<<'\n';
}
