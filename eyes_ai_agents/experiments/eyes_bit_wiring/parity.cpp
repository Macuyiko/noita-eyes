#include <array>
#include <cassert>
#include <fstream>
#include <vector>
using namespace std;
int main(int argc,char**argv){
    ifstream f(argv[1]);int n;f>>n;assert(n==576);
    vector<vector<int>> rows(9);
    for(auto&r:rows){int l;f>>l;r.resize(l);for(int&c:r)f>>c;}
    vector<int> parity(83);for(int&p:parity)f>>p;
    vector<array<int,83>> dec(n);for(auto&r:dec)for(int&v:r)f>>v;
    vector<vector<int>> step(n,vector<int>(n));for(auto&r:step)for(int&v:r)f>>v;
    vector<int> hist(84);ofstream fit(argv[3]);
    for(int a=0;a<n;++a)for(int b=0;b<n;++b){
        unsigned __int128 used=0;
        for(auto&r:rows){int state=0;for(int c:r){
            used|=(unsigned __int128)1<<dec[state][c];state=step[parity[c]?b:a][state];
        }}
        int ns=__builtin_popcountll((unsigned long long)used)+__builtin_popcountll((unsigned long long)(used>>64));
        ++hist[ns];if(ns<=37)fit<<a<<" "<<b<<" "<<ns<<"\n";
    }
    ofstream out(argv[2]);for(int i=0;i<=83;++i)if(hist[i])out<<i<<" "<<hist[i]<<"\n";
}
