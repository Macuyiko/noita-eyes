#include <algorithm>
#include <array>
#include <iostream>
#include <numeric>
#include <vector>

using Bits=__uint128_t;
using Moves=unsigned long long;
Bits bit(int i){return Bits(1)<<i;}
struct Test {
    std::vector<int> witness;int n,cap,nodes=0;bool stopped=false;Bits start[83]{},changed[41];
    int z[41];std::vector<int> ct,labels;
    Bits transition(Bits p,int u,bool emit,bool reverse)const{
        int h=2*u+1,t=h+1,s=z[u];
        if(emit)return reverse?((p&bit(t))?bit(h):0):((p&bit(h))?bit(t):0);
        Bits dest=p&~changed[u];
        if(!reverse){if(p&bit(t))dest|=bit(s);if(p&bit(s))dest|=bit(h);}
        else {if(p&bit(s))dest|=bit(t);if(p&bit(h))dest|=bit(s);}
        return dest;
    }
    bool filter(std::vector<Moves>& domain)const{
        bool again;
        do {
            again=false;
            for(int c:labels){
                std::vector<Bits> reach(n+1);reach[0]=start[c];
                for(int i=0;i<n;i++){
                    Bits out=0;bool emit=ct[i]==c;
                    for(Moves opts=domain[i];opts;opts&=opts-1)
                        out|=transition(reach[i],__builtin_ctzll(opts),emit,false);
                    if(!out)return false;
                    reach[i+1]=out;
                }
                Bits next=reach[n];
                for(int i=n-1;i>=0;i--){
                    Bits pre=0;Moves kept=0;bool emit=ct[i]==c;
                    for(Moves opts=domain[i];opts;opts&=opts-1){
                        int u=__builtin_ctzll(opts);
                        Bits earlier=reach[i]&transition(next,u,emit,true);
                        if(earlier){pre|=earlier;kept|=1ULL<<u;}
                    }
                    if(!kept)return false;
                    if(kept!=domain[i]){again=true;domain[i]=kept;}
                    next=pre;
                }
            }
        }while(again);
        return true;
    }
    bool solve(std::vector<Moves> domain){
        if(++nodes>cap){stopped=true;return false;}
        if(!filter(domain))return false;
        int pick=-1,small=42;
        for(int i=0;i<n;i++){
            int k=__builtin_popcountll(domain[i]);
            if(k>1 && k<small){small=k;pick=i;}
        }
        if(pick<0){
            std::array<int,83> d,at;std::iota(d.begin(),d.end(),0);at.fill(-1);
            for(int i=0;i<n;i++){
                int u=__builtin_ctzll(domain[i]),c=ct[i],h=2*u+1,t=h+1,s=z[u],v=d[h];
                if(!(start[c]&bit(v)) || (at[c]>=0 && at[c]!=v))return false;
                at[c]=v;std::swap(d[h],d[t]);std::swap(d[h],d[s]);
            }
            Bits used=0;for(int c:labels){if(used&bit(at[c]))return false;used|=bit(at[c]);}
            witness.clear();for(Moves d:domain)witness.push_back(__builtin_ctzll(d));
            return true;
        }
        for(Moves opts=domain[pick];opts && !stopped;opts&=opts-1){
            domain[pick]=opts&-opts;if(solve(domain))return true;
        }
        return false;
    }
};
int main(){
    int id,original;
    while(std::cin>>id>>original){
        Test t;std::cin>>t.n;t.cap=100;
        for(int u=0;u<41;u++){std::cin>>t.z[u];t.changed[u]=bit(t.z[u])|bit(2*u+1)|bit(2*u+2);}
        Bits free=0;
        for(int v=0;v<83;v++){int c;std::cin>>c;if(c<0)free|=bit(v);else t.start[c]=bit(v);}
        for(Bits &b:t.start)if(!b)b=free;
        t.ct.resize(t.n);for(int &c:t.ct)std::cin>>c;
        t.labels=t.ct;std::sort(t.labels.begin(),t.labels.end());t.labels.erase(std::unique(t.labels.begin(),t.labels.end()),t.labels.end());
        bool ok=t.solve(std::vector<Moves>(t.n,(1ULL<<41)-1));
        std::cout<<id<<" "<<ok<<" "<<t.stopped<<" "<<t.nodes;for(int u:t.witness)std::cout<<" "<<u;std::cout<<"\n";
    }
}

