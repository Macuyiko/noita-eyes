#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <random>
#include <vector>
using Bits=unsigned __int128;
using Matrix=std::array<Bits,83>;
Bits bit(int i){return Bits(1)<<i;}
struct Model {
    int n,d,s;
    Bits all,H;
    Model(int n,int d,int s,Bits h):n(n),d(d),s(s),all(bit(n)-1),H(h){}
    Bits rotate(Bits x,int shift) const {
        shift=(shift+n)%n;
        return ((x<<shift)|(x>>(n-shift)))&all;
    }
    int dest(int x,int h) const {
        int j=(h+d)%n;
        return ((x==h?j:x==j?h:x)+s)%n;
    }
    Matrix back(const Matrix& next,int obs) const {
        Matrix straight{},prev{};
        for(int a=0;a<n;++a)straight[a]=rotate(next[(a+s)%n],-s);
        for(int a=0;a<n;++a){
            int j=(a+d)%n,h=(a+n-d)%n;
            Bits p=0;
            if(obs==1 && (H&bit(a))){
                p=straight[j]&~bit(j);
                if(straight[j]&bit(a))p|=bit(j);
            }else if(obs==2){
                p=rotate(straight[a],-d)&~bit(h);
                if(straight[h]&bit(a))p|=bit(h);
                p&=H;
            }else if(obs==0){
                p=straight[a];
                if(H&bit(h))p|=straight[h]&~bit(h);
                p|=rotate(straight[a]&H,d)&~bit(j);
            }
            prev[a]=p&~bit(a);
        }
        return prev;
    }
};
void test(){
    std::mt19937 rng(101800);
    for(int trial=0;trial<150;++trial){
        int n=11;
        Bits H=0;
        while(__builtin_popcountll((uint64_t)H)<5)H|=bit(rng()%n);
        Model m(n,1+rng()%(n-1),rng()%n,H);
        Matrix tail{};
        for(int a=0;a<n;++a)tail[a]=(rng()&2047)&~bit(a);
        for(int obs=0;obs<3;++obs){
            auto prev=m.back(tail,obs);
            for(int a=0;a<n;++a)for(int b=0;b<n;++b){
                bool ok=false;
                if(a!=b)for(int h=0;h<n;++h)if((H&bit(h))&&((h==a?1:h==b?2:0)==obs))
                    ok|=bool(tail[m.dest(a,h)]&bit(m.dest(b,h)));
                assert(ok==bool(prev[a]&bit(b)));
            }
        }
    }
}
int main(int argc,char**argv){
    test();assert(argc==3);
    std::ifstream in(argv[1]);std::ofstream out(argv[2],std::ios::binary);
    std::vector<std::vector<int>> rows(9);
    for(auto& row:rows){int n;in>>n;row.resize(n);for(int& c:row)in>>c;}
    int anchor=rows[0][1];int p;
    while(in>>p){
        Bits H=bit(p);
        for(int i=1;i<40;++i){in>>p;H|=bit(p);}
        Model m(83,33,8,H);
        for(int c=0;c<83;++c){
            std::array<Matrix,9> seen;
            if(c!=anchor)for(int i=0;i<9;++i){
                Matrix tail{};
                for(int a=0;a<83;++a)tail[a]=m.all&~bit(a);
                for(int t=int(rows[i].size())-1;t>=1;--t){
                    auto prev=m.back(tail,rows[i][t]==anchor?1:rows[i][t]==c?2:0);
                    if(t>1 && prev==tail && rows[i][t]!=c && rows[i][t]!=anchor){
                        while(t>1 && rows[i][t-1]!=c && rows[i][t-1]!=anchor)--t;
                    }
                    tail=prev;
                }
                seen[i]=tail;
            }
            for(int q=0;q<83;++q)if(H&bit(q)){
                int root=(q+75)%83;
                Bits roots=0;
                if(c==anchor)roots=bit(root);
                else{
                    Bits clean=m.all,used=0;
                    Bits header=H&~(bit(root)|bit((root+50)%83));
                    for(int i=0;i<9;++i){
                        Bits normal=m.rotate(seen[i][q],-8);
                        if(c==rows[i][0]){
                            Bits selected=m.rotate(normal,-33)&header;
                            clean&=selected;used&=selected;
                        }else{
                            Bits passive=m.rotate(normal&header,33);
                            used=(used&normal)|(clean&passive);
                            clean&=normal;
                        }
                    }
                    roots=(clean|used)&~bit(root);
                }
                for(int k=0;k<11;++k)out.put(char(roots>>(8*k)));
            }
        }
    }
    assert(out.good());
}
