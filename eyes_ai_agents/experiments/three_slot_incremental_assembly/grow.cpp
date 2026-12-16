#include <algorithm>
#include <array>
#include <iostream>
#include <vector>

struct State {
    // Each active connected component has one unowned boundary slot.
    int slots=0, actors=0;
    int deck[42]{}, component[42]{}, head[14]{}, tail[14]{}, attach[14]{};
    bool boundary[42]{};
    int make_slot(){
        int s=slots++;
        deck[s]=-1;
        component[s]=s;
        boundary[s]=true;
        return s;
    }
};
struct Search {
    std::vector<int> ids,labels;
    std::array<int,128> assigned;
    int cap=0, nodes=0, limit=0;
    State solution;
    bool act(State st,int u,int j){
        auto h=st.head[u],t=st.tail[u],z=st.attach[u];
        int want=labels[j];
        if(st.deck[h]!=want){
            if(st.deck[h]>=0 || std::find(st.deck,st.deck+st.slots,want)!=st.deck+st.slots)
                return false;
            st.deck[h]=want;
        }
        int tmp=st.deck[h];st.deck[h]=st.deck[z];st.deck[z]=st.deck[t];st.deck[t]=tmp;
        int id=ids[j],old=assigned[id];assigned[id]=u;
        if(visit(st,j+1)) return true;
        assigned[id]=old;
        return false;
    }
    bool visit(const State& st,int j){
        if(++nodes>cap)return false;
        if(j==(int)ids.size()){
            if(std::count(st.boundary,st.boundary+st.slots,true)!=1)return false;
            solution=st;
            return true;
        }
        int known=assigned[ids[j]];
        if(known>=0) return act(st,known,j);
        for(int u=0;u<st.actors && nodes<cap;u++)
            if(act(st,u,j))return true;
        if(st.actors>=limit || nodes>=cap)return false;
        auto ptr=std::find(st.deck,st.deck+st.slots,labels[j]);
        int required=(ptr==st.deck+st.slots)?-1:int(ptr-st.deck);
        if(required>=0 && !st.boundary[required])return false;
        for(int h=-1;h<st.slots;h++){
            if(h>=0 && !st.boundary[h])continue;
            if(required>=0 && h!=required)continue;
            if(required<0 && h>=0 && st.deck[h]>=0)continue;
            for(int t=-1;t<st.slots;t++){
                if(t>=0 && (!st.boundary[t] || t==h))continue;
                // Try touching existing slots before a new disjoint attachment.
                for(int sel=0;sel<=st.slots;sel++){
                    if(nodes>=cap)return false;
                    int z=(sel==st.slots)?-1:sel;
                    if(z>=0 && ((h>=0 && st.component[z]==st.component[h])||
                                (t>=0 && st.component[z]==st.component[t])))continue;
                    State next=st;
                    int hh=(h<0)?next.make_slot():h,tt=(t<0)?next.make_slot():t;
                    int zz=(z<0)?next.make_slot():z;
                    int u=next.actors++;
                    next.head[u]=hh;next.tail[u]=tt;next.attach[u]=zz;
                    next.boundary[hh]=next.boundary[tt]=false;
                    int oldh=next.component[hh],oldt=next.component[tt],dest=next.component[zz];
                    for(int n=0;n<next.slots;n++)
                        if(next.component[n]==oldh||next.component[n]==oldt)next.component[n]=dest;
                    if(act(next,u,j))return true;
                }
            }
        }
        return false;
    }
};
int main(){
    int id,n,limit,cap;
    while(std::cin>>id>>n>>limit>>cap){
        Search s;s.assigned.fill(-1);s.cap=cap;
        for(int i=0;i<n;i++){int p,c;std::cin>>p>>c;s.ids.push_back(p);s.labels.push_back(c);}
        bool fit=false;
        for(s.limit=1;s.limit<=limit && s.nodes<cap;s.limit++){
            if(s.visit(State{},0)){fit=true;break;}
        }
        std::cout<<id<<" "<<s.nodes<<" "<<(fit?s.solution.actors:0);
        if(fit){
            auto &st=s.solution;int rename[42]{};
            for(int u=0;u<st.actors;u++){rename[st.head[u]]=2*u+1;rename[st.tail[u]]=2*u+2;}
            for(int u=0;u<st.actors;u++)std::cout<<" "<<rename[st.attach[u]];
            for(int a:s.assigned)std::cout<<" "<<a;
        }
        std::cout<<"\n";
    }
}
