#define main older_driver
#include "../naugam_passage_slots/sweep.cpp"
#undef main
#include <numeric>
#include <string>
using V=vector<State>;
int pop(Mask m){return __builtin_popcountll((unsigned long long)m)+__builtin_popcountll((unsigned long long)(m>>64));}
int low(Mask m){return (unsigned long long)m?__builtin_ctzll((unsigned long long)m):64+__builtin_ctzll((unsigned long long)(m>>64));}
bool augment(int c,const State& dom,array<int,83>& owner,Mask& seen){
    Mask options=dom[c]&~seen;
    while(options){Mask z=options&-options;options-=z;if(seen&z)continue;seen|=z;
        int p=low(z);if(owner[p]<0||augment(owner[p],dom,owner,seen)){owner[p]=c;return true;}}
    return false;
}
// Every alternative perfect matching differs by alternating cycles.
bool filter_matching(State& dom){
    array<int,83> idx,owner,home;owner.fill(-1);iota(idx.begin(),idx.end(),0);
    sort(idx.begin(),idx.end(),[&](int a,int b){return pop(dom[a])<pop(dom[b]);});
    for(int c:idx){Mask seen=0;if(!augment(c,dom,owner,seen))return false;}
    State reach;
    for(int p=0;p<83;p++){home[owner[p]]=p;reach[p]=dom[owner[p]];}
    for(int k=0;k<83;k++)for(int p=0;p<83;p++)if((reach[p]>>k)&1)reach[p]|=reach[k];
    for(int c=0;c<83;c++){
        Mask keep=0,options=dom[c];int start=home[c];
        while(options){Mask z=options&-options;options-=z;if((reach[low(z)]>>start)&1)keep|=z;}
        dom[c]=keep;
    }
    return true;
}
Mask swapbits(Mask x,int a,int b){return (((x>>a)^(x>>b))&1)?x^(Mask(1)<<a)^(Mask(1)<<b):x;}
// Enumerate the emitted card's possible locations. For each such location,
// propagate the actual slot permutation and retain only edges in a perfect matching.
bool exact_tick(State& left,State& right,int c,int d,int s){
    State inverse,prev{},next{};
    for(int y=0;y<83;y++)inverse[y]=rot(right[y],(83-s)%83);
    Mask choices=left[c]&rot(right[c],(166-d-s)%83);
    while(choices){
        Mask bit=choices&-choices;choices-=bit;int a=low(bit),b=(a+d)%83;State dom;
        bool open=true;
        for(int y=0;y<83;y++){
            dom[y]=left[y]&swapbits(inverse[y],a,b)&(y==c?bit:~bit);
            if(!dom[y]){open=false;break;}
        }
        if(!open||!filter_matching(dom))continue;
        for(int y=0;y<83;y++){prev[y]|=dom[y];next[y]|=rot(swapbits(dom[y],a,b),s);}
    }
    left=prev;right=next;return left[c]!=0;
}
using Partial=array<int,83>;
bool compare_prefixes(const Input& in,V& domains,int distance,bool& changed){
    // Follow the known part of the same-slot label correspondence. Each side
    // changes two labels at a swap, and a shared head preserves the entire map.
    for(int a=0;a<9;a++)for(int b=a+1;b<9;b++){
        Partial phi;iota(phi.begin(),phi.end(),0);
        for(int t=0;t<26;t++){
            State &u=domains[in.start[a]+t],&v=domains[in.start[b]+t];
            bool any=false;
            for(int c=0;c<83;c++)if(phi[c]>=0){
                any=true;int e=phi[c];Mask common=u[c]&v[e];if(!common)return false;
                changed|=(common!=u[c]||common!=v[e]);u[c]=v[e]=common;
            }
            if(!any)break;
            int x=in.c[a][t],y=in.c[b][t];
            if(phi[x]==y)continue;
            Mask hu=u[x],hv=v[y];
            if(one(hu)&&hu==hv){phi[x]=y;continue;}
            Mask lu=rot(hu,distance),lv=rot(hv,distance);
            array<bool,83> au{},av{};int pu=-1,pv=-1,nu=0,nv=0;
            for(int c=0;c<83;c++){
                if(c!=x&&(u[c]&lu)){au[c]=true;pu=c;nu++;}
                if(c!=y&&(v[c]&lv)){av[c]=true;pv=c;nv++;}
            }
            if(!nu||!nv)return false;
            Partial next;next.fill(-1);
            for(int c=0;c<83;c++)if(phi[c]>=0){
                int e=phi[c],i=c,j=e;
                if(nu==1){if(c==x)i=pu;else if(c==pu)i=x;}
                else if(c==x||au[c])continue;
                if(nv==1){if(e==y)j=pv;else if(e==pv)j=y;}
                else if(e==y||av[e])continue;
                next[i]=j;
            }
            phi=next;
        }
    }
    return true;
}
struct Search{
    const Input& in;int d,s,budget,nodes=0; bool strong=false,local=false,compare=false;array<int,83> key{};
    int visit(V& v){
        if(nodes>=budget)return -1;nodes++;
        State common;
        for(int round=0;round<5;round++){
            int passes=0;if(!solve(in,{},v,d,s,passes,16))return 0;
            common.fill(ALL);
            for(int h:in.start)for(int c=0;c<83;c++)common[c]&=v[h][c];
            auto old=common;if(!filter_matching(common))return 0;
            for(int h:in.start)v[h]=common;
            bool changed=(old!=common);
            if(strong){
                for(auto& state:v){
                    Mask available=0,repeated=0;
                    for(Mask z:state){repeated|=available&z;available|=z;}
                    if(available!=ALL)return 0;
                    Mask single=ALL^repeated;
                    for(Mask& z:state)if((z&single)&&!one(z)){
                        z&=single;if(!one(z))return 0;changed=true;
                    }
                }
                for(int j=0;j<9;j++){
                    int chosen=-1,minmass=83*83+1;
                    for(int t=1;t<int(in.c[j].size());t+=4){
                        int mass=0;for(Mask z:v[in.start[j]+t])mass+=pop(z);
                        if(mass<minmass){minmass=mass;chosen=in.start[j]+t;}
                    }
                    auto& snap=v[chosen];auto before=snap;
                    if(!filter_matching(snap))return 0;
                    changed|=(snap!=before);
                    if(local){
                        int t=chosen-in.start[j];auto& other=v[chosen+1];auto oldnext=other;before=snap;
                        if(!exact_tick(snap,other,in.c[j][t],d,s))return 0;
                        changed|=(snap!=before||other!=oldnext);
                    }
                }
            }
            if(compare && !compare_prefixes(in,v,d,changed))return 0;
            if(!changed)break;
        }
        int label=-1,size=84,tick=-1;Mask choices=0;
        for(int c=0;c<83;c++){
            int count=pop(common[c]);if(count>1&&count<size){size=count;choices=common[c];label=c;}
        }
        if(label<0){
            array<int,83> deck;for(int c=0;c<83;c++)deck[low(common[c])]=c;key=deck;
            for(auto& r:in.c){deck=key;for(int c:r){
                int h=find(deck.begin(),deck.end(),c)-deck.begin();if(h>=26)return 0;
                swap(deck[h],deck[(h+d)%83]);rotate(deck.begin(),deck.end()-s,deck.end());}}
            return 1;
        }
        // A fixed head determines the entire position permutation of that step.
        for(int j=0;j<9;j++)for(int t=0;t<int(in.c[j].size());t++){
            int z=in.start[j]+t,c=in.c[j][t];if(t==0)continue;
            Mask m=v[z][c];int count=pop(m);if(count>1 && count<size){size=count;choices=m;label=c;tick=z;}
        }
        while(choices){
            Mask z=choices&-choices;choices-=z;V branch=v;
            if(tick>=0)branch[tick][label]=z;else for(int h:in.start)branch[h][label]=z;
            int r=visit(branch);if(r!=0)return r;
        }
        return 0;
    }
};
#ifndef REPLAY_INCLUDE
int main(int argc,char**argv){
    Input in;string tag=argv[1];ifstream fin(tag+".in");int budget=stoi(argv[3]);
    for(int j=0;j<9;j++){int n;if(!(fin>>n))return 2;in.start[j]=in.states;in.states+=n+1;in.c[j].resize(n);for(int& c:in.c[j])fin>>c;}
    vector<array<int,3>> jobs;ifstream js(argv[2]);int d,s,p;while(js>>d>>s>>p)jobs.push_back({d,s,p});
    #pragma omp parallel for schedule(dynamic,1) num_threads(8)
    for(int job=0;job<int(jobs.size());job++){
        auto [D,S,pos]=jobs[job];State full;full.fill(ALL);V v(in.states,full);
        for(int j=0;j<9;j++)for(int t=0;t<int(in.c[j].size());t++)v[in.start[j]+t][in.c[j][t]]=(Mask(1)<<26)-1;
        for(int h:in.start)v[h][77]=Mask(1)<<pos;
        Search search{in,D,S,budget};search.strong=argc>4;search.local=argc>5 && string(argv[5])=="local";search.compare=argc>5 && string(argv[5])=="compare";int r=search.visit(v);
        #pragma omp critical
        {
            cout<<D<<" "<<S<<" "<<pos<<" "<<r<<" "<<search.nodes<<endl;
            if(r==1){ofstream key(tag+"."+to_string(D)+"."+to_string(S)+"."+to_string(pos)+".key");for(int c:search.key)key<<c<<" ";key<<"\n";}
        }
    }
}




#endif
