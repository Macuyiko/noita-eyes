#include <stdint.h>
typedef unsigned __int128 U;
#define B(x) (((U)1)<<(x))
#define ALL (B(83)-1)
typedef struct {
 U e[3],d[3],plain,allowed[83],seen;
 int starts[3],ends[3],owner[83],count,pass,matched;
 const unsigned char *data;
 uint64_t *out;
} Context;
static inline U back(Context *s,U v){
 U y=(v>>1)&s->plain;
 for(int k=0;k<3;k++) if(s->d[k]&v)y|=s->e[k];
 return y;
}
static int aug(Context *s,int c){
 U t=s->allowed[c]&~s->seen;
 while(t){
  int i=(uint64_t)t?__builtin_ctzll((uint64_t)t):64+__builtin_ctzll((uint64_t)(t>>64));
  s->seen|=B(i);
  if(s->owner[i]<0||aug(s,s->owner[i])){s->owner[i]=c;return 1;}
  t&=~s->seen;
 }
 return 0;
}
static void check(Context *s,U H){
 for(int i=0;i<3;i++)if((s->e[i]&H)&&!(s->d[i]&~H))return;
 s->count++;
 const unsigned char *buf=s->data;
 for(int j=0;j<83;j++){
  int c=*buf++,n=*buf++;
  U dom=ALL;
  for(int i=0;i<n;i++){
   int m=*buf++;
   U v=ALL;
   for(int f=0;f<m;f++){
    int gap=*buf++;
    v=back(s,v&~H)&H;
    while(gap--)v=back(s,v);
    if(!v)return;
   }
   dom&=v;if(!dom)return;
  }
  s->allowed[c]=dom;s->owner[c]=-1;
 }
 s->pass++;
 for(int i=0;i<83;i++){s->seen=0;if(!aug(s,i))return;}
 if(s->matched<20000){s->out[2*s->matched]=(uint64_t)H;s->out[2*s->matched+1]=(uint64_t)(H>>64);}
 s->matched++;
}
static void gen(Context *s,int k,int i,int left,U H){
 if(!left){check(s,H);return;}
 if(k==3)return;
 if(i>s->ends[k]){gen(s,k+1,s->ends[k]+1,left,H);return;}
 int rem=(s->ends[k]-i+2)/2;
 for(int z=k+1;z<3;z++)rem+=(s->ends[z]-s->starts[z]+2)/2;
 if(rem<left)return;
 gen(s,k,i+1,left,H);gen(s,k,i+2,left-1,H|B(i));
}
__declspec(dllexport) void run(unsigned char *g,const unsigned char *buf,uint64_t *out,int *stats,uint64_t *pin){
 Context a={0},*s=&a;s->data=buf;s->out=out;s->plain=ALL;
 for(int k=0;k<3;k++){
  s->starts[k]=k?s->ends[k-1]+1:0;s->ends[k]=s->starts[k]+g[6+k]-1;
  s->e[k]=B(s->ends[k]);s->plain^=s->e[k];
 }
 for(int k=0;k<3;k++)s->d[k]=B(s->starts[g[k]])|B(s->starts[g[k+3]]);
 if(pin)check(s,(U)pin[0]|((U)pin[1]<<64));else gen(s,0,0,41,0);
 stats[0]=s->count;stats[1]=s->pass;stats[2]=s->matched;
}
