#define EXTEND
#include "phrase_orbit.cpp"
int main(){
 int n;cin>>n;
 while(n--){
  int s,l,r,h;cin>>s>>l>>r>>h;
  Moves p;p.init(s,l,r);Plan a;a.read(cin);
  cout<<a.loop(p,h)<<a.check(p,h)<<"\n";
 }
}
