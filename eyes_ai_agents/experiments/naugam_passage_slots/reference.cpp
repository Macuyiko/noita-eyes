#include <array>
#include <algorithm>
#include <vector>
#include <fstream>
#include <iostream>
#include <random>
#include <numeric>
using namespace std;
using M=unsigned __int128;using S=array<M,83>;
M bit(int j){return M(1)<<j;}
M roll(M a,int j){return ((a<<j)&(bit(83)-1)) | (a>>(83-j));}
// For each concrete head the complete permutation of every slot is known.
M trans(M a,int i,int j){
    if(bool(a&bit(i))!=bool(a&bit(j)))a^=bit(i)|bit(j);
    return a;
}
bool filter(S& left,S& right,int emitted,int d,int s,int K){
    S old{},next{},unturned;for(int c=0;c<83;c++)unturned[c]=roll(right[c],(83-s)%83);
    for(int h=0;h<K;h++)if(left[emitted]&bit(h)){
        int j=(h+d)%83;S candidates;bool feasible=true;
        for(int c=0;c<83;c++){
            M choices=(c==emitted?bit(h):~bit(h))&left[c]&trans(unturned[c],h,j);
            if(!choices){feasible=false;break;}
            candidates[c]=choices;
        }
        if(!feasible)continue;
        for(int c=0;c<83;c++){
            old[c]|=candidates[c];next[c]|=roll(trans(candidates[c],h,j),s);
        }
    }
    left=old;right=next;return old[emitted]!=0;
}
int main(int argc,char**argv){
    int d=stoi(argv[2]),s=stoi(argv[3]),K=stoi(argv[4]),m=stoi(argv[5]);
    ifstream f(argv[1]);vector<vector<int>> words(9);vector<vector<S>> domains(9);
    S full;full.fill(bit(83)-1);
    for(int i=0;i<9;i++){
        int n;f>>n;words[i].resize(n);domains[i].assign(n+1,full);for(int& x:words[i])f>>x;
        for(int j=0;j<n;j++)domains[i][j][words[i][j]]=bit(K)-1;
    }
    int spec[][5]={{6,68,7,71,34},{1,29,2,34,28},{2,39,2,74,32}};
    for(int sweep=0;sweep<24;sweep++){
        for(int k=0;k<m;k++){
            auto t=spec[k];for(int off=0;off<t[4];off++){
                int x=words[t[0]][t[1]+off],y=words[t[2]][t[3]+off];
                for(int j=0;j<=t[4];j++){
                    M &a=domains[t[0]][t[1]+j][x],&b=domains[t[2]][t[3]+j][y];a&=b;b=a;
                    if(!a){cout<<"EMPTY frame "<<sweep<<endl;return 0;}
                }
            }
        }
        for(int c=0;c<83;c++){M common=bit(83)-1;for(auto& v:domains)common&=v[0][c];for(auto& v:domains)v[0][c]=common;}
        for(auto& v:domains)for(S& a:v){
            M used=0;for(auto x:a)if(x && !(x&(x-1))){
                if(used&x){cout<<"EMPTY injectivity "<<sweep<<endl;return 0;}used|=x;
            }
            for(auto& x:a)if(x&(x-1))x&=~used;
        }
        for(int i=0;i<9;i++)for(int sign:{1,-1}){
            int n=words[i].size();
            for(int z=0;z<n;z++){int j=sign==1?z:n-z-1;
                if(!filter(domains[i][j],domains[i][j+1],words[i][j],d,s,K)){
                    cout<<"EMPTY step "<<sweep<<" "<<i<<" "<<j<<endl;return 0;}
            }
        }
    }
    cout<<"SURVIVED"<<endl;
}
