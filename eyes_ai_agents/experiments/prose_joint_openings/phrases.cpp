#include <array>
#include <vector>
#include <string>
#include <fstream>
#include <map>
#include <unordered_map>
#include <numeric>
using namespace std;
int main(){
    ifstream f("query");int ng;f>>ng;unordered_map<string,int> ix;vector<int> lens;
    for(int i=0;i<ng;i++){int n,v;f>>n;string key;while(n--){f>>v;key+=char(v);}ix[key]=i;lens.push_back(key.size());}
    if(!f||ix.size()!=size_t(ng))return 2;
    ifstream source("book");string book;getline(source,book);for(auto& c:book)c=c==' '?0:c-'a'+1;
    ofstream o("hits");
    for(int g=0;g<2;g++){
        array<int,83> id,b,m; iota(id.begin(),id.end(),0);
        for(int k=0;k<83;k++){if(!g)b[k]=k<=41?82-2*k:2*(k-42)+1;else{int v=(k+37)%83;int x=0;while(x<83 && v*x%83!=1)x++;b[k]=x%83;}}
        vector<int> count(ng),first(ng,-1),multi(ng);
        for(int a=0;a+12<=(int)book.size();a++){
            auto frame=id;array<int,83> last{};int rot=0;string sig;sig.reserve(32);
            for(int i=0;i<32 && a+i<(int)book.size();i++){
                int p=book[a+i],s=frame[(rot+p)%83];sig+=char(last[s]?i+1-last[s]:0);last[s]=i+1;
                if(i==11||i==15||i==23||i==31){auto it=ix.find(sig);if(it!=ix.end()){
                    int q=it->second;count[q]++;if(first[q]<0)first[q]=a;
                    else if(!multi[q] && book.compare(first[q],i+1,book,a,i+1)!=0)multi[q]=1;
                }}
                if(p)rot=(rot+37)%83;else{for(int k=0;k<83;k++)m[k]=frame[(rot+b[k])%83];frame=m;rot=0;}
            }
        }
        for(int i=0;i<ng;i++)o<<g<<' '<<i<<' '<<count[i]<<' '<<first[i]<<' '<<multi[i]<<'\n';
    }
}
