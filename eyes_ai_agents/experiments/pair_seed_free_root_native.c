/* Compare slot tokens lazily. Different panels share the partial order. */
#include <stdint.h>
#include <stdio.h>
#include <string.h>
#include <stdlib.h>
typedef unsigned char u8;
typedef struct { u8 a,b; } Pair;
static Pair reads[9][256]; static int n[9],at[9],total,pivot0,pivot[9],root[13];
static u8 pos[9][13]; static uint64_t nodes,limit;
static int visit(int depth,const uint16_t *less){
    if(++nodes>limit)return -1;
    if(depth==total){
        int next=1;root[0]=pivot0;
        for(int count=12;count>=0;count--)for(int k=0;k<13;k++)
            if(k!=pivot0 && __builtin_popcount(less[k])==count)root[next++]=k;
        return 1;
    }
    int selected=-1,minopts=3,longest=-1,allowed=0;
    for(int j=0;j<9;j++){
        int i=at[j];if(i==n[j])continue;
        int a=reads[j][i].a,b=reads[j][i].b,pa=pos[j][a],pb=pos[j][b];
        if(a==pivot[j]||b==pivot[j])return 0;
        Pair following=i+1<n[j]?reads[j][i+1]:(Pair){13,13};
        int mask=(a!=following.a&&a!=following.b&&!(less[pb]&(1<<pa)))+
                 2*(b!=following.a&&b!=following.b&&!(less[pa]&(1<<pb)));
        if(mask==0)return 0;
        int options=1+(mask==3),remain=n[j]-i;
        if(options<minopts || (options==minopts && remain>longest)){
            minopts=options;longest=remain;selected=j;allowed=mask;
        }
    }
    int j=selected,prev=pivot[j];Pair q=reads[j][at[j]++];
    for(int flip=0;flip<2;flip++)if(allowed&(1<<flip)){
        int lo=flip?q.b:q.a,hi=flip?q.a:q.b,lt=pos[j][lo],ht=pos[j][hi];
        uint16_t updated[13];const uint16_t *order=less;
        if(!(less[lt]&(1<<ht))){
            uint16_t add=less[ht]|(1<<ht);
            for(int k=0;k<13;k++)updated[k]=less[k]|((k==lt||(less[k]&(1<<lt)))?add:0);
            order=updated;
        }
        pivot[j]=lo;pos[j][prev]=ht;pos[j][hi]=lt;pos[j][lo]=pivot0;
        int r=visit(depth+1,order);
        pivot[j]=prev;pos[j][prev]=pivot0;pos[j][hi]=ht;pos[j][lo]=lt;
        if(r){at[j]--;return r;}
    }
    at[j]--;return 0;
}
int main(int argc,char **argv){
    if(argc!=2)return 1;limit=strtoull(argv[1],0,10);
    Pair pairs[78];int e=0;
    for(int i=0;i<13;i++)for(int j=i+1;j<13;j++)pairs[e++]=(Pair){i,j};
    for(int j=0;j<9;j++){
        int cells;if(scanf("%d",&cells)!=1||cells<0||cells>256)return 2;
        for(int i=0;i<cells;i++){
            int v;if(scanf("%d",&v)!=1||v<0||v>=83)return 2;
            if(v<78)reads[j][n[j]++]=pairs[v];
        }
        total+=n[j];
    }
    int r=0;
    for(pivot0=0;pivot0<13;pivot0++){
        for(int j=0;j<9;j++){pivot[j]=pivot0;for(int k=0;k<13;k++)pos[j][k]=k;}
        uint16_t empty[13]={0};
        r=visit(0,empty);if(r)break;
    }
    printf("%d %llu",r,(unsigned long long)nodes);
    if(r==1)for(int k=0;k<13;k++)printf(" %d",root[k]);
    puts("");return 0;
}
