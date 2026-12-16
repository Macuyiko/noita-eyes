#define REPLAY_INCLUDE
#include "search.cpp"
#include <tuple>
struct Shave{
    const Input& in;int d,s;
    bool prune(V& v){
        for(int it=0;it<3;it++){
            int passes=0;if(!solve(in,{},v,d,s,passes,24))return false;
            State r;r.fill(ALL);for(int h:in.start)for(int c=0;c<83;c++)r[c]&=v[h][c];
            auto old=r;if(!filter_matching(r))return false;
            bool changed=old!=r;for(int h:in.start)v[h]=r;
            if(!compare_prefixes(in,v,d,changed))return false;
            if(!changed)break;
        }
        return true;
    }
    long long mass(const V& v){long long m=0;for(auto& st:v)for(auto x:st)m+=pop(x);return m;}
    int work(V& v,int budget,int& count){
        if(!prune(v))return 0;
        for(int round=0;round<3;round++){
            bool improved=false;vector<tuple<int,int,int>> vars;
            for(int c=0;c<83;c++){int n=pop(v[0][c]);if(n>1)vars.emplace_back(n,-1,c);}
            for(int j=0;j<9;j++)for(int t=1;t<int(in.c[j].size());t++){
                int i=in.start[j]+t,c=in.c[j][t],n=pop(v[i][c]);
                if(n>1&&n<=5)vars.emplace_back(n+2,i,c);
            }
            sort(vars.begin(),vars.end());
            for(auto [rank,i,c]:vars){
                Mask vals=v[max(0,i)][c];if(one(vals))continue;
                if(count+pop(vals)>budget)return -1;
                V united(in.states);int live=0;
                while(vals){
                    Mask b=vals&-vals;vals-=b;auto child=v;
                    if(i<0){for(int h:in.start)child[h][c]=b;}else child[i][c]=b;
                    count++;if(!prune(child))continue;
                    if(!live)united=move(child);
                    else for(int t=0;t<in.states;t++)for(int j=0;j<83;j++)united[t][j]|=child[t][j];
                    ++live;
                }
                if(!live)return 0;
                if(v!=united){v.swap(united);improved=true;if(!prune(v))return 0;}
            }
            if(!improved)break;
        }
        return -1;
    }
};
int main(int argc,char**argv){
    string tag=argv[1];Input in;ifstream fin(tag+".in");
    for(int j=0;j<9;j++){int n;fin>>n;in.start[j]=in.states;in.states+=n+1;in.c[j].resize(n);for(int& c:in.c[j])fin>>c;}
    vector<array<int,3>> jobs;ifstream js(argv[2]);int d,s,p;while(js>>d>>s>>p)jobs.push_back({d,s,p});
    #pragma omp parallel for schedule(dynamic,1) num_threads(8)
    for(int j=0;j<int(jobs.size());j++){
        auto [D,S,pos]=jobs[j];State full;full.fill(ALL);V v(in.states,full);
        for(int i=0;i<9;i++)for(int t=0;t<int(in.c[i].size());t++)v[in.start[i]+t][in.c[i][t]]=(Mask(1)<<26)-1;
        for(int h:in.start)v[h][77]=Mask(1)<<pos;
        Shave sh{in,D,S};int count=0;int res=sh.work(v,stoi(argv[3]),count);
        if(res){
            Search tree{in,D,S,stoi(argv[4])};tree.strong=true;tree.compare=true;
            res=tree.visit(v);count+=tree.nodes;
            if(res==1){ofstream k(tag+"."+to_string(D)+"."+to_string(S)+"."+to_string(pos)+".shavekey");for(int x:tree.key)k<<x<<" ";k<<"\n";}
        }
        #pragma omp critical
        cout<<D<<" "<<S<<" "<<pos<<" "<<res<<" "<<count<<endl;
    }
}
