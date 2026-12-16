/* Reuse the slot masks and input format of the read-first implementation. */
#define main unused_trace_main
#include "seeded_cover_active_trace.c"
#undef main
static Mask all,opts[83],reserve;
static Frame initial[9];
static uint64_t layouts,trace_nodes;
static int member(Mask x,int i){return has(x,i);}
static int nextbit(Mask *m){
    if(m->lo){int i=__builtin_ctzll(m->lo);m->lo&=m->lo-1;return i;}
    int i=__builtin_ctzll(m->hi);m->hi&=m->hi-1;return 64+i;
}
static Mask meet(Mask x,Mask y){return (Mask){x.lo&y.lo,x.hi&y.hi};}
static int nonempty(Mask x){return x.lo||x.hi;}
static int class_search(Frame *parent,int freebad,int *safe){
    trace_nodes++;
    Frame local[9];memcpy(local,parent,np*sizeof(Frame));
    int best=-1,least=4;
    for(int j=0;j<np;j++){
        Frame *f=&local[j];
        while(f->t<lens[j]){
            int h=f->pos[texts[j][f->t]];
            if(has(reserve,h))return 0;
            if(tab[h]<0){
                int cnt=(freebad||!safe[h])?3:__builtin_popcount(safe[h]);
                if(cnt<least){least=cnt;best=h;}
                break;
            }
            int *r=rows[tab[h]];
            for(int i=0;i<n;i++)f->pos[i]=r[f->pos[i]];
            f->t++;
        }
    }
    if(best==-1){
        for(int h=0;h<n;h++)answer[h]=has(reserve,h)?-1:tab[h]>=0?tab[h]:safe[h]?__builtin_ctz(safe[h]):0;
        return 1;
    }
    for(int c=0;c<3;c++){
        int charge=safe[best]&&!(safe[best]&(1<<c));
        if(charge>freebad)continue;
        tab[best]=c;
        int r=class_search(local,freebad-charge,safe);
        tab[best]=-1;if(r)return 1;
    }
    return 0;
}
static int finish(Mask selected){
    int safe[83]={0},bad=0;reserve=selected;layouts++;
    for(int h=0;h<n;h++)if(!has(reserve,h)){
        for(int c=0;c<3;c++)if(has(reserve,rows[c][h]))safe[h]|=1<<c;
        if(!safe[h])bad++;
    }
    if(bad>budget)return 0;
    return class_search(initial,budget-bad,safe);
}
static int cover_search(Mask available,Mask need,Mask chosen,int left,int misses){
    if(++nodes>cap)return -1;
    int count=size(need),na=size(available);
    if(na<left||count>left*4+misses)return 0;
    if(!left)return count<=misses?finish(chosen):0;
    if(na==left)return finish(join(chosen,available));
    if(!count){
        Mask a=available;int i=nextbit(&a);
        int r=cover_search(a,need,join(chosen,mask[i]),left-1,misses);
        return r?r:cover_search(a,need,chosen,left,misses);
    }
    int gains[5]={0},gain[83];Mask a=available;
    while(nonempty(a)){int i=nextbit(&a);gain[i]=size(meet(cover[i],need));gains[gain[i]]++;}
    int rem=left,upper=misses;
    for(int j=4;j>0;j--){int t=gains[j]<rem?gains[j]:rem;upper+=j*t;rem-=t;}
    if(upper<count)return 0;
    int best=-1,bscore=10000,forced_miss=0;
    Mask un=need,packmask={0,0};int disjoint=0;
    while(nonempty(un)){
        int h=nextbit(&un);Mask o=meet(opts[h],available);
        int cnt=size(o);
        if(!cnt){if(++forced_miss>misses)return 0;need=minus(need,mask[h]);continue;}
        if(!nonempty(meet(packmask,o))){packmask=join(packmask,o);disjoint++;}
        int score=cnt*32;
        while(nonempty(o)){int i=nextbit(&o);score+=gain[i];}
        if(score<bscore){best=h;bscore=score;}
    }
    misses-=forced_miss;
    if(disjoint>left+misses)return 0;
    if(best<0)return cover_search(available,need,chosen,left,misses);
    Mask options=meet(opts[best],available);
    while(nonempty(options)){
        int i=nextbit(&options);
        available=minus(available,mask[i]);
        int r=cover_search(available,minus(need,cover[i]),join(chosen,mask[i]),left-1,misses);
        if(r)return r;
    }
    return misses?cover_search(available,minus(need,mask[best]),chosen,left,misses-1):0;
}
int main(int argc,char **argv){
    if(argc!=2)return 2;
    cap=strtoull(argv[1],0,10);
    if(scanf("%d%d%d%d",&n,&k,&budget,&np)!=4||n>83||np>9)return 2;
    int v;
    for(int i=0;i<n;i++){mask[i]=i<64?(Mask){1ULL<<i,0}:(Mask){0,1ULL<<(i-64)};tab[i]=-1;all=join(all,mask[i]);opts[i]=cover[i]=mask[i];}
    for(int c=0;c<3;c++)for(int h=0;h<n;h++){
        if(scanf("%d",&v)!=1||v<0||v>=n)return 2;
        rows[c][h]=v;cover[v]=join(cover[v],mask[h]);opts[h]=join(opts[h],mask[v]);
    }
    for(int h=0;h<n;h++){if(scanf("%d",&v)!=1)return 2;for(int j=0;j<np;j++)initial[j].pos[v]=h;}
    Mask avail=all;
    for(int j=0;j<np;j++){
        if(scanf("%d",&lens[j])!=1||lens[j]>256||lens[j]<1)return 2;
        for(int i=0;i<lens[j];i++){if(scanf("%d",&v)!=1)return 2;texts[j][i]=v;}
        avail=minus(avail,mask[initial[j].pos[texts[j][0]]]);
    }
    int r=cover_search(avail,all,(Mask){0,0},n-k,budget);
    printf("%d %llu",r,(unsigned long long)nodes);
    if(r==1)for(int h=0;h<n;h++)printf(" %d",answer[h]);
    puts("");fprintf(stderr,"%llu %llu\n",(unsigned long long)layouts,(unsigned long long)trace_nodes);
    return 0;
}
