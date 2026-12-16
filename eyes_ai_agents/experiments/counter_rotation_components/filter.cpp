#define main counter_rotation_primary
#include "../counter_rotating_swaps/scan.cpp"
#undef main

constexpr int PAIRS=P*P, TRIPLES=P*P*P;

struct Corpus {
    Book rows;
    std::array<std::array<std::vector<int>,P>,N> occurs;
    explicit Corpus(Book book):rows(std::move(book)) {
        for (int p=0;p<N;++p) for (int t=0;t<int(rows[p].size());++t) {
            occurs[p][rows[p][t]].push_back(t);
        }
    }
};

struct Part {
    std::vector<int> sites;
    int colors;
    int phase;
};

struct Compatibility {
    const Corpus& source;
    std::array<std::vector<uint16_t>,4> pair;
    std::array<std::vector<uint16_t>,8> triple;
    std::array<std::array<bool,512>,4> support2{};
    std::array<std::array<bool,512>,8> support3{};

    explicit Compatibility(const Corpus& b):source(b) {
        for (auto& v:pair) v.resize(PAIRS);
        for (auto& v:triple) v.resize(TRIPLES);
        #pragma omp parallel for schedule(dynamic)
        for (int x=0;x<P;++x) for (int y=0;y<P;++y) {
            if (x==y) continue;
            for (int key=0;key<4;++key) pair[key][P*x+y]=panels({x,y,-1},2,key%2,key/2);
            for (int z=0;z<P;++z) if (z!=x&&z!=y) {
                for (int key=0;key<8;++key) {
                    triple[key][(P*x+y)*P+z]=panels({x,y,z},3,key%4,key/4);
                }
            }
        }
        auto mark=[](auto& bits,const auto& data) {
            for (int mask:data) bits[mask]=true;
            for (int i=0;i<N;++i) for (int mask=0;mask<512;++mask) {
                if (!(mask&(1<<i))) bits[mask]=bits[mask]||bits[mask|(1<<i)];
            }
        };
        for (int i=0;i<4;++i) mark(support2[i],pair[i]);
        for (int i=0;i<8;++i) mark(support3[i],triple[i]);
    }

    int panels(const std::array<int,3>& cards,int count,int colors,int start) const {
        int result=0;
        std::array<std::array<int,3>,2> commands;
        for (auto& m:commands) m.fill(-1);
        for (int i=0;i<count-1;++i) {
            int phase=(colors>>i)&1;
            commands[phase][i+phase]=i+1-phase;
        }
        for (int p=0;p<N;++p) {
            auto layout=cards;
            std::array<const std::vector<int>*,3> times{};
            std::array<std::size_t,3> next{};
            for (int i=0;i<count;++i) times[i]=&source.occurs[p][cards[i]];
            bool valid=true;
            for (;;) {
                int event=1000,symbol=-1;
                for (int i=0;i<count;++i) {
                    if (next[i]<times[i]->size()&&(*times[i])[next[i]]<event) {
                        symbol=i;
                        event=(*times[i])[next[i]];
                    }
                }
                if (symbol<0) break;
                int index=0;
                while (layout[index]!=cards[symbol]) ++index;
                const int other=commands[(start+event)&1][index];
                if (other<0) {
                    valid=false;
                    break;
                }
                ++next[symbol];
                std::swap(layout[index],layout[other]);
            }
            if (valid) result|=1<<p;
        }
        return result;
    }

    bool possible(const Part& part,int panels,const Domains& slots) const {
        const auto& s=part.sites;
        if (s.size()==2) {
            int key=2*part.phase+part.colors;
            if (!support2[key][panels]) return false;
            for (Bits a=slots[s[0]];a;a&=a-1) for (Bits b=slots[s[1]]&~bit(first(a));b;b&=b-1) {
                if ((pair[key][first(a)*P+first(b)]&panels)==panels) return true;
            }
        } else {
            int key=4*part.phase+part.colors;
            if (!support3[key][panels]) return false;
            for (Bits a=slots[s[0]];a;a&=a-1) {
                const int x=first(a);
                for (Bits b=slots[s[1]]&~bit(x);b;b&=b-1) {
                    const int y=first(b);
                    for (Bits c=slots[s[2]]&~(bit(x)|bit(y));c;c&=c-1) {
                        if ((triple[key][(P*x+y)*P+first(c)]&panels)==panels) return true;
                    }
                }
            }
        }
        return false;
    }
};

struct Outcome {
    int base_common=0, base_mixed=-1, common2=0,mixed2=-1,common3=0,mixed3=-1;
};

Outcome screen_components(const Compatibility& cache,const Design& k) {
    const auto [d,s,width,sign]=k;
    const Bits heads=(Bits(1)<<width)-1;
    Families where;
    for (int p=0;p<N;++p) for (int start=0;start<2;++start) {
        const auto& row=cache.source.rows[p];
        std::array<Bits,2> access{heads,heads};
        access[1-start]=rot(heads,start?s:-s);
        const auto& present=cache.source.occurs[p];
        for (int x=0;x<P;++x) {
            Bits state=ALL;
            if (!present[x].empty()) for (int t=int(row.size())-1;t>=0&&state;--t) {
                const int phase=(start+t)&1;
                const int delta=phase?sign*d:d;
                if (row[t]==x) state=access[phase]&rot(state,-delta);
                else state|=rot(state&access[phase],delta);
            }
            where[p][start][x]=state;
        }
    }
    std::array<std::vector<Part>,2> parts;
    for (int start=0;start<2;++start) {
        Bits color0=rot(heads,start?s:0);
        Bits color1=rot(heads,-d-(start?0:s));
        const Bits edges=color0|color1;
        for (int pos=0;pos<P;++pos) {
            if (edges&bit(mod(pos-d))) continue;
            Part p{{pos},0,start};
            int current=pos;
            while (edges&bit(current)) {
                if (color1&bit(current)) p.colors|=1<<((p.sites.size()-1)%2);
                current=mod(current+d);
                p.sites.push_back(current);
            }
            if (p.sites.size()==2||p.sites.size()==3) parts[start].push_back(std::move(p));
        }
    }
    Outcome result;
    auto examine=[&](int mask) {
        Domains available;
        available.fill(ALL);
        for (int p=0;p<N;++p) if (!intersect(available,where[p][(mask>>p)&1])) return;
        if (!matching(available)) return;
        const int uniform=mask==0?1:mask==511?2:0;
        if (uniform) result.base_common|=uniform;
        else if (result.base_mixed<0) result.base_mixed=mask;
        Domains positions{};
        for (int x=0;x<P;++x) for (Bits set=available[x];set;set&=set-1) positions[first(set)]|=bit(x);
        for (int n=2;n<=3;++n) {
            bool ok=true;
            for (int start=0;start<2&&ok;++start) {
                int selection=start?mask:511^mask;
                if (!selection) continue;
                for (const auto& part:parts[start]) {
                    if (int(part.sites.size())==n&&!cache.possible(part,selection,positions)) {
                        ok=false;break;
                    }
                }
            }
            if (!ok) return;
            if (n==2) {
                if (uniform) result.common2|=uniform;
                else if (result.mixed2<0) result.mixed2=mask;
            } else {
                if (uniform) result.common3|=uniform;
                else if (result.mixed3<0) result.mixed3=mask;
            }
        }
    };
    examine(0);
    examine(511);
    for (int mask=1;mask<511&&result.mixed3<0;++mask) examine(mask);
    return result;
}

int main() {
    Book rows;
    for (auto& row:rows) {
        int n;
        std::cin>>n;
        row.resize(n);
        for (int& x:row) std::cin>>x;
    }
    std::vector<Design> keys;
    Design k;
    while (std::cin>>k.d>>k.s>>k.k>>k.sign) keys.push_back(k);
    const Corpus source(std::move(rows));
    const Compatibility lookup(source);
    std::vector<Outcome> results(keys.size());
    #pragma omp parallel for schedule(dynamic)
    for (std::size_t i=0;i<keys.size();++i) results[i]=screen_components(lookup,keys[i]);
    for (const auto& r:results) {
        std::cout<<r.base_common<<' '<<r.base_mixed<<' '<<r.common2<<' '<<r.mixed2<<' '
                 <<r.common3<<' '<<r.mixed3<<'\n';
    }
}
