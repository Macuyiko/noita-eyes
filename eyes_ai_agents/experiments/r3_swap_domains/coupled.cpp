#define main previous
#include "all.cpp"
#undef main
using State=array<Mask,N>;
bool one(Mask x){return x&&!(x&(x-1));}
bool step(State& A,State& B,int c,int s,int a,int b){
    Mask i=Mask(1)<<a,j=Mask(1)<<b;
    auto exchange=[&](Mask x){return (x&~(i|j))|((x&i)?j:0)|((x&j)?i:0);};
    State X{},Y{};
    for(int trigger=0;trigger<2;trigger++){
        State x,y;bool ok=true;
        for(int d=0;d<N;d++){
            Mask next=trigger?exchange(B[d]):B[d];
            x[d]=A[d]&rotate(next,s);
            if(d==c)x[d]&=(trigger?Mask(1):ALL^1);
            if(!x[d]){ok=false;break;}
            Mask before=rotate(x[d],N-s);
            y[d]=trigger?exchange(before):before;
        }
        if(ok)for(int d=0;d<N;d++){X[d]|=x[d];Y[d]|=y[d];}
    }
    if(!X[c])return false;
    A=X;B=Y;return true;
}
bool solve(const vector<vector<int>>& rows,int k,int s,int a,int b,int rootLabel=-1,int pos=-1){
    State full;full.fill(ALL);vector<vector<State>> states;
    for(auto& row:rows){
        states.emplace_back(row.size()+1, full);
        auto& v=states.back();
        for(size_t t=0;t<row.size();t++)v[t][row[t]]=(Mask(1)<<k)-1;
        if(rootLabel>=0)v[0][rootLabel]&=Mask(1)<<pos;
    }
    for(int n=0;n<14;n++){
        State common=full;
        for(auto& v:states)for(int c=0;c<N;c++)common[c]&=v[0][c];
        for(auto m:common)if(!m)return false;
        for(size_t j=0;j<rows.size();j++){
            auto& v=states[j];auto& r=rows[j];v[0]=common;
            for(auto& st:v){
                Mask used=0;
                for(auto val:st){
                    if(!val)return false;
                    if(one(val)){
                        if(used&val)return false;
                        used|=val;
                    }
                }
                for(auto& val:st)if(!one(val)){val&=~used;if(!val)return false;}
            }
            for(int t=0;t<int(r.size());t++)if(!step(v[t],v[t+1],r[t],s,a,b))return false;
            for(int t=int(r.size())-1;t>=0;t--)if(!step(v[t],v[t+1],r[t],s,a,b))return false;
        }
    }
    return true;
}
int main(int argc,char** argv){
    string tag=argc>1?argv[1]:"eyes";
    ifstream f(tag+".in");vector<vector<int>> rows(9);
    for(auto& r:rows){int n;f>>n;r.resize(n);for(int& x:r)f>>x;}
    ifstream prior(argc>1?tag+".jobs":"all.out");
    vector<array<int,4>> jobs;
    int k,s,n,live;char comma;
    while(prior>>k>>s>>n>>live)while(live--){
        int a,b;prior>>a>>comma>>b;jobs.push_back({k,s,a,b});
    }
    #pragma omp parallel for schedule(dynamic,1) num_threads(8)
    for(int i=0;i<int(jobs.size());i++){
        auto [k,s,a,b]=jobs[i];
        bool ok=solve(rows,k,s,a,b);
        #pragma omp critical
        cout<<k<<" "<<s<<" "<<a<<" "<<b<<" "<<ok<<endl;
    }
}
