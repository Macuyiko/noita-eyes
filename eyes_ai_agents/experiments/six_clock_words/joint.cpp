#define main old_driver
#include "../two_spare_clock/check.cpp"
#undef main
#include <set>
using Stream=array<vector<int>,6>;
struct Choice{int p,q;Graph g;};
const int clk[]={0,0,1,0,1,1};

using Bits=uint64_t;
void gather(const vector<Edge>& E,Bits live,int remaining,set<Bits>& repairs){
    int src[83]{},dst[83]{};
    for(int i=0;i<int(E.size());i++)if((live>>i)&1){
        auto x=E[i].x,y=E[i].y;
        int a=src[x]-1,b=dst[y]-1;
        int j=a>=0 && E[a].y!=y?a:(b>=0 && E[b].x!=x?b:-1);
        if(j>=0){
            if(remaining){
                gather(E,live^(Bits(1)<<i),remaining-1,repairs);
                gather(E,live^(Bits(1)<<j),remaining-1,repairs);
            }
            return;
        }
        src[x]=dst[y]=i+1;
    }
    repairs.insert(live);
}
int main(int argc,char**argv){
    string tag=argv[1];int start=stoi(argv[2]);Rows rows;ifstream f(tag+".in");
    for(auto& r:rows){int n;f>>n;r.resize(n);for(int& c:r)f>>c;r.erase(r.begin(),r.begin()+start);}
    long long counts[8]{};array<vector<int>,8> first;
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
                
                int allowed[]={1,0,5}; set<Bits> repairs;
                gather(edges,(Bits(1)<<edges.size())-1,allowed[m],repairs);
                for(auto mask:repairs){
                    vector<Edge> kept;Graph partial;
                    for(int i=0;i<int(edges.size());i++)if(mask>>i&1){partial.link(edges[i]);kept.push_back(edges[i]);}
                    if(partial.possible(a,b))variants[m].push_back({p,q,kept});
                }

            }
        }
        for(int sub=1;sub<8;sub++){
            bool found=false;array<int,9> sel;for(int i=0;i<9;i++)sel[i]=phases[i][0];
            auto go=[&](auto&& go,int m,Graph g)->void{
                if(found)return;
                if(m==3){found=true;counts[sub]++;if(first[sub].empty()){first[sub]={a,b};first[sub].insert(first[sub].end(),sel.begin(),sel.end());}return;}
                if(!(sub>>m&1)){go(go,m+1,g);return;}
                auto z=spec[m];
                for(auto& v:variants[m]){
                    if(m==2&&(sub&2)&&sel[2]!=v.p)continue;
                    Graph k=g;for(auto e:v.edges)k.link(e);
                    if(!k.possible(a,b))continue;
                    sel[z[0]]=v.p;sel[z[2]]=v.q;go(go,m+1,k);
                    if(found)return;
                }
            };
            go(go,0,Graph{});
        }
    }
    for(int j=0;j<8;j++){cout<<j<<" "<<counts[j];for(int v:first[j])cout<<" "<<v;cout<<endl;}
}
