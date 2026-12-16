#include <algorithm>
#include <array>
#include <fstream>
#include <iostream>
#include <string>
#include <vector>
using namespace std;
using Mask=unsigned __int128;
constexpr int N=83;
constexpr Mask ALL=(Mask(1)<<N)-1;
using State=array<Mask,N>;
using Perm=array<int,N>;
Mask rot(Mask x,int s){return ((x<<s)&ALL)|(x>>(N-s));}
bool one(Mask x){return x&&!(x&(x-1));}
struct Move{
    array<array<Mask,256>,11> table{};
    Move(const Perm& p){
        for(int i=0;i<11;i++)for(int v=1;v<256;v++){
            int bit=__builtin_ctz(v),slot=8*i+bit;
            table[i][v]=table[i][v&(v-1)]|(slot<N?(Mask(1)<<p[slot]):0);
        }
    }
    Mask apply(Mask x) const {
        Mask ans=0;
        for(auto& t:table){ans|=t[int(x&255)];x>>=8;}
        return ans;
    }
};
struct Job{int id,s,k;Perm perm;};
using Rows=vector<vector<int>>;
bool step(State& A,State& B,int c,int s,const Move& f,const Move& inv){
    bool plain=(A[c] & (ALL^1) & rot(B[c],s))!=0;
    bool trig=(A[c]&1&f.apply(B[c]))!=0;
    State x{},y{},u{},v{};
    if(plain)for(int d=0;d<N;d++){
        x[d]=A[d]&rot(B[d],s);
        if(d==c)x[d]&=ALL^1;
        if(!x[d]){plain=false;break;}
        y[d]=rot(x[d],N-s);
    }
    if(trig)for(int d=0;d<N;d++){
        u[d]=A[d]&f.apply(B[d]);
        if(d==c)u[d]&=1;
        if(!u[d]){trig=false;break;}
        v[d]=inv.apply(u[d]);
    }
    if(!plain&&!trig)return false;
    for(int d=0;d<N;d++){
        A[d]=(plain?x[d]:0)|(trig?u[d]:0);
        B[d]=(plain?y[d]:0)|(trig?v[d]:0);
    }
    return true;
}
bool two(State& A,State& B,State& C,int c,int d,int s,const Move& f,const Move& inv){
    State U{},V{},W{};
    for(int q=0;q<4;q++){
        auto ba=[&](Mask x){return (q&1)?f.apply(x):rot(x,s);};
        auto bb=[&](Mask x){return (q&2)?f.apply(x):rot(x,s);};
        auto fa=[&](Mask x){return (q&1)?inv.apply(x):rot(x,N-s);};
        auto fb=[&](Mask x){return (q&2)?inv.apply(x):rot(x,N-s);};
        Mask first=q&1?Mask(1):ALL^1,second=q&2?Mask(1):ALL^1;
        if(!(A[c]&first&ba(B[c]&bb(C[c])))||!(B[d]&second&bb(C[d])))continue;
        State a,b,z;
        bool ok=true;
        for(int p=0;p<N;p++){
            Mask mid=B[p]&bb(C[p]);if(p==d)mid&=second;
            a[p]=A[p]&ba(mid);if(p==c)a[p]&=first;
            if(!a[p]){ok=false;break;}
            b[p]=fa(a[p]);z[p]=fb(b[p]);
        }
        if(ok)for(int p=0;p<N;p++){U[p]|=a[p];V[p]|=b[p];W[p]|=z[p];}
    }
    if(!U[c])return false;
    A=U;B=V;C=W;return true;
}
bool solve(const Rows& rows,const Job& j,int reverse){
    Perm p;for(int i=0;i<N;i++)p[j.perm[i]]=i;
    Move f(j.perm),inv(p);
    State full;full.fill(ALL);
    vector<vector<State>> states;
    for(auto& row:rows){
        states.emplace_back(row.size()+1,full);
        for(size_t t=0;t<row.size();t++)states.back()[t][row[t]]=(Mask(1)<<j.k)-1;
    }
    for(int n=0;n<28;n++){
        State common=full;
        for(auto& v:states)for(int d=0;d<N;d++)common[d]&=v[0][d];
        for(auto m:common)if(!m)return false;
        for(int idx=0;idx<int(rows.size());idx++){
            int i=reverse?int(rows.size())-1-idx:idx;
            auto& a=states[i];auto& r=rows[i];a[0]=common;
            for(auto& st:a){
                Mask used=0;
                for(auto val:st){
                    if(!val)return false;
                    if(one(val)){if(used&val)return false;used|=val;}
                }
                for(auto& val:st)if(!one(val)){val&=~used;if(!val)return false;}
            }
            for(int side:{reverse,1-reverse}){
                for(int k=0;k<int(r.size());k++){
                    int t=side?int(r.size())-1-k:k;
                    if(!step(a[t],a[t+1],r[t],j.s,f,inv))return false;
                    if(t+1<int(r.size())&&!two(a[t],a[t+1],a[t+2],r[t],r[t+1],j.s,f,inv))return false;
                }
            }
        }
    }
    return true;
}
int main(int argc,char**argv){
    string tag=argv[1];int reverse=argc>2;
    ifstream f(tag+".in");
    Rows rows(9);
    for(auto& r:rows){int n;f>>n;r.resize(n);for(int& x:r)f>>x;}
    ifstream p(tag+".jobs");vector<Job> jobs;Job j;
    while(p>>j.id>>j.s>>j.k){for(int& x:j.perm)p>>x;jobs.push_back(j);}
    #pragma omp parallel for schedule(dynamic,1) num_threads(8)
    for(int i=0;i<int(jobs.size());i++){
        auto& key=jobs[i];bool ok=solve(rows,key,reverse);
        #pragma omp critical
        cout<<key.id<<" "<<key.s<<" "<<key.k<<" "<<ok<<endl;
    }
}
