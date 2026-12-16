#include <bits/stdc++.h>
using namespace std;
using B=__uint128_t;
using V=array<int,83>;
int bit(B m){return (uint64_t)m?__builtin_ctzll((uint64_t)m):64+__builtin_ctzll(m>>64);}
int sizeb(B m){return __builtin_popcountll(m);}
const B full=(B(1)<<83)-1;
struct Trial{
 mt19937 gen;
 V H,A,loc[9];B ok[150][3],dom[10][83],seen;
 vector<array<int,3>>read[9];
 int extra=0,n,who[83],par[10]={0,0,0,0,0,0,0,1,1,0},t[10]={0,4,8,7,11,22,22,26,26,60};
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
  for(int k=0;k<10;k++)fill(dom[k],dom[k]+83,full);
  for(int k=0;k<9;k++){
   for(auto [c,d,b]:read[k]){
    int j=k;
    if((k==1||k>6)&&d<t[1])j=0;else if(d<t[k])j=par[k];
    if(k==extra&&d>=t[9])j=9;
    dom[j][c]&=ok[d][1];
   }
  }
  int pen=0;
  for(int k=0;k<9;k++)for(int c=0;c<83;c++)if(!dom[k][c])pen+=10;
  for(int way:{-1,1})for(int z=1;z<=9;z++){
   int k=way<0?10-z:z;
   B blank=ok[t[k]][0];
   for(int c=0;c<83;c++){
    B &x=dom[par[k]][c],&y=dom[k][c];
    B u= (x&y)|((x&blank)&&(y&blank)?blank:0);
    x&=u;y&=u;
   }
  }
  int bad=0;
  for(int k=0;k<10;k++)for(int c=0;c<83;c++)if(!dom[k][c])bad+=20;
  if(bad>9)return 500+bad+pen;
  for(int k=0;k<10;k++){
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
 for(int seed=0;seed<300;seed++){
  if(!best)continue;
  Trial s=base;s.gen.seed(2230100+seed);
  int u=5+s.gen()%2,v=7+s.gen()%2;
  if(s.gen()%3)swap(s.read[0],s.read[u]);else u=0;
  if(s.gen()%3)swap(s.read[1],s.read[v]);else v=1;
  int lim[10]={0,6,9,10,21,49,49,44,44,90},lo[10]={0,4,7,7,11,22,22,26,26,50};
  s.par[9]=s.extra=s.gen()%9;
  vector<int> blocks(46);fill(blocks.begin(),blocks.begin()+37,1);fill(blocks.begin()+37,blocks.begin()+37,2);
  shuffle(blocks.begin(),blocks.end(),s.gen);
  int cut=2+s.gen()%22;
  auto layout=[&](){int j=0;for(int z=0;z<46;z++){if(z==cut)s.n=j;s.H[j++]=blocks[z];if(blocks[z])s.H[j++]=0;}};
  layout();int val=s.score();
  for(int i=0;i<12000&&best;i++){
   int a=s.gen()%46,b=s.gen()%46;
   int j=1+s.gen()%9,old=s.t[j];
   if(blocks[a]==blocks[b])s.t[j]=lo[j]+s.gen()%(lim[j]-lo[j]+1);
   swap(blocks[a],blocks[b]);layout();int r=s.score();
   if(r<best){
    #pragma omp critical
    if(r<best){
     best=r;cerr<<seed<<" "<<i<<" "<<r<<endl;
     ofstream o("tmp/delay_one.txt");o<<s.n<<" "<<r<<endl;for(int j:s.H)o<<j<<" ";o<<endl<<u<<" "<<v<<" "<<s.extra<<" ";for(int z:s.t)o<<z<<" ";o<<endl;
    }
   }
   if(r<=val||s.gen()%1000<2)val=r;else {s.t[j]=old;swap(blocks[a],blocks[b]);}
  }
 }
}

