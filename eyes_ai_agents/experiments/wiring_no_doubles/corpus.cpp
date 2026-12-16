#include <array>
#include <cassert>
#include <fstream>
#include <vector>
using namespace std;
using Bits=unsigned __int128;
Bits bit(int n){return Bits(1)<<n;}
int main(int argc,char**argv){
    ifstream t("tables"),f(argv[1]);ofstream out(argv[2]),stats(argv[3]);int n,k;t>>n>>k;
    array<int,83> orb;for(auto&x:orb)t>>x;
    vector<vector<unsigned short>> mul(n,vector<unsigned short>(n));
    for(auto&r:mul)for(auto&x:r)t>>x;
    vector<array<unsigned char,83>> read(n);
    for(auto&r:read)for(auto&x:r){int v;t>>v;x=v;}
    vector<int> inv(n);for(auto&x:inv)t>>x;
    vector<vector<int>> rows(9);for(auto&r:rows){int l;f>>l;r.resize(l);for(auto&x:r)f>>x;}
    for(int mode=0;mode<(1<<(k-1));++mode){
        int routes[83];for(int i=0;i<83;++i)routes[i]=(mode>>orb[i])&1;
        long long tested=0,passed=0;int furthest=0;
        for(int a=0;a<n;++a)for(int b=0;b<(mode?n:1);++b){
            ++tested;Bits used=0,blocked=0;int processed=0;bool ok=true;
            const unsigned short* moves[]={mul[a].data(),mul[b].data()};
            const unsigned char* forbid[]={read[inv[a]].data(),read[inv[b]].data()};
            for(const auto&r:rows){
                int state=0;
                for(int y:r){
                    int x=read[state][y],sel=routes[y],z=forbid[sel][x];
                    used|=bit(x);blocked|=bit(z);++processed;
                    if(used&blocked){ok=false;break;}
                    state=moves[sel][state];
                }
                if(!ok)break;
            }
            furthest=max(furthest,processed);
            if(ok){++passed;out<<mode<<" "<<a<<" "<<b<<" "<<__builtin_popcountll((unsigned long long)used)+__builtin_popcountll((unsigned long long)(used>>64))<<"\n";}
        }
        stats<<mode<<" "<<tested<<" "<<passed<<" "<<furthest<<"\n";
    }
}
