// Exact backward 2-card supports. Parallelize across second card identities
// within each 64-bit word; positional axes stay explicit.
#include <cstdio>
#include <fstream>
#include <vector>
#include <cstdint>
#include <array>
using namespace std;
using U=uint64_t;constexpr int N=83,P=N*N;
int main(){
    ifstream in("pair.in");ofstream out("pairs.bin",ios::binary);int np;in>>np;vector<vector<int>> rows(np);
    for(auto& row:rows){int n;in>>n;row.resize(n);for(int& c:row)in>>c;}
    int b[N];for(int i=0;i<N;i++){int k;in>>k;b[k]=i;}if(!in)return 2;
    vector<U> saved(N*N*N*2); // (first label, first slot, second slot, label block)
    #pragma omp parallel for schedule(dynamic) num_threads(2)
    for(int a=0;a<N;a++)for(int bl=0;bl<2;bl++){
        U valid=bl?((U(1)<<19)-1):~U(0);if(a/64==bl)valid&=~(U(1)<<(a%64));
        vector<U> live(P),prev(P),root(P,valid);
        for(auto& row:rows){
            fill(live.begin(),live.end(),valid); // same-slot states zeroed below; permutations preserve inequality
            for(int t=int(row.size())-1;t>=0;t--){int c=row[t];U bit=c/64==bl?U(1)<<(c%64):0;
                for(int i=0;i<N;i++){
                    int io=(i+N-37)%N,it=b[i];
                    for(int j=0;j<N;j++){
                        U nm,tm;
                        if(c==a){nm=(i>0&&i<27)?valid:0;tm=i==0?valid:0;}
                        else{nm=(j>0&&j<27)?valid:valid&~bit;
                             tm=j==0?valid&bit:(i!=0?valid&~bit:0);}
                        prev[i*N+j]=(live[io*N+(j+N-37)%N]&nm)|(live[it*N+b[j]]&tm);
                    }
                }live.swap(prev);
            }for(int q=0;q<P;q++)root[q]&=live[q];
        }for(int q=0;q<P;q++)saved[(a*P+q)*2+bl]=(q/N==q%N?0:root[q]);
    }
    out.write((char*)saved.data(),saved.size()*sizeof(U));return !out.good();
}
