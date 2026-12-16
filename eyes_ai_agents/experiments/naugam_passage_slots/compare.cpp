#define main preliminary_main
#include "sweep.cpp"
#undef main
int main(int argc,char**argv){
    string tag=argv[1];Input in;ifstream fin(tag+".in");
    for(int i=0;i<9;i++){int n;if(!(fin>>n))return 2;in.start[i]=in.states;in.states+=n+1;
        in.c[i].resize(n);for(int& x:in.c[i])fin>>x;}
    vector<int> depths={0,2,3};
    array<vector<Link>,3> ties={links(in,0),links(in,2),links(in,3)};
    vector<array<int,3>> cases;ifstream list(argv[2]);int d,s,k;while(list>>d>>s>>k)cases.push_back({d,s,k});
    vector<array<Mask,3>> domains(cases.size());
    #pragma omp parallel for schedule(dynamic,1) num_threads(8)
    for(int i=0;i<int(cases.size());i++){
        auto [D,S,K]=cases[i];State full;full.fill(ALL);vector<State> v(in.states,full);
        for(int j=0;j<9;j++)for(int t=0;t<int(in.c[j].size());t++)
            v[in.start[j]+t][in.c[j][t]]=(Mask(1)<<K)-1;
        Mask prev=ALL;
        for(int mode=0;mode<3;mode++){
            int passes=0;if(!solve(in,ties[mode],v,D,S,passes,24))break;
            for(int start:in.start)prev&=v[start][77];
            Mask saved=0;
            for(int pos=0;pos<83;pos++)if((prev>>pos)&1){
                vector<State> branch=v;for(int start:in.start)branch[start][77]=Mask(1)<<pos;
                passes=0;if(solve(in,ties[mode],branch,D,S,passes,10))saved|=Mask(1)<<pos;
            }
            domains[i][mode]=saved;prev=saved;if(!saved)break;
            for(int start:in.start)v[start][77]&=saved;
        }
    }
    for(int i=0;i<int(cases.size());i++){
        auto [D,S,K]=cases[i];cout<<D<<" "<<S<<" "<<K;
        for(auto m:domains[i])cout<<" "<<(unsigned long long)(m>>64)<<" "<<(unsigned long long)m;
        cout<<"\n";
    }
    return 0;
}
