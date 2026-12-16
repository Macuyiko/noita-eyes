#include <array>
#include <fstream>
#include <vector>
#include <algorithm>
#include <cstdio>
using namespace std; using M=__uint128_t;constexpr M all=(M(1)<<83)-1;using Deck=array<int,83>;
M bit(int s){return M(1)<<s;}int low(M m){return (uint64_t)m?__builtin_ctzll((uint64_t)m):64+__builtin_ctzll(uint64_t(m>>64));}
struct Tape{int mask;Deck f;array<M,83>d;};
int main(){ifstream in("in");vector<Tape>a[2]; vector<int> labels, comps[83];Deck next,prev;next.fill(-1);prev.fill(-1);bool used[83]{},cycle[83]{};int first[2],second[2];
for(int k=0;k<2;k++){int n,l;in>>l;vector<int> arm(l);for(int &c:arm){in>>c;used[c]=true;}first[k]=arm[0];second[k]=arm[1];int c0;in>>c0>>n;used[c0]=true;
 for(int i=0;i<n;i++){Tape t;in>>t.mask;t.d.fill(all);for(int q=0;q<83;q++)t.f[q]=q;
 for(int h=0;h<l;h++){bool z=t.mask>>h&1;M opts=0;if(z)opts=bit(t.f[0]);else for(int j=1;j<37;j++)opts|=bit(t.f[j]);t.d[arm[h]]&=opts;Deck f=t.f;for(int j=0;j<83;j++)t.f[j]=f[z?(j<=41?82-2*j:2*j-83):(j+37)%83];}M opts=0;for(int j=0;j<37;j++)opts|=bit(t.f[j]);t.d[c0]&=opts;a[k].push_back(t);}}
int x,y;while(in>>x>>y){next[x]=y;prev[y]=x;} int nc=0;bool seen[83]{};for(int i=0;i<83;i++)if(used[i])labels.push_back(i);
for(int pass=0;pass<2;pass++)for(int i=0;i<83;i++)if(next[i]>=0&&!seen[i]&&(pass||prev[i]<0)){int q=i;while(q>=0&&!seen[q]){comps[nc].push_back(q);seen[q]=true;q=next[q];}cycle[nc++]=q==i;}
long long total=0,unary=0,count=0;ofstream out("pairs",ios::binary);ofstream sample("sample");
for(auto& w:a[0])for(auto& e:a[1]){if(first[0]!=first[1]&&(w.mask&e.mask&1))continue;if(!((w.mask|e.mask)&1)&&second[0]==second[1]&&((w.mask^e.mask)&2))continue;total++;array<M,83>d;d.fill(all);M occupied=0;bool ok=true;
for(int c:labels){M m=d[c]=w.d[c]&e.d[c];if(!m){ok=false;break;}if(!(m&(m-1))){if(m&occupied){ok=false;break;}occupied|=m;}}
if(ok){unary++;Deck h;for(int j=0;j<83;j++)h[e.f[j]]=w.f[j];for(int g=0;g<nc;g++){auto &seq=comps[g];bool fit=false;
for(M m=d[seq[0]];m;m&=m-1){int s=low(m),p=s;M taken=0;bool f=true;for(int c:seq){M b=bit(p);if(!(d[c]&b)||(taken&b)||((occupied&b)&&d[c]!=b)){f=false;break;}taken|=b;p=h[p];}if(f&&(!cycle[g]||p==s)){fit=true;break;}}
if(!fit){ok=false;break;}}}
if(ok){unsigned v=(unsigned(w.mask)<<12)|unsigned(e.mask);out.write((char*)&v,4);count++;}if(total%50021==1)sample<<w.mask<<' '<<e.mask<<' '<<ok<<'\n';}
printf("%lld %lld %lld\n",total,unary,count);}
