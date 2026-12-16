#include <cstdio>
#include <cstdint>
#include <cstring>
#include <algorithm>
#include <omp.h>
using namespace std;
struct Cards {unsigned char d[83],p[83];};
Cards deal(uint32_t seed){
 uint32_t r[426];r[0]=seed?seed:1;
 for(int i=1;i<31;i++)r[i]=(uint64_t)16807*r[i-1]%2147483647;
 for(int i=31;i<34;i++)r[i]=r[i-31];
 for(int i=34;i<426;i++)r[i]=r[i-31]+r[i-3];
 Cards c;
 for(int i=0;i<83;i++)c.d[i]=i;
 for(int j=82;j;j--)swap(c.d[j],c.d[(r[426-j]>>1)%(j+1)]);
 for(int i=0;i<83;i++)c.p[c.d[i]]=i;
 return c;
}
int row[9][160],n[9];
inline int mod(int i){return i>=83?i-83:i;}
inline int test(const Cards& root,int s,int start,int k, unsigned char *seen){
 Cards c=root;int off=0,last=-1,back=83-s;
 for(int i=start;i<n[k];i++){
  int label=row[k][i],a=c.p[label],h=mod(a+off);
  if(seen[mod(h+s)]|seen[mod(h+back)])return i-start;
  seen[h]=1;
  if(last>=0){
   int b=mod(last+83-off),other=c.d[b];
   c.d[a]=other;c.d[b]=label;c.p[other]=a;c.p[label]=b;
  }
  off=mod(off+s);last=h;
 }
 return n[k]-start;
}
struct Record{int depth=0,seed=0,shift=0;uint64_t hits=0,full=0;};
int main(){
 int lo,hi;
 if(scanf("%d%d",&lo,&hi)!=2)return 1;
 for(int i=0;i<9;i++){
  if(scanf("%d",&n[i])!=1||n[i]<=0||n[i]>160)return 1;
  for(int j=0;j<n[i];j++)if(scanf("%d",&row[i][j])!=1)return 1;
 }
 Record best[2][2];double t=omp_get_wtime();
 #pragma omp parallel num_threads(10)
 {
 Record rec[2][2];
 #pragma omp for schedule(static)
 for(int seed=lo;seed<hi;seed++){
  Cards c=deal(seed);
  for(int dir=0;dir<2;dir++){
   for(int start=0;start<2;start++)for(int s=1;s<=82;s++){
    unsigned char seen[83]={};int len=test(c,s,start,0,seen);
    auto &b=rec[dir][start];
    if(len>b.depth){b.depth=len;b.seed=seed;b.shift=s;}
    if(len==n[0]-start){
     b.hits++;int k=1;
     for(;k<9;k++)if(test(c,s,start,k,seen)!=n[k]-start)break;
     if(k==9){
      b.full++;
      #pragma omp critical
      printf("hit %d %d %d %d\n",seed,dir,start,s);
     }
    }
   }
   swap(c.d,c.p);
  }
 }
 #pragma omp critical
 for(int i=0;i<2;i++)for(int j=0;j<2;j++){
    auto&r=rec[i][j];auto&b=best[i][j];
    b.hits+=r.hits;b.full+=r.full;
    if(r.depth>b.depth||(r.depth==b.depth&&r.seed<b.seed)){
     b.depth=r.depth;b.seed=r.seed;b.shift=r.shift;
    }
 }
 }
 for(int i=0;i<2;i++)for(int j=0;j<2;j++){
    auto&b=best[i][j];
    printf("best %d %d %d %d %d %llu %llu\n",i,j,b.depth,b.seed,b.shift,(unsigned long long)b.hits,(unsigned long long)b.full);
 }
 fprintf(stderr,"%.3f seconds\n",omp_get_wtime()-t);
}
