#include "three41.c"
__declspec(dllexport) void dom(unsigned char *g,const unsigned char *buf,uint64_t *out,uint64_t *pin){
 Context a={0},*s=&a;s->data=buf;s->out=out;s->plain=ALL;
 for(int k=0;k<3;k++){
  s->starts[k]=k?s->ends[k-1]+1:0;s->ends[k]=s->starts[k]+g[6+k]-1;
  s->e[k]=B(s->ends[k]);s->plain^=s->e[k];
 }
 for(int k=0;k<3;k++)s->d[k]=B(s->starts[g[k]])|B(s->starts[g[k+3]]);
 check(s,(U)pin[0]|((U)pin[1]<<64));
 for(int i=0;i<83;i++){out[2*i]=s->allowed[i];out[2*i+1]=s->allowed[i]>>64;}
}
