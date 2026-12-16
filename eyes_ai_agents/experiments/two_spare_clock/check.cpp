#include <algorithm>
#include <array>
#include <fstream>
#include <iostream>
#include <numeric>
#include <string>
#include <vector>
using namespace std;
using Rows=array<vector<int>,9>;
struct Edge{int x,y,d;};
const int spec[][5]={{6,68,7,71,34},{1,29,2,34,28},{2,39,2,74,32}};
struct Graph{
    int parent[83],phase[83]{},winding[83]{};
    Graph(){iota(parent,parent+83,0);}
    int root(int x){
        if(x==parent[x])return x;
        int old=parent[x];parent[x]=root(old);phase[x]+=phase[old];
        return parent[x];
    }
    void link(Edge e){
        int a=root(e.x),b=root(e.y);
        int diff=phase[e.x]+e.d-phase[e.y];
        if(a==b)winding[a]=gcd(winding[a],diff);
        else{parent[b]=a;phase[b]=diff;winding[a]=gcd(winding[a],winding[b]);}
    }
    bool possible(int h0,int h1){
        vector<int> group[83];
        for(int x=0;x<83;x++)if(x!=h0&&x!=h1){
            int r=root(x);group[r].push_back(phase[x]);
        }
        for(int r=0;r<83;r++)if(!group[r].empty() && (group[r].size()>1||winding[r])){
            bool valid=false;
            for(int n=group[r].size();n<=81;n++)if(winding[r]%n==0){
                bool used[81]{};valid=true;
                for(int v:group[r]){int p=(v%n+n)%n;if(used[p]){valid=false;break;}used[p]=true;}
                if(valid)break;
            }
            if(!valid)return false;
        }
        return true;
    }
};
int main(int argc,char**argv){
    string tag=argv[1];int begin=stoi(argv[2]);ifstream f(tag+".in");Rows c;
    for(auto& r:c){int n;f>>n;r.resize(n);for(int& x:r)f>>x;r.erase(r.begin(),r.begin()+begin);}
    bool control=argc>3;int maxL=control?5:8;
    for(int L=2;L<=maxL;L++)for(int mask=2;mask<(1<<L);mask+=2){
        if(control && (L!=5||mask!=18))continue;
        auto clk=[&](int t){return (mask>>(t%L))&1;};
        bool primitive=true;
        for(int k=1;k<L;k++)if(L%k==0){bool same=true;for(int t=k;t<L;t++)same&=clk(t)==clk(t-k);if(same)primitive=false;}
        if(!primitive)continue;
        int allowed[2][83];for(auto& v:allowed)fill(v,v+83,1);
        bool ok=true;
        for(auto& r:c){
            int hold[2]={-1,-1};
            for(int t=0;t<int(r.size());t++){
                for(int j=0;j<2;j++){
                    if(hold[j]==r[t])ok=false;
                    if(hold[j]<0)allowed[j][r[t]]=0;
                }
                hold[clk(t)]=r[t];
            }
        }
        int count[8]{};array<int,3> example{-1,-1,-1};
        if(ok)for(int a=0;a<83;a++)if(allowed[0][a])for(int b=0;b<83;b++)if(a!=b&&allowed[1][b]){
            if(control&&(a!=stoi(argv[3])||b!=stoi(argv[4])))continue;
            count[0]++;
            vector<Edge> edges[3];
            int tok[9][150];
            for(int i=0;i<9;i++){
                int owner[83];iota(owner,owner+83,0);int hold[2]={a,b};
                for(int t=0;t<int(c[i].size());t++){
                    int v=c[i][t],j=clk(t);int x=owner[v];
                    if(v==hold[0]||v==hold[1])return 3;
                    tok[i][t]=x;owner[hold[j]]=x;hold[j]=v;
                }
            }
            for(int j=0;j<3;j++){
                auto p=spec[j];
                for(int t=1;t<p[4];t++)edges[j].push_back({tok[p[2]][p[3]+t-begin],tok[p[0]][p[1]+t-begin],p[3]-p[1]});
            }
            bool good[8]={true};
            for(int sub=1;sub<8;sub++){
                bool skip=false;for(int i=0;i<3;i++)if((sub>>i&1)&&!good[sub^(1<<i)])skip=true;
                if(skip)continue;
                Graph graph;for(int i=0;i<3;i++)if(sub>>i&1)for(auto e:edges[i])graph.link(e);
                good[sub]=graph.possible(a,b);
                if(good[sub]){count[sub]++;if(sub>example[0])example={sub,a,b};}
            }
        }
        cout<<L<<" "<<mask;for(int v:count)cout<<" "<<v;for(int v:example)cout<<" "<<v;cout<<endl;
    }
}

