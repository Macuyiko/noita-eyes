#include <array>
#include <bitset>
#include <cassert>
#include <fstream>
#include <set>
#include <string>
#include <vector>
using namespace std;
constexpr int n=576;
static int mul[n][n],inv[n],chg[n][n];
int main(int argc,char**argv){
 ifstream f(argv[1]);array<vector<int>,9> rows;
 for(auto&r:rows){int m;f>>m;r.resize(m);for(int&x:r)f>>x;}
 int panel[4],length[4];for(int i=0;i<4;++i)f>>panel[i]>>length[i];
 for(auto&r:mul)for(int&x:r)f>>x;for(int&x:inv)f>>x;
 int count;f>>count;vector<string> patterns(count);for(auto& s:patterns)f>>s;
 vector<vector<int>> target(n*n);
 for(int k=0;k<n;++k){
    for(int j=0;j<n;++j)chg[k][j]=mul[mul[inv[k]][j]][k];
    target[n*chg[k][1]+chg[k][2]].push_back(k);
 }
 set<array<int,3>> hits;
 for(int u=0;u<n;++u){
    bool canonical=true;for(int k=0;k<n;++k)if(chg[k][u]<u)canonical=false;
    if(!canonical)continue;
    for(int v=0;v<n;++v){
        bitset<n> seen;vector<int> orbit{0};seen.set(0);
        for(size_t i=0;i<orbit.size();++i)for(int t:{u,v}){
            int j=mul[t][orbit[i]];if(!seen[j]){seen.set(j);orbit.push_back(j);}
        }
        if(orbit.size()!=n)continue;
        for(int c=0;c<count;++c){
            int d[4];for(int j=0;j<4;++j){
                int z=0;for(int t=0;t<length[j];++t)z=mul[inv[patterns[c][rows[panel[j]][t]]=='1'?v:u]][z];
                d[j]=z;
            }
            int ra=mul[inv[d[1]]][d[0]],rb=mul[inv[d[3]]][d[2]];
            for(int k:target[ra*n+rb])hits.insert({c,chg[inv[k]][u],chg[inv[k]][v]});
        }
    }
 }
 ofstream out(argv[2]);for(auto h:hits)out<<h[0]<<" "<<h[1]<<" "<<h[2]<<"\n";
}
