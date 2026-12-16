#include <algorithm>
#include <array>
#include <iostream>
#include <vector>
using namespace std;
array<int,118> row;
array<array<int,83>,83> adj{};
long long total=0,winners=0, six=0;
void check(){
    total++;
    int first[118][118]{};
    for(int i=0;i<118;i++){
        int seen[83]{},next=1;
        for(int t=i;t<118;t++){
            if(!seen[row[t]])seen[row[t]]=next++;
            first[i][t-i]=seen[row[t]];
        }
    }
    bool qualifies=false, strong=false; for(int j=62;j<112;j++)for(int i=0;i<j-6;i++){
        int furthest=min(j-i,118-j);
        int k=0,distinct=0;
        for(;k<furthest;k++){
            if(first[i][k]!=first[j][k]||row[i+k]==row[j+k])break;
            distinct=max(distinct,first[i][k]);
        }
        qualifies |= k-distinct>=6; strong |= k-distinct>6 || (k-distinct==6 && k>=32);
    }
    winners+=strong; six+=qualifies;
}
void walk(int t){
    if(t==118){check();return;}
    auto& options=adj[row[t-1]];
    for(int y=0;y<83;y++)if(options[y]){
        options[y]--;row[t]=y;walk(t+1);options[y]++;
    }
}
int main(){
    for(int& x:row)cin>>x;
    for(int j=62;j<118;j++)adj[row[j-1]][row[j]]++;
    walk(62);
    cout<<total<<" "<<winners<<" "<<six<<"\n";
}

