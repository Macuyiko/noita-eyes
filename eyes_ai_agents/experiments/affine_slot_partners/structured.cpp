#define AFFINE_SLOT_LIBRARY
#include "scan.cpp"

struct Order {
    std::array<int,N> position, deck;
};

Order from_positions(std::array<int,N> xs) {
    Order ret;
    ret.position=xs;
    for (int c=0;c<N;++c) ret.deck[xs[c]]=c;
    return ret;
}

std::vector<Order> make_orders(int mode) {
    std::vector<Order> out;
    if (mode==0) {
        for (int a=1;a<N;++a) {
            std::array<int,N> q;
            for (int c=0;c<N;++c) q[c]=a*c%N;
            out.push_back(from_positions(q));
        }
        return out;
    }
    std::array<int,3> axes{0,1,2};
    do {
        std::array<int,5> glyphs{0,1,2,3,4};
        do {
            std::array<int,N> ranks,xs,number;
            for (int c=0;c<N;++c) {
                std::array<int,3> digits{c/25,c/5%5,c%5};
                ranks[c]=25*glyphs[digits[axes[0]]]+5*glyphs[digits[axes[1]]]+glyphs[digits[axes[2]]];
                number[c]=c;
            }
            std::sort(number.begin(),number.end(),[&](int a,int b){return ranks[a]<ranks[b];});
            for (int i=0;i<N;++i) xs[number[i]]=i;
            out.push_back(from_positions(xs));
        } while(std::next_permutation(glyphs.begin(),glyphs.end()));
    } while(std::next_permutation(axes.begin(),axes.end()));
    return out;
}

bool valid(const std::vector<std::vector<int>>& rows,const Order& q,int cut,int a,int u,int s,Mask read) {
    for (auto& row:rows) {
        auto position=q.position, slots=q.deck;
        int phase=cut;
        for (int c:row) {
            int prior=position[c];
            int h=mod(prior+phase);
            if (!(read&(Mask(1)<<h))) return false;
            int mirror=mod(mod((a+u*h)%N)-phase);
            std::swap(position[c],position[slots[mirror]]);
            std::swap(slots[prior],slots[mirror]);
            phase=mod(phase+s);
        }
    }
    return true;
}

int main() {
    int n, mode, shape;
    std::cin>>n>>mode>>shape;
    std::vector<std::vector<int>> rows(n);
    for (auto& row:rows) {
        int steps;
        std::cin>>steps;
        row.resize(steps);
        for (int& c:row) std::cin>>c;
    }
    Mask read=0;
    if (shape==28) read=(Mask(1)<<28)-1;
    else for (int i=1;i<N;++i) read|=Mask(1)<<((i*i)%N);
    auto charts=make_orders(mode);
    std::vector<std::array<int,3>> settings;
    int a,u,s;
    while (std::cin>>a>>u>>s) settings.push_back({a,u,s});
    std::vector<std::array<int,5>> fits;
    long long survivors=0;
    #pragma omp parallel for schedule(dynamic) reduction(+:survivors)
    for (int i=0;i<int(charts.size());++i) {
        auto& q=charts[i];
        for (int cut=0;cut<N;++cut) {
            bool readable=std::all_of(rows.begin(),rows.end(),[&](auto& r){
                return (read&(Mask(1)<<mod(q.position[r[0]]+cut)))!=0;
            });
            if (!readable) continue;
            survivors+=settings.size();
            for (auto [a,u,s]:settings) if (valid(rows,q,cut,a,u,s,read)) {
                #pragma omp critical
                fits.push_back({i,cut,a,u,s});
            }
        }
    }
    std::sort(fits.begin(),fits.end());
    for (auto& k:fits) {
        for (auto& x:k) std::cout<<x<<' ';
        std::cout<<'\n';
    }
    std::cout<<"TOTAL "<<charts.size()<<' '<<survivors<<'\n';
}
