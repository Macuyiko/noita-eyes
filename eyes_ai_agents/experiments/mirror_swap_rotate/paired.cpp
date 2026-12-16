#define main standalone_scan
#include "scan.cpp"
#undef main

using Relation=std::array<Mask,N>;

int paired(const Rows& rows,int a,int s,int k,int first,int second) {
    Mask read=(Mask(1)<<k)-1;
    int offset=mod(a+s);
    Mask passive=reflect(read,a)&~(Mask(1)<<mod(42*a%N));
    Relation common;
    for (int x=0;x<N;++x) common[x]=all^(Mask(1)<<x);
    for (auto& row:rows) {
        Relation future;
        for (int x=0;x<N;++x) future[x]=all^(Mask(1)<<x);
        for (auto tick=row.rbegin();tick!=row.rend();++tick) {
            Relation current{};
            for (int x=0;x<N;++x) {
                int nx=mod(x+s), partner=mod(a-x), hit=mod(offset-x);
                Mask avoid=(Mask(1)<<x)|(Mask(1)<<partner);
                if (*tick==first) {
                    if (x>=k) continue;
                    current[x]=rotate(future[hit],N-s)&~avoid;
                    if (partner!=x&&(future[hit]&(Mask(1)<<nx))) current[x]|=Mask(1)<<partner;
                } else if (*tick==second) {
                    current[x]=reflect(future[nx],offset)&read&~avoid;
                    if (partner!=x&&partner<k&&(future[mod(partner+s)]&(Mask(1)<<nx)))
                        current[x]|=Mask(1)<<partner;
                } else {
                    current[x]=rotate(future[nx],N-s);
                    current[x]|=reflect(future[nx],offset)&passive&~avoid;
                    if (passive&(Mask(1)<<x)) current[x]|=rotate(future[hit],N-s)&~avoid;
                    current[x]&=~(Mask(1)<<x);
                }
            }
            if (std::all_of(current.begin(),current.end(),[](Mask w){return w==0;})) return 0;
            future=current;
        }
        for (int x=0;x<N;++x) common[x]&=future[x];
    }
    return std::any_of(common.begin(),common.end(),[](Mask v){return v!=0;}) ? 2 : 1;
}

int main() {
    Rows rows;
    for (auto& row:rows) {
        int n;
        std::cin>>n;
        row.resize(n);
        for (int& c:row) std::cin>>c;
    }
    int np;
    std::cin>>np;
    std::vector<std::array<int,2>> watched(np);
    for (auto& p:watched) std::cin>>p[0]>>p[1];
    std::vector<std::array<int,3>> all;
    int a,s,k;
    while (std::cin>>a>>s>>k) all.push_back({a,s,k});
    std::vector<std::vector<int>> statuses(all.size());
    #pragma omp parallel for schedule(dynamic)
    for (int j=0;j<int(all.size());++j) {
        auto [a,s,k]=all[j];
        for (auto [x,y]:watched) {
            int check=paired(rows,a,s,k,x,y);
            statuses[j].push_back(check);
            if (check!=2) break;
        }
    }
    for (auto& row:statuses) {
        for (int x:row) std::cout<<x<<' ';
        std::cout<<'\n';
    }
}
