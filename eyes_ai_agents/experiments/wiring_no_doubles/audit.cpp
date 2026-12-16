#include <array>
#include <cassert>
#include <fstream>
#include <map>
#include <vector>
using namespace std;
using P=array<int,8>;using Bits=unsigned __int128;
P comp(P a,P b){P r;for(int i=0;i<8;++i)r[i]=a[b[i]];return r;}
int act(P p,int v){int y=0;for(int i=0;i<8;++i)if((v>>i)&1)y|=1<<p[i];return y;}
int main(int argc,char**argv){
    ifstream w("witness61"),f(argv[1]);P a,b,id={0,1,2,3,4,5,6,7};for(int&v:a)w>>v;for(int&v:b)w>>v;
    array<int,83> byte;map<int,int> ix;for(int i=0;i<83;++i){w>>byte[i];ix[byte[i]]=i;}
    vector<P> g{id};map<P,int> ids{{id,0}};
    for(size_t j=0;j<g.size();++j)for(P s:{a,b}){P p=comp(g[j],s);if(!ids.count(p)){ids[p]=g.size();g.push_back(p);}}
    int n=g.size();assert(n==1440);
    vector<vector<unsigned short>> step(n,vector<unsigned short>(n));
    vector<array<int,83>> decode(n),forward(n);
    for(int s=0;s<n;++s){
        for(int m=0;m<n;++m)step[m][s]=ids.at(comp(g[s],g[m]));
        for(int x=0;x<83;++x){int y=ix.at(act(g[s],byte[x]));decode[s][y]=x;forward[s][x]=y;}
    }
    map<int,int> classes;int orbit[83];for(int x=0;x<83;++x){
        int low=83;for(auto &r:forward)low=min(low,r[x]);classes.emplace(low,0);orbit[x]=low;
    }
    int num=0;for(auto&kv:classes)kv.second=num++;
    for(int&j:orbit)j=classes[j];
    vector<vector<int>> rows(9);for(auto&r:rows){int l;f>>l;r.resize(l);for(int&v:r)f>>v;}
    ofstream out(argv[2]);ofstream witness(argv[3]);
    for(int m=0;m<16;++m){
        int c[83];for(int x=0;x<83;++x)c[x]=(m>>orbit[x])&1;
        int furthest=0,passed=0;long long trials=0;
        for(int p=0;p<n;++p)for(int q=0;q<(m?n:1);++q){
            ++trials;Bits used=0;int t=0;bool ok=true;const int ops[]={p,q};
            for(auto&r:rows){int s=0;
                for(int y:r){
                    int x=decode[s][y],u=ops[c[x]];used|=Bits(1)<<x;++t;
                    if((used>>decode[u][x]&1)||(used>>forward[u][x]&1)){ok=false;break;}
                    s=step[u][s];
                }if(!ok)break;
            }
            if(t==46&&!ok && witness.tellp()==0){
                witness<<m<<"\n";for(int u:ops){for(auto j:g[u])witness<<j<<" ";witness<<"\n";}
            }
            furthest=max(furthest,t);passed+=ok;
        }
        out<<m<<" "<<trials<<" "<<passed<<" "<<furthest<<"\n";
    }
}
