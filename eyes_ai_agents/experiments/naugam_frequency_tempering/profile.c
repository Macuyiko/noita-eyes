#include <stdint.h>
#include <string.h>
#include <math.h>
#include <limits.h>
#define API __declspec(dllexport)
API int profile(int n,int d,int s,int k,int m,const int *lens,const int *text,const int *costs,const int *key,int *bad){
 int slots[83],pos[83],count[83]={0},offset=0;*bad=0;
 for(int row=0;row<m;row++){
  memcpy(slots,key,n*sizeof(int));for(int q=0;q<n;q++)pos[slots[q]]=q;int clock=0;
  for(int t=0;t<lens[row];t++){
   int c=text[offset+t],q=pos[c],h=(q+clock)%n;
   if(t){if(h>=k)(*bad)++;else count[h]++;}
   int j=(q+d)%n,other=slots[j];slots[q]=other;pos[other]=q;slots[j]=c;pos[c]=j;clock=(clock+s)%n;
  }offset+=lens[row];
 }
 for(int i=1;i<k;i++){int v=count[i],j=i;while(j>0 && count[j-1]<v){count[j]=count[j-1];j--;}count[j]=v;}
 int total=4096*(*bad);for(int h=0;h<k;h++)total+=count[h]*costs[h];return total;
}
static uint64_t next(uint64_t *state){uint64_t x=*state;x^=x>>12;x^=x<<25;x^=x>>27;*state=x;return x*UINT64_C(2685821657736338717);}
static double uniform(uint64_t *state){return ((next(state)>>11)+0.5)*0x1.0p-53;}
API int batch(int n,int d,int s,int k,int m,const int *lens,const int *text,const int *costs,int *key,double T,uint64_t *rng,int attempts,int *bestkey,int *validkey,int *out,uint64_t *stats){
 int bad,E=profile(n,d,s,k,m,lens,text,costs,key,&bad),best=E,bestbad=bad,found=bad==0,validcost=found?E:INT_MAX;
 memcpy(bestkey,key,n*sizeof(int));memset(validkey,-1,n*sizeof(int));memset(stats,0,5*sizeof(uint64_t));if(found)memcpy(validkey,key,n*sizeof(int));
 for(int t=0;t<attempts && !found;t++){
  int i=(int)(next(rng)%n),j=(int)(next(rng)%(n-1));if(j>=i)j++;
  int tmp=key[i];key[i]=key[j];key[j]=tmp;int trialbad,trial=profile(n,d,s,k,m,lens,text,costs,key,&trialbad),delta=trial-E;
  if(trialbad==0){found=1;validcost=trial;memcpy(validkey,key,n*sizeof(int));}
  int accepted=delta<=0 || uniform(rng)<exp(-(double)delta/T);stats[0]++;
  if(accepted){stats[1]++;stats[delta>0?2:delta<0?3:4]++;E=trial;bad=trialbad;if(E<best){best=E;bestbad=bad;memcpy(bestkey,key,n*sizeof(int));}}
  else{tmp=key[i];key[i]=key[j];key[j]=tmp;}
 }
 out[0]=bad;out[1]=best;out[2]=bestbad;out[3]=found;out[4]=validcost;return E;
}
