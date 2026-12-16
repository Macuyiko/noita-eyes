#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <numeric>
#include <vector>
#include <omp.h>
using Bits=unsigned __int128;
constexpr Bits all=(Bits(1)<<83)-1;
Bits bit(int p){return Bits(1)<<p;}
int pop(Bits x){return __builtin_popcountll(uint64_t(x))+__builtin_popcountll(uint64_t(x>>64));}
int mod(int p){return (p%83+83)%83;}
Bits align(Bits h,int offset){return ((h>>offset)|(h<<(83-offset)))&all;}
std::vector<std::vector<int>> gaps;
int maxgap=0;
Bits allpanels(Bits H){
    Bits table[150],m=H;int g=0;
    auto pre=[&](Bits v){Bits base=align(v,8);return base|align(base&H,50);};
    for(;g<=maxgap;++g){table[g]=m;if(m==all)break;m=pre(m);}
    Bits keep=H;
    for(const auto& chain:gaps){
        Bits v=H;
        for(int d:chain){
            if(v==H)v=table[std::min(d,g)];
            else for(int j=0;j<d && v && v!=all;++j)v=pre(v);
            v=H&align(v,41);
        }
        keep&=v;
    }
    return keep;
}
struct Counts {
    uint64_t shapes=0,total=0,bad=0,forced=0,dead=0,allforced=0;
    void add(const Counts& b){shapes+=b.shapes;total+=b.total;bad+=b.bad;forced+=b.forced;dead+=b.dead;allforced+=b.allforced;}
};
struct Scan {
    int k,delay;
    bool maximal;
    std::array<int,43> e{};
    std::array<int,20> finaloff{};
    int passive[20][20]{};
    std::array<Counts,12> counts{};
    std::vector<std::array<int,4>> tasks;
    Scan(int size,int gap,bool maxonly):k(size),delay(gap),maximal(maxonly){
        for(int m=0;m<=gap;++m)finaloff[m]=mod(41+8*gap-33*m);
        for(int t=0;t<gap;++t)for(int m=0;m<=t;++m)passive[t][m]=mod(8+8*t-33*m);
    }
    std::pair<Bits,Bits> replay(Bits h)const{
        // good[m] holds all heads q that can finish from q+41+8*t-33*m.
        Bits good[21]={};
        for(int m=0;m<=delay;++m)good[m]=align(h,finaloff[m]);
        for(int t=delay-1;t>0;--t)
            for(int m=0;m<=t;++m)good[m]|=good[m+1]&align(h,passive[t][m]);
        Bits without=good[0]&h;
        Bits possible=without|(h&good[1]&align(h,passive[0][0]));
        return {possible,possible&~without};
    }
    void leaf(Bits h,int odd){
        Bits ok=allpanels(h),forced=0;
        auto& c=counts[odd];++c.shapes;c.total+=k;c.bad+=k-pop(ok);c.forced+=pop(forced);
        c.dead+=!ok;c.allforced+=ok && ok==forced;
    }
    void recurse(int t,int period,int left,int p,Bits h,int odd){
        if(t>k){if(!left && k%period==0){assert(p==0);leaf(h,odd);}return;}
        int low=e[t-period],high=maximal?std::min(left,1):left;
        for(int v=(t==k?std::max(low,left):low);v<=high;++v){
            if(maximal && left-v>k-t)continue;
            e[t]=v;
            recurse(t+1,v==low?period:t,left-v,mod(p-1+41*v),h|bit(p),odd+(v%2));
        }
    }
    struct Job{int t,per,left,p,odd;Bits h;std::array<int,43> prefix;};
    void split(std::vector<Job>& jobs,int t,int per,int left,int p,Bits h,int odd){
        if(t==9){jobs.push_back({t,per,left,p,odd,h,e});return;}
        int low=e[t-per];
        for(int v=low;v<=(maximal?std::min(left,1):left);++v){
            e[t]=v;split(jobs,t+1,v==low?per:t,left-v,mod(p-1+41*v),h|bit(p),odd+v%2);
        }
    }
    void run(){
        std::vector<Job> jobs;split(jobs,1,1,83-2*k,0,0,0);
        #pragma omp parallel
        {
            Scan worker(k,delay,maximal);
            #pragma omp for schedule(dynamic,1)
            for(size_t i=0;i<jobs.size();++i){
                auto& j=jobs[i];worker.e=j.prefix;worker.recurse(j.t,j.per,j.left,j.p,j.h,j.odd);
            }
            #pragma omp critical
            for(int i=0;i<12;++i)counts[i].add(worker.counts[i]);
        }
    }
};
int main(int argc,char**argv){
    assert(argc==5);std::ifstream input(argv[4]); for(int n;input>>n;){std::vector<int> times(n),chain;for(int& t:times)input>>t;assert(times[0]==1);for(int i=n-1;i>0;--i){int d=times[i]-times[i-1]-1;chain.push_back(d);maxgap=std::max(maxgap,d);}if(!chain.empty() && std::find(gaps.begin(),gaps.end(),chain)==gaps.end())gaps.push_back(chain);}assert(!gaps.empty()); Scan scan(std::stoi(argv[1]),std::stoi(argv[2]),std::stoi(argv[3]));
    scan.run();
    for(int i=0;i<12;++i){const auto& c=scan.counts[i];if(c.shapes)std::cout<<i<<" "<<c.shapes<<" "<<c.total<<" "<<c.bad<<" "<<c.forced<<" "<<c.dead<<" "<<c.allforced<<"\n";}
}
