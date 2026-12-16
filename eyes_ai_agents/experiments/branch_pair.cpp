#include <bits/stdc++.h>
using namespace std;
using B=__uint128_t;using V=array<int,83>;
int bit(B z){return uint64_t(z)?__builtin_ctzll((uint64_t)z):64+__builtin_ctzll(z>>64);}
int countb(B z){return __builtin_popcountll(z);}
V A,L[2],powA[150],backA[150];
int t[8],card[8];
B dom[10][83];
struct Trial{
 V x[2],inv[2],match[4];int path[8];
 B setv[83],seen;
 bool augment(int i,V& who){
  for(B z=setv[i]&~seen;z;z&=z-1){
   int j=bit(z);B m=B(1)<<j;if(seen&m)continue;seen|=m;
   if(who[j]<0||augment(who[j],who)){who[j]=i;return true;}
  }
  return false;
 }
 void change(int k,int a,int b){
  swap(x[k][a],x[k][b]);inv[k][x[k][a]]=a;inv[k][x[k][b]]=b;
 }
 int pre(int i,int p){return inv[i>=6][backA[t[i]][p]];}
 int cost(int start=0,int limit=4){
  int bad=0;
  for(int j=start;j<limit;j++){
   int u=path[2*j],v=path[2*j+1];int loss=0;
   V &who=match[j];who.fill(-1);
   if(u==0){
    for(int p=0;p<83;p++){
     int dest=powA[t[0]+1][x[1][pre(0,p)]];
     who[dest]=p;
     if(!(dom[v+2][pre(v,p)]>>dest&1))loss++;
    }
   }else{
    for(int p=0;p<83;p++){
     setv[p]=dom[u+2][pre(u,p)]&dom[v+2][pre(v,p)];
     if(!setv[p])loss++;
    }
    if(!loss){
     for(int p=0;p<83;p++){
      seen=0;if(!augment(p,who))loss++;
     }
    }
   }
   bad+=loss;
  }
  return bad;
 }
};
int main(){
 for(int &v:A)cin>>v;for(auto &u:L)for(int &v:u)cin>>v;
 for(int &v:t)cin>>v;for(int &v:card)cin>>v;
 for(auto &m:dom)for(auto &v:m){string s;cin>>s;for(int i=0;i<83;i++)if(s[i]=='1')v|=B(1)<<i;}
 for(int j=0;j<83;j++)for(int k=0,v=j;k<150;k++,v=A[v]){powA[k][j]=v;backA[k][v]=j;}
 vector<array<int,8>> charts;
 array<int,5> g={1,2,3,4,5};
 do{
  if(g[1]<g[2]&&t[g[1]]!=t[g[2]])charts.push_back({0,g[0],g[1],g[2],6,g[3],7,g[4]});
 }while(next_permutation(g.begin(),g.end()));
 atomic<int> best(1000);
 #pragma omp parallel for num_threads(8) schedule(dynamic)
 for(int seed=0;seed<charts.size();seed++){
  mt19937 gen(222200+seed);
  Trial s;copy(charts[seed].begin(),charts[seed].end(),s.path);
  for(int k=0;k<2;k++){
   s.x[k]=L[k];for(int i=0;i<83;i++)s.inv[k][L[k][i]]=i;
  }
  int score=s.cost();
  for(int z=0;z<600000/int(charts.size())&&best;z++){
   int k=gen()%2,a,b;
   for(int rep=0;rep<1000;rep++){
    a=gen()%83;b=gen()%83;
    if(a!=b&&(dom[k][a]>>s.x[k][b]&1)&&(dom[k][b]>>s.x[k][a]&1))break;
   }
   s.change(k,a,b);
   int r=s.cost();
   if(r<best){
    #pragma omp critical
    if(r<best){
     best=r;cerr<<seed<<" "<<z<<" "<<r<<endl;
     ofstream f("tmp/branch_pair_best.txt");
     for(int v:s.path)f<<v<<" ";f<<endl;
     for(auto &v:s.x){for(int i:v)f<<i<<" ";f<<endl;}
     for(auto &v:s.match){for(int i:v)f<<i<<" ";f<<endl;}
    }
   }
   if(r<=score||gen()%1000<7)score=r;else s.change(k,a,b);
  }
 }
}
