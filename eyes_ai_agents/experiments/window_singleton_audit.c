#include "window_singleton_recovery.c"
__declspec(dllexport) int partial(int *lengths,int a,int b,int c,int d,int q,const uint8_t *allowed,uint8_t *result){
    geometry(a,b,c,d);memcpy(lens,lengths,sizeof(lens));
    CSP state;
    for(int x=0;x<83;x++){
        Bits r=0;
        for(int i=0;i<83;i++)if(allowed[83*x+i])r|=one(i);
        state.roots[x]=r;
    }
    int ok=forced_prefix(q,&state);
    if(ok)for(int x=0;x<83;x++)for(int i=0;i<83;i++)result[83*x+i]=(state.roots[x]>>i)&1;
    return ok;
}
