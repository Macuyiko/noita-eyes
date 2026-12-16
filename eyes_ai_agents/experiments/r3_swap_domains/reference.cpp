#include <algorithm>
#include <array>
#include <fstream>
#include <iostream>
#include <numeric>
#include <vector>
using namespace std;
using Mask=unsigned __int128;
constexpr int N=83;
constexpr Mask ALL=(Mask(1)<<N)-1;
Mask rotate(Mask m,int stride){return ((m<<stride)&ALL)|(m>>(N-stride));}
using Dates=array<vector<vector<int>>,N>;

int main(){
    ifstream f("eyes.in");Dates times;
    for(int j=0;j<9;j++){
        int n;f>>n;for(auto& streams:times)streams.emplace_back();
        for(int t=0;t<n;t++){int c;f>>c;times[c].back().push_back(t);}
    }
    array<int,N> order; iota(order.begin(),order.end(),0);
    sort(order.begin(),order.end(),[&](int a,int b){
        auto hits=[&](int x){size_t n=0;for(auto& t:times[x])n+=t.size();return n;};
        return hits(a)>hits(b);
    });
    struct Job{int k,s;};vector<Job> jobs;
    for(int k=1;k<=42;k++)for(int s=k;s<=N-k+1 && s<N;s++)jobs.push_back({k,s});
    #pragma omp parallel for schedule(dynamic,1) num_threads(8)
    for(int ji=0;ji<int(jobs.size());ji++){
        auto [k,s]=jobs[ji];
        Mask read=(Mask(1)<<k)-1;
        int tested=0,no_empty=0;
        vector<pair<int,int>> left;
        for(int a=0;a<N;a++)for(int b=a+1;b<N;b++){
            Mask swap=(Mask(1)<<a)|(Mask(1)<<b);
            // G = R_s o swap. Both R_s and G must avoid consecutive doubles.
            int inverse_zero=N-s;
            if(inverse_zero==a)inverse_zero=b;
            else if(inverse_zero==b)inverse_zero=a;
            if(k!=min({s,N-s+1,inverse_zero}))continue;
            tested++;
            bool ok=true;
            for(int c:order){
                Mask root=ALL;
                for(auto& ticks:times[c]){
                    if(ticks.empty())continue;
                    Mask d=rotate(read,(ticks.back()*s)%N);
                    for(int i=int(ticks.size())-1;i>=0;i--){
                        int start=ticks[i],end=i?ticks[i-1]:0;
                        for(int t=start;t>end;t--){
                            Mask event=rotate(swap,(t*s)%N); if(d&event)d|=event;
                        }
                        if(i)d&=rotate(read,(end*s)%N);
                    }
                    root&=d;
                    if(!root){ok=false;break;}
                }
                if(!ok)break;
            }
            if(ok){no_empty++;left.push_back({a,b});}
        }
        #pragma omp critical
        {
            cout<<k<<" "<<s<<" "<<tested<<" "<<no_empty;
            for(auto [a,b]:left)cout<<" "<<a<<","<<b;
            cout<<endl;
        }
    }
}




