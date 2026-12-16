#include <stdint.h>
#include <string.h>
#include <math.h>
#define API __declspec(dllexport)
API int energy(int n,int d,int s,int k,int m,const int *lens,const int *text,const int *key){
 int slots[83],pos[83],offset=0,bad=0;
 for(int row=0;row<m;row++){
  memcpy(slots,key,n*sizeof(int));for(int q=0;q<n;q++)pos[slots[q]]=q;
  int clock=0;
  for(int t=0;t<lens[row];t++){
   int c=text[offset+t],q=pos[c],h=(q+clock)%n;
   if(t && h>=k)bad++;
   int j=(q+d)%n,other=slots[j];slots[q]=other;pos[other]=q;slots[j]=c;pos[c]=j;
   clock=(clock+s)%n;
  }
  offset+=lens[row];
 }
 return bad;
}
static uint64_t next(uint64_t *state){uint64_t x=*state;x^=x>>12;x^=x<<25;x^=x>>27;*state=x;return x*UINT64_C(2685821657736338717);}
static double uniform(uint64_t *state){return ((next(state)>>11)+0.5)*0x1.0p-53;}
API int batch(int n,int d,int s,int k,int m,const int *lens,const int *text,int *key,double T,uint64_t *rng,int attempts,int *bestkey,int *bestscore,uint64_t *stats){
 int E=energy(n,d,s,k,m,lens,text,key),best=E;memcpy(bestkey,key,n*sizeof(int));memset(stats,0,5*sizeof(uint64_t));
 for(int t=0;t<attempts && best;t++){
  int i=(int)(next(rng)%n),j=(int)(next(rng)%(n-1));if(j>=i)j++;
  int tmp=key[i];key[i]=key[j];key[j]=tmp;
  int trial=energy(n,d,s,k,m,lens,text,key),delta=trial-E;
  int accepted=delta<=0 || uniform(rng)<exp(-(double)delta/T);stats[0]++;
  if(accepted){stats[1]++;stats[delta>0?2:delta<0?3:4]++;E=trial;if(E<best){best=E;memcpy(bestkey,key,n*sizeof(int));}}
  else{tmp=key[i];key[i]=key[j];key[j]=tmp;}
 }
 *bestscore=best;return E;
}
