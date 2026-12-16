#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
static int pc(unsigned v){int n=0;while(v){v&=v-1;n++;}return n;}
static int comb(int n,int k){if(n<k)return 0;if(k==1)return n;if(k==2)return n*(n-1)/2;return n*(n-1)*(n-2)/6;}
int main(int argc,char **argv){
 if(argc!=7)return 2;FILE *in=fopen(argv[1],"rb"),*proof=fopen(argv[2],"rb");if(!in||!proof)return 3;
 long first=strtol(argv[3],0,10),last=strtol(argv[4],0,10);int minimum=atoi(argv[5]);FILE *out=fopen(argv[6],"w");if(!out)return 4;
 uint32_t np;if(fread(&np,4,1,in)!=1||np!=9)return 5;int lens[9],total=0;uint8_t tokens[9][137];
 for(int p=0;p<9;p++){uint32_t n;if(fread(&n,4,1,in)!=1||n>137)return 6;lens[p]=n;total+=n;if(fread(tokens[p],1,n,in)!=n)return 7;}fclose(in);
 int lists[2][84],rank[512],lex=0;
 for(int i=0;i<512;i++)rank[i]=-1;
 for(int a=0;a<7;a++)for(int b=a+1;b<8;b++)for(int c=b+1;c<9;c++){
  int mask=(1<<a)|(1<<b)|(1<<c);lists[0][lex]=mask;rank[mask]=lex++;lists[1][comb(a,1)+comb(b,2)+comb(c,3)]=mask;
 }
 long witnesses=0;
 for(long key=first;key<last;key++){
  uint16_t stop;uint8_t receipt;if(fread(&stop,2,1,proof)!=1||fread(&receipt,1,1,proof)!=1)return 8;
  if(stop>=total||receipt<minimum||receipt>83)return 9;
  long v=key;int shift=v%83;v/=83;int scale=v%82+1;v/=82;int hole=v%84,order=v/84;int mapping[84];
  mapping[0]=lists[order][hole];for(int c=0;c<83;c++){int r=(c*scale+shift)%83;mapping[c+1]=lists[order][r+(r>=hole)];}
  uint8_t used[84]={0};int count=0,flat=0;
  for(int p=0;p<9;p++){
   int history[9];for(int c=0;c<9;c++)history[c]=(mapping[0]>>c)&1;
   for(int i=0;i<lens[p];i++){
    int target=mapping[tokens[p][i]],all[9]={0},sel[9]={0};
    for(int c=0;c<9;c++){all[history[c]]++;if(target>>c&1)sel[history[c]]++;}
    int forced=1,pos=0,offset=0;
    for(int h=8;h>=0;h--){
     if(sel[h] && sel[h]!=all[h])forced=0;
     if(sel[h] && sel[h]==all[h])pos|=((1<<all[h])-1)<<offset;
     offset+=all[h];
    }
    if(forced){int r=rank[pos];if(r<=0)return 10;if(!used[r]){used[r]=1;count++;}}
    if(flat+i==stop)goto finished;
    unsigned values=0;int updated[9];for(int c=0;c<9;c++){updated[c]=history[c]+16*((target>>c)&1);values|=1U<<updated[c];}
    for(int c=0;c<9;c++)history[c]=pc(values&((1U<<updated[c])-1));
   }
   flat+=lens[p];
  }
finished:
  if(count!=receipt){fprintf(stderr,"key %ld receipt %d computed %d\n",key,receipt,count);return 11;}
  if(receipt==minimum){if(stop!=total-1)return 12;witnesses++;}
 }
 if(fgetc(proof)!=EOF)return 13;fclose(proof);fprintf(out,"{\"checked\":%ld,\"minimum\":%d,\"complete_minimum_witnesses\":%ld}\n",last-first,minimum,witnesses);fclose(out);return 0;
}
