#define main old_driver
#include "../r3_trigger_domains/sweep.cpp"
#undef main
#include <numeric>
int failure(const Rows& rows,const Job& j,const array<bool,N>& space){
    State allowed;allowed.fill(ALL);
    int tick=0;
    for(auto& r:rows){
        Perm deck;iota(deck.begin(),deck.end(),0);
        for(int c:r){
            Mask m=0;bool flag=space[c];
            for(int h=flag?0:1;h<(flag?1:j.k);h++)m|=Mask(1)<<deck[h];
            allowed[c]&=m;
            if(!allowed[c])return tick;
            Perm next;
            for(int h=0;h<N;h++)next[h]=deck[flag?j.perm[h]:(h+j.s)%N];
            deck=next;tick++;
        }
    }
    // An augmenting-path matching resolves all charts left by the mask.
    Perm own;own.fill(-1);
    for(int c=0;c<N;c++){
        Mask seen=0;
        auto place=[&](auto&& place,int label)->bool{
            for(int h=0;h<N;h++){
                Mask bit=Mask(1)<<h;
                if(!(allowed[label]&bit)||seen&bit)continue;
                seen|=bit;
                if(own[h]<0||place(place,own[h])){own[h]=label;return true;}
            }
            return false;
        };
        if(!place(place,c))return tick;
    }
    return -1;
}
int main(){
    Rows rows(9);ifstream in("eyes.in");
    for(auto& r:rows){int n;in>>n;r.resize(n);for(int& x:r)in>>x;}
    vector<Job> jobs;ifstream p("eyes.jobs");Job j;
    while(p>>j.id>>j.s>>j.k){for(int& x:j.perm)p>>x;jobs.push_back(j);}
    vector<array<bool,N>> cases;ifstream f("masks.in");int count;
    while(f>>count){
        array<bool,N> row{};
        while(count--){int x;f>>x;row[x]=true;}
        cases.push_back(row);
    }
    #pragma omp parallel for schedule(dynamic,1) num_threads(8)
    for(int i=0;i<int(jobs.size());i++){
        auto j=jobs[i];
        for(int c=0;c<int(cases.size());c++){
            int t=failure(rows,j,cases[c]);
            #pragma omp critical
            cout<<j.id<<" "<<j.s<<" "<<j.k<<" "<<c<<" "<<t<<endl;
        }
    }
}
