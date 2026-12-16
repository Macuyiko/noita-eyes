#define main unseeded_search_main
#include "grow.cpp"
#undef main
int main(){
    int id,n,k,maxk,cap;
    while(std::cin>>id>>n>>k>>maxk>>cap){
        State st;st.actors=k;st.slots=2*k+1;st.boundary[0]=true;
        for(int u=0;u<k;u++){st.head[u]=2*u+2;st.tail[u]=2*u+1;std::cin>>st.attach[u];}
        for(int i=0;i<st.slots;i++)std::cin>>st.deck[i];
        Search s;s.assigned.fill(-1);s.cap=cap;
        for(int i=0;i<n;i++){int p,c;std::cin>>p>>c;s.ids.push_back(p);s.labels.push_back(c);}
        bool fit=false;
        for(s.limit=k;s.limit<=maxk && s.nodes<cap;s.limit++){
            if(s.visit(st,0)){fit=true;break;}
        }
        std::cout<<id<<" "<<s.nodes<<" "<<(fit?s.solution.actors:0);
        if(fit){
            auto &fin=s.solution;int pos[42]{};
            for(int u=0;u<fin.actors;u++){pos[fin.head[u]]=2*u+2;pos[fin.tail[u]]=2*u+1;}
            for(int u=0;u<fin.actors;u++)std::cout<<" "<<pos[fin.attach[u]];
            for(int a:s.assigned)std::cout<<" "<<a;
        }
        std::cout<<"\n";
    }
}
