#include <algorithm>
#include <array>
#include <iostream>
#include <numeric>
#include <vector>

constexpr int P=83;
constexpr int count=P*P*P;
using Quad=std::array<int,4>;
using Eq=std::array<int,4>;

int mod(int x) {
    const int r=x%P;
    return r<0 ? r+P : r;
}

struct Correct {
    std::array<int,P> inverse{};
    Correct() {
        for (int x=1;x<P;++x) for (int y=1;y<P;++y) if ((x*y)%P==1) inverse[x]=y;
    }
};

struct Row {
    Eq first, second;
};

void add(Eq a,Eq b,std::vector<int>& score,int amount,const Correct& f) {
    int pivot=-1;
    for (int i=0;i<3;++i) if (a[i]) {pivot=i;break;}
    if (pivot<0) {
        if (a[3]) return;
        std::swap(a,b);
        for (int i=0;i<3;++i) if (a[i]) {pivot=i;break;}
        if (pivot<0) return;
    }
    const int mult=mod(b[pivot]*f.inverse[a[pivot]]);
    for (int i=0;i<4;++i) b[i]=mod(b[i]-mult*a[i]);
    int next=-1;
    for (int i=0;i<3;++i) if (b[i]) {next=i;break;}
    auto index=[](const std::array<int,3>& x) {return (x[0]*P+x[1])*P+x[2];};
    if (next<0) {
        if (b[3]) return;
        int first=(pivot+1)%3,second=(pivot+2)%3;
        int inv=f.inverse[a[pivot]];
        const int d=mod(-a[second]*inv);
        std::array<int,3> x{};
        for (x[first]=0;x[first]<P;++x[first]) {
            x[pivot]=mod((a[3]-a[first]*x[first])*inv);
            for (x[second]=0;x[second]<P;++x[second]) {
                if (x[0]) score[index(x)]+=amount;
                x[pivot]+=d;
                if (x[pivot]>=P) x[pivot]-=P;
            }
        }
        return;
    }
    int free=3-pivot-next;
    std::array<int,3> x{}, d{};
    const int ia=f.inverse[a[pivot]],ib=f.inverse[b[next]];
    x[next]=mod(b[3]*ib);
    x[pivot]=mod((a[3]-a[next]*x[next])*ia);
    d[next]=mod(-b[free]*ib);
    d[pivot]=mod((-a[next]*d[next]-a[free])*ia);
    for (x[free]=0;x[free]<P;++x[free]) {
        if (x[0]) score[index(x)]+=amount;
        x[next]+=d[next];
        x[pivot]+=d[pivot];
        if (x[next]>=P) x[next]-=P;
        if (x[pivot]>=P) x[pivot]-=P;
    }
}

std::vector<std::array<int,5>> process(int chart,const std::vector<Quad>& entries,
                                      const std::vector<int>& weights,const Correct& inv) {
    std::array<int,P> q;
    for (int x=0;x<P;++x) q[x]=chart==0 ? x : inv.inverse[mod(x-chart+1)];
    auto feat=[](int x,int y,int c) -> Eq {return {x,y*y%P,y,c};};
    std::vector<Row> rows;
    for (auto [a,b,c,d]:entries) rows.push_back({feat(q[a],q[b],q[c]),feat(q[b],q[c],q[d])});
    std::vector<int> score(count);
    for (int i=0;i<int(rows.size());++i) for (int j=0;j<i;++j) {
        Eq a,b;
        for (int k=0;k<4;++k) {
            a[k]=mod(rows[i].first[k]-rows[j].first[k]);
            b[k]=mod(rows[i].second[k]-rows[j].second[k]);
        }
        add(a,b,score,weights[i]*weights[j],inv);
    }
    std::vector<int> indices(count-P*P);
    std::iota(indices.begin(),indices.end(),P*P);
    const int keep=8;
    std::partial_sort(indices.begin(),indices.begin()+keep,indices.end(),[&](int a,int b){
        if (score[a]!=score[b]) return score[a]>score[b];
        return a<b;
    });
    std::vector<std::array<int,5>> best;
    for (int i=0;i<keep;++i) {
        int k=indices[i];
        best.push_back({chart,k/(P*P),k/P%P,k%P,score[k]});
    }
    return best;
}

int main() {
    int n;
    std::cin>>n;
    std::vector<Quad> entries(n);
    std::vector<int> weights(n);
    for (int i=0;i<n;++i) {
        for (auto& x:entries[i]) std::cin>>x;
        std::cin>>weights[i];
    }
    std::vector<int> charts;
    int chart;
    while(std::cin>>chart) charts.push_back(chart);
    const Correct inv;
    std::vector<std::vector<std::array<int,5>>> ans(charts.size());
    #pragma omp parallel for schedule(dynamic)
    for (int i=0;i<int(charts.size());++i) ans[i]=process(charts[i],entries,weights,inv);
    for (auto& r:ans) for (auto& row:r) {
        for (int v:row) std::cout<<v<<' ';
        std::cout<<'\n';
    }
}
