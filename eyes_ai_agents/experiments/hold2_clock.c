#include <stdio.h>
#include <stdlib.h>
typedef unsigned __int128 U;
static inline int mod(int x){return (x+820)%82;}
static inline int put(U *mask,int x){
 U s=(U)1<<mod(x);
 if(*mask&s)return 0;
 *mask|=s;return 1;
}
static inline int tuple(U *m,int p,int f,int u,int v){
 return put(m,p)&&put(m,p+f)&&put(m,p+u)&&put(m,p+f+v);
}
// coordinates relative to token 47. R is token 0, P is token 62.
int check(int f,int u,int v,int d,int j,int k,int *example){
 U start=0;
 if(!tuple(&start,0,f,u,v))return 0;
 if(!put(&start,f-u)||!put(&start,2*f-u)||!put(&start,2*f-u+v))return 0;
 for(int p=0;p<82;p++){
    U m=start;
    if(!tuple(&m,p,f,u,v)||!put(&m,p+v+d*j)||!put(&m,3*f-u+v+p))continue;
    int r=mod(-p-2*u-v+d*k);
    if(!tuple(&m,r,f,u,v)||!put(&m,r+u+f)||!put(&m,r+2*u)||!put(&m,r+u+f+v))continue;
    // At 99, identical inputs imply zero class difference there.
    if(k && mod(p-r)==mod(-p-f+d*k))continue;
    *example=p;return 1;
 }
 return 0;
}
int main(){
 int a,b;
 while(scanf("%d%d",&a,&b)==2){
  int d=mod(b-a);
  for(int x=0;x<=30;x++)for(int y=0;y<=35;y++){
   if(x-y>18||y-x>23)continue;
   int u=mod(30*a+d*x),v=mod(35*a+d*y);
   for(int z=-6;z<=11;z++){
    int f=mod(5*a+d*z),mask=0,example=0;
    for(int j=-1;j<=1;j++){
      if(z-j < -5||z-j>10)continue;
      for(int k=-1;k<=1;k++)if(check(f,u,v,d,j,k,&example))mask|=1<<(3*(j+1)+k+1);
    }
    unsigned char buf[2]={(unsigned char)mask,(unsigned char)((mask>>8)|(example<<1))};
    printf("%02x%02x",buf[0],buf[1]);
   }
  }
  puts("");
 }
}
