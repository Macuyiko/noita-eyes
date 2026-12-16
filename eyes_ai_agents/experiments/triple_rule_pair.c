#include <stdint.h>
typedef unsigned __int128 bits;
#define N 83
static const bits all=(((bits)1)<<N)-1;
static inline bits bit(int i){return ((bits)1)<<i;}
static inline bits down(bits x){return (x>>1)|((x&1)<<82);}
static inline bits exchange(bits x,int a,int b,bits mask){
    return (((x>>a)^(x>>b))&1)?x^mask:x;
}
__declspec(dllexport) void paircheck(const int *text,const int *lens,int count,const uint8_t *allowed,
 int q,int a,int b,int c,int d,int x,int y,uint8_t *out){
    bits root[N],buf[2][N],h=0,ab=bit(a)|bit(b),cd=bit(c)|bit(d);
    int dest[N],off=0;
    for(int i=0;i<N;i++){if(allowed[i])h|=bit(i);root[i]=all^bit(i);dest[i]=i;}
    dest[a]=b;dest[b]=a;dest[c]=d;dest[d]=c;
    for(int n=0;n<count;n++){
        int bank=0;
        for(int i=0;i<N;i++)buf[0][i]=all^bit(i);
        for(int j=lens[n]-1;j>=0;j--){
            int read=text[off+j];
            for(int i=0;i<N;i++){
                bits v=down(buf[bank][(i+1)%N]);
                bits w=down(buf[bank][(dest[i]+1)%N]);
                w=exchange(exchange(w,a,b,ab),c,d,cd);
                if(read==x)v=allowed[i]?(i==q?w:v):0;
                else if(read==y)v=(v&(h^bit(q)))|(w&bit(q));
                else if(i!=q)v|=w&~bit(q);
                buf[1-bank][i]=v&~bit(i);
            }
            bank=1-bank;
        }
        for(int i=0;i<N;i++)root[i]&=buf[bank][i];
        off+=lens[n];
    }
    for(int i=0;i<N;i++)for(int j=0;j<N;j++)out[N*i+j]=(root[i]>>j)&1;
}
