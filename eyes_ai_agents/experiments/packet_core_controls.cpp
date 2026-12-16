#define main search_program
#include "packet_core.cpp"
#undef main
int main(){
 int x[83],p[83],q[83];
 while(scanf("%d",x)==1){
   for(int i=1;i<83;i++)assert(scanf("%d",x+i)==1);
   for(int d=0;d<83;d++){
     for(int i=0;i<83;i++){p[i]=m(x[i]-d);q[p[i]]=i;}
     assert(fast(p,q,d));
   }
 }
}
