#include "free_trigger_guard.c"
static Bits rotback(Bits v){return (v>>1)|((v&1)<<82);}
static Bits exch(Bits v,int a,int b,Bits mask){
    return (((v>>a)^(v>>b))&1)?v^mask:v;
}
// Return existence for a common pair of root slots across the nine panels.
static int pair(int a,int b,int c,int d,int x,int y,Bits dx,Bits dy){
    int dest[83];
    Bits rel[83], bank[2][83],pre[83],spec[83];
    Bits p=one(a)|one(b),q=one(c)|one(d);
    Bits safe=head&~(blocked(a,b)|blocked(c,d));
    for(int i=0;i<83;i++){dest[i]=i;rel[i]=(dx&one(i))?(dy&~one(i)):0;}
    dest[a]=b;dest[b]=a;dest[c]=d;dest[d]=c;
    for(int j=0;j<9;j++){
        int t=last[x][j]>last[y][j]?last[x][j]:last[y][j];
        if(t<0)continue;
        int bank_id=0;
        for(int i=0;i<83;i++)bank[0][i]=all^one(i);
        for(;t>=0;t--){
            for(int i=0;i<83;i++){
                pre[i]=rotback(bank[bank_id][(i+1)%83]);
                spec[i]=exch(exch(pre[i],a,b,p),c,d,q);
            }
            int read=rows[j][t];
            for(int i=0;i<83;i++){
                Bits v=pre[i],w=spec[dest[i]];
                if(read==x){
                    v=(head&one(i))?v:0;
                    w=(safe&one(i))?w:0;
                }else if(read==y){v&=head;w&=safe;}
                bank[1-bank_id][i]=v|w;
            }
            bank_id=1-bank_id;
        }
        Bits any=0;
        for(int i=0;i<83;i++){rel[i]&=bank[bank_id][i];any|=rel[i];}
        if(!any)return 0;
    }
    return 1;
}
__declspec(dllexport) int fixedpair(int a,int b,int c,int d,int x,int y,int s,int t){
    return pair(a,b,c,d,x,y,one(s),one(t));
}
static int probe(int a,int b,int c,int d){
    if(stage(a,b,c,d)!=2)return 0;
    Bits p=one(a)|one(b),q=one(c)|one(d),safe=head&~(blocked(a,b)|blocked(c,d)),dom[83];
    int best[4]={-1,-1,-1,-1},sizes[4]={84,84,84,84};
    for(int x=0;x<83;x++){
        dom[x]=guarded(x,p,q,safe);
        int size=__builtin_popcountll((uint64_t)dom[x])+__builtin_popcountll((uint64_t)(dom[x]>>64));
        for(int k=0;k<4;k++)if(size<sizes[k]){
            for(int n=3;n>k;n--){sizes[n]=sizes[n-1];best[n]=best[n-1];}
            sizes[k]=size;best[k]=x;break;
        }
    }
    int n=0;
    for(int i=0;i<4;i++)for(int j=i+1;j<4;j++){
        n++;
        if(!pair(a,b,c,d,best[i],best[j],dom[best[i]],dom[best[j]]))return n;
    }
    return 7;
}
__declspec(dllexport) void sample(int a,int64_t *counts,int mask){
    for(int b=a+1;b<81;b++)for(int c=b+1;c<82;c++)for(int d=c+1;d<83;d++){
        int m[3][3]={{b,c,d},{c,b,d},{d,b,c}};
        for(int k=0;k<3;k++){
            uint32_t id=(((a*83u+b)*83+c)*83+d)*3+k;
            id^=id>>16;id*=0x7feb352du;id^=id>>15;id*=0x846ca68bu;id^=id>>16;
            if((id&mask)==0)counts[probe(a,m[k][0],m[k][1],m[k][2])]++;
        }
    }
}
