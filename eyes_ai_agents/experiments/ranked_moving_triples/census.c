#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <time.h>

static int masks[2][84],pc[512],choose[10][10];
static int F[4]={7,11,25,56};

static void init(void){
 int q=0;
 for(int a=0;a<7;a++)for(int b=a+1;b<8;b++)for(int c=b+1;c<9;c++)masks[0][q++]=(1<<a)|(1<<b)|(1<<c);
 q=0;
 for(int c=2;c<9;c++)for(int b=1;b<c;b++)for(int a=0;a<b;a++)masks[1][q++]=(1<<a)|(1<<b)|(1<<c);
 for(int i=0;i<512;i++){int x=i;while(x){pc[i]+=x&1;x>>=1;}}
 for(int n=0;n<=9;n++){choose[n][0]=1;for(int k=1;k<=n;k++)choose[n][k]=(n?choose[n-1][k-1]:0)+(n?choose[n-1][k]:0);}
}

static int forced_bad(int *blocks,int nb,int target){
 int ways=1,offset=0,sizes[9],counts[9],position[9];
 for(int j=0;j<nb;j++){
  sizes[j]=pc[blocks[j]];counts[j]=pc[blocks[j]&target];ways*=choose[sizes[j]][counts[j]];
  if(ways>4)return 0;
  position[j]=((1<<sizes[j])-1)<<offset;offset+=sizes[j];
 }
 int bad=0;
 for(int f=0;f<4;f++){
  int ok=1;for(int j=0;j<nb;j++)if(pc[F[f]&position[j]]!=counts[j]){ok=0;break;}
  bad+=ok;
 }
 return ways==bad;
}

int main(int argc,char **argv){
 if(argc!=5){fprintf(stderr,"input start end output\n");return 2;}
 FILE *in=fopen(argv[1],"rb");if(!in)return 3;
 uint32_t np; if(fread(&np,4,1,in)!=1||np!=9)return 4;
 int lengths[9];uint8_t target[9][137];
 for(int p=0;p<9;p++){
  uint32_t n;if(fread(&n,4,1,in)!=1||n>137)return 5;lengths[p]=(int)n;
  if(fread(target[p],1,n,in)!=n)return 6;
  for(int i=0;i<(int)n;i++)if(target[p][i]>83)return 7;
 }
 fclose(in);init();
 long first=strtol(argv[2],0,10),last=strtol(argv[3],0,10);if(first<0||last>1143408||last<first)return 8;
 FILE *out=fopen(argv[4],"wb");if(!out)return 9;
 long survivors=0;clock_t begun=clock();
 for(long key=first;key<last;key++){
  long v=key;int b=v%83;v/=83;int a=v%82+1;v/=82;int blank=v%84;int order=v/84;
  int chart[84];chart[0]=masks[order][blank];
  for(int c=0;c<83;c++){int r=(a*c+b)%83;chart[c+1]=masks[order][r+(r>=blank)];}
  uint16_t receipt=65535;int flat=0;
  for(int p=0;p<9&&receipt==65535;p++){
   int blocks[9]={chart[0],511^chart[0]},nb=2;
   for(int i=0;i<lengths[p];i++){
    int selected=chart[target[p][i]];
    if(forced_bad(blocks,nb,selected)){receipt=(uint16_t)(flat+i);break;}
    int next[9],n=0;
    for(int j=0;j<nb;j++)if(blocks[j]&selected)next[n++]=blocks[j]&selected;
    for(int j=0;j<nb;j++)if(blocks[j]&~selected)next[n++]=blocks[j]&~selected;
    nb=n;for(int j=0;j<n;j++)blocks[j]=next[j];
   }
   flat+=lengths[p];
  }
  if(receipt==65535)survivors++;
  if(fwrite(&receipt,2,1,out)!=1)return 10;
 }
 fclose(out);printf("{\"charts\":%ld,\"survivors\":%ld,\"cpu_seconds\":%.6f}\n",last-first,survivors,(double)(clock()-begun)/CLOCKS_PER_SEC);return 0;
}
