#include <cstdint>
using Bits=uint64_t;
bool repair(const vector<Edge>& e,Bits alive,int budget,Bits& result){
    int src[83]{},dst[83]{};
    Bits cells=alive;
    while(cells){
        int i=__builtin_ctzll(cells);cells&=cells-1;
        int a=src[e[i].x]-1,b=dst[e[i].y]-1;
        int j=(a>=0&&e[a].y!=e[i].y)?a:((b>=0&&e[b].x!=e[i].x)?b:-1);
        if(j>=0){
            if(!budget)return false;
            return repair(e,alive^(Bits(1)<<i),budget-1,result)||repair(e,alive^(Bits(1)<<j),budget-1,result);
        }
        src[e[i].x]=dst[e[i].y]=i+1;
    }
    result=alive;return true;
}
