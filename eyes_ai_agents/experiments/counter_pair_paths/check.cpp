#include <algorithm>
#include <array>
#include <cstdint>
#include <iostream>
#include <map>
#include <vector>

constexpr int P=83, COUNT=P*P;
using Bits=unsigned __int128;

struct Node {
    int depth;
    std::map<int,int> children;
};

int main() {
    std::array<std::vector<int>,2> heads;
    for (auto& a:heads) {
        int n;
        std::cin>>n;
        a.resize(n);
        for (int& x:a) std::cin>>x;
    }
    int rows;
    std::cin>>rows;
    std::vector<Node> nodes{{0,{}}};
    for (int p=0;p<rows;++p) {
        int n,j=0;
        std::cin>>n;
        for (int i=0;i<n;++i) {
            int v;
            std::cin>>v;
            auto hit=nodes[j].children.find(v);
            if (hit!=nodes[j].children.end()) j=hit->second;
            else {
                int depth=nodes[j].depth+1;
                int next=nodes.size();
                nodes[j].children[v]=next;
                nodes.push_back({depth,{}});
                j=next;
            }
        }
    }
    std::array<std::array<std::vector<std::vector<int>>,3>,2> successors;
    for (int phase=0;phase<2;++phase) for (auto& type:successors[phase]) type.resize(COUNT);
    for (int phase=0;phase<2;++phase) for (int a=0;a<P;++a) for (int b=0;b<P;++b) {
        if (a==b) continue;
        for (int h:heads[phase]) {
            int r=h+(phase?-1:1);
            auto emit=[&](int x) {return x==h?r:x==r?h:x;};
            int type=h==a?1:h==b?2:0;
            auto& to=successors[phase][type][a*P+b];
            int next=emit(a)*P+emit(b);
            if (std::find(to.begin(),to.end(),next)==to.end()) to.push_back(next);
        }
    }
    int x,y,verified=0,errors=0;
    while (std::cin>>x>>y) {
        std::array<Bits,P> expectation;
        for (auto& mask:expectation) {
            uint64_t lo,hi;
            std::cin>>lo>>hi;
            mask=Bits(lo)|(Bits(hi)<<64);
        }
        std::vector<std::vector<uint8_t>> d(nodes.size(),std::vector<uint8_t>(COUNT,1));
        for (std::size_t i=nodes.size();i>0;) {
            --i;
            auto& node=nodes[i];
            for (int j=0;j<P;++j) d[i][j*P+j]=0;
            for (auto [v,child]:node.children) {
                const int type=v==x?1:v==y?2:0;
                const auto& gotoes=successors[node.depth%2][type];
                for (int q=0;q<COUNT;++q) if (d[i][q]) {
                    bool valid=false;
                    for (int to:gotoes[q]) valid|=d[child][to]!=0;
                    d[i][q]=valid;
                }
            }
        }
        for (int a=0;a<P;++a) for (int b=0;b<P;++b) {
            if (int((expectation[a]>>b)&1)!=d[0][a*P+b]) ++errors;
        }
        ++verified;
    }
    std::cout<<verified<<' '<<errors<<' '<<nodes.size()<<'\n';
}
