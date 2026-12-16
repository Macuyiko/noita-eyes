#include <algorithm>
#include <array>
#include <iostream>
#include <vector>

const int n=83;
using Panels=std::array<std::vector<int>,9>;

int trial(const Panels& panels,int a,int s,int width,int first,int second) {
    using Out=std::array<std::vector<int>,3>;
    std::vector<Out> states(n*n);
    for (int u=0;u<n;++u) for (int v=0;v<n;++v) {
        if (u==v) continue;
        int id=u*n+v;
        for (int h=0;h<width;++h) {
            int peer=(a-h+n)%n;
            auto physical=[&](int x) {
                int k=x==h ? peer : x==peer ? h : x;
                return (k+s)%n;
            };
            int which=h==u ? 0 : h==v ? 1 : 2;
            auto& paths=states[id][which];
            int j=physical(u)*n+physical(v);
            if (std::find(paths.begin(),paths.end(),j)==paths.end()) paths.push_back(j);
        }
    }
    std::array<bool,n*n> same_root;
    same_root.fill(true);
    for (const auto& row:panels) {
        std::array<bool,n*n> next;
        next.fill(true);
        for (auto p=row.rbegin();p!=row.rend();++p) {
            int e=*p==first ? 0 : *p==second ? 1 : 2;
            bool any=false;
            std::array<bool,n*n> current;
            for (int x=0;x<n*n;++x) {
                const auto& paths=states[x][e];
                current[x]=std::any_of(paths.begin(),paths.end(),[&](int y){return next[y];});
                any|=current[x];
            }
            if (!any) return 0;
            next=current;
        }
        for (int i=0;i<n*n;++i) same_root[i]&=next[i];
    }
    return std::any_of(same_root.begin(),same_root.end(),[](bool b){return b;}) ? 2 : 1;
}

int main() {
    Panels data;
    for (auto& row:data) {
        int k;
        std::cin>>k;
        row.resize(k);
        for (int& i:row) std::cin>>i;
    }
    int a,s,k,x,y;
    while (std::cin>>a>>s>>k>>x>>y) std::cout<<trial(data,a,s,k,x,y)<<'\n';
}
