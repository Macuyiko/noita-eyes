#define main preliminary_main
#include "sweep.cpp"
#undef main
using V=vector<State>;
int countbits(Mask m){return __builtin_popcountll((unsigned long long)m)+__builtin_popcountll((unsigned long long)(m>>64));}
bool match(int c,const State& dom,array<int,83>& who,Mask& seen){
    Mask choices=dom[c]&~seen;
    while(choices){
        Mask b=choices&-choices;int p=(unsigned long long)b?__builtin_ctzll((unsigned long long)b):64+__builtin_ctzll((unsigned long long)(b>>64));
        choices-=b;if(seen&b)continue;seen|=b;
        if(who[p]<0||match(who[p],dom,who,seen)){who[p]=c;return true;}
    }
    return false;
}
bool hall(const State& dom){
    array<int,83> order,owner;owner.fill(-1);
    for(int i=0;i<83;i++)order[i]=i;
    sort(order.begin(),order.end(),[&](int a,int b){return countbits(dom[a])<countbits(dom[b]);});
    for(int c:order){Mask seen=0;if(!match(c,dom,owner,seen))return false;}
    return true;
}
struct Search{
    const Input& in;const vector<Link>& ties;int d,s,k,mode,nodes=0,limit=3000;
    // 0 = exhausted, -1 = budget, 1 = physical solution.
    array<int,83> recovered{};
    int visit(V& v){
        if(nodes>=limit)return -1;nodes++;
        int passes=0;if(!solve(in,ties,v,d,s,passes,32))return 0;
        State common;common.fill(ALL);
        for(int h:in.start)for(int c=0;c<83;c++)common[c]&=v[h][c];
        if(!hall(common))return 0;
        int label=-1,size=84;
        for(int c=0;c<83;c++){int n=countbits(common[c]);if(n>1&&n<size){size=n;label=c;}}
        if(label<0){
            array<int,83> root;vector<vector<int>> words;
            for(int c=0;c<83;c++)for(int h=0;h<83;h++)if((common[c]>>h)&1)root[h]=c;
            for(auto& row:in.c){
                auto deck=root;vector<int>w;
                for(int c:row){int h=find(deck.begin(),deck.end(),c)-deck.begin();if(h>=k)return 0;
                    w.push_back(h);swap(deck[h],deck[(h+d)%83]);rotate(deck.begin(),deck.end()-s,deck.end());}
                words.push_back(w);
            }
            for(int j=0;j<mode;j++){auto z=regions[j];
                for(int i=0;i<z[4];i++)if(words[z[0]][z[1]+i]!=words[z[2]][z[3]+i])return 0;}
            recovered=root;return 1;
        }
        for(int p=0;p<83;p++)if((common[label]>>p)&1){
            V child=v;for(int h:in.start)child[h][label]=Mask(1)<<p;
            int r=visit(child);if(r!=0)return r;
        }
        return 0;
    }
};
int main(int argc,char**argv){
    Input in;ifstream fin(argc>2?argv[2]:"eyes.in");
    for(int i=0;i<9;i++){int n;fin>>n;in.start[i]=in.states;in.states+=n+1;in.c[i].resize(n);for(int&x:in.c[i])fin>>x;}
    ifstream jobs(argv[1]);vector<array<int,6>> js;array<int,6> a;
    while(jobs>>a[0]>>a[1]>>a[2]>>a[3]>>a[4]>>a[5])js.push_back(a);
    vector<array<int,2>> out(js.size());
    #pragma omp parallel for schedule(dynamic,1) num_threads(8)
    for(int i=0;i<int(js.size());i++){
        auto [d,s,k,m,x,y]=js[i];auto locks=links(in,m);State full;full.fill(ALL);V v(in.states,full);
        for(int j=0;j<9;j++)for(int t=0;t<int(in.c[j].size());t++)v[in.start[j]+t][in.c[j][t]]=(Mask(1)<<k)-1;
        for(int h:in.start){v[h][77]=Mask(1)<<x;v[h][79]=Mask(1)<<y;}
        Search search{in,locks,d,s,k,m};int status=search.visit(v);out[i]={status,search.nodes};if(argc>3 && status==1){ofstream key(argv[3]);for(int v:search.recovered)key<<v<<" ";key<<"\n";}
    }
    for(int i=0;i<int(js.size());i++){for(int x:js[i])cout<<x<<" ";cout<<out[i][0]<<" "<<out[i][1]<<"\n";}
}

