#include <algorithm>
#include <array>
#include <bitset>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <numeric>
#include <set>
#include <vector>
using namespace std;
using Byte=unsigned char;
struct Linear{array<Byte,256> f{},inv{};};
static array<array<Byte,256>,256> addtab{},subtab{};
struct Map{const Linear*p=nullptr;int a=0,e=0,b=0;int at(int x,bool back=false)const{return back?p->inv[subtab[x][b]]:addtab[p->f[x]][b];}};
struct Edge{int x,k,y;};
struct Step{Edge edge;bool back,fresh;};
struct State{array<Byte,83> val{};bitset<256> used;};
using Maps=array<Map,3>;
struct Component{int root;vector<Step> steps;};
vector<Step> expand(vector<Edge>& edges,bitset<83>& known,int cap){
    vector<Step> plan;
    while(true){
        int best=-1,score=0;
        for(int t=0;t<int(edges.size());t++){
            auto s=edges[t];int v=int(known[s.x])+int(known[s.y]);
            if(s.k<cap && v>score){best=t;score=v;}
        }
        if(best<0)break;
        auto s=edges[best];edges.erase(edges.begin()+best);
        bool back=!known[s.x];if(back)swap(s.x,s.y);
        bool fresh=!known[s.y];known.set(s.y);plan.push_back({s,back,fresh});
    }
    return plan;
}
bool apply_plan(State& state,const vector<Step>& steps,const Maps& maps){
    for(const auto& step:steps){
        auto e=step.edge;int v=maps[e.k].at(state.val[e.x],step.back);
        if(step.fresh){if(state.used[v])return false;state.used.set(v);state.val[e.y]=v;}
        else if(v!=state.val[e.y])return false;
    }
    return true;
}
bool fill(int index,const vector<Component>& others,int q,State& state,const Maps& maps){
    if(index==int(others.size()))return true;
    auto& c=others[index];
    for(int v=0;v<q;v++)if(!state.used[v]){
        State next=state;next.val[c.root]=v;next.used.set(v);
        if(apply_plan(next,c.steps,maps)&&fill(index+1,others,q,next,maps)){state=next;return true;}
    }
    return false;
}
int main(int argc,char**argv){
    int q=stoi(argv[1]),m=(q==128?7:q==256?8:q==125?3:q==243?5:q==83?1:2);
    ifstream in(argv[2]);int root,one;if(!(in>>root>>one))return 1;
    vector<Edge> edges,third;
    for(int k=0;k<3;k++){int n;if(!(in>>n)||n<0)return 1;while(n--){int a,b;in>>a>>b;edges.push_back({a,k,b});if(k==2)third.push_back(edges.back());}}
    bitset<83> known;known.set(root);
    auto first=expand(edges,known,2);
    vector<Edge> bridge;
    for(auto e:third)if(known[e.x]&&known[e.y])bridge.push_back(e);
    
    auto second=expand(edges,known,3);
    vector<Component> others;
    while(!edges.empty()){
        int v=edges[0].x;known.set(v);others.push_back({v,expand(edges,known,3)});
    }
    sort(others.begin(),others.end(),[](const auto&a,const auto&b){return a.steps.size()>b.steps.size();});
    array<array<Byte,256>,256> mul{};
    array<int,256> inv{};
    ifstream field("field"+to_string(q)+".bin",ios::binary);
    if(!field)return 6;
    for(auto* table:{&addtab,&subtab,&mul})
        for(int i=0;i<q;i++)field.read(reinterpret_cast<char*>((*table)[i].data()),q);
    for(int i=1;i<q;i++)for(int j=1;j<q;j++)if(mul[i][j]==1)inv[i]=j;
    vector<vector<Linear>> tab(m,vector<Linear>(q));
    for(int e=0;e<m;e++){
        array<Byte,256> power{};field.read(reinterpret_cast<char*>(power.data()),q);
        for(int a=1;a<q;a++)for(int x=0;x<q;x++){
            int v=mul[a][power[x]];tab[e][a].f[x]=v;tab[e][a].inv[v]=x;
        }
    }
    if(!field)return 7;
    long long raw=0,tried=0,pass=0,checks=0;
    State initial;initial.val[root]=0;initial.used.set(0);
    Maps maps;
    auto report=[&](State& state){
        if(!fill(0,others,q,state,maps))return false;
        for(int v=0;v<83;v++)if(!known[v])for(int j=0;j<q;j++)if(!state.used[j]){
            state.used.set(j);state.val[v]=j;break;}
        cout<<"FOUND\n";for(auto g:maps)cout<<g.a<<" "<<g.e<<" "<<g.b<<"\n";
        for(auto x:state.val)cout<<int(x)<<" ";cout<<"\n";return true;
    };
    for(int a=1;a<q;a++)for(int b=1;b<q;b++){
        vector<int> orbit;
        int x=a,y=b;bool rep=true;
        do{if(make_pair(x,y)<make_pair(a,b)){rep=false;break;}
            orbit.push_back(x*q+y);x=tab[1%m][1].f[x];y=tab[1%m][1].f[y];}while(x!=a||y!=b);
        if(!rep)continue;
        for(int i=0;i<m;i++)for(int j=0;j<m;j++){
            maps[0]={&tab[i][a],a,i,1};maps[1]={&tab[j][b],b,j,0};
            for(int d=0;d<q;d++){
                raw+=orbit.size();tried++;maps[1].b=d;
                State s=initial;if(!apply_plan(s,first,maps))continue;
                if(s.val[one]!=1)return 3;
                pass++;
                if(third.empty()){
                    maps[2]={&tab[0][1],1,0,0};
                    if(report(s))return 0;continue;
                }
                if(bridge.size()<2){
                    for(int k=0;k<m;k++)for(int scale=1;scale<q;scale++){
                        int count=bridge.empty()?q:1;
                        for(int h=0;h<count;h++){
                            int shift=bridge.empty()?h:subtab[s.val[bridge[0].y]][tab[k][scale].f[s.val[bridge[0].x]]];
                            maps[2]={&tab[k][scale],scale,k,shift};checks++;
                            State candidate=s;
                            if(apply_plan(candidate,second,maps)&&report(candidate))return 0;
                        }
                    }
                    continue;
                }
                auto u=bridge[0],v=bridge[1];
                int diff=subtab[s.val[u.x]][s.val[v.x]],out=subtab[s.val[u.y]][s.val[v.y]];
                if(!diff||!out)return 4;
                for(int k=0;k<m;k++){
                    int scale=mul[out][inv[tab[k][1].f[diff]]];
                    int shift=subtab[s.val[u.y]][tab[k][scale].f[s.val[u.x]]];
                    maps[2]={&tab[k][scale],scale,k,shift};checks++;
                    State candidate=s;
                    if(apply_plan(candidate,second,maps)&&report(candidate))return 0;
                }
            }
        }
    }
    cout<<"EXHAUSTED "<<raw<<" "<<tried<<" "<<pass<<" "<<checks<<"\n";
    return raw==1LL*(q-1)*(q-1)*m*m*q?0:5;
}


