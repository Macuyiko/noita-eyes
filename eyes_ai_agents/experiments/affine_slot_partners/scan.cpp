#define SHARED_HEADS_LIBRARY
#include "../mirror_swap_rotate/shared_heads.cpp"

struct Table {
    std::array<int,N> mapping;
    std::array<std::array<Mask,256>,11> blocks{};
    Table(int a,int u) {
        for (int h=0;h<N;++h) mapping[h]=mod((a+u*h)%N);
        for (int q=0;q<11;++q) for (int b=1;b<256;++b) {
            int where=q*8+__builtin_ctz(b);
            blocks[q][b]=blocks[q][b&(b-1)];
            if (where<N) blocks[q][b]|=Mask(1)<<mapping[where];
        }
    }
    Mask apply(Mask bits) const {
        Mask value=0;
        for (auto& part:blocks) {
            value|=part[int(bits&255)];
            bits>>=8;
            if (!bits) break;
        }
        return value;
    }
};

struct Key {
    int a,u,s,k,reciprocal;
    Table move,invert;
    Mask touched,active;

    static int inverse(int u) {
        for (int d=1;d<N;++d) if ((u*d)%N==1) return d;
        std::abort();
    }
    Key(int a,int u,int s,int k,Mask support=0):a(a),u(u),s(s),k(k),reciprocal(inverse(u)),
        move(a,u), invert(mod(-(a*reciprocal)%N),reciprocal),
        touched(0),active(support ? support : (Mask(1)<<k)-1) {
        for (int h=0;h<N;++h) if (move.mapping[h]!=h) touched|=Mask(1)<<h;
    }
};

bool step(Domains& left,Domains& right,int card,const Key& key,bool& changed) {
    Domains stay,passive;
    Mask heads=left[card]&key.active&key.invert.apply(rotate(right[card],N-key.s));
    for (int c=0;c<N&&heads;++c) {
        if (c==card) continue;
        Mask end=rotate(right[c],N-key.s);
        Mask before=left[c]&end;
        Mask swap=key.invert.apply(left[c])&end&key.touched;
        stay[c]=before;
        passive[c]=swap;
        int count=size(before);
        if (!count) heads&=swap;
        else if (count==1) heads&=~(before|key.invert.apply(before))|swap;
        else if (count==2) heads&=~(before&key.invert.apply(before)&key.touched)|swap;
    }
    if (!heads) return false;
    Mask blocked=0;
    if (size(heads)<=2) {
        blocked=all;
        for (Mask h=heads;h;h&=h-1) {
            int i=low(h);
            blocked &=(Mask(1)<<i)|(Mask(1)<<key.move.mapping[i]);
        }
    }
    for (int c=0;c<N;++c) {
        Mask l,r;
        if (c==card) {
            l=heads;
            r=rotate(key.move.apply(heads),key.s);
        } else {
            Mask keep=stay[c]&~blocked;
            Mask swap=passive[c]&heads;
            l=keep|key.move.apply(swap);
            r=rotate(keep|swap,key.s);
        }
        if (!l||!r) return false;
        changed|=l!=left[c]||r!=right[c];
        left[c]=l;
        right[c]=r;
    }
    return true;
}

int run(const Trie& tree,const Key& key,int passes) {
    Domains empty;
    empty.fill(all);
    std::vector<Domains> deck(tree.heads.size(),empty);
    for (auto [u,v,c]:tree.edges) {
        deck[u][c]&=key.active;
        deck[v][c]&=rotate(key.move.apply(key.active),key.s);
    }
    for (int p=1;p<=passes;++p) {
        bool changed=false;
        for (auto e=tree.edges.rbegin();e!=tree.edges.rend();++e) {
            auto [u,v,c]=*e;
            if (!step(deck[u],deck[v],c,key,changed)) return -p;
        }
        for (int i=0;i<int(deck.size());++i) {
            if (!remove_collisions(deck[i],changed)) return -p;
            if (tree.heads[i].size()>1&&!fork_filter(deck[i],tree.heads[i],changed)) return -p;
        }
        if (!match(deck[0])) return -p;
        for (auto [u,v,c]:tree.edges)
            if (!step(deck[u],deck[v],c,key,changed)) return -p;
        if (!changed) return p;
    }
    return passes+1;
}

#ifndef AFFINE_SLOT_LIBRARY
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
    Trie tree(rows);
    std::vector<std::array<int,4>> tasks;
    int a,u,s,k;
    while (std::cin>>a>>u>>s>>k) tasks.push_back({a,u,s,k});
    std::vector<int> output(tasks.size());
    #pragma omp parallel for schedule(dynamic)
    for (int j=0;j<int(tasks.size());++j) {
        auto [a,u,s,k]=tasks[j];
        output[j]=run(tree,Key(a,u,s,k),passes);
    }
    for (int v:output) std::cout<<v<<'\n';
}
#endif
