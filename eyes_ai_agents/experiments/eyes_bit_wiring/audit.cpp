#include <array>
#include <cassert>
#include <cstdint>
#include <fstream>
#include <map>
#include <vector>
using namespace std;
using Perm=array<int,8>;
Perm compose(Perm a,Perm b){Perm p;for(int i=0;i<8;++i)p[i]=a[b[i]];return p;}
int act(Perm a,int word){int w=0;for(int i=0;i<8;++i)if((word>>i)&1)w+=1<<a[i];return w;}
int main(int argc,char**argv){
    ifstream key("full_witness.txt");Perm a,b,I={0,1,2,3,4,5,6,7};for(int&i:a)key>>i;for(int&i:b)key>>i;
    array<int,83> code;map<int,int> label;for(int i=0;i<83;++i){key>>code[i];label[code[i]]=i;}
    vector<Perm> g{I};map<Perm,int> id{{I,0}};
    for(size_t k=0;k<g.size();++k)for(auto t:{a,b}){auto h=compose(g[k],t);if(!id.count(h)){id[h]=g.size();g.push_back(h);}}
    int n=g.size();assert(n==576);
    vector<vector<int>> trans(n,vector<int>(n));
    vector<array<int,83>> inverseRead(n);
    for(int s=0;s<n;++s){
        for(int p=0;p<n;++p)trans[p][s]=id.at(compose(g[s],g[p]));
        for(int x=0;x<83;++x)inverseRead[s][label.at(act(g[s],code[x]))]=x;
    }
    vector<vector<int>> rows(9);
    ifstream fin(argv[1]);for(auto&r:rows){int m;fin>>m;r.resize(m);for(int&x:r)fin>>x;}
    ofstream out(argv[2]);
    for(int mode:{0,2,4}){
        array<int,84> hist={};
        for(int p=0;p<n;++p)for(int q=0;q<n;++q){
            uint64_t words[2]={};
            for(auto&r:rows){int s=0;for(int y:r){int x=inverseRead[s][y];words[x/64]|=uint64_t(1)<<(x%64);
                bool cls=__builtin_popcount(code[x])==mode;s=trans[cls?q:p][s];}}
            ++hist[__builtin_popcountll(words[0])+__builtin_popcountll(words[1])];
        }
        for(int i=0;i<84;++i)if(hist[i])out<<mode<<" "<<i<<" "<<hist[i]<<"\n";
    }
}
