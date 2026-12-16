#include <algorithm>
#include <array>
#include <iostream>
#include <vector>
using Bits=std::array<unsigned long long,3>;
struct Search {
    int n,cap;std::vector<int> ct,alphabet,group; Bits occurrences[83]{};
    int slots[7]{},label[7],card[83],seq[180],order[180],len,k,attach[3];
    bool trace(int j){
        if(j==len)return true;
        int c=seq[j];
        for(int u=0;u<k;u++){
            int h=2*u+1,t=h+1,z=attach[u],a=slots[h];
            if((card[c]>=0 && card[c]!=a)||(label[a]>=0 && label[a]!=c))continue;
            bool fresh=card[c]<0;card[c]=a;label[a]=c;
            std::swap(slots[h],slots[t]);std::swap(slots[h],slots[z]);order[j]=u;
            if(trace(j+1))return true;
            std::swap(slots[h],slots[z]);std::swap(slots[h],slots[t]);
            if(fresh){card[c]=-1;label[a]=-1;}
        }
        return false;
    }
    void test(Bits mask){
        len=0;
        for(int b=0;b<3;b++)while(mask[b]){
            int i=64*b+__builtin_ctzll(mask[b]);mask[b]&=mask[b]-1;
            if(len && ct[i]==seq[len-1])return;
            seq[len++]=ct[i];
        }
        int types=0;
        for(int mode=0;mode<=3;mode++){
            k=mode==0?1:2;if((int)group.size()>2*k+1)continue;
            attach[0]=0;attach[1]=mode-1;
            for(int i=0;i<2*k+1;i++){label[i]=-1;slots[i]=i;}
            for(int c:group)card[c]=-1;
            if(trace(0))types|=1<<mode;
        }
        if(types){std::cout<<types;for(int c:group)std::cout<<" "<<c;std::cout<<"\n";}
    }
    void sets(int start,Bits mask){
        if(!group.empty())test(mask);
        if((int)group.size()==cap)return;
        for(int i=start;i<(int)alphabet.size();i++){
            int c=alphabet[i];group.push_back(c);Bits merged=mask;
            for(int b=0;b<3;b++)merged[b]|=occurrences[c][b];
            sets(i+1,merged);group.pop_back();
        }
    }
};
int main(){
    Search s;std::cin>>s.n>>s.cap;s.ct.resize(s.n);
    for(int i=0;i<s.n;i++){std::cin>>s.ct[i];s.occurrences[s.ct[i]][i/64]|=1ULL<<(i%64);}
    s.alphabet=s.ct;std::sort(s.alphabet.begin(),s.alphabet.end());
    s.alphabet.erase(std::unique(s.alphabet.begin(),s.alphabet.end()),s.alphabet.end());
    s.sets(0,Bits{});
}
