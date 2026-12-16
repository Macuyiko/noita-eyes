#include <stdint.h>
#include <stdlib.h>
#include <string.h>
#include <windows.h>

static uint64_t hash(const uint8_t *s,int m){
    uint64_t h=1469598103934665603ULL;
    for(int i=0;i<m;i++){h^=s[i];h*=1099511628211ULL;}
    return h;
}
static int insert(uint8_t *data,int *count,int cap,int m,int *table,int mask,const uint8_t *state){
    int b=(int)(hash(state,m)&(uint64_t)mask);
    while(table[b]){
        if(!memcmp(data+(size_t)(table[b]-1)*m,state,m))return 1;
        b=(b+1)&mask;
    }
    if(*count==cap)return 0;
    memcpy(data+(size_t)(*count)*m,state,m);table[b]=++*count;return 1;
}
// 0 complete UNSAT,1 complete projected SAT,2 state cap,3 wall cap,-1 bad args.
__declspec(dllexport) int project(int p,int d,int s,int k,int m,
 const int *labels,const int *initial,int n,const int *ct,int cap,
 uint64_t budget_ms,int *counts){
    if(p<2||p>83||d<0||d>=p||s<0||s>=p||k<1||k>p||m<0||m>p||cap<1)return -1;
    int idx[83],seen[83]={0};for(int c=0;c<p;c++)idx[c]=-1;
    for(int i=0;i<m;i++){
        if(labels[i]<0||labels[i]>=p||initial[i]<0||initial[i]>=p||idx[labels[i]]!=-1||seen[initial[i]])return -1;
        idx[labels[i]]=i;seen[initial[i]]=1;
    }
    for(int t=0;t<n;t++)if(ct[t]<0||ct[t]>=p)return -1;
    int buckets=1;while(buckets<4*cap)buckets*=2;
    size_t bytes=(size_t)cap*(m?m:1);
    uint8_t *current=malloc(bytes),*next=malloc(bytes);int *table=malloc((size_t)buckets*sizeof(int));
    if(!current||!next||!table){free(current);free(next);free(table);return -1;}
    for(int t=0;t<=n;t++)counts[t]=-1;
    for(int i=0;i<m;i++)current[i]=(uint8_t)initial[i];
    int size=1,result=1;counts[0]=1;uint64_t start=GetTickCount64();
    for(int t=0;t<n;t++){
        memset(table,0,(size_t)buckets*sizeof(int));int out=0;
        for(int a=0;a<size;a++){
            if((a&63)==0 && GetTickCount64()-start>budget_ms){result=3;goto done;}
            const uint8_t *x=current+(size_t)a*m;uint8_t base[83];int mark=idx[ct[t]];
            if(mark>=0){
                int h=x[mark];if(h>=k)continue;int j=(h+d)%p;
                for(int i=0;i<m;i++){int y=x[i]==h?j:x[i]==j?h:x[i];base[i]=(uint8_t)((y+s)%p);}
                if(!insert(next,&out,cap,m,table,buckets-1,base)){result=2;goto done;}
            }else{
                int occupied[83]={0},freeheads=k,partners[83],touch[83],nt=0;
                for(int i=0;i<m;i++){occupied[x[i]]=1;if(x[i]<k)freeheads--;base[i]=(uint8_t)((x[i]+s)%p);}
                for(int i=0;i<m;i++){
                    int h=(x[i]+p-d)%p;
                    if(h<k&&!occupied[h]){partners[nt]=h;touch[nt++]=i;}
                }
                if(freeheads>nt && !insert(next,&out,cap,m,table,buckets-1,base)){result=2;goto done;}
                for(int z=0;z<nt;z++){
                    int i=touch[z];uint8_t old=base[i];base[i]=(uint8_t)((partners[z]+s)%p);
                    if(!insert(next,&out,cap,m,table,buckets-1,base)){result=2;goto done;}
                    base[i]=old;
                }
            }
        }
        counts[t+1]=out;
        if(!out){result=0;goto done;}
        uint8_t *tmp=current;current=next;next=tmp;size=out;
    }
done:
    free(current);free(next);free(table);return result;
}
