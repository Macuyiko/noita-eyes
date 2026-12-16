/* Backward position pairs for two specific cards. Each row is a bitset of
   allowed B positions at one A position. Right shift of the deck is positive. */
#include <stdint.h>
typedef unsigned __int128 Mask;
#define N 83
static const Mask all=(((Mask)1)<<N)-1;
static Mask bit(int p){return (Mask)1<<p;}
static Mask rot(Mask x,int k){return ((x<<k)&all)|(x>>(N-k));}
static Mask replace(Mask mask,Mask slot,int allowed){
    return allowed ? mask|slot : mask&~slot;
}
__declspec(dllexport) void pairs(const int *text,const int *lengths,int panels,
                                  int d,int s,int k,int A,int B,uint8_t *out){
    Mask common[N],buffers[2][N],read=bit(k)-1;
    int offset=0;
    for(int a=0;a<N;a++)common[a]=all^bit(a);
    for(int panel=0;panel<panels;panel++){
        Mask *next=buffers[0],*prev=buffers[1];
        for(int a=0;a<N;a++)next[a]=all^bit(a);
        for(int t=lengths[panel]-1;t>=0;t--){
            int c=text[offset+t];
            for(int a=0;a<N;a++){
                int r=(a+s)%N,partner=(a+d)%N,h=(a+N-d)%N;
                Mask v;
                if(c==A){
                    Mask row=rot(next[(partner+s)%N],(N-s)%N);
                    v=a<k?replace(row,bit(partner),(row&bit(a))!=0):0;
                }else if(c==B){
                    v=rot(next[r],(2*N-d-s)%N)&read;
                    v=replace(v,bit(h),h<k && (next[(h+s)%N]&bit(r)));
                }else{
                    v=rot(next[r],(N-s)%N);
                    if(h<k)v|=rot(next[(h+s)%N],(N-s)%N)&~bit(h);
                    v|=rot(next[r],(N+d-s)%N)&rot(read,d)&~bit(partner);
                }
                prev[a]=v&~bit(a);
            }
            Mask *tmp=next;next=prev;prev=tmp;
        }
        for(int a=0;a<N;a++)common[a]&=next[a];
        offset+=lengths[panel];
    }
    for(int a=0;a<N;a++)for(int b=0;b<N;b++)out[a*N+b]=(common[a]>>b)&1;
}
