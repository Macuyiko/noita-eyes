#include <bits/stdc++.h>
using namespace std;
using B=__uint128_t;
using V=array<int,83>;
int bit(B m){return (uint64_t)m?__builtin_ctzll((uint64_t)m):64+__builtin_ctzll(m>>64);}
int sizeb(B m){return __builtin_popcountll(m);}
const B full=(B(1)<<83)-1;
struct Trial{
 mt19937 gen;
 V H,A,loc[9];B ok[150][3],dom[9][83],seen;
 vector<array<int,3>>read[9];
 int n,who[83],par[9]={0,0,0,0,0,0,0,1,1},t[9]={0,4,8,7,11,22,22,26,26};
 int dest(int j,int d){return j<n?(j+d)%n:n+(j-n+d)%(83-n);}
 bool aug(int k,int c){
  for(B z=dom[k][c]&~seen;z;z&=z-1){
   int i=bit(z);B mask=B(1)<<i;if(seen&mask)continue;
   seen|=mask;
   if(who[i]<0||aug(k,who[i])){who[i]=c;return true;}
  }return false;
 }
 int score(){
  for(int j=0;j<83;j++)A[j]=dest(j,1);
  fill(ok[0],ok[0]+3,0);
  for(int i=0;i<83;i++)ok[0][H[i]]|=B(1)<<i;
  B lo=(B(1)<<n)-1;
  for(int i=1;i<150;i++)for(int k=0;k<3;k++){
   B a=ok[i-1][k]&lo,b=ok[i-1][k]>>n;
   ok[i][k]=(a>>1)|((a&1)<<(n-1))|(((b>>1)|((b&1)<<(82-n)))<<n);
  }
  for(int k=0;k<9;k++){
   fill(dom[k],dom[k]+83,full);
   for(auto [c,d,b]:read[k])dom[k][c]&=ok[d][b!=0];
  }
  for(int way:{-1,1})for(int z=1;z<=8;z++){
   int k=way<0?9-z:z;
   B blank=ok[t[k]][0];
   for(int c=0;c<83;c++){
    B &x=dom[par[k]][c],&y=dom[k][c];
    B u= (x&y)|((x&blank)&&(y&blank)?blank:0);
    x&=u;y&=u;
   }
  }
  int bad=0;
  for(int k=0;k<9;k++)for(int c=0;c<83;c++)if(!dom[k][c])bad+=20;
  if(bad)return 500+bad;
  for(int k=0;k<9;k++){
   fill(who,who+83,-1);
   for(int c=0;c<83;c++){seen=0;if(!aug(k,c))bad++;}
  }
  return bad;
 }
};
int main(){
 Trial base;
 int m;cin>>m;
 for(int k=0;k<9;k++){
  int n;cin>>n;while(n--){int c,t,b;cin>>c>>t>>b;base.read[k].push_back({c,t,b});}
 }
 atomic<int> best(100000);
 #pragma omp parallel for num_threads(8) schedule(dynamic)
 for(int seed=0;seed<64;seed++){
  if(!best)continue;
  Trial s=base;s.gen.seed(223000+seed);
  vector<int> blocks(46);fill(blocks.begin(),blocks.begin()+37,1);fill(blocks.begin()+37,blocks.begin()+37,2);
  shuffle(blocks.begin(),blocks.end(),s.gen);
  int cut=2+s.gen()%22;
  auto layout=[&](){int j=0;for(int z=0;z<46;z++){if(z==cut)s.n=j;s.H[j++]=blocks[z];if(blocks[z])s.H[j++]=0;}};
  layout();int val=s.score();
  for(int i=0;i<10000&&best;i++){
   int a=s.gen()%46,b=s.gen()%46;
   if(blocks[a]==blocks[b])continue;
   swap(blocks[a],blocks[b]);layout();int r=s.score();
   if(r<best){
    #pragma omp critical
    if(r<best){
     best=r;cerr<<seed<<" "<<i<<" "<<r<<endl;
     ofstream o("tmp/delay_ten.txt");o<<s.n<<" "<<r<<endl;for(int j:s.H)o<<j<<" ";o<<endl;
    }
   }
   if(r<=val||s.gen()%1000<7)val=r;else swap(blocks[a],blocks[b]);
  }
 }
}

