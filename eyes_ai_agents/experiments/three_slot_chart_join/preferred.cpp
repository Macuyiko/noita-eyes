#include <algorithm>
#include <array>
#include <iostream>
#include <numeric>
#include <vector>

struct Search {
    int k,cap,n,calls=0;
    std::vector<int> ids,ct,z,pref;
    std::array<int,128> word;
    std::array<int,83> label,card,left,right;
    int choices(int p,bool back,int *opts){
        int m=0,id=ids[p],c=ct[p];
        auto &d=back?left:right;
        for(int u=0;u<k;u++){
            int a=d[2*u+(back?2:1)];
            if((word[id]<0 || word[id]==u) && (card[c]<0 || card[c]==a) &&
               (label[a]<0 || label[a]==c))opts[m++]=u;
        }
        if(pref[p]>=0){auto q=std::find(opts,opts+m,pref[p]);if(q!=opts+m)std::iter_swap(opts,q);}
        return m;
    }
    bool visit(int lo,int hi){
        if(++calls>cap)return false;
        if(lo==0 && hi==n)return true;
        int a[41],b[41];
        int na=lo?choices(lo-1,true,a):42, nb=hi<n?choices(hi,false,b):42;
        if(std::min(na,nb)==0)return false;
        bool back=na<nb || (na==nb && lo>n-hi);
        int p=back?lo-1:hi, count=back?na:nb;
        int *opts=back?a:b;
        auto &d=back?left:right;
        for(int j=0;j<count && calls<cap;j++){
            int u=opts[j], h=2*u+1,t=h+1;
            if(back)std::swap(h,t);
            int s=z[u],c=ct[p],id=ids[p],v=d[h];
            int old=word[id],oldlabel=label[v],oldcard=card[c];
            word[id]=u;card[c]=v;label[v]=c;
            std::swap(d[h],d[t]);std::swap(d[h],d[s]);
            if(visit(lo-back,hi+!back))return true;
            std::swap(d[h],d[s]);std::swap(d[h],d[t]);
            word[id]=old;label[v]=oldlabel;card[c]=oldcard;
        }
        return false;
    }
};
int main(){
    int job;Search s;
    while(std::cin>>job>>s.n>>s.k>>s.cap){
        int cut;std::cin>>cut;
        s.ids.resize(s.n);s.ct.resize(s.n);s.pref.resize(s.n);s.z.resize(s.k);
        for(int &v:s.z)std::cin>>v;
        for(int i=0;i<s.n;i++)std::cin>>s.ids[i]>>s.ct[i]>>s.pref[i];
        s.word.fill(-1);s.label.fill(-1);s.card.fill(-1);s.calls=0;
        std::iota(s.left.begin(),s.left.end(),0);s.right=s.left;
        bool ok=s.visit(cut,cut);
        std::cout<<job<<" "<<s.calls<<" "<<ok;
        if(ok)for(int i:s.ids)std::cout<<" "<<s.word[i];
        std::cout<<"\n";
    }
}

