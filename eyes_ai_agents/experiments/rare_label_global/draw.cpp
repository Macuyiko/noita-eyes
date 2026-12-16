#include <algorithm>
#include <array>
#include <cassert>
#include <fstream>
#include <numeric>
#include <random>
#include <vector>
using namespace std;
struct Slot{int row,t;};
int main(int argc,char**argv){
    ifstream f(argv[1]);ofstream out(argv[2]),sample(argv[3]);mt19937_64 rng(stoull(argv[4]));
    vector<vector<int>> rows(9);
    for(auto&r:rows){int n;f>>n;r.resize(n);for(int&c:r)f>>c;}
    array<vector<Slot>,5> slots;
    array<vector<vector<char>>,5> ok;
    array<vector<int>,5> perm;
    for(int size=1;size<=4;++size){
        int n;f>>n;auto&v=slots[size];v.resize(n);
        for(auto&z:v)f>>z.row>>z.t;
        perm[size].resize(n);iota(perm[size].begin(),perm[size].end(),0);
        ok[size].assign(n,vector<char>(n));
        for(int i=0;i<n;++i)for(int j=0;j<n;++j){
            auto [a,t]=v[i];auto [b,u]=v[j];
            ok[size][i][j]=(t==0||rows[a][t-1]!=rows[b][u])&&(t+size==rows[a].size()||rows[a][t+size]!=rows[b][u+size-1]);
        }
    }
    int hist[84]={},named=0,zero=0,label27=0;
    array<long long,5> tries{};
    for(int trial=0;trial<50000;++trial){
        auto draw=rows;
        for(int size=1;size<=4;++size){
            auto &v=slots[size];auto &p=perm[size];
            bool valid=false;
            while(!valid){
                ++tries[size];shuffle(p.begin(),p.end(),rng);valid=true;
                for(int i=0;i<v.size();++i)if(!ok[size][i][p[i]]){valid=false;break;}
            }
            for(int i=0;i<v.size();++i){
                auto [a,t]=v[i];auto [b,u]=v[p[i]];
                copy_n(rows[b].begin()+u,size,draw[a].begin()+t);
            }
        }
        array<bool,83> good;good.fill(true);
        for(auto&r:draw){
            array<bool,83> seen{};
            for(int c:r){if(seen[c])good[c]=false;seen[c]=true;}
        }
        ++hist[count(good.begin(),good.end(),true)];named+=good[0]&&good[27];zero+=good[0];label27+=good[27];
        if(trial%500==0){sample<<trial<<"\n";for(auto&r:draw){for(int c:r)sample<<c<<" ";sample<<"\n";}}
    }
    out<<named<<" "<<zero<<" "<<label27<<"\n";for(int i=0;i<84;++i)if(hist[i])out<<i<<" "<<hist[i]<<"\n";
}
