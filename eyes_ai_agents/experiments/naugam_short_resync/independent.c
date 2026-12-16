#include "types.h"
#include <stdlib.h>
#include <string.h>
#include <windows.h>
typedef struct{uint8_t final[83],head[4],read[4];} Full;
static int order(const void*left,const void*right){return memcmp(((const Full*)left)->final,((const Full*)right)->final,83);}
static uint32_t canonical(const Full*left,const Full*right,int L){
 uint32_t pattern=0;unsigned next=0;uint8_t text[8];memcpy(text,left->read,L);memcpy(text+L,right->read,L);
 for(int i=0;i<2*L;i++){
  unsigned digit=next;for(int j=0;j<i;j++)if(text[j]==text[i]){digit=(pattern>>(3*j))&7;break;}
  if(digit==next)next++;pattern|=digit<<(3*i);
 }
 return pattern;
}
__declspec(dllexport) int independent(int p,int d,int s,int k,int L,uint64_t deadline,uint8_t*any,uint8_t*reset,uint8_t*other,Witness*w,uint32_t*sizes,Stats*out){
 uint64_t begin=GetTickCount64(),count=1;for(int t=0;t<L;t++)count*=k;memset(out,0,sizeof(*out));out->words=count;
 size_t bytes=((size_t)1<<(6*L))/8;memset(any,0,bytes);memset(reset,0,bytes);memset(other,0,bytes);Full*words=malloc(count*sizeof(Full));if(!words)return-2;
 uint8_t rotated[83];memset(rotated,255,83);for(int i=0;i<p;i++)rotated[i]=((i-L*s)%p+p)%p;
 for(uint64_t index=0;index<count;index++){
  if(!(index%4096)&&GetTickCount64()>=deadline){free(words);out->status=-1;return-1;}
  Full*r=&words[index];memset(r,255,sizeof(*r));uint64_t value=index;for(int t=L-1;t>=0;t--){r->head[t]=value%k;value/=k;}
  uint8_t deck[83],nextdeck[83];memset(deck,255,83);for(int i=0;i<p;i++)deck[i]=i;
  for(int t=0;t<L;t++){
   int h=r->head[t],partner=(h+d)%p;r->read[t]=deck[h];uint8_t temp=deck[h];deck[h]=deck[partner];deck[partner]=temp;
   for(int i=0;i<p;i++)nextdeck[(i+s)%p]=deck[i];memcpy(deck,nextdeck,p);
  }
  memcpy(r->final,deck,83);
 }
 qsort(words,count,sizeof(Full),order);
 uint64_t at=0;
 while(at<count){
  if(GetTickCount64()>=deadline){free(words);out->status=-1;return-1;}
  uint64_t stop=at+1;while(stop<count&&!memcmp(words[at].final,words[stop].final,83))stop++;
  uint32_t n=stop-at;sizes[out->classes++]=n;if(n>out->maxclass)out->maxclass=n;int kind=memcmp(words[at].final,rotated,83)?2:1;uint8_t*extra=kind==1?reset:other;
  for(uint64_t a=at;a<stop;a++)for(uint64_t b=at;b<stop;b++){
   if(!(out->pairs++%65536)&&GetTickCount64()>=deadline){free(words);out->status=-1;return-1;}
   uint32_t c=canonical(&words[a],&words[b],L);unsigned mask=1u<<(c&7);
   if(!(any[c>>3]&mask)){any[c>>3]|=mask;out->patterns[0]++;}
   if(!(extra[c>>3]&mask)){extra[c>>3]|=mask;out->patterns[kind]++;}
  }
  at=stop;
 }
 free(words);out->elapsed=GetTickCount64()-begin;out->status=1;return 1;
}
