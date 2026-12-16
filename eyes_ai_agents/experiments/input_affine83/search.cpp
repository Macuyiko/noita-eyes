#include <array>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <vector>
#include <algorithm>
using namespace std;
constexpr int Q=83;
using Row=vector<int>;
using Corpus=array<Row,9>;
using Key=array<int,4>;
int mod(int x){int r=x%Q;return r<0?r+Q:r;}
int inv[Q];
struct Stats{long long valid=0,ties[3]{},hist[84]{},train=0;int low=84;Key best{};};
bool same(const Corpus& w,int i,int a,int j,int b,int len){
    return equal(w[i].begin()+a,w[i].begin()+a+len,w[j].begin()+b);
}
bool decode(const Corpus& ct,const Key& key,int limit,int cap,Corpus& w,int& size){
    bool used[83]{};size=0;
    for(int i=0;i<limit;i++){
        int scale=1,shift=0;
        w[i].resize(ct[i].size());
        for(size_t t=0;t<ct[i].size();t++){
            int p=mod((ct[i][t]-shift)*inv[scale]);
            if(!used[p]){used[p]=true;if(++size>cap)return false;}
            w[i][t]=p;
            int next=scale*(key[0]*p+key[1])%Q;
            if(!next)return false;
            shift=(shift+scale*(key[2]*p+key[3]))%Q;scale=next;
        }
    }
    return true;
}
void score(const Corpus& ct,const Key& key,Stats& s,Corpus& w,ofstream& small){
    int size;if(!decode(ct,key,9,83,w,size))return;
    s.valid++;s.hist[size]++;
    if(size<s.low){s.low=size;s.best=key;}
    bool h3=same(w,6,68,7,71,34),h5=same(w,1,29,2,34,28);
    s.ties[0]+=h3;s.ties[1]+=h3&&h5;
    s.ties[2]+=h3&&h5&&same(w,2,54,2,89,9);
    if(size<=41){for(int z:key)small<<z<<" ";small<<size<<"\n";}
}
struct Form{int u,v,c;};
int main(int argc,char**argv){
    if(argc<2)return 2;string tag=argv[1];bool training=tag!="eyes";
    ifstream in(tag+".in");Corpus ct,w;
    for(auto&r:ct){int n;if(!(in>>n))return 3;r.resize(n);for(auto& z:r)in>>z;}
    for(int x=1;x<Q;x++)for(int y=1;y<Q;y++)if(x*y%Q==1)inv[x]=y;
    Stats stats[2];ofstream tiny(tag+".small"),learn(tag+".train");
    auto train=[&](const Key& key,Stats& s){
        if(!training)return;
        int size;if(!decode(ct,key,2,37,w,size))return;
        s.train++;for(int z:key)learn<<z<<" ";learn<<size<<"\n";
    };
    for(int beta=1;beta<Q;beta++)for(int gamma=0;gamma<Q;gamma++)for(int delta=0;delta<Q;delta++){
        Key key={0,beta,gamma,delta};train(key,stats[0]);score(ct,key,stats[0],w,tiny);
    }
    // E[-1]=u, E[0]=c[0]+v. Each nonzero E requirement removes a line of (u,v).
    for(int h=0;h<Q;h++)for(int g=0;g<Q;g++){
        bool removed[Q][Q]{};
        for(int panel=0;panel<9;panel++){
            const Row&r=ct[panel];
            Form prev{1,0,0},cur{0,1,r[0]};
            for(int t=0;t<int(r.size());t++){
                if(cur.v){
                    int start=mod(-cur.c*inv[cur.v]),step=mod(-cur.u*inv[cur.v]);
                    for(int u=1,v=start;u<Q;u++){v+=step;if(v>=Q)v-=Q;removed[u][v]=true;}
                }else if(cur.u){
                    int u=mod(-cur.c*inv[cur.u]);fill(removed[u],removed[u]+Q,true);
                }else if(!cur.c){
                    for(auto& row:removed)fill(row,row+Q,true);
                    break;
                }
                if(t+1<int(r.size())){
                    Form next{mod((1-h)*cur.u-g*prev.u),mod((1-h)*cur.v-g*prev.v),
                              mod(r[t+1]-r[t]+(1-h)*cur.c-g*prev.c)};
                    prev=cur;cur=next;
                }
            }
            if(panel!=8 && !(training&&panel==1))continue;
            for(int u=1;u<Q;u++)for(int v=0;v<Q;v++)if(!removed[u][v]){
                int alpha=inv[u],beta=v*alpha%Q,gamma=(h+beta)%Q,delta=mod((g-(1-gamma)*beta)*u);
                Key key={alpha,beta,gamma,delta};
                if(panel==1)train(key,stats[1]);else score(ct,key,stats[1],w,tiny);
            }
        }
    }
    for(const Stats&s:stats){
        cout<<s.valid<<" "<<s.low<<" ";for(int v:s.best)cout<<v<<" ";
        for(long long n:s.ties)cout<<n<<" ";cout<<s.train<<"\n";
        for(int i=0;i<84;i++)if(s.hist[i])cout<<i<<":"<<s.hist[i]<<" ";cout<<"\n";
    }
}
