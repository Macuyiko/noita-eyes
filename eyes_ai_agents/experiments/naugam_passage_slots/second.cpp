#define main preliminary_main
#include "sweep.cpp"
#undef main
struct Job{int d,s,k,mode,x,y;};
int main(int argc,char**argv){
    Input in;ifstream fin(argc>3?argv[3]:"eyes.in");
    for(int i=0;i<9;i++){int n;fin>>n;in.start[i]=in.states;in.states+=n+1;in.c[i].resize(n);for(int& x:in.c[i])fin>>x;}
    array<vector<Link>,4> ties={links(in,0),{},links(in,2),links(in,3)};
    ifstream src(argv[1]);vector<Job> jobs;Job j;
    while(src>>j.d>>j.s>>j.k>>j.mode>>j.x>>j.y)jobs.push_back(j);
    vector<Mask> answers(jobs.size());
    #pragma omp parallel for schedule(dynamic,1) num_threads(8)
    for(int id=0;id<int(jobs.size());id++){
        auto [D,S,K,mode,x,y]=jobs[id];State full;full.fill(ALL);vector<State> v(in.states,full);
        for(int i=0;i<9;i++)for(int t=0;t<int(in.c[i].size());t++)v[in.start[i]+t][in.c[i][t]]=(Mask(1)<<K)-1;
        for(int h:in.start)v[h][77]=Mask(1)<<x;
        int pass=0;if(!solve(in,ties[mode],v,D,S,pass,30))continue;
        Mask choices=ALL;for(int h:in.start)choices&=v[h][79];
        if(y>=0)choices&=Mask(1)<<y;
        Mask viable=0;
        for(int p=0;p<83;p++)if((choices>>p)&1){
            auto branch=v;for(int h:in.start)branch[h][79]=Mask(1)<<p;
            pass=0;if(!solve(in,ties[mode],branch,D,S,pass,20))continue;
            if(argc>2){
                int label=stoi(argv[2]);Mask rest=ALL;
                for(int h:in.start)rest&=branch[h][label];
                bool supported=false;
                for(int z=0;z<83 && !supported;z++)if((rest>>z)&1){
                    auto last=branch;for(int h:in.start)last[h][label]=Mask(1)<<z;
                    pass=0;supported=solve(in,ties[mode],last,D,S,pass,30);
                }
                if(!supported)continue;
            }
            viable|=Mask(1)<<p;
        }
        answers[id]=viable;
    }
    for(int i=0;i<int(jobs.size());i++){auto j=jobs[i];auto m=answers[i];cout<<j.d<<" "<<j.s<<" "<<j.k<<" "<<j.mode<<" "<<j.x<<" "<<(unsigned long long)(m>>64)<<" "<<(unsigned long long)m<<"\n";}
}


