#include "free_trigger_scan.c"
#include <string.h>

static Bits guarded(int x,Bits p,Bits q,Bits safe){
    Bits root=all;
    for(int j=0;j<9;j++){
        int t=last[x][j];
        if(t<0)continue;
        Bits v=head;
        while(--t>=0){
            v=(v>>1)|((v&1)<<82);
            Bits extra=(v&p ? p:0) | (v&q ? q:0);
            if(rows[j][t]==x)v=(v| (extra & safe)) &head;
            else v|=extra;
            if(!v)return 0;
        }
        root &= v;
        if(!root)break;
    }
    return root;
}

static int low(Bits v){
    uint64_t lo=(uint64_t)v;
    return lo ? __builtin_ctzll(lo):64+__builtin_ctzll((uint64_t)(v>>64));
}
static int assign(int x,Bits *dom,int *owner,Bits *seen){
    Bits candidates;
    while((candidates=dom[x]&~*seen)){
        int s=low(candidates);
        *seen|=one(s);
        if(owner[s]<0 || assign(owner[s],dom,owner,seen)){
            owner[s]=x;
            return 1;
        }
    }
    return 0;
}
static int matching(Bits *dom){
    int owner[83];
    memset(owner,-1,sizeof(owner));
    Bits used=0;
    for(int x=0;x<83;x++){
        Bits free_slots=dom[x]&~used;
        if(free_slots){
            int s=low(free_slots);
            owner[s]=x;used|=one(s);
        }else{
            Bits seen=0;
            if(!assign(x,dom,owner,&seen))return 0;
            used|=seen; /* all visited slots are now occupied */
        }
    }
    return 1;
}
static Bits blocked(int a,int b){
    return (head & one((b+1)%83)?one(a):0) | (head & one((a+1)%83)?one(b):0);
}
static int stage(int a,int b,int c,int d){
    Bits p=one(a)|one(b),q=one(c)|one(d), dom[83];
    Bits safe=head&~(blocked(a,b)|blocked(c,d));
    for(int n=0;n<83;n++){
        int x=n==0?60:n<=60?n-1:n;
        dom[x]=guarded(x,p,q,safe);
        if(!dom[x])return 0;
    }
    return matching(dom)?2:1;
}
__declspec(dllexport) int check(int a,int b,int c,int d){return stage(a,b,c,d);}
__declspec(dllexport) int guard_controls(void){
    Bits dom[83];
    for(int i=0;i<83;i++)dom[i]=one(i);
    if(!matching(dom))return 0;
    dom[0]=one(0)|one(1);dom[1]=one(0);
    if(!matching(dom))return 0;
    dom[2]=one(1)|one(0);
    return !matching(dom);
}
__declspec(dllexport) void guards(int a,int64_t *counts){
    for(int b=a+1;b<81;b++)for(int c=b+1;c<82;c++)for(int d=c+1;d<83;d++){
        counts[stage(a,b,c,d)]++;
        counts[stage(a,c,b,d)]++;
        counts[stage(a,d,b,c)]++;
    }
}
__declspec(dllexport) int guarded_has(int x,int a,int b,int c,int d,int s){
    return !!(guarded(x,one(a)|one(b),one(c)|one(d),head&~(blocked(a,b)|blocked(c,d)))&one(s));
}
