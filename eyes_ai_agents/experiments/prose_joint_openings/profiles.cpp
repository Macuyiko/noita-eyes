#include <vector>
#include <array>
#include <fstream>
#include <cmath>
#include <iomanip>
using namespace std;
using Row=array<int,25>;using P=array<int,83>;
struct Hist{
    array<Row,651> ct{};array<array<double,25>,651> logp{};
    void learn(const vector<int>& tape){int a=0,b=0;P last;last.fill(-100);
        for(int t=0;t<(int)tape.size();t++){int c=tape[t],v=t-last[c];last[c]=t;if(v>24)v=0;
            if(t>=26){ct[0][v]++;ct[1+b][v]++;ct[26+25*a+b][v]++;}a=b;b=v;}}
    void finish(){for(int r=0;r<651;r++){int total=0;for(auto n:ct[r])total+=n;
        for(int v=0;v<25;v++)logp[r][v]=r?log((ct[r][v]+32*exp(logp[r<=25?0:1+(r-26)%25][v]))/(total+32)):log((ct[r][v]+1.)/(total+25));}}
};
int main(){ifstream src("book"),rules("rules"),in("cases");ofstream out("scores");out<<setprecision(15);string book;getline(src,book);int n;rules>>n;vector<Hist> hs(n);
    for(auto& h:hs){int s,m;rules>>s>>m;while(m--){P b,d,tmp;for(int& v:b)rules>>v;for(int i=0;i<83;i++)d[i]=i;int r=0;vector<int> ct;ct.reserve(book.size());
        for(char c:book){int p=c==' '?0:c-'a'+1;ct.push_back(d[(r+p)%83]);if(p)r=(r+s)%83;else{for(int i=0;i<83;i++)tmp[i]=d[(r+b[i])%83];d=tmp;r=0;}}h.learn(ct);}h.finish();}
    while(in>>n){array<vector<int>,2> tok;
        for(int k=0;k<n;k++){int len;in>>len;P last;last.fill(-100);int a=0,b=0;
            for(int t=0;t<len;t++){int c;in>>c;int v=t-last[c];last[c]=t;if(v>24)v=0;if(t>=26)tok[k>=7].push_back((26+25*a+b)*25+v);a=b;b=v;}}
        for(auto& h:hs)for(auto& seq:tok){double x=0,y=0;for(int q:seq){x+=h.logp[q/25][q%25];y+=h.logp[0][q%25];}out<<x<<' '<<y<<' ';}out<<'\n';}
}
