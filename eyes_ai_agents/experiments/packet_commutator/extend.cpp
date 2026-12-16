#include <algorithm>
#include <array>
#include <fstream>
#include <iostream>
#include <numeric>
#include <string>
#include <vector>
using namespace std;
using Mask=unsigned __int128;
using Perm=array<int,83>;
struct Step{int parent,child,op;};
struct Component{int root;vector<Step> steps;};
struct Option{Mask used;vector<pair<int,int>> position;};
bool place(const vector<vector<Option>>& lists,int i,Mask used,Perm& chart){
    if(i==int(lists.size()))return true;
    for(auto& o:lists[i])if(!(used&o.used)&&place(lists,i+1,used|o.used,chart)){
        for(auto [x,y]:o.position)chart[x]=y;
        return true;
    }
    return false;
}
bool fit(const vector<Component>& comps,const array<Perm,6>& ops,Perm& chart){
    vector<vector<Option>> lists;
    for(auto& part:comps){
        vector<Option> pool;
        for(int origin=0;origin<83;origin++){
            Perm q;q.fill(-1);q[part.root]=origin;Mask mask=Mask(1)<<origin;
            bool ok=true;
            for(auto [x,y,op]:part.steps){
                int v=ops[op][q[x]];
                if(q[y]>=0){if(q[y]!=v){ok=false;break;}}
                else{Mask bit=Mask(1)<<v;if(mask&bit){ok=false;break;}mask|=bit;q[y]=v;}
            }
            if(ok){
                Option o{mask,{}};for(int i=0;i<83;i++)if(q[i]>=0)o.position.push_back({i,q[i]});
                pool.push_back(move(o));
            }
        }
        if(pool.empty())return false;
        lists.push_back(move(pool));
    }
    sort(lists.begin(),lists.end(),[](auto& a,auto& b){return a.size()<b.size();});
    chart.fill(-1);
    return place(lists,0,0,chart);
}
int main(int argc,char**argv){
    int trim=stoi(argv[1]),target=stoi(argv[2]),a=stoi(argv[3]),b=stoi(argv[4]);
    vector<pair<int,int>> adj[83];int op,x,y;ifstream in("edges"+to_string(trim)+".in");
    while(in>>op>>x>>y)if(op<2||op==target){
        int k=min(op,2);adj[x].push_back({y,k});adj[y].push_back({x,k+3});
    }
    vector<Component> comps;array<bool,83> seen{};
    for(int i=0;i<83;i++)if(!seen[i]&&!adj[i].empty()){
        seen[i]=true;vector<int> todo{i};Component part{i,{}};
        for(size_t j=0;j<todo.size();j++){
            int v=todo[j];for(auto [u,k]:adj[v]){
                part.steps.push_back({v,u,k});if(!seen[u]){seen[u]=true;todo.push_back(u);}
            }
        }
        comps.push_back(move(part));
    }
    sort(comps.begin(),comps.end(),[](auto& a,auto& b){return a.steps.size()>b.steps.size();});
    array<Perm,6> P;for(int i=0;i<83;i++){
        P[0][i]=(i+1)%83;P[1][i]=i<a?i+b:i<a+b?i-a:i;
        P[3][P[0][i]]=i;P[4][P[1][i]]=i;
    }
    int count=0,wins=0;
    for(int sign:{0,1,-1})for(int left=0;left<(sign?83:1);left++)for(int right=0;right<83;right++){
        for(int i=0;i<83;i++){
            int j=(i+left)%83;if(sign)j=P[sign==1?1:4][j];
            P[2][i]=(j+right)%83;P[5][P[2][i]]=i;
        }
        Perm chart;count++;
        if(fit(comps,P,chart)){
            if(!wins){cout<<"w "<<sign<<" "<<left<<" "<<right;for(int v:chart)cout<<" "<<v;cout<<"\n";}
            wins++;
        }
    }
    cout<<trim<<" "<<target<<" "<<a<<" "<<b<<" "<<count<<" "<<wins<<"\n";
}
