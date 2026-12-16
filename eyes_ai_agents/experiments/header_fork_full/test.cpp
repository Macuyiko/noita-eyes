#define main previous_driver
#include "../naugam_passage_slots/sweep.cpp"
#undef main
int main(int argc,char**argv){
    string tag=argv[1]; Input in; ifstream src(tag+".in");
    for(int j=0;j<9;j++){int n;if(!(src>>n))return 2;in.start[j]=in.states;in.states+=n+1;in.c[j].resize(n);for(int& c:in.c[j])src>>c;}
    vector<array<int,4>> jobs;ifstream js(tag+".jobs");int d,s,p,c;
    while(js>>d>>s>>p>>c)jobs.push_back({d,s,p,c});
    #pragma omp parallel for schedule(dynamic,1) num_threads(8)
    for(int j=0;j<int(jobs.size());j++){
        auto [D,S,pos,pre]=jobs[j];State full;full.fill(ALL);vector<State> v(in.states,full);
        for(int i=0;i<9;i++)for(int t=0;t<int(in.c[i].size());t++)v[in.start[i]+t][in.c[i][t]]=(Mask(1)<<37)-1;
        for(int start:in.start){
            v[start][77]=Mask(1)<<pos;v[start][pre]=Mask(1)<<((pos+83-D)%83);
            if(pre==27)v[start][33]=Mask(1)<<((pos+166-2*D)%83);
        }
        set<pair<int,int>> pairs;
        for(int t=1;t<=21;t++)pairs.emplace(in.c[6][t],in.c[8][t]);
        if(pre==27){
            for(int a=0;a<83;a++){
                int x=(a==27?77:a==77?27:a);
                int b=(x==27?33:x==33?27:x);
                pairs.emplace(a,b);
            }
        }
        vector<Link> locks;
        for(auto [a,b]:pairs)for(int t=1;t<=22;t++)locks.push_back({in.start[6]+t,in.start[8]+t,a,b});
        if(argc>2)locks.clear(); int passes=0;bool ok=solve(in,locks,v,D,S,passes,8);
        #pragma omp critical
        cout<<D<<" "<<S<<" "<<pos<<" "<<pre<<" "<<ok<<" "<<passes<<endl;
    }
}

