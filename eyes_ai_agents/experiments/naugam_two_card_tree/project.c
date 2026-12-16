#include <stdint.h>
#include <stdlib.h>
#include <string.h>
#include <windows.h>
typedef struct{int p,d,s,k,n;int *offset,*label,*child;}Tree;
typedef struct{int p,d,s,k,size;int *normal,*ta,*tb,*ea,*eb,*cap;}Maps;
__declspec(dllexport) uint64_t now_ms(void){return GetTickCount64();}
__declspec(dllexport) void *maps_new(int p,int d,int s,int k){
 Maps*m=calloc(1,sizeof(*m));m->p=p;m->d=d;m->s=s;m->k=k;m->size=p*p;
 int*base=malloc(6*m->size*sizeof(int));m->normal=base;m->ta=base+m->size;m->tb=base+2*m->size;m->ea=base+3*m->size;m->eb=base+4*m->size;m->cap=base+5*m->size;
 for(int a=0;a<p;a++)for(int b=0;b<p;b++){
  int z=a*p+b,ra=(a+s)%p,rb=(b+s)%p,ha=(a-d+p)%p,hb=(b-d+p)%p;
  m->normal[z]=ra*p+rb;m->ta[z]=ha<k&&ha!=a&&ha!=b?((ha+s)%p)*p+rb:-1;
  m->tb[z]=hb<k&&hb!=a&&hb!=b?ra*p+(hb+s)%p:-1;
  m->ea[z]=a<k?((a+d+s)%p)*p+(b==(a+d)%p?ra:rb):-1;
  m->eb[z]=b<k?(a==(b+d)%p?rb:ra)*p+(b+d+s)%p:-1;
  int excluded[4]={a,b,ha,hb},count=0;
  for(int i=0;i<4;i++)if(excluded[i]<k){int unique=1;for(int j=0;j<i;j++)if(excluded[j]==excluded[i])unique=0;count+=unique;}
  m->cap[z]=k-count;
 }
 return m;
}
__declspec(dllexport) void maps_free(void*v){Maps*m=v;free(m->normal);free(m);}
__declspec(dllexport) int capacity(int cap,const int*masks,int n){
 int counts[8]={0};for(int i=0;i<n;i++){if(!masks[i])return 0;counts[masks[i]]++;}
 for(int subset=1;subset<8;subset++){
  int demand=0;for(int mask=1;mask<8;mask++)if(!(mask&~subset))demand+=counts[mask];
  int limit=(subset&1?cap:0)+(subset&2?1:0)+(subset&4?1:0);if(demand>limit)return 0;
 }
 return 1;
}
__declspec(dllexport) int two(const Tree*t,const void*vm,int A,int B,uint8_t*out,uint64_t deadline){
 const Maps*m=vm;int p=m->p,size=m->size;uint8_t*table=malloc((size_t)t->n*size);if(!table)return-2;
 int masks[83];
 for(int node=t->n-1;node>=0;node--){
  if(!(node%32)&&now_ms()>=deadline){free(table);return-1;}
  uint8_t*row=table+(size_t)node*size;int degree=t->offset[node+1]-t->offset[node];
  for(int z=0;z<size;z++){
   if(z/p==z%p){row[z]=0;continue;}
   int ok=1,n=0,forced=0,onlya=0,onlyb=0,fast=m->cap[z]>=degree;
   for(int edge=t->offset[node];edge<t->offset[node+1];edge++){
    const uint8_t*child=table+(size_t)t->child[edge]*size;int label=t->label[edge];
    if(label==A||label==B){int target=label==A?m->ea[z]:m->eb[z];if(target<0||!child[target]){ok=0;break;}continue;}
    int normal=child[m->normal[z]],a=m->ta[z]>=0&&child[m->ta[z]],b=m->tb[z]>=0&&child[m->tb[z]];
    if(fast){
     if(normal)continue;
     if((!a&&!b)||++forced>2||(a&&!b&&++onlya>1)||(b&&!a&&++onlyb>1)){ok=0;break;}
    }else masks[n++]=normal+2*a+4*b;
   }
   if(ok&&!fast)ok=capacity(m->cap[z],masks,n);row[z]=ok;
  }
 }
 memset(out,0,(size+7)/8);int count=0;for(int z=0;z<size;z++)if(table[z]){out[z/8]|=1<<(z%8);count++;}
 free(table);return count;
}
__declspec(dllexport) int single(const Tree*t,int A,uint8_t*out){
 int p=t->p,d=t->d,s=t->s,k=t->k;uint8_t*table=malloc((size_t)t->n*p);int masks[83];
 for(int node=t->n-1;node>=0;node--)for(int a=0;a<p;a++){
  int r=(a+s)%p,h=(a-d+p)%p,touch=h<k&&h!=a?(h+s)%p:-1,cap=k-(a<k)-(h<k&&h!=a),ok=1,n=0,forced=0;
  int degree=t->offset[node+1]-t->offset[node];
  for(int edge=t->offset[node];edge<t->offset[node+1];edge++){
   const uint8_t*child=table+(size_t)t->child[edge]*p;
   if(t->label[edge]==A){if(a>=k||!child[(a+d+s)%p]){ok=0;break;}}
   else{int normal=child[r],partner=touch>=0&&child[touch];
    if(cap>=degree){if(!normal&&(!partner||++forced>1)){ok=0;break;}}
    else masks[n++]=normal+2*partner;
   }
  }
  if(ok&&cap<degree)ok=capacity(cap,masks,n);table[(size_t)node*p+a]=ok;
 }
 memset(out,0,(p+7)/8);int count=0;for(int a=0;a<p;a++)if(table[a]){out[a/8]|=1<<(a%8);count++;}free(table);return count;
}
