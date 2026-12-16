#define main primary_main
#include "sweep.cpp"
#undef main
#include <random>
#include <numeric>
int main(){
    mt19937 rng(1032);long long supported=0,empty=0;
    for(int trial=0;trial<4500;trial++){
        int d=1+rng()%82,s=rng()%83;
        array<int,83> deck;for(int j=0;j<83;j++)deck[j]=j;shuffle(deck.begin(),deck.end(),rng);
        int h=rng()%83,j=(h+d)%83;
        vector<int> pos={h,j};
        while(pos.size()<5){int i=rng()%83;if(find(pos.begin(),pos.end(),i)==pos.end())pos.push_back(i);}
        vector<int> labels;for(int i:pos)labels.push_back(deck[i]);
        int emit=labels[0];
        State before{},after{};
        for(int i=0;i<83;i++)before[deck[i]]=Mask(1)<<i;
        auto simulate=[&](array<int,83> a){
            int p=find(a.begin(),a.end(),emit)-a.begin();swap(a[p],a[(p+d)%83]);rotate(a.begin(),a.end()-s,a.end());return a;
        };
        auto next=simulate(deck);
        for(int i=0;i<83;i++)after[next[i]]=Mask(1)<<i;
        // The other 78 labels are fixed before the update. Every supported
        // physical state can therefore be enumerated by the five free labels.
        for(int x:labels){
            if(trial%2==0){before[x]=0;after[x]=0;}
            for(int i:pos){
                if(rng()%2)before[x]|=Mask(1)<<i;
                for(int p:{i,(i+d)%83,(i+83-d)%83})if(rng()%4==0)after[x]|=Mask(1)<<((p+s)%83);
            }
        }
        // Untracked cards can become passive as the read position varies.
        for(int i:pos){int p=(i+d)%83;after[deck[p]]|=Mask(1)<<((i+s)%83);}
        State u=before,v=after;bool live=step(u,v,emit,d,s);int found=0;
        sort(labels.begin(),labels.end());
        do{
            auto a=deck;for(int k=0;k<5;k++)a[pos[k]]=labels[k];
            auto b=simulate(a);bool fit=true,retain=true;
            for(int i=0;i<83;i++){
                if(!((before[a[i]]>>i)&1)||!((after[b[i]]>>i)&1)){fit=false;break;}
                if(!((u[a[i]]>>i)&1)||!((v[b[i]]>>i)&1))retain=false;
            }
            if(fit){found++;if(!live||!retain)return 2;}
        }while(next_permutation(labels.begin(),labels.end()));
        supported+=found;empty+=!live;
    }
    cout<<supported<<" "<<empty<<"\n";return supported&&empty?0:1;
}
