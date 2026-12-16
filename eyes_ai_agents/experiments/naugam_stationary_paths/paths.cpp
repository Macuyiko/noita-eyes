#include <algorithm>
#include <array>
#include <iostream>
#include <vector>
using Row=std::vector<int>;
std::vector<Row> rows;
std::array<int,4> chosen;
std::array<int,83> index_by_label;
void check(int k) {
    std::vector<Row> proj;
    for(const auto& row:rows) {
        Row v;
        int last=-1,run=0;
        for(int c:row) {
            int i=index_by_label[c];
            if(i<0) continue;
            run=(last==i)?run+1:1; last=i;
            if(run>=k) return;
            v.push_back(i);
        }
        proj.push_back(v);
    }
    std::array<int,4> order={0,1,2,3};
    do {
        bool ok=true;
        for(const auto& row:proj) {
            auto local=order;
            for(int i:row) {
                int j=0;
                while(local[j]!=i) ++j;
                if(j==k-1) {ok=false;break;}
                std::swap(local[j],local[j+1]);
            }
            if(!ok) break;
        }
        if(ok) {
            for(int j=0;j<k;j++) std::cout<<chosen[order[j]]<<" ";
            std::cout<<"\n";
            return;
        }
    } while(std::next_permutation(order.begin(), order.begin()+k));
}
void enumerate(int n,int k,int depth,int lo) {
    if(depth==k) {check(k); return;}
    for(int c=lo;c<=n-k+depth;c++) {
        chosen[depth]=c;index_by_label[c]=depth;
        enumerate(n,k,depth+1,c+1);
        index_by_label[c]=-1;
    }
}
int main(int argc,char**argv) {
    int n,m;
    std::cin>>n>>m;
    for(int i=0;i<m;i++) {
        int l;std::cin>>l;Row r(l);
        for(int& c:r) std::cin>>c;
        rows.push_back(r);
    }
    index_by_label.fill(-1);
    for(int k=2;k<=4;k++) enumerate(n,k,0,0);
}
