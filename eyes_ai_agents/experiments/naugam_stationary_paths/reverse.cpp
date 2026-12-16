#include <algorithm>
#include <array>
#include <iostream>
#include <vector>
#include <unordered_map>
using namespace std;
vector<vector<int>> rows;
array<int,83> tag;
array<int,4> sel;
int k,full;
vector<array<int,4>> transitions;
array<unordered_map<int,int>,4> cache;
int previous(int c,int good) {
    auto it=cache[c].find(good);
    if(it!=cache[c].end()) return it->second;
    int mask=0;
    for(int p=0;p<(int)transitions.size();p++) {
        int q=transitions[p][c];
        if(q>=0 && (good&(1<<q))) mask|=(1<<p);
    }
    cache[c][good]=mask;
    return mask;
}
void scan(int depth,int first) {
    if(depth<k) {
        for(int x=first;x<=83-k+depth;x++) {
            sel[depth]=x;tag[x]=depth;
            scan(depth+1,x+1);
            tag[x]=-1;
        }
        return;
    }
    int allowed=full;
    for(const auto& row:rows) {
        int mask=full;
        for(auto it=row.rbegin();it!=row.rend();++it) {
            int c=tag[*it];
            if(c>=0 && !(mask=previous(c,mask))) return;
        }
        allowed&=mask;
        if(!allowed) return;
    }
    for(int i=0;i<k;i++) cout<<sel[i]<<" ";
    cout<<"\n";
}
int main() {
    int n,m;cin>>n>>m;if(n!=83) return 1;
    for(int i=0;i<m;i++) {
        int l;cin>>l;vector<int> r(l);for(int& x:r) cin>>x;rows.push_back(r);
    }
    tag.fill(-1);
    for(k=2;k<=4;k++) {
        array<int,4> order={0,1,2,3};vector<array<int,4>> states;
        do states.push_back(order);while(next_permutation(order.begin(),order.begin()+k));
        transitions.clear(); for(auto& c:cache)c.clear();
        for(auto state:states) {
            array<int,4> next{};
            for(int c=0;c<k;c++) {
                int i=find(state.begin(),state.begin()+k,c)-state.begin();
                next[c]=-1;
                if(i+1<k) {
                    auto dest=state;swap(dest[i],dest[i+1]);
                    next[c]=find(states.begin(),states.end(),dest)-states.begin();
                }
            }
            transitions.push_back(next);
        }
        full=(1<<states.size())-1;
        scan(0,0);
    }
}
