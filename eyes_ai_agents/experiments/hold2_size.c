#include <stdint.h>
#include <string.h>
typedef unsigned __int128 U;
static const U all=(((U)1)<<82)-1;
static inline U rot(U h,int y){return ((h<<y)&all)|(h>>(82-y));}
static inline int pop(U x){return __builtin_popcountll(x)+__builtin_popcountll(x>>64);}
static uint32_t seed;
static inline uint32_t rnd(void){seed^=seed<<13;seed^=seed>>17;seed^=seed<<5;return seed;}
typedef struct {U slots,a,b;int p;} Block;
static Block g[83];
static int n;
static int pick(int t,U taken,U a,U b,int noise){
    int best=999,k=0,p=-1;
    Block v=g[t];
    for(int i=0;i<82;i++){
        if(rot(v.slots,i)&taken)continue;
        U x=rot(v.a,i),y=rot(v.b,i);
        if((x&b)|(y&a))continue;
        int cost=pop((x|y)&~(a|b));
        if(noise && (rnd()%5==0))cost--;
        if(cost<best){best=cost;p=i;k=1;}
        else if(cost==best && rnd()%(++k)==0)p=i;
    }
    return p;
}
static void put(int t,U *taken,U *a,U *b){
    Block v=g[t];*taken|=rot(v.slots,v.p);*a|=rot(v.a,v.p);*b|=rot(v.b,v.p);
}
__declspec(dllexport) int layout(unsigned char *buf,unsigned char *out,int start,int rounds,uint32_t s){
    seed=s|1;n=*buf++;
    U taken=1,a=1,b=0;
    for(int i=0;i<n;i++){
        U m[3]={0};
        for(int j=0;j<3;j++){int count=*buf++;while(count--)m[j]|=(U)1<<(*buf++);}
        if(m[1]&m[2])return 99;
        g[i]=(Block){m[0],m[1],m[2],0};
        int p=start?out[i]:pick(i,taken,a,b,0);
        if(p<0)return 99;
        g[i].p=p;out[i]=p;put(i,&taken,&a,&b);
    }
    int best=pop(a|b),cur=best;
    for(int r=0;r<rounds;r++){
        int i=rnd()%n,j=rnd()%n;
        if(rnd()%3==0)j=i;
        taken=a=1;b=0;
        for(int t=0;t<n;t++)if(t!=i && t!=j)put(t,&taken,&a,&b);
        int u=g[i].p,v=g[j].p;
        int noisy=r%512<200;
        int p=pick(i,taken,a,b,noisy);
        if(p<0)continue;
        g[i].p=p;put(i,&taken,&a,&b);
        if(i!=j){
            int q=pick(j,taken,a,b,noisy);
            if(q<0){g[i].p=u;continue;}
            g[j].p=q;put(j,&taken,&a,&b);
        }
        int next=pop(a|b);
        if(next>cur && !(noisy && next==cur+1 && rnd()%10==0)){g[i].p=u;g[j].p=v;continue;}
        cur=next;
        if(cur<best){best=cur;for(int t=0;t<n;t++)out[t]=g[t].p;}
    }
    return best;
}
