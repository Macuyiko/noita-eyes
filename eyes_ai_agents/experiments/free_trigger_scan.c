#include <stdint.h>
typedef unsigned __int128 Bits;
static const Bits all = (((Bits)1<<83)-1);
static Bits head;
static int rows[9][160], last[83][9];
static Bits one(int i){ return (Bits)1<<i; }
__declspec(dllexport) void init(int *data){
    head=0;
    for(int i=0;i<83;i++) if(i*25%83<25 || (i*25%83>=50 && i*25%83<58)) head |= one(i);
    for(int i=0;i<83;i++) for(int j=0;j<9;j++) last[i][j]=-1;
    for(int j=0;j<9;j++) for(int t=0;t<160;t++){
        int x=data[160*j+t]; rows[j][t]=x;
        if(x>=0)last[x][j]=t;
    }
}
static Bits roots(int x,Bits p,Bits q){
    Bits root=all;
    for(int j=0;j<9;j++){
        int t=last[x][j];
        if(t<0)continue;
        Bits v=head;
        while(--t>=0){
            v=(v>>1)|((v&1)<<82);
            v |= (v&p ? p:0) | (v&q ? q:0);
            if(rows[j][t]==x) v &=head;
            if(!v)return 0;
        }
        root &= v;
        if(!root)break;
    }
    return root;
}
__declspec(dllexport) int has(int x,int a,int b,int c,int d,int i){
    return !!(roots(x,one(a)|one(b),one(c)|one(d))&one(i));
}
__declspec(dllexport) void scan(int a, int64_t *counts){
    for(int b=a+1;b<81;b++)for(int c=b+1;c<82;c++)for(int d=c+1;d<83;d++){
        int mates[3][3]={{b,c,d},{c,b,d},{d,b,c}};
        for(int k=0;k<3;k++){
            Bits p=one(a)|one(mates[k][0]),q=one(mates[k][1])|one(mates[k][2]);
            int n=0;
            for(;n<83;n++){
                int x=n==0?60:n<=60?n-1:n;
                if(!roots(x,p,q))break;
            }
            counts[n]++;
        }
    }
}
