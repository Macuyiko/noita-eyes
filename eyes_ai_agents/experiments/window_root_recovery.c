#include "fixed_window_classes.c"
#include <time.h>
// gate bit 1 permits ordinary, bit 2 special. Slot coordinates advance by one per cut.
typedef struct {Bits roots[83];uint8_t gate[9][160];} CSP;
static int lens[9],ga,gb,gc,gd;
static Bits special,ordinary,ab,cd;
static time_t stop_at;
static int nodes,rounds;
static inline Bits left(Bits v){return ((v<<1)&all)|(v>>82);}
static inline Bits perm(Bits v){return exch(exch(v,ga,gb,ab),gc,gd,cd);}
static inline int pop(Bits v){return __builtin_popcountll((uint64_t)v)+__builtin_popcountll((uint64_t)(v>>64));}
static int propagate(CSP *s){
    int changed;
    do{
        changed=0;rounds++;
        Bits used=0;
        for(int x=0;x<83;x++){
            Bits r=s->roots[x];
            if(!(r&(r-1))){
                if(!r || (used&r))return 0;
                used|=r;
            }
        }
        for(int x=0;x<83;x++){
            Bits r=s->roots[x];
            if(r&(r-1))r&=~used;
            if(!r)return 0;
            for(int j=0;j<9;j++){
                int length=lens[j];Bits pre[160],f=r;
                for(int t=0;t<length;t++){
                    int read=rows[j][t]==x,g=s->gate[j][t];
                    pre[t]=f;
                    Bits a=g&1?(read?f&ordinary:f):0;
                    Bits b=g&2?(read?f&special:f):0;
                    f=left(a|perm(b));
                    if(!f)return 0;
                }
                Bits v=all;
                for(int t=length-1;t>=0;t--){
                    int read=rows[j][t]==x,g=s->gate[j][t];
                    Bits a=rotback(v), b=perm(a);
                    if(read){a&=ordinary;b&=special;}
                    int feasible=((a&pre[t])?1:0)|((b&pre[t])?2:0);
                    g&=feasible;
                    if(!g)return 0;
                    changed|=g!=s->gate[j][t];s->gate[j][t]=g;
                    v=((g&1)?a:0)|((g&2)?b:0);
                }
                r&=v;if(!r)return 0;
            }
            changed|=r!=s->roots[x];s->roots[x]=r;
        }
    }while(changed);
    return matching(s->roots);
}
static int search(CSP *s){
    if(time(NULL)>=stop_at)return -1;
    nodes++;
    if(!propagate(s))return 0;
    int x=-1,k=84;
    for(int i=0;i<83;i++){
        int n=pop(s->roots[i]);
        if(n>1 && n<k){k=n;x=i;}
    }
    if(x<0)return 1; // unique roots determine every actual read, verified by external replay
    for(Bits options=s->roots[x];options;options&=options-1){
        CSP child=*s;
        child.roots[x]=options&-options;
        int result=search(&child);
        if(result==1)*s=child;
        if(result)return result;
    }
    return 0;
}
__declspec(dllexport) int recover(int *lengths,int a,int b,int c,int d,int small,int seconds,int *result,int *stats){
    memcpy(lens,lengths,sizeof(lens));ga=a;gb=b;gc=c;gd=d;ab=one(a)|one(b);cd=one(c)|one(d);
    special=window(small);ordinary=head^special;
    CSP state;memset(state.gate,3,sizeof(state.gate));
    for(int x=0;x<83;x++)state.roots[x]=all;
    nodes=rounds=0;stop_at=time(NULL)+seconds;
    int status=search(&state);
    stats[0]=nodes;stats[1]=rounds;
    if(status==1)for(int x=0;x<83;x++)result[x]=low(state.roots[x]);
    return status;
}
