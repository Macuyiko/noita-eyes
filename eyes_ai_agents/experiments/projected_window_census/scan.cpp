#include <algorithm>
#include <array>
#include <iostream>
#include <tuple>
#include <vector>

constexpr int P=83, PANELS=9, MINIMUM=16;
constexpr std::array<int,3> thresholds{3,5,7};
using Word=std::vector<int>;
using Book=std::array<Word,PANELS>;

struct Best {
    int repeated=-1,length=0,p=0,i=0,q=0,j=0;
    auto score() const {return std::tuple(repeated,length,-p,-i,-q,-j);}
};

struct Result {
    Best best;
    std::array<int,3> coverage{};
    std::array<int,3> suffixes{};
};

int drop(int raw,int axis) {
    const int a=raw/25,b=raw/5%5,c=raw%5;
    if (axis==0) return b*5+c;
    if (axis==1) return a*5+c;
    return a*5+b;
}

void constrain(int old,int value,const Word& other,int delta,int& start) {
    if (old>=start && other[old+delta]!=value) start=old+1;
}

Result profile(const Book& raw,int axis) {
    Book projection=raw;
    for (auto& row:projection) for (auto& x:row) x=drop(x,axis);
    std::array<Book,3> covered;
    for (auto& q:covered) for (int i=0;i<PANELS;++i) q[i].resize(raw[i].size()+1);
    Result output;
    for (int p=0;p<PANELS;++p) for (int q=p;q<PANELS;++q) {
        const int n=int(raw[p].size()),m=int(raw[q].size());
        const auto& a=raw[p];
        const auto& b=raw[q];
        const auto& x=projection[p];
        const auto& y=projection[q];
        for (int delta=p==q ? 1 : 1-n;delta<m;++delta) {
            const int begin=std::max(0,-delta),end=std::min(n,m-delta);
            std::array<int,P> last_a,last_b;
            std::array<int,25> last_x,last_y;
            last_a.fill(-1);
            last_b.fill(-1);
            last_x.fill(-1);
            last_y.fill(-1);
            std::array<int,25> count{};
            int left=begin, raw_left=begin, kept_left=begin, distinction=0, last_mismatch=-1;
            for (int i=begin;i<end;++i) {
                const int j=i+delta;
                constrain(last_a[a[i]],b[j],b,delta,raw_left);
                // Last right-side indices use the left coordinate system too.
                constrain(last_b[b[j]],a[i],a,0,raw_left);
                last_a[a[i]]=last_b[b[j]]=i;
                constrain(last_x[x[i]],y[j],y,delta,left);
                constrain(last_y[y[j]],x[i],x,0,left);
                last_x[x[i]]=last_y[y[j]]=i;
                if (p==q) left=std::max(left,i-delta+1);
                if (x[i]!=y[j]) last_mismatch=i;
                distinction+=count[x[i]]++==0;
                while (kept_left<left) distinction-=--count[x[kept_left++]]==0;
                const int length=i-left+1;
                if (length<MINIMUM || raw_left<=left || last_mismatch<left) continue;
                const int repeat=length-distinction;
                Best k{repeat,length,p,left,q,left+delta};
                if (k.score()>output.best.score()) output.best=k;
                for (int h=0;h<3;++h) if (repeat>=thresholds[h]) {
                    auto& c=covered[h];
                    ++output.suffixes[h];
                    ++c[p][left];
                    --c[p][i+1];
                    ++c[q][left+delta];
                    --c[q][j+1];
                }
            }
        }
    }
    for (int h=0;h<3;++h) for (const auto& row:covered[h]) {
        int layers=0;
        for (std::size_t i=0;i+1<row.size();++i) {
            layers+=row[i];
            output.coverage[h]+=layers>0;
        }
    }
    return output;
}

int main() {
    int n;
    std::cin>>n;
    std::vector<Book> data(n);
    for (auto& book:data) for (auto& row:book) {
        int n;
        std::cin>>n;
        row.resize(n);
        for (int& x:row) std::cin>>x;
    }
    std::vector<std::array<Result,3>> all(n);
    #pragma omp parallel for schedule(dynamic)
    for (int i=0;i<n;++i) for (int axis=0;axis<3;++axis) all[i][axis]=profile(data[i],axis);
    for (auto& book:all) for (const auto& a:book) {
        const auto b=a.best;
        std::cout<<b.repeated<<' '<<b.length<<' '<<b.p<<' '<<b.i<<' '<<b.q<<' '<<b.j;
        for (auto x:a.coverage) std::cout<<' '<<x;
        for (auto x:a.suffixes) std::cout<<' '<<x;
        std::cout<<'\n';
    }
}
