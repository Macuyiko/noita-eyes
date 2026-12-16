#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
typedef unsigned char u8;
typedef unsigned long long ull;
// Values are the labels in the derived pairs, followed by extra components.
static u8 L[31]={64,6,41,57,47,48,68,17,5,10,62,49,13,72,23,44,19,46,67,40,42,16,21,26,63,79,4,37,66,60};
static ull count[2][6];
static inline void deal(uint32_t seed,u8 *deck){
 uint32_t r[426];r[0]=seed?seed:1;
 int64_t v=((int64_t)(int32_t)r[0]*16807)%2147483647;
 r[1]=v<0?v+2147483647:v;
 #pragma clang loop unroll(full)
 for(int i=2;i<31;i++)r[i]=(uint64_t)16807*r[i-1]%2147483647;
 for(int i=31;i<34;i++)r[i]=r[i-31];
 for(int i=34;i<426;i++)r[i]=r[i-31]+r[i-3];
 for(int i=0;i<83;i++)deck[i]=i;
 #pragma clang loop unroll(full)
 for(int i=82;i>0;i--){
  int j=(r[426-i]>>1)%(i+1);
  u8 t=deck[i];deck[i]=deck[j];deck[j]=t;
 }
}
static void test(const u8 *p,int dir,uint32_t seed){
 ull *st=count[dir];
 int x=(83+p[L[1]]-p[L[0]])%83,y=x;
 for(int i=2;i<8;i+=2){
  int a=(83+p[L[i+1]]-p[L[i]])%83;
  if(a!=x){if(y!=x && a!=y)return;y=a;}
 }
 st[0]++;
 for(int m=1;m<=41;m++){
  int nb=abs((x*m)%83-(y*m)%83);
  if(nb && (nb<7||nb>72))continue;
  int q[30],lo=83,hi=0;
  for(int i=0;i<30;i++)q[i]=((83+p[L[i]]-p[L[0]])*m)%83;
  for(int i=11;i<18;i++){
   if(q[i]<lo)lo=q[i];if(q[i]>hi)hi=q[i];
  }
  if(nb && hi-lo>=nb)continue;
  int left=0,right=83;
  for(int i=1;i<11;i++){
   if(q[i]<lo){if(q[i]>left)left=q[i];}
   else if(q[i]>hi){if(q[i]<right)right=q[i];}
   else {right=0;break;}
  }
  if(!right)continue;
  int low=hi-lo+1,high=right-left-1;
  if(nb && (nb<low||nb>high))continue;
  st[1]++;
  for(int n=nb?nb:low;n<=(nb?nb:high);n++){
   int a=(n+q[12]-q[11])%n,b=(n+q[12]-q[17])%n;
   int c=(n+q[14]-q[13])%n,d=(n+q[16]-q[15])%n;
   if((c!=a&&c!=b)||(d!=a&&d!=b)||a==b)continue;
   st[2]++;
   for(int f=left+1;f<=lo && f+n<=right;f++){
    if(f+n<=hi)continue;
    int ok=1;
    for(int i=18;i<30;i++){
     int g=i<24?18:i&~1;
     if((q[i]>=f&&q[i]<f+n)!=(q[g]>=f&&q[g]<f+n)){ok=0;break;}
    }
    if(!ok)continue;
    st[3]++;st[4]+=(n==41);st[5]+=(abs(a-b)==1||abs(a-b)==n-1);
    printf("H %u %d %d %d %d\n",seed,dir,m,f,n);
   }
  }
 }
}
int main(int argc,char **argv){
 if(argc<3)return 1;
 ull a=strtoull(argv[1],0,10),b=strtoull(argv[2],0,10);
 if(argc==4)for(int i=0;i<30;i++)L[i]=strtol((char[]){argv[3][2*i],argv[3][2*i+1],0},0,16);
 for(ull i=a;i<b;i++){
  u8 d[83],p[83];deal(i,d);
  for(int j=0;j<83;j++)p[d[j]]=j;
  if(b==a+1){printf("D ");for(int j=0;j<83;j++)printf("%02x",d[j]);puts("");}
  test(p,0,i);test(d,1,i);
 }
 for(int i=0;i<2;i++){printf("S %d",i);for(int j=0;j<6;j++)printf(" %llu",count[i][j]);puts("");}
}
