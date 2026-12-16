#include <stdio.h>
#include <stdint.h>
#include <stdlib.h>
#include <string.h>
#include <assert.h>
static uint64_t state;
static unsigned rn(unsigned n){state^=state<<13;state^=state>>7;state^=state<<17;return (state>>20)%n;}
typedef struct {int x,y,n;} Window;
Window w[5];int size[76],cell[76][6],weak[154],H[82],s[2],base[512],q[512],ct[512];
unsigned char masks[16416][207];
int heads(int skew){int x=rn(37);if(skew)for(int i=0;i<3;i++){int y=rn(37);if(y<x)x=y;}return x;}
int dist;
int score(int *p,int *consistent){
 int lengths[]={106,96,102,105};
 for(int k=0;k<4;k++){
   int f[82];for(int i=0;i<82;i++)f[i]=i;int d[83],phase=0;for(int i=0;i<83;i++)d[i]=i;
   for(int t=1;t<lengths[k];t++){
     int i=128*k+t,y=p[i],j=f[(H[y]+phase)%82];
     ct[i]=d[j];d[j]=d[82];d[82]=ct[i];if(y%2){int other=(phase+dist)%82,tmp=f[phase];f[phase]=f[other];f[other]=tmp;}
     phase=(phase+1)%82;
   }
 }
 int cnt=0;*consistent=1;
 for(int k=0;k<5;k++){
    unsigned char a[83]={0},b[83]={0},rep[83]={0};Window v=w[k];
    for(int t=0;t<v.n;t++){
      int x=ct[v.x+t],y=ct[v.y+t];
      if((a[x]&&a[x]!=y+1)||(b[y]&&b[y]!=x+1))return -1;
      a[x]=y+1;b[y]=x+1;rep[x]++;
    }
    for(int t=0;t<v.n;t++)if(rep[ct[v.x+t]]>1){
      cnt++;if(p[v.x+t]!=p[v.y+t])*consistent=0;
    }
 }
 return cnt;
}
int main(){
 FILE *f=fopen("experiments/hold2_surv_sim.txt","r");
 for(int k=0;k<5;k++){int a,i,b,j,n;fscanf(f,"%d%d%d%d%d",&a,&i,&b,&j,&n);w[k]=(Window){128*a+i,128*b+j,n};}
 for(int i=0;i<76;i++){fscanf(f,"%d",&size[i]);for(int j=0;j<size[i];j++)fscanf(f,"%d",&cell[i][j]);}
 for(int i=0;i<154;i++)fscanf(f,"%d",&weak[i]);fclose(f);
 f=fopen("experiments/hold2_surv_sim.bin","rb");size_t got=fread(masks,207,16416,f);assert(got==16416);fclose(f);
 for(int skew=0;skew<2;skew++)for(int arm=0;arm<5;arm++)for(int mode=0;mode<2;mode++){
    state=225902+1234*arm+123456*skew;
    int yes=0,strong=0,clean=0,kept=0,valid=0,sc=0,tries=0;
    for(int z=0;z<100000;){
      tries++;
      for(int i=0;i<82;i++)H[i]=i;
      for(int i=0;i<37;i++){int j=i+rn(82-i),x=H[i];H[i]=H[j];H[j]=x;}
      s[0]=rn(82);do{s[1]=rn(82);}while(s[1]==s[0]);
      for(int i=0;i<512;i++)base[i]=heads(skew);
      for(int i=1;i<25;i++)base[128+i]=base[i];
      for(int i=1;i<21;i++)base[384+i]=base[256+i];
      for(int i=1;i<3;i++)base[256+i]=base[384+i]=base[i];
      if(base[3]==base[259]||base[25]==base[153]||base[277]==base[405])continue;
      memcpy(q,base,sizeof q);
      int pos=0,idx=arm?32+4096*(arm-1)+rn(4096):rn(32);
      for(int i=0;i<76;i++){
         int v[6]={heads(skew),-1,-1,-1,-1,-1};
         for(int j=0;j<size[i];j++){
            int y=masks[idx][pos++],l=cell[i][j];
            if(v[y]<0)for(;;){
                int h=heads(skew),ok=1;
                if(!mode && h%2!=v[0]%2)continue;
                for(int k=0;k<6;k++)if(v[k]==h)ok=0;
                if(ok){v[y]=h;break;}
            }
            base[l]=v[0];q[l]=v[y];
         }
      }
      int cost=0,off=0;
      for(int k=0;k<5;k++)for(int j=0;j<w[k].n;j++){
         int e=q[w[k].x+j]!=q[w[k].y+j];cost+=e;assert(!e||!weak[off]);off++;
      }
      assert(cost==(arm<2?11:arm==2?15:arm==3?20:12));
      dist=1+(z%41);int ok=0,b0=score(base,&ok);assert(b0>=0&&ok);clean+=b0>=60;
      int b=score(q,&ok);yes+=b>=0;strong+=b>=60;kept+=b>=0&&b0>=60;
      valid+=b>=0&&ok;sc+=b>=60&&ok;z++;
    }
    printf("%d %d %d %d %d %d %d %d %d %d\n",skew,arm,mode,tries,yes,strong,clean,kept,valid,sc);fflush(stdout);
 }
}
