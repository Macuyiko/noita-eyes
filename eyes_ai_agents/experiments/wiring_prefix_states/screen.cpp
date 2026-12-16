#include <array>
#include <bitset>
#include <cassert>
#include <fstream>
#include <string>
#include <vector>
using namespace std;
constexpr int N=576;
using Table=array<array<int,N>,N>;
static Table M,C;
int main(int argc,char**argv){
    ifstream f(argv[1]);ofstream out(argv[2]);ofstream stats(argv[3]);
    vector<vector<int>> rows(9);
    for(auto&r:rows){int size;f>>size;r.resize(size);for(int& x:r)f>>x;}
    int L[2],R[2],s[2],t[2];
    for(int i=0;i<2;++i)f>>L[i]>>s[i]>>R[i]>>t[i];
    for(auto&r:M)for(int& v:r)f>>v;
    array<int,N>I;for(int& v:I)f>>v;
    int nc;f>>nc;vector<string> bits(nc);for(auto&b:bits)f>>b;
    int read[N][83];for(auto&r:read)for(int&v:r)f>>v;
    for(int k=0;k<N;++k)for(int v=0;v<N;++v)C[k][v]=M[M[k][v]][I[k]];
    vector<vector<int>> maps(N*N);
    // If (E,F) is a conjugate of (A,B), save every conjugator bringing it back.
    for(int k=0;k<N;++k)maps[N*C[k][1]+C[k][2]].push_back(I[k]);
    vector<bool> seen(N*N,false);int reps=0;long long hits=0;
    for(int u=0;u<N;++u)for(int v=0;v<N;++v){
        if(seen[N*u+v])continue;++reps;
        for(int k=0;k<N;++k)seen[N*C[k][u]+C[k][v]]=true;
        // A match would generate both target wirings; generate the subgroup exactly.
        vector<int> stack{0};bitset<N> field;field.set(0);
        for(size_t i=0;i<stack.size();++i)for(int m:{u,v}){
            int n=M[stack[i]][m];if(!field[n]){field.set(n);stack.push_back(n);}
        }
        if(stack.size()!=N)continue;
        for(int id=0;id<nc;++id){
            auto&bit=bits[id];
            auto state=[&](int row,int n){int z=0;for(int j=0;j<n;++j)z=M[z][bit[rows[row][j]]=='1'?v:u];return z;};
            int e=M[state(R[0],t[0])][I[state(L[0],s[0])]];
            int g=M[state(R[1],t[1])][I[state(L[1],s[1])]];

            int last_a=-1,last_b=-1;
            for(int k:maps[N*e+g]){
                int a=C[k][u],b=C[k][v];
                // Centralizers of the target pair commute with the generated group.
                if(a==last_a && b==last_b)continue;
                last_a=a;last_b=b;
                bitset<83> needed;
                for(const auto&row:rows){int z=0;for(int y:row){int x=read[I[z]][y];
                    if(x>=0)needed.set(x);z=M[z][bit[y]=='1'?b:a];
                }}
                out<<id<<" "<<a<<" "<<b<<" "<<needed.count()<<"\n";++hits;
            }
        }
    }
    stats<<reps<<" "<<hits<<"\n";
}
