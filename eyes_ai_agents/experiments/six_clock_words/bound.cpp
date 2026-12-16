#define main old_driver
#include "../two_spare_clock/check.cpp"
#undef main
#include <set>
using Stream=array<vector<int>,6>;
struct Choice{int p,q;Graph g;};
const int clk[]={0,0,1,0,1,1};
#include "bound.inc"
int main(int argc,char**argv){
    string tag=argv[1];int start=stoi(argv[2]);Rows rows;ifstream f(tag+".in");
    for(auto& r:rows){int n;f>>n;r.resize(n);for(int& c:r)f>>c;r.erase(r.begin(),r.begin()+start);}
    int best[3]={34,28,32}; long long counts[8]{};array<vector<int>,8> first;
    for(int a=0;a<83;a++)for(int b=0;b<83;b++)if(a!=b){
        if(argc>3&&(a!=stoi(argv[3])||b!=stoi(argv[4])))continue;
        array<Stream,9> words;array<vector<int>,9> phases;bool valid=true;
        for(int i=0;i<9;i++){
            for(int p=0;p<6;p++){
                int hold[]={a,b},owner[83];iota(owner,owner+83,0);
                auto& w=words[i][p];for(int t=0;t<int(rows[i].size());t++){
                    int c=rows[i][t],j=clk[(t+p)%6];
                    if(c==hold[0]||c==hold[1])break;
                    w.push_back(owner[c]);owner[hold[j]]=owner[c];hold[j]=c;
                }
                if(w.size()==rows[i].size())phases[i].push_back(p);
            }
            if(phases[i].empty()){valid=false;break;}
        }
        if(!valid)continue;
        counts[0]++;
        struct Variant{int p,q;vector<Edge> edges;};vector<Variant> variants[3];
        for(int m=0;m<3;m++){
            auto z=spec[m];
            for(int p:phases[z[0]])for(int q:phases[z[2]]){
                if(z[0]==z[2]&&p!=q)continue;
                Graph g;vector<Edge> edges;
                for(int k=1;k<z[4];k++){
                    Edge e{words[z[2]][q][z[3]-start+k],words[z[0]][p][z[1]-start+k],z[3]-z[1]};
                    g.link(e);edges.push_back(e);
                }
                Bits kept=0,all=(Bits(1)<<edges.size())-1;
                while(best[m]>0 && repair(edges,all,best[m]-1,kept)){
                    best[m]=int(edges.size())-__builtin_popcountll(kept);
                    cout<<m<<" "<<best[m]<<" "<<a<<" "<<b<<" "<<kept;
                    for(int i=0;i<9;i++)cout<<" "<<(i==z[0]?p:i==z[2]?q:phases[i][0]);cout<<endl;
                }
            }
        }
    }
}
