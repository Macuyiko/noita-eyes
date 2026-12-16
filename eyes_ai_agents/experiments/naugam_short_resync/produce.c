#include "types.h"
#include <stdlib.h>
#include <string.h>
#include <windows.h>
typedef struct{uint8_t sig[16],read[4],head[4];} Rec;
typedef struct{int p,d,s,k,L;uint8_t deck[83],read[4],head[4];uint64_t used,deadline;Rec*records;int stop;} Gen;
static void visit(Gen*g,int t){
 if(g->stop)return;
 if(t==g->L){
  if(!(g->used%4096)&&GetTickCount64()>=g->deadline){g->stop=1;return;}
  Rec*r=&g->records[g->used++];memset(r,255,sizeof(*r));memcpy(r->read,g->read,g->L);memcpy(r->head,g->head,g->L);int offset=0;
  for(int slot=0;slot<g->p;slot++)if(g->deck[slot]!=slot){r->sig[offset++]=slot;r->sig[offset++]=g->deck[slot];}
  return;
 }
 for(int h=0;h<g->k;h++){
  int a=((h-t*g->s)%g->p+g->p)%g->p,b=(a+g->d)%g->p;uint8_t temp=g->deck[a];g->head[t]=h;g->read[t]=temp;
  g->deck[a]=g->deck[b];g->deck[b]=temp;visit(g,t+1);temp=g->deck[a];g->deck[a]=g->deck[b];g->deck[b]=temp;
 }
}
static int compare(const void*a,const void*b){return memcmp(((const Rec*)a)->sig,((const Rec*)b)->sig,16);}
static uint32_t code(const Rec*a,const Rec*b,int L){
 uint8_t names[83];memset(names,255,83);uint32_t result=0;int next=0;
 for(int i=0;i<2*L;i++){int x=i<L?a->read[i]:b->read[i-L];if(names[x]==255)names[x]=next++;result|=(uint32_t)names[x]<<(3*i);}
 return result;
}
__declspec(dllexport) uint64_t now_ms(void){return GetTickCount64();}
__declspec(dllexport) int produce(int p,int d,int s,int k,int L,uint64_t deadline,uint8_t*any,uint8_t*reset,uint8_t*other,Witness*w,uint32_t*sizes,Stats*out){
 uint64_t begin=GetTickCount64(),count=1;for(int i=0;i<L;i++)count*=k;memset(out,0,sizeof(*out));out->words=count;
 size_t bytes=((size_t)1<<(6*L))/8;memset(any,0,bytes);memset(reset,0,bytes);memset(other,0,bytes);Rec*records=malloc(count*sizeof(Rec));if(!records)return-2;
 Gen gen={.p=p,.d=d,.s=s,.k=k,.L=L,.deadline=deadline,.records=records};for(int i=0;i<p;i++)gen.deck[i]=i;visit(&gen,0);
 if(gen.stop){free(records);out->status=-1;return-1;}qsort(records,count,sizeof(Rec),compare);
 for(uint64_t start=0;start<count;){
  if(GetTickCount64()>=deadline){free(records);out->status=-1;return-1;}
  uint64_t end=start+1;while(end<count&&!compare(&records[start],&records[end]))end++;uint32_t n=(uint32_t)(end-start);sizes[out->classes++]=n;if(n>out->maxclass)out->maxclass=n;
  int kind=records[start].sig[0]==255?1:2;uint8_t*special=kind==1?reset:other;
  for(uint64_t i=start;i<end;i++)for(uint64_t j=start;j<end;j++){
   if(!(out->pairs++%65536)&&GetTickCount64()>=deadline){free(records);out->status=-1;return-1;}
   uint32_t c=code(&records[i],&records[j],L);uint8_t bit=1u<<(c%8);uint8_t*sets[2]={any,special};int kinds[2]={0,kind};
   for(int z=0;z<2;z++)if(!(sets[z][c/8]&bit)){
    sets[z][c/8]|=bit;out->patterns[kinds[z]]++;Witness*item=&w[out->witnesses++];item->code=c;item->kind=kinds[z];memcpy(item->lh,records[i].head,4);memcpy(item->rh,records[j].head,4);memcpy(item->lr,records[i].read,4);memcpy(item->rr,records[j].read,4);
   }
  }
  start=end;
 }
 free(records);out->elapsed=GetTickCount64()-begin;out->status=1;return 1;
}
