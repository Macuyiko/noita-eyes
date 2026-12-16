/* Each seed defines its chart and initial deck before any ciphertext is read. */
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
typedef unsigned char u8;
typedef struct { int length[9]; u8 row[9][256]; } Corpus;
static int load(const char *file, Corpus *d) {
    FILE *f=fopen(file,"r");
    if (!f) return 0;
    for(int r=0;r<9;r++){
        if(fscanf(f,"%d",&d->length[r])!=1 || d->length[r]<51 || d->length[r]>256)return 0;
        for(int i=0;i<d->length[r];i++){
            int v;
            if(fscanf(f,"%d",&v)!=1 || v<0 || v>=83)return 0;
            d->row[r][i]=(u8)v;
        }
    }
    fclose(f);return 1;
}
static void draws(uint32_t seed,uint32_t *r) {
    r[0]=seed?seed:1;
    int64_t first=(int32_t)r[0];
    int64_t second=(first*16807)%2147483647;
    r[1]=(uint32_t)(second<0?second+2147483647:second);
    for(int i=2;i<31;i++)r[i]=(uint64_t)16807*r[i-1]%2147483647;
    for(int i=31;i<34;i++)r[i]=r[i-31];
    for(int i=34;i<438;i++)r[i]=r[i-31]+r[i-3];
}
static void shuffle(u8 *a,int n,const uint32_t *p){
    for(int i=0;i<n;i++)a[i]=(u8)i;
    for(int i=n-1;i>0;i--){
        int j=(*p++>>1)%(i+1);
        u8 v=a[i];a[i]=a[j];a[j]=v;
    }
}
static int decode(const u8 *row,int len,int start,const u8 *chart,const u8 *root,
                  const u8 *lo,const u8 *hi){
    u8 pos[13];
    for(int i=0;i<13;i++)pos[root[i]]=(u8)i;
    int pivot=root[0];
    for(int i=start;i<len;i++){
        int id=chart[row[i]];
        if(id>=78)continue;
        int a=lo[id],b=hi[id],pa=pos[a],pb=pos[b];
        if(!pa || !pb)return i-start;
        if(pa>pb){int t=a;a=b;b=t;t=pa;pa=pb;pb=t;}
        pos[pivot]=(u8)pb;pos[b]=(u8)pa;pos[a]=0;pivot=a;
    }
    return len-start;
}
int main(int argc,char **argv){
    if(argc!=5)return 1;
    Corpus corp[2];if(!load(argv[1],corp)||!load(argv[2],corp+1))return 2;
    uint64_t low=strtoull(argv[3],NULL,10),high=strtoull(argv[4],NULL,10);
    if(low>=high || high>4294967296ULL)return 3;
    u8 left[78],right[78];int k=0;
    for(int i=0;i<13;i++)for(int j=i+1;j<13;j++){left[k]=i;right[k++]=j;}
    uint64_t stats[2][8][5]={0};
    for(uint64_t index=low;index<high;index++){
        uint32_t seed=(uint32_t)index;
        uint32_t r[438];u8 charts[2][83],roots[2][13];
        draws(seed,r);shuffle(charts[0],83,r+344);shuffle(roots[1],13,r+426);
        for(int i=0;i<13;i++)roots[0][i]=(u8)i;
        for(int i=0;i<83;i++)charts[1][charts[0][i]]=(u8)i;
        for(int d=0;d<2;d++)for(int v=0;v<8;v++){
            Corpus *c=corp+d; const u8 *chart=charts[v>>2],*root=roots[(v>>1)&1];
            int start=v&1;
            int n=decode(c->row[0],c->length[0],start,chart,root,left,right);
            stats[d][v][0]+=n>=24;stats[d][v][1]+=n>=50;
            if(n!=c->length[0]-start)continue;
            stats[d][v][2]++;
            int panel=1;
            for(;panel<9;panel++){
                if(decode(c->row[panel],c->length[panel],start,chart,root,left,right)!=c->length[panel]-start)break;
                if(panel==1)stats[d][v][3]++;
            }
            if(panel==9){stats[d][v][4]++;printf("H %d %d %u\n",d,v,seed);}
        }
    }
    for(int d=0;d<2;d++)for(int v=0;v<8;v++){
        printf("S %d %d",d,v);
        for(int j=0;j<5;j++)printf(" %llu",(unsigned long long)stats[d][v][j]);
        puts("");
    }
    return 0;
}
