#include <algorithm>
#include <array>
#include <iostream>
#include <numeric>
#include <vector>
using Board=std::array<int,11>;
struct Brute {
    std::vector<std::vector<int>> traces;std::vector<int> order,attachments;
    Board initial,occupied{},must_head{};
    int k;
    bool literal(){
        for(const auto& row:traces){
            Board pos=initial;
            for(int c:row){
                int h=pos[c];if(h%2==0)return false;
                int t=h+1,z=attachments[(h-1)/2];
                for(int v=0;v<=2*k;v++){
                    int p=pos[v];pos[v]=(p==h?t:p==t?z:p==z?h:p);
                }
            }
        }return true;
    }
    bool boards(int num){
        if(num>2*k)return literal();
        int c=order[num];
        for(int p=0;p<=2*k;p++)if(!occupied[p] && (!must_head[c] || p%2)){
            initial[c]=p;occupied[p]=1;
            if(boards(num+1))return true;
            occupied[p]=0;
        }
        return false;
    }
    bool charts(int u){
        if(u==k)return boards(0);
        for(int q=0;q<=2*u;q++){attachments[u]=q;if(charts(u+1))return true;}
        return false;
    }
};
int main(){int k,nrows;
while(std::cin>>k>>nrows){
    Brute b;b.k=k;b.attachments.resize(k);b.order.resize(2*k+1);
    std::iota(b.order.begin(),b.order.end(),0);
    for(int i=0;i<nrows;i++){
        int n;std::cin>>n;std::vector<int> row(n);for(int &c:row)std::cin>>c;
        if(n)b.must_head[row.front()]=1;b.traces.push_back(row);
    }
    std::stable_sort(b.order.begin(),b.order.end(),[&](int a,int c){return b.must_head[a]>b.must_head[c];});
    std::cout<<b.charts(0)<<"\n";
}}
