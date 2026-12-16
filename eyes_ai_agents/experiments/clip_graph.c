#include <stdint.h>
#include <string.h>
typedef unsigned __int128 U;
typedef uint8_t B;
#define BIT(x) ((U)1<<(x))
#define ALL (BIT(83)-1)
static inline U rot(U x,int i){return ((x<<i)|(x>>(83-i)))&ALL;}
static inline int pop(U x){return __builtin_popcountll(x)+__builtin_popcountll(x>>64);}
static inline int low(U x){return (uint64_t)x?__builtin_ctzll(x):64+__builtin_ctzll(x>>64);}
typedef struct {U types[6],a[20],b[20],c[20];} Charts;
static inline U opts(Charts *z,const B *f){
 U v=ALL-1;
 for(int k=f[0];k;k&=k-1)v&=z->types[__builtin_ctz(k)];
 return v&z->a[f[1]]&z->b[f[2]]&z->c[f[3]];
}
static inline U dilate(U v){return rot(v,81)|rot(v,82)|v|rot(v,1)|rot(v,2);}
static int chart(const B *s,const B *feat,Charts *z){
 U a=0,b=0;
 for(int i=0;i<5;i++){a|=BIT(s[i]);b|=BIT((83-s[i])%83);}
 U d=dilate(a)&~(U)1,e=dilate(b)&~(U)1;
 if(pop(d)<19||pop(d&e)<8||pop(d|e)<32)return 1;
 U u=0,v=0,w=0,x=0;
 for(int i=0;i<5;i++){u|=rot(a,s[i]);v|=rot(b,83-s[i]);}
 u=dilate(u);v=dilate(v);
 if(!(u&1))return 2;
 for(int i=0;i<5;i++){w|=rot(u,s[i]);x|=rot(v,83-s[i]);}
 z->types[0]=d;z->types[1]=e;z->types[2]=u;z->types[3]=v;z->types[4]=w;z->types[5]=x;
 for(int i=0;i<3;i++)if((feat[4*(83*60+60)]&(1<<(2*i)))&&!(z->types[2*i]&1))return 3;
 // All graph pairs at distance j have at most the following overlaps.
 U both=d&e;int possible=0;
 while(both){int j=low(both);both&=both-1;if(pop(d&rot(d,j))>=6){possible=1;break;}}
 if(!possible)return 4;
 memset(z->a,0,sizeof(z->a));memset(z->b,0,sizeof(z->b));memset(z->c,0,sizeof(z->c));
 for(int j=1;j<=82;j++){
    U bit=BIT(j);
    int ac=pop(d&rot(d,j)),bc=pop(d&rot(e,j));
    z->a[ac>19?19:ac]|=bit;z->b[bc>19?19:bc]|=bit;
    z->c[bc>19?19:bc]|=BIT(83-j);
 }
 for(int j=18;j>=0;j--){z->a[j]|=z->a[j+1];z->b[j]|=z->b[j+1];z->c[j]|=z->c[j+1];}
 return 0;
}
static int screen(const B *s,const B *feat){
 Charts z;
 int t=chart(s,feat,&z);if(t)return t;
 const int roots[]={60,26,54,13,5,47,63,21};
 for(int k=0;k<8;k++){
    int i=roots[k];U cover=0;int n=0;
    for(int j=0;j<83;j++)if(j!=i){
        const B *f=feat+4*(83*i+j);
        if(!(f[0]&3))continue;
        U h=opts(&z,f);
        if(!h)return 5;
        cover|=h;
        if(pop(cover)<++n)return 6;
    }
 }
 for(int i=0;i<83;i++)for(int j=0;j<i;j++)if(!opts(&z,feat+4*(83*i+j)))return 7;
 return 0;
}
__declspec(dllexport) int batch(int lane,const B *feat,uint64_t *hist,B *out,int limit){
 int n=0;B s[5];
 for(int a=0;a<79;a++)for(int b=a+1;b<80;b++)if((a*83+b)%12==lane)
 for(int c=b+1;c<81;c++)for(int d=c+1;d<82;d++)for(int e=d+1;e<83;e++){
   if((a?a:b)+e>83)continue;
   s[0]=a;s[1]=b;s[2]=c;s[3]=d;s[4]=e;
   int t=screen(s,feat);hist[t]++;
   if(!t){if(n==limit)return -1;memcpy(out+5*n++,s,5);}
 }
 return n;
}
