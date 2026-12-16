#define REPLAY_INCLUDE
#include "search.cpp"
#undef main
#include <cstdint>
struct Track{
    array<unsigned char,83> root,site; // physical slot before removing the known time rotation
    int t=0,phase=0;
};
struct Node{State dom;array<Track,9> panel;};
struct Replay{
    const Input& in;const V& v;int d,s,cap,nodes=0;array<int,83> deck{};
    array<vector<vector<int>>,9> tight;
    Replay(const Input& data,const V& domains,int dd,int ss,int budget):in(data),v(domains),d(dd),s(ss),cap(budget){
        for(int j=0;j<9;j++)for(int t=0;t<=int(in.c[j].size());t++){
            vector<int> cards;auto& snap=v[in.start[j]+t];
            for(int c=0;c<83;c++)if(pop(snap[c])<=30)cards.push_back(c);
            tight[j].push_back(cards);
        }
    }
    bool restrict_front(Node& z,int j){
        auto& tr=z.panel[j];const State& snap=v[in.start[j]+tr.t];
        for(int c:tight[j][tr.t]){
            Mask curr=rot(snap[c],(83-tr.phase)%83),u=z.dom[c],keep=0;
            if(pop(curr)<pop(u)){
                while(curr){Mask b=curr&-curr;curr-=b;keep|=Mask(1)<<tr.root[low(b)];}
                keep&=u;
            }else{
                while(u){Mask b=u&-u;u-=b;if((curr>>tr.site[low(b)])&1)keep|=b;}
            }
            if(!keep)return false;z.dom[c]=keep;
        }
        return true;
    }
    int visit(Node& z){
        if(nodes>=cap)return -1;nodes++;
        int choice=-1;
        for(;;){
            bool moved=false;
            Mask used=0;
            for(Mask m:z.dom)if(one(m)){if(used&m)return 0;used|=m;}
            for(auto& m:z.dom)if(!one(m)){m&=~used;if(!m)return 0;}
            for(int j=0;j<9;j++){
                auto& tr=z.panel[j];auto& row=in.c[j];
                while(tr.t<int(row.size())){
                    int c=row[tr.t];if(!one(z.dom[c]))break;
                    int q=low(z.dom[c]),at=tr.site[q],h=(at+tr.phase)%83;
                    if(h>=26 || !((v[in.start[j]+tr.t][c]>>h)&1))return 0;
                    int to=(at+d)%83,other=tr.root[to];
                    swap(tr.root[at],tr.root[to]);tr.site[q]=to;tr.site[other]=at;
                    tr.phase=(tr.phase+s)%83;tr.t++;moved=true;
                    if(!restrict_front(z,j))return 0;
                }
            }
            if(moved)continue;
            auto prior=z.dom;if(!filter_matching(z.dom))return 0;
            if(z.dom!=prior)continue;
            int size=84;
            for(int j=0;j<9;j++){
                auto& tr=z.panel[j];if(tr.t==int(in.c[j].size()))continue;
                int c=in.c[j][tr.t],n=pop(z.dom[c]);
                if(n<size){size=n;choice=c;}
            }
            break;
        }
        if(choice<0){
            for(int c=0;c<83;c++)if(!one(z.dom[c]))return -1;else deck[low(z.dom[c])]=c;
            return 1;
        }
        Mask options=z.dom[choice];
        while(options){
            Mask b=options&-options;options-=b;Node child=z;child.dom[choice]=b;
            int res=visit(child);if(res)return res;
        }
        return 0;
    }
};
int main(int argc,char** argv){
    string tag=argv[1];Input in;ifstream fin(tag+".in");
    for(int j=0;j<9;j++){int n;fin>>n;in.start[j]=in.states;in.states+=n+1;in.c[j].resize(n);for(int& c:in.c[j])fin>>c;}
    vector<array<int,3>> jobs;ifstream js(argv[2]);int d,s,p;while(js>>d>>s>>p)jobs.push_back({d,s,p});
    #pragma omp parallel for schedule(dynamic,1) num_threads(8)
    for(int job=0;job<int(jobs.size());job++){
        auto [D,S,pos]=jobs[job];State full;full.fill(ALL);V v(in.states,full);for(int h:in.start)v[h][77]=Mask(1)<<pos;
        for(int j=0;j<9;j++)for(int t=0;t<int(in.c[j].size());t++)v[in.start[j]+t][in.c[j][t]]&=(Mask(1)<<26)-1;
        int passes=0;bool good=true;
        for(int k=0;k<5;k++){
            if(!solve(in,{},v,D,S,passes,32)){good=false;break;}
            bool changed=false;if(!compare_prefixes(in,v,D,changed)){good=false;break;}if(!changed)break;
        }
        int r=0,count=0;
        if(good){
            Replay rep(in,v,D,S,stoi(argv[3]));Node node;node.dom=full;
            for(int j=0;j<9;j++){
                for(int c=0;c<83;c++)node.dom[c]&=v[in.start[j]][c];
                auto& tr=node.panel[j];iota(tr.root.begin(),tr.root.end(),0);iota(tr.site.begin(),tr.site.end(),0);
            }
            r=rep.visit(node);count=rep.nodes;
            if(r==1){ofstream key(tag+"."+to_string(D)+"."+to_string(S)+"."+to_string(pos)+".replay");for(int x:rep.deck)key<<x<<" ";key<<"\n";}
        }
        #pragma omp critical
        cout<<D<<" "<<S<<" "<<pos<<" "<<r<<" "<<count<<endl;
    }
}
