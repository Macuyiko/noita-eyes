/* For each marked eye, backwards DP of table positions with a finite set of
   ciphertext labels already used to pass it since the last marked read. */
#include <stdint.h>
#include <string.h>
typedef unsigned __int128 bits;
#define N 83
static const bits all=(((bits)1)<<N)-1;
static bits rot(bits x,int k){return ((x<<k)&all)|(x>>(N-k));}
__declspec(dllexport) void roots(const int *text,int len,int d,int s,int k,
                                 int width,int shift,uint8_t *out){
    bits future[N],mem[2][64];
    bits window=(((bits)1)<<k)-1,partner=rot(window,d);
    for(int x=0;x<N;x++)future[x]=all;
    for(int hi=len;hi>0;){
        int lo=hi-1-((hi-1+shift)%width);
        if(lo<0)lo=0;
        int counts[N]={0},flag[N]={0},tags=0;
        for(int i=lo;i<hi;i++)counts[text[i]]++;
        for(int c=0;c<N&&tags<6;c++)if(counts[c]>1)flag[c]=1<<tags++;
        for(int x=0;x<N;x++){
            int bank=0,states=1<<tags;
            for(int m=0;m<states;m++)mem[bank][m]=future[x];
            for(int t=hi-1;t>=lo;t--){
                bits *next=mem[bank],*prev=mem[1-bank];int f=flag[text[t]];
                if(text[t]==x){
                    bits v=rot(next[0],(2*N-s-d)%N)&window;
                    for(int m=0;m<states;m++)prev[m]=v;
                }else{
                    for(int m=0;m<states;m++){
                        bits stay=rot(next[m],(N-s)%N);
                        bits pass=(m&f)?0:(rot(next[m|f],(N+d-s)%N)&partner);
                        prev[m]=stay|pass;
                    }
                }
                bank=1-bank;
            }
            future[x]=mem[bank][0];
        }
        hi=lo;
    }
    for(int x=0;x<N;x++)for(int i=0;i<N;i++)out[x*N+i]=(uint8_t)(future[x]>>i)&1;
}
