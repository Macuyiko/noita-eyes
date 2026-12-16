// Enumerate a strictly dominating subtree at each depth; no beam approximation.
#include <array>
#include <vector>
#include <iostream>
#include <fstream>
#include <string>
#include <algorithm>
using namespace std;
using Perm=array<int,83>;
int lm[19683][27], seen[83], owner[83], target[81], countPaths, cap, ht;
long long nodes;
vector<int> cipher, truth;
Perm B;
int stride;
ofstream witnesses;
array<char,81> word;
void visit(int t,int ctx,int score,bool diff,const Perm& frame,int rot){
    ++nodes;
    for(int p=0;p<27 && countPaths<cap;p++){
        const int next=score+lm[ctx][p];
        bool d=diff || p!=truth[t];
        if(d && next<=target[t+1]) continue;
        int c=cipher[t], slot=frame[(rot+p)%83];
        if((seen[c]>=0 && seen[c]!=slot)||(owner[slot]>=0 && owner[slot]!=c)) continue;
        word[t]=char(p);
        if(t+1==ht){
            if(d){
                ++countPaths;
                if(witnesses.is_open()) witnesses.write(word.data(),ht);
            }
            continue;
        }
        int a=seen[c],b=owner[slot];
        seen[c]=slot;owner[slot]=c;
        int ctx2=(ctx*27+p)%19683;
        if(p) visit(t+1,ctx2,next,d,frame,(rot+stride)%83);
        else {
            Perm child;
            for(int i=0;i<83;i++)child[i]=frame[(rot+B[i])%83];
            visit(t+1,ctx2,next,d,child,0);
        }
        seen[c]=a;owner[slot]=b;
    }
}
int main(int argc,char**argv){
    if(argc!=4)return 2;
    ifstream model("lm.bin",ios::binary);
    if(!model.read(reinterpret_cast<char*>(lm),sizeof lm))return 2;
    ifstream in(argv[1]); int n;
    in>>n>>stride;
    cipher.resize(n);truth.resize(n);
    for(int& x:cipher)in>>x;
    for(int& x:truth)in>>x;
    for(int& x:B)in>>x;
    if(!in || n>80)return 2;
    cap=stoi(argv[2]);
    int ctx=0;
    for(int t=0;t<n;t++){
        target[t+1]=target[t]+lm[ctx][truth[t]];
        ctx=(ctx*27+truth[t])%19683;
    }
    Perm identity;
    for(int i=0;i<83;i++)identity[i]=i;
    fill(seen,seen+83,-1);fill(owner,owner+83,-1);
    for(ht=1;ht<=n;ht++){
        countPaths=0;nodes=0;
        visit(0,0,0,false,identity,0);
        cout<<ht<<" "<<countPaths<<" "<<nodes<<endl;
        if(countPaths==cap){
            witnesses.open(argv[3],ios::binary);
            countPaths=0;visit(0,0,0,false,identity,0);
            return witnesses.good()?0:3;
        }
    }
}
