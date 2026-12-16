#include <bits/stdc++.h>
using namespace std;
using B=unsigned __int128;
B U=(B(1)<<83)-1;
B rot(B m,int i){return ((m<<i)&U)|(m>>(83-i));}
struct Req{int j,n,t[12];};
vector<Req> req;
int score(B m){
 B q[200],s=U^ (m|rot(m,82));
 for(int i=0;i<83;i++){q[i]=rot(m,i);q[i+100]=rot(s,i);}
 B seen[50]={};int cost=0;
 for(auto &r:req){
  B z=U;for(int i=0;i<r.n;i++)z&=q[r.t[i]];
  if(!z)cost+=10;
  else if(!(z&(z-1))){if(seen[r.j]&z)cost+=7;seen[r.j]|=z;cost+=0;}
 }
 return cost;
}
int main(){
 int k;cin>>k; Req r;
 while(cin>>r.j>>r.n){for(int i=0;i<r.n;i++)cin>>r.t[i];req.push_back(r);}
 int best=9999;
 #pragma omp parallel for num_threads(8) schedule(dynamic)
 for(int rep=0;rep<2000;rep++){
  mt19937 gen(2232+rep);B m=0;int x[40];
  auto put=[&](int i){int p;do p=gen()%83;while((m|rot(m,1)|rot(m,82))>>p&1);m|=B(1)<<p;x[i]=p;};
  for(int i=0;i<k;i++)put(i);
  int c=score(m);
  for(int t=0;t<12000;t++){
   int i=gen()%k,j=x[i];B o=m;m^=B(1)<<j;put(i);int d=score(m);
   if(d<=c||gen()*2.3283064365386963e-10<exp((c-d)/(0.45+12*(1-t/12000.)))){
    c=d;
    if(c<60){
     #pragma omp critical
     {if(c<best){best=c;cerr<<rep<<" "<<c<<endl;}
      if(c<=best+3 && j!=x[i]){cout<<rep<<" "<<c;for(int h=0;h<k;h++)cout<<" "<<x[h];cout<<endl;}}
    }
   }else{m=o;x[i]=j;}
  }
 }
}


