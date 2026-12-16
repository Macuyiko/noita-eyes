#define main partition_program
#include "partition.cpp"
#undef main
struct Anchored: Run {
    int a,b;
    std::vector<int> anchor_group,anchor_op;
    std::array<int,83> lock;
    std::vector<int> free_labels;
    struct Frame {
        int k,n,lo,hi,limit,nodes=0,best=0,word[150],c[150],z[7];
        std::array<int,15> l,r,bind;std::array<int,83> inv;
        int choices(int i,bool back,int *opts){
            int count=0;auto &deck=back?l:r;
            for(int u=0;u<k;u++){
                int h=2*u+(back?2:1),v=deck[h];
                if((inv[c[i]]<0 || inv[c[i]]==v)&&(bind[v]<0||bind[v]==c[i]))opts[count++]=u;
            }
            return count;
        }
        bool visit(int i,int j){
            best=std::max(best,j-i);if(i==0 && j==n)return true;
            if(++nodes>limit)return false;
            int A[7],B[7],na=i?choices(i-1,true,A):9,nb=j<n?choices(j,false,B):9;
            bool back=na<nb || (na==nb && i>n-j);
            int *op=back?A:B,count=back?na:nb,p=back?i-1:j;
            auto &deck=back?l:r;
            for(int e=0;e<count && nodes<limit;e++){
                int u=op[e],h=2*u+(back?2:1),t=2*u+(back?1:2),s=z[u],v=deck[h];
                bool fresh=inv[c[p]]<0;inv[c[p]]=v;bind[v]=c[p];
                word[p]=u;std::swap(deck[h],deck[t]);std::swap(deck[h],deck[s]);
                if(visit(i-back,j+!back))return true;
                std::swap(deck[h],deck[s]);std::swap(deck[h],deck[t]);
                if(fresh){inv[c[p]]=-1;bind[v]=-1;}
            }
            return false;
        }
    };
    int penalty(int g){
        Frame f;f.k=charts[g].size();std::copy(charts[g].begin(),charts[g].end(),f.z);
        std::iota(f.l.begin(),f.l.end(),0);f.r=f.l;f.bind.fill(-1);f.inv.fill(-1);
        f.lo=f.hi=f.n=0;f.limit=500;
        int duplicates=0;
        for(int i=0;i<n;i++)if(owner[ct[i]]==g){
            int c=ct[i];if(f.n && f.c[f.n-1]==c)duplicates++;
            if(i<a)f.lo++;
            if(i<b)f.hi++;
            if(i>=a && i<b){
                int u=anchor_op[i-a],h=2*u+1,t=h+1,s=f.z[u],v=f.r[h];
                if((f.bind[v]>=0 && f.bind[v]!=c)||(f.inv[c]>=0 && f.inv[c]!=v))return 1000;
                f.bind[v]=c;f.inv[c]=v;f.word[f.n]=u;
                std::swap(f.r[h],f.r[t]);std::swap(f.r[h],f.r[s]);
            }
            f.c[f.n++]=c;
        }
        f.visit(f.lo,f.hi);
        return f.best==f.n?0:10+3*(f.n-f.best)+4*duplicates;
    }
    void solve_pinned(){
        lock.fill(-1);
        for(int i=a;i<b;i++)lock[ct[i]]=anchor_group[i-a];
        rng.seed(seed);
        std::vector<int> pool,counts(ng);
        for(int c:symbols)if(lock[c]>=0){owner[c]=lock[c];counts[owner[c]]++;}else free_labels.push_back(c);
        for(int g=0;g<ng;g++)
            for(int i=counts[g];i<int(2*charts[g].size()+1);i++)pool.push_back(g);
        std::shuffle(pool.begin(),pool.end(),rng);
        for(size_t i=0;i<free_labels.size();i++){owner[free_labels[i]]=pool[i];counts[pool[i]]++;}
        std::vector<int> scores(ng);for(int g=0;g<ng;g++)scores[g]=penalty(g);
        int best=999999;auto keep=owner;std::uniform_real_distribution<double> uniform(0,1);
        for(int iter=0;iter<=steps;iter++){
            int energy=std::accumulate(scores.begin(),scores.end(),0);
            if(energy<best){best=energy;keep=owner;}
            if(!energy||iter==steps)break;
            int ca=free_labels[rng()%free_labels.size()],cb=free_labels[rng()%free_labels.size()];
            int g=owner[ca],h=owner[cb];
            if(g==h || (!scores[g]&&!scores[h] && rng()%10))continue;
            bool shift=rng()%4==0 && counts[h]<int(2*charts[h].size()+1);
            owner[ca]=h;if(!shift)owner[cb]=g;
            int A=penalty(g),B=penalty(h),diff=A+B-scores[g]-scores[h];
            double temp=0.45+5*(1-(iter%3000)/3000.0);
            if(diff<=0||uniform(rng)<std::exp(-diff/temp)){
                scores[g]=A;scores[h]=B;if(shift){counts[h]++;counts[g]--;}
            }else{owner[ca]=g;if(!shift)owner[cb]=h;}
        }
        std::cout<<seed<<" "<<best;
        for(int c:symbols)std::cout<<" "<<c<<" "<<keep[c];
        std::cout<<"\n";
    }
};
int main(){int n;while(std::cin>>n){
    Anchored r;r.n=n;std::cin>>r.ng>>r.seed>>r.steps>>r.a>>r.b;r.ct.resize(n);
    for(int &v:r.ct)std::cin>>v;r.charts.resize(r.ng);
    for(auto& z:r.charts){int k;std::cin>>k;z.resize(k);for(int &v:z)std::cin>>v;}
    r.anchor_group.resize(r.b-r.a);r.anchor_op.resize(r.b-r.a);
    for(int i=0;i<r.b-r.a;i++)std::cin>>r.anchor_group[i]>>r.anchor_op[i];
    r.symbols=r.ct;std::sort(r.symbols.begin(),r.symbols.end());
    r.symbols.erase(std::unique(r.symbols.begin(),r.symbols.end()),r.symbols.end());
    r.owner.fill(-1);r.solve_pinned();
}}
