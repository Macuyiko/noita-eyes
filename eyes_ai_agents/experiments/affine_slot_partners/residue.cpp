#define AFFINE_SLOT_LIBRARY
#include "scan.cpp"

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
    Mask support=0;
    for (int i=1;i<N;++i) support|=Mask(1)<<((i*i)%N);
    std::vector<std::array<int,2>> tasks;
    int u,s;
    while (std::cin>>u>>s) tasks.push_back({u,s});
    std::vector<int> output(tasks.size());
    #pragma omp parallel for schedule(dynamic)
    for (int j=0;j<int(tasks.size());++j) {
        auto [u,s]=tasks[j];
        output[j]=run(tree,Key(N-s,u,s,41,support),passes);
    }
    for (int v:output) std::cout<<v<<'\n';
}
