#include <algorithm>
#include <array>
#include <cstdio>
#include <iostream>
#include <numeric>
#include <set>
#include <vector>
using Chart=std::array<int,5>;
struct Search{
    int k,n,r;
    Chart z{};
    std::vector<std::vector<int>> rows;
    std::array<int,11> label,card;
    std::array<int,9> cursor{};
    std::array<std::array<int,11>,9> deck;
    bool solve(){
        int options[11],best=100,pick=-1;
        for(int p=0;p<r;p++){
            if(cursor[p]==(int)rows[p].size())continue;
            int c=rows[p][cursor[p]],candidate[5],count=0;
            for(int u=0;u<k;u++){
                int v=deck[p][2*u+1];
                if((card[c]<0 || card[c]==v) && (label[v]<0 || label[v]==c))candidate[count++]=u;
            }
            if(!count)return false;
            if(count<best){best=count;pick=p;std::copy(candidate,candidate+count,options);}
        }
        if(pick<0)return true;
        auto &d=deck[pick];int c=rows[pick][cursor[pick]++];
        for(int i=0;i<best;i++){
            int u=options[i],h=2*u+1,t=h+1,s=z[u],v=d[h];
            bool fresh=card[c]<0;card[c]=v;label[v]=c;
            std::swap(d[h],d[t]);std::swap(d[h],d[s]);
            if(solve())return true;
            std::swap(d[h],d[s]);std::swap(d[h],d[t]);
            if(fresh){card[c]=-1;label[v]=-1;}
        }
        --cursor[pick];return false;
    }
    bool trychart(Chart v){
        z=v;cursor.fill(0);card.fill(-1);label.fill(-1);
        for(int p=0;p<r;p++)std::iota(deck[p].begin(),deck[p].end(),0);
        return solve();
    }
};
struct Catalog{
    int k;std::set<Chart> shapes;Chart z{};
    void add(int i){
        if(i<k){for(int s=0;s<=2*i;s++){z[i]=s;add(i+1);}return;}
        Chart names{};std::iota(names.begin(),names.begin()+k,0);
        Chart canon=z;
        do {
            Chart transformed{};
            for(int u=0;u<k;u++){int s=z[u];transformed[names[u]]=s?2*names[(s-1)/2]+1+(s-1)%2:0;}
            canon=std::min(canon,transformed);
        }while(std::next_permutation(names.begin(),names.begin()+k));
        shapes.insert(canon);
    }
};
int main(int argc,char**argv){
    int k,r;std::cin>>k>>r;std::vector<std::vector<int>> data(r);
    for(auto& row:data){int n;std::cin>>n;row.resize(n);for(int&v:row)std::cin>>v;}
    Catalog cat;cat.k=k;cat.add(0);FILE* in=fopen(argv[1],"r");if(!in)return 2;
    std::array<int,11> g;std::array<int,83> index;long long checked=0,fit=0;
    while(fscanf(in,"%d",&g[0])==1){
        index.fill(-1);index[g[0]]=0;
        for(int j=1;j<=2*k;j++){if(fscanf(in,"%d",&g[j])!=1)return 3;index[g[j]]=j;}
        Search search;search.k=k;search.r=r;search.rows.resize(r);
        for(int p=0;p<r;p++)for(int c:data[p])if(index[c]>=0)search.rows[p].push_back(index[c]);
        checked++;
        for(auto z:cat.shapes){
            bool valid=true;
            for(int p=0;p<r && valid;p++){Search local;local.k=k;local.r=1;local.rows.push_back(search.rows[p]);valid=local.trychart(z);}
            if(valid){
            fit++;for(int j=0;j<=2*k;j++)std::cout<<g[j]<<" ";std::cout<<"\n";break;
        }
    }
    }fclose(in);std::cerr<<cat.shapes.size()<<" "<<checked<<" "<<fit<<"\n";
}

