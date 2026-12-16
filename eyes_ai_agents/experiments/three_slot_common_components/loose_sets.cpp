#include <algorithm>
#include <array>
#include <iostream>
#include <vector>
using Set=__uint128_t;
Set bit(int i){return Set(1)<<i;}
int count(Set a){return __builtin_popcountll((unsigned long long)a)+__builtin_popcountll((unsigned long long)(a>>64));}
int first(Set a){return (unsigned long long)a?__builtin_ctzll((unsigned long long)a):64+__builtin_ctzll((unsigned long long)(a>>64));}
struct Test{
    int size,alphabet,k;
    std::vector<std::vector<int>> rows;
    std::array<std::vector<Set>,83> gaps;
    long long nodes=0,complete=0,cover=0;
    std::vector<int> group;
    void check(Set s){
        int firsts=0;Set heads=0;
        for(auto& row:rows){
            for(int c:row)if(s&bit(c)){heads|=bit(c);break;}
        }
        if(count(heads)>k)return;
        // Prefixes read from one starting deck can have at most k distinct next labels.
        struct Node{std::vector<std::pair<int,int>> edges;};
        std::vector<Node> trie(1);
        for(auto&row:rows){
            int cur=0;
            for(int c:row)if(s&bit(c)){
                int next=-1;for(auto e:trie[cur].edges)if(e.first==c){next=e.second;break;}
                if(next<0){
                    if((int)trie[cur].edges.size()==k)return;
                    next=trie.size();trie[cur].edges.push_back({c,next});trie.push_back({});
                }cur=next;
            }
        }
        cover++;
        for(Set v=s;v;v&=v-1)std::cout<<first(v)<<" ";
        std::cout<<"\n";
    }
    void visit(Set selected, Set free,int remaining){
        nodes++;
        if(count(free)<remaining)return;
        Set pivot=0;int smallest=100;
        for(Set v=selected;v;v&=v-1)
            for(Set gap:gaps[first(v)]){
                if(gap&selected)continue;
                Set available=gap&free;
                int n=count(available);
                if(!n||remaining==0)return;
                if(n<smallest){smallest=n;pivot=available;}
            }
        if(!remaining){complete++;for(Set v=selected;v;v&=v-1)std::cout<<first(v)<<" ";std::cout<<"\n";return;}
        if(!pivot)pivot=free;
        while(pivot){
            Set b=pivot&-pivot;pivot^=b;free^=b;
            visit(selected|b,free,remaining-1);
        }
    }
    void run(){
        for(auto& row:rows){
            std::vector<int> prev(alphabet,-1);
            for(int i=0;i<(int)row.size();i++){
                int c=row[i],a=prev[c];prev[c]=i;
                if(a<0)continue;
                Set mask=0;for(int j=a+1;j<i;j++)mask|=bit(row[j]);
                gaps[c].push_back(mask);
            }
        }
        for(auto&v:gaps){
            std::sort(v.begin(),v.end(),[](Set a,Set b){return count(a)<count(b);});
            std::vector<Set> keep;
            for(Set a:v){bool sup=false;for(Set b:keep)if((a&b)==b){sup=true;break;}if(!sup)keep.push_back(a);}
            v=keep;
        }
        visit(0,(bit(alphabet)-1),size);
        std::cerr<<nodes<<" "<<complete<<" "<<cover<<"\n";
    }
};
int main(){Test t;int r;std::cin>>t.alphabet>>t.k>>r;t.size=2*t.k+1;t.rows.resize(r);
for(auto&x:t.rows){int n;std::cin>>n;x.resize(n);for(int&v:x)std::cin>>v;}t.run();}

