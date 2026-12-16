#include <iostream>
#include <vector>
#include <algorithm>
#include <array>
struct Test{
    int k,n,want;
    std::vector<int> word,cipher,attach;
    long long tested=0,fit=0,can=0,head=0,tail=0,external=0;
    std::vector<int> exemplar;
    void evaluate(){
        tested++;
        int state[42],label[42],position[83];
        for(int i=0;i<3*k;i++){state[i]=i;label[i]=-1;}
        std::fill(position,position+83,-1);
        for(int j=0;j<n;j++){
            int u=word[j],h=2*u,t=h+1,z=attach[u],c=cipher[j],v=state[h];
            if((label[v]>=0 && label[v]!=c)||(position[c]>=0 && position[c]!=v))return;
            label[v]=c;position[c]=v;
            std::swap(state[h],state[t]);std::swap(state[h],state[z]);
        }
        fit++;
        int p=position[want];
        if(p<0)return;
        if(p>=2*k)external++;
        else if(p%2)tail++;
        else head++;
        if(p>=2*k || p%2){can++;if(exemplar.empty())exemplar=attach;}
    }
    void enumerate(int u,int roots){
        if(u==k){evaluate();return;}
        for(int z=0;z<=2*k+roots;z++){
            int s=z/2;
            while(s<u)s=attach[s]/2;
            if(s==u)continue;
            attach[u]=z;
            enumerate(u+1,roots+(z==2*k+roots));
        }
    }
};
int main(){
    Test s;if(!(std::cin>>s.k>>s.n>>s.want))return 2;
    s.word.resize(s.n);s.cipher.resize(s.n);s.attach.resize(s.k);
    for(int j=0;j<s.n;j++)std::cin>>s.word[j]>>s.cipher[j];
    s.enumerate(0,0);
    std::cout<<s.tested<<" "<<s.fit<<" "<<s.head<<" "<<s.tail<<" "<<s.external<<" ";
    for(int z:s.exemplar)std::cout<<z<<" ";
    std::cout<<"\n";
}
