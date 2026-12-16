#include "window_root_recovery.c"
// An identity-frame token at offset i occupies normalized slot i+t at time t,
// except for the known endpoint swaps. Stop a panel as soon as both moves fit.
static int forced_prefix(int q,CSP *state){
    for(int pass=0;pass<4;pass++){
        int changed=0;
        for(int j=0;j<9;j++){
            int tok[83];for(int i=0;i<83;i++)tok[i]=i;
            Bits visible=head;
            for(int t=0;t<lens[j];t++){
                int x=rows[j][t],off=(q+166-t)%83;
                Bits before=state->roots[x],r=before&visible;
                if(!r)return 0;
                changed|=r!=before;state->roots[x]=r;
                if(t+1==lens[j])break;
                Bits trigger_token=one(tok[off]);
                if((r&trigger_token) && (r&~trigger_token))break;
                int special_move=(r&trigger_token)!=0;
                // Build next visible set by querying the new permutation of root
                // tokens. Shift of read heads is relative to the frame at t+1.
                if(special_move){
                    int ends[]={ga,gb,gc,gd};
                    for(int e=0;e<4;e+=2){
                        int a=(ends[e]+166-t)%83,b=(ends[e+1]+166-t)%83;
                        int k=tok[a];tok[a]=tok[b];tok[b]=k;
                    }
                }
                visible=0;
                for(Bits h=head;h;h&=h-1)visible|=one(tok[(low(h)+165-t)%83]);
            }
        }
        if(!changed)break;
    }
    return 1;
}
static int singleton_search(int q,int budget,CSP *state){
    if(!forced_prefix(q,state))return 0;
    special=one(q);ordinary=head^special;
    nodes=rounds=0;stop_at=time(NULL)+budget;
    memset(state->gate,3,sizeof(state->gate));
    return search(state);
}
static void geometry(int a,int b,int c,int d){
    ga=a;gb=b;gc=c;gd=d;ab=one(a)|one(b);cd=one(c)|one(d);
}
__declspec(dllexport) int recover_single(int *lengths,int a,int b,int c,int d,int q,int *out){
    memcpy(lens,lengths,sizeof(lens));geometry(a,b,c,d);
    CSP state;
    for(int x=0;x<83;x++)state.roots[x]=all;
    int result=singleton_search(q,10,&state);
    if(result==1)for(int x=0;x<83;x++)out[x]=low(state.roots[x]);
    return result;
}
__declspec(dllexport) void batch(int a,int mask,int *lengths,int64_t *counts,int *saved,int cap){
    memcpy(lens,lengths,sizeof(lens));
    for(int b=a+1;b<81;b++)for(int c=b+1;c<82;c++)for(int d=c+1;d<83;d++){
        int m[3][3]={{b,c,d},{c,b,d},{d,b,c}};
        for(int k=0;k<3;k++){
            uint32_t id=(((a*83u+b)*83+c)*83+d)*3+k;
            id^=id>>16;id*=0x7feb352du;id^=id>>15;id*=0x846ca68bu;id^=id>>16;
            if(id&mask)continue;
            geometry(a,m[k][0],m[k][1],m[k][2]);
            Bits support=ab|cd;
            // All non-endpoint triggers give the same one-marked-card domains.
            Bits outside=head&~support;
            for(Bits options=(head&support)|one(low(outside));options;options&=options-1){
                int q0=low(options);
                Bits qs=(one(q0)&support)?one(q0):outside;
                CSP base;
                int n=0;
                for(;n<83;n++){
                    int x=n==0?60:n<=60?n-1:n;
                    base.roots[x]=domain(x,ga,gb,gc,gd,one(q0));
                    if(!base.roots[x])break;
                }
                if(n<83 || !matching(base.roots)){counts[0]+=pop(qs);continue;}
                for(;qs;qs&=qs-1){
                    int q=low(qs);
                    CSP state;
                    memcpy(state.roots,base.roots,sizeof(base.roots));
                    int status=singleton_search(q,3,&state);
                    if(status==0)counts[1]++;
                    else{
                        int index=counts[2]+counts[3];
                        if(index<cap){
                            int *p=saved+index*6;p[0]=ga;p[1]=gb;p[2]=gc;p[3]=gd;p[4]=q;p[5]=status;
                        }
                        counts[status==1?2:3]++;
                    }
                }
            }
        }
    }
}
