#include "free_trigger_pair_sample.c"

typedef struct {
    int a,b,c,d, panel;
    Bits safe, dom[83], merged[83];
    int slots[83]; /* root tokens in the frame before the cut */
    int found;
} Opening;
static void toggle(int *s,int a,int b){int k=s[a];s[a]=s[b];s[b]=k;}
static int off(int s,int t){return (s+83-t)%83;}
static void visit(Opening *o,int t){
    int x=rows[o->panel][t];
    Bits before=o->dom[x],read=0,guard=0;
    for(Bits bits=head;bits;bits&=bits-1){
        int s=low(bits);
        Bits token=one(o->slots[off(s,t)]);
        read |=token;
        if(o->safe&one(s))guard|=token;
    }
    if(!(before&read))return;
    o->dom[x]=before&read;
    if(t==11){
        if(matching(o->dom)){
            o->found=1;
            for(int n=0;n<83;n++)o->merged[n]|=o->dom[n];
        }
    }else{
        visit(o,t+1);
        o->dom[x]=before&guard;
        if(o->dom[x]){
            int a=off(o->a,t),b=off(o->b,t),c=off(o->c,t),d=off(o->d,t);
            toggle(o->slots,a,b);toggle(o->slots,c,d);
            visit(o,t+1);
            toggle(o->slots,a,b);toggle(o->slots,c,d);
        }
    }
    o->dom[x]=before;
}
__declspec(dllexport) int opening(int a,int b,int c,int d,int *key){
    Bits p=one(a)|one(b),q=one(c)|one(d);
    Opening o={.a=a,.b=b,.c=c,.d=d,.safe=head&~(blocked(a,b)|blocked(c,d))};
    for(int x=0;x<83;x++){o.slots[x]=x;o.dom[x]=guarded(x,p,q,o.safe);}
    for(int pass=0;pass<4;pass++){
        int changed=0;
        for(o.panel=0;o.panel<9;o.panel++){
            o.found=0;memset(o.merged,0,sizeof(o.merged));visit(&o,0);
            if(!o.found)return pass;
            for(int x=0;x<83;x++){
                changed|=o.dom[x]!=o.merged[x];o.dom[x]=o.merged[x];
                if(key && !(o.dom[x]&one(key[x])))return -1;
            }
        }
        if(!changed)break;
    }
    return 4;
}
__declspec(dllexport) void survey(int a,int64_t *counts){
    for(int b=a+1;b<81;b++)for(int c=b+1;c<82;c++)for(int d=c+1;d<83;d++){
        int m[3][3]={{b,c,d},{c,b,d},{d,b,c}};
        for(int k=0;k<3;k++){
            uint32_t id=(((a*83u+b)*83+c)*83+d)*3+k;
            id^=id>>16;id*=0x7feb352du;id^=id>>15;id*=0x846ca68bu;id^=id>>16;
            if(id&1023)continue;
            int u=m[k][0],v=m[k][1],w=m[k][2];
            if(probe(a,u,v,w)!=7){counts[0]++;continue;}
            int result=opening(a,u,v,w,0);
            counts[1+result]++;
            if(result==4){
                Bits pm=one(a)|one(u),qm=one(v)|one(w);
                Bits safe=head&~(blocked(a,u)|blocked(v,w)),dom[83],heads=head;
                for(int x=0;x<83;x++)dom[x]=guarded(x,pm,qm,safe);
                int depth=0;
                while(depth<12){
                    for(int j=0;j<9;j++)dom[rows[j][depth]] &= heads;
                    if(!matching(dom))break;
                    depth++;
                    heads=rotback(heads);
                }
                counts[6+depth]++;
            }
        }
    }
}
