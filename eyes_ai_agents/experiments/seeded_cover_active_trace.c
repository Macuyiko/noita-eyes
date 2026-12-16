/* Branch on actually read heads, then complete unvisited head slots. */
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
typedef unsigned char u8;
static int n,k,budget,np,lens[9],rows[3][83],tab[83],answer[83];
static u8 texts[9][256];static uint64_t nodes,cap;
typedef struct { u8 pos[83];int t; } Frame;
typedef struct { uint64_t lo,hi; } Mask;
static Mask mask[83],cover[83];
static Mask join(Mask a,Mask b){return (Mask){a.lo|b.lo,a.hi|b.hi};}
static Mask minus(Mask a,Mask b){return (Mask){a.lo&~b.lo,a.hi&~b.hi};}
static int size(Mask a){return __builtin_popcountll(a.lo)+__builtin_popcountll(a.hi);}
static int has(Mask a,int i){return i<64?(a.lo>>i)&1:(a.hi>>(i-64))&1;}
static int visit(Frame *parent,Mask assigned){
    if(++nodes>cap)return -1;
    Frame local[9];Frame *f[9];
    int freq[83]={0};Mask heads=assigned;
    for(int j=0;j<np;j++){
        f[j]=&parent[j];
        while(f[j]->t<lens[j]){
            int h=f[j]->pos[texts[j][f[j]->t]];
            heads=join(heads,mask[h]);
            if(tab[h]<0){freq[h]++;break;}
            if(f[j]!=&local[j]){local[j]=*f[j];f[j]=&local[j];}
            int *r=rows[tab[h]];
            for(int i=0;i<n;i++)f[j]->pos[i]=r[f[j]->pos[i]];
            f[j]->t++;
        }
    }
    if(size(heads)>k)return 0;
    int bad=0;Mask dest={0},covered={0};
    for(int h=0;h<n;h++)if(has(heads,h)){
        if(tab[h]>=0){
            int d=rows[tab[h]][h];
            if(has(heads,d))bad++;
            else if(!has(dest,d)){dest=join(dest,mask[d]);covered=join(covered,cover[d]);}
        }else if(has(heads,rows[0][h])&&has(heads,rows[1][h])&&has(heads,rows[2][h]))bad++;
    }
    if(bad>budget)return 0;
    /* At most budget-bad distinct destinations outside known heads can
       be absent from the reserve. Optimistically give them all for free. */
    int extra=n-k-size(dest)+budget-bad;
    if(extra<0 || size(covered)+4*extra+budget<n)return 0;
    int gain[5]={0};
    for(int h=0;h<n;h++)if(!has(heads,h)&&!has(dest,h))
        gain[size(minus(cover[h],covered))]++;
    int possible=size(covered)+budget;
    for(int g=4;g>0;g--){int take=gain[g]<extra?gain[g]:extra;possible+=g*take;extra-=take;}
    if(possible<n)return 0;
    int chosen=-1,score=-1;
    for(int h=0;h<n;h++)if(freq[h]){
        int risk=has(heads,rows[0][h])+has(heads,rows[1][h])+has(heads,rows[2][h]);
        int s=16*risk+freq[h];
        if(s>score){score=s;chosen=h;}
    }
    Frame next[9];for(int j=0;j<np;j++)next[j]=*f[j];
    if(chosen<0){
        if(size(assigned)==k){
            memcpy(answer,tab,sizeof(tab));return 1;
        }
        /* Completion: every unused readable slot has a distinct name.
           Enumerate options here only if the entire observed stream fits. */
        for(int h=0;h<n;h++)if(tab[h]==-1){chosen=h;break;}
        if(chosen<0)return 0;
        tab[chosen]=-2;
        int r=visit(next,assigned);
        tab[chosen]=-1;if(r)return r;
    }
    for(int c=0;c<3;c++){
        tab[chosen]=c;
        int r=visit(next,join(assigned,mask[chosen]));
        tab[chosen]=-1;if(r)return r;
    }
    return 0;
}
int main(int argc,char **argv){
    if(argc!=2)return 2;cap=strtoull(argv[1],0,10);
    if(scanf("%d%d%d%d",&n,&k,&budget,&np)!=4||n>83||np>9)return 2;
    Frame start[9]={0};int v;
    for(int i=0;i<n;i++){mask[i]=i<64?(Mask){1ULL<<i,0}:(Mask){0,1ULL<<(i-64)};tab[i]=-1;cover[i]=mask[i];}
    for(int c=0;c<3;c++)for(int h=0;h<n;h++){
        if(scanf("%d",&v)!=1||v<0||v>=n)return 2;
        rows[c][h]=v;cover[v]=join(cover[v],mask[h]);
    }
    for(int h=0;h<n;h++){
        if(scanf("%d",&v)!=1)return 2;
        for(int j=0;j<np;j++)start[j].pos[v]=h;
    }
    for(int j=0;j<np;j++){
        if(scanf("%d",&lens[j])!=1||lens[j]>256)return 2;
        for(int i=0;i<lens[j];i++){if(scanf("%d",&v)!=1)return 2;texts[j][i]=v;}
    }
    int result=visit(start,(Mask){0,0});printf("%d %llu",result,(unsigned long long)nodes);
    if(result==1)for(int h=0;h<n;h++)printf(" %d",answer[h]);
    puts("");return 0;
}
