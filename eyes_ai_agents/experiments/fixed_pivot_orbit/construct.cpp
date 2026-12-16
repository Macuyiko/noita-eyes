#include <algorithm>
#include <array>
#include <fstream>
#include <iostream>
#include <numeric>
#include <random>
#include <string>
#include <vector>
using namespace std;
using Key=array<int,83>;
int cost(const Key& key,const vector<vector<int>>& rows,int L){
    int bad=0;
    for(const auto& r:rows){
        Key deck=key,pos;
        for(int k=0;k<83;k++)pos[deck[k]]=k;
        int pivot=0;
        for(int c:r){
            int h=pos[c],passive=deck[pivot];
            bad+=(h==pivot);
            swap(deck[pivot],deck[h]);pos[c]=pivot;pos[passive]=h;
            pivot=(pivot+L-1)%L;
        }
    }
    return bad;
}
int main(int argc,char**argv){
    string tag=argv[1];ifstream f(tag+".in");vector<vector<int>> rows;int n;
    while(f>>n){rows.emplace_back(n);for(int& c:rows.back())f>>c;}
    if(rows.size()!=9)return 2;
    mt19937 gen(1037);uniform_int_distribution<int> slot(0,82);
    for(int start=0;start<12;start++){
        Key key;iota(key.begin(),key.end(),0);shuffle(key.begin(),key.end(),gen);
        int old=cost(key,rows,74);
        for(int step=0;step<20000;step++){
            if(!old){cout<<start<<" "<<step<<"\n";for(int v:key)cout<<v<<" ";cout<<"\n";return 0;}
            int i=slot(gen),j=slot(gen);swap(key[i],key[j]);int now=cost(key,rows,74);
            if(now<=old)old=now;else swap(key[i],key[j]);
        }
    }
    return 1;
}
