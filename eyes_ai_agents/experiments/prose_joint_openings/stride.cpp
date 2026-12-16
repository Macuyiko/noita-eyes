#include <fstream>
#include <array>
#include <string>
#include <vector>
#include <numeric>
using namespace std;using P=array<int,83>;
int main(){ifstream f("models"),source("book");ofstream out("hist");string book;getline(source,book);int n,s,off,L,m;
 while(f>>n>>s>>off>>L>>m){array<int,27> heads;for(auto& h:heads)f>>h;vector<P> perm(m);for(auto& p:perm)for(auto& x:p)f>>x;
 P d,last;last.fill(-100);iota(d.begin(),d.end(),0);array<int,25> counts{};int rot=0;
 for(int i=0;i<L;i++){int x=book[off+i]==' '?0:book[off+i]-'a'+1;int slot=heads[x],eye=d[(slot+rot)%83],lag=i-last[eye];last[eye]=i;if(i>=26)counts[lag<=24?lag:0]++;
 if(x && m==1)rot=(rot+s)%83;else {auto& p=perm[x==0?0:(m==2?1:x)];P next;for(int k=0;k<83;k++)next[k]=d[(p[k]+rot)%83];d=next;rot=0;}}
 out<<n;for(auto v:counts)out<<' '<<v;out<<'\n';}
}
