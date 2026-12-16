#include <algorithm>
#include <array>
#include <iostream>
#include <numeric>
#include <random>
#include <vector>
using namespace std;
constexpr int N=83;
using Ring=array<int,N>;
int mod(int x){return (x%N+N)%N;}
vector<int> readrow(){int n;cin>>n;vector<int> r(n);for(int& x:r)cin>>x;return r;}
Ring slots(Ring ring,const vector<int>& reads){
    Ring pos;for(int j=0;j<N;j++)pos[ring[j]]=j;
    for(int x:reads){int at=pos[x],to=(at+1)%N;pos[ring[to]]=at;pos[x]=to;swap(ring[at],ring[to]);}
    return pos;
}
int main(){
    auto left=readrow(),right=readrow();int m;cin>>m;
    vector<pair<int,int>> edges(m);vector<vector<pair<int,int>>> adj(N);
    int sigma=0;while((33*sigma)%N!=8)sigma++;
    int drift=mod((int(left.size())-int(right.size()))*sigma);
    for(auto& [a,b]:edges){
        cin>>a>>b;
        int diff=drift+int(count(left.begin(),left.end(),a))-int(count(right.begin(),right.end(),b));
        adj[a].push_back({b,diff});adj[b].push_back({a,-diff});
    }
    Ring offset;offset.fill(-1);vector<vector<int>> groups;vector<int> single;
    for(int a=0;a<N;a++)if(offset[a]<0){
        if(adj[a].empty()){single.push_back(a);continue;}
        vector<int> group={a};offset[a]=0;
        for(size_t i=0;i<group.size();i++)for(auto [b,d]:adj[group[i]]){
            int p=mod(offset[group[i]]+d);
            if(offset[b]==-1){offset[b]=p;group.push_back(b);}else if(offset[b]!=p)return 2;
        }
        Ring check{};for(int v:group)if(check[offset[v]]++)return 3;
        groups.push_back(group);
    }
    sort(groups.begin(),groups.end(),[](auto&a,auto&b){return a.size()>b.size();});
    mt19937 rng(1031);int best=-1;
    for(int trial=0;trial<2000000;trial++){
        Ring ring;ring.fill(-1);
        bool failed=false;
        for(auto& group:groups){
            int s=0,attempt=0;bool fit=false;
            while(!fit && attempt++<100){s=rng()%N;fit=true;for(int v:group)if(ring[(s+offset[v])%N]>=0){fit=false;break;}}
            if(!fit){failed=true;break;}
            for(int v:group)ring[(s+offset[v])%N]=v;
        }
        if(failed)continue;
        shuffle(single.begin(),single.end(),rng);int taken=0;
        for(int& v:ring)if(v<0)v=single[taken++];
        auto x=slots(ring,left),y=slots(ring,right);int score=0;
        for(auto [a,b]:edges)score+=mod(y[b]-x[a])==drift;
        if(score>best){best=score;cout<<trial<<" "<<best<<"\n";}
        if(score==m){for(int v:ring)cout<<v<<" ";cout<<"\n";return 0;}
    }
    return 1;
}
