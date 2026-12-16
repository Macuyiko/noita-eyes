#include "free_trigger_pair_sample.c"

static Bits domain(int x,int a,int b,int c,int d,Bits trigger){
    Bits root=all,p=one(a)|one(b),q=one(c)|one(d);
    for(int j=0;j<9;j++){
        int t=last[x][j];
        if(t<0)continue;
        Bits v=head;
        while(--t>=0){
            v=rotback(v);
            if(rows[j][t]==x){
                Bits w=exch(exch(v,a,b,p),c,d,q);
                v=(v&(head^trigger))|(w&trigger);
            }else{
                v|=(v&p?p:0)|(v&q?q:0);
            }
            if(!v)return 0;
        }
        root &=v;
        if(!root)break;
    }
    return root;
}
static int fits(int a,int b,int c,int d,Bits trigger,int *key){
    Bits dom[83];
    for(int n=0;n<83;n++){
        int x=n==0?60:n<=60?n-1:n;
        dom[x]=domain(x,a,b,c,d,trigger);
        if(!dom[x] || (key && !(dom[x]&one(key[x]))))return 0;
    }
    return matching(dom);
}
static Bits window(int small){
    Bits w=0;
    for(int i=0;i<83;i++)if((head&one(i)) && (i*25%83>=50)==small)w|=one(i);
    return w;
}
__declspec(dllexport) int planted(int a,int b,int c,int d,int small,int *key){
    return fits(a,b,c,d,window(small),key);
}
static int windowpair(int a,int b,int c,int d,Bits trigger,int x,int y,Bits dx,Bits dy){
    int dest[83];
    Bits bank[2][83],rel[83],pre[83],spec[83];
    for(int i=0;i<83;i++){dest[i]=i;rel[i]=dx&one(i)?dy&~one(i):0;}
    dest[a]=b;dest[b]=a;dest[c]=d;dest[d]=c;
    for(int j=0;j<9;j++){
        int t=last[x][j]>last[y][j]?last[x][j]:last[y][j];
        int k=0;
        for(int i=0;i<83;i++)bank[0][i]=all^one(i);
        for(;t>=0;t--){
            for(int i=0;i<83;i++){
                pre[i]=rotback(bank[k][(i+1)%83]);
                spec[i]=exch(exch(pre[i],a,b,one(a)|one(b)),c,d,one(c)|one(d));
            }
            for(int i=0;i<83;i++){
                Bits v=pre[i],w=spec[dest[i]];
                if(rows[j][t]==x){
                    if(!(head&one(i)))v=0;
                    else if(trigger&one(i))v=w;
                }else if(rows[j][t]==y)v=(v&(head^trigger))|(w&trigger);
                else v|=w;
                bank[1-k][i]=v;
            }
            k=1-k;
        }
        Bits any=0;
        for(int i=0;i<83;i++){rel[i]&=bank[k][i];any|=rel[i];}
        if(!any)return 0;
    }
    return 1;
}
__declspec(dllexport) int pairplant(int a,int b,int c,int d,int small,int x,int y,int sx,int sy){
    return windowpair(a,b,c,d,window(small),x,y,one(sx),one(sy));
}
static void testgeometry(int a,int b,int c,int d,int64_t *counts){
    if(probe(a,b,c,d)!=7)return;
    counts[0]++;
    Bits support=one(a)|one(b)|one(c)|one(d),bad=blocked(a,b)|blocked(c,d);
    Bits eligible=head&support&~bad;
    int any=0;
    for(Bits t=eligible;;t=(t-1)&eligible){
        if(fits(a,b,c,d,t,0)){any=1;break;}
        if(!t)break;
    }
    if(!any)return;
    counts[1]++;
    for(int small=0;small<=1;small++){
        Bits trigger=window(small);
        if(trigger&bad || !fits(a,b,c,d,trigger,0))continue;
        counts[2+2*small]++;
        Bits dom[83];int best=-1,size=84;
        for(int x=0;x<83;x++){
            dom[x]=domain(x,a,b,c,d,trigger);
            int k=__builtin_popcountll((uint64_t)dom[x])+__builtin_popcountll((uint64_t)(dom[x]>>64));
            if(k<size){size=k;best=x;}
        }
        int passes=1;
        for(int z=0;z<83 && passes;z++){
            int y=z==0?60:z<=60?z-1:z;
            if(y!=best)passes=windowpair(a,b,c,d,trigger,best,y,dom[best],dom[y]);
        }
        counts[3+2*small]+=passes;
    }
}
__declspec(dllexport) void census(int a,int64_t *counts,int mask){
    for(int b=a+1;b<81;b++)for(int c=b+1;c<82;c++)for(int d=c+1;d<83;d++){
        int m[3][3]={{b,c,d},{c,b,d},{d,b,c}};
        for(int k=0;k<3;k++){
            uint32_t id=(((a*83u+b)*83+c)*83+d)*3+k;
            id^=id>>16;id*=0x7feb352du;id^=id>>15;id*=0x846ca68bu;id^=id>>16;
            if(!(id&mask))testgeometry(a,m[k][0],m[k][1],m[k][2],counts);
        }
    }
}
