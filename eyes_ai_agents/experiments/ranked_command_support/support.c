#define main old_rank_main_not_used
#include "../ranked_moving_triples/census.c"
#undef main

int main(int argc,char **argv){
 if(argc!=5)return 2;
 FILE *in=fopen(argv[1],"rb");if(!in)return 3;uint32_t np;
 if(fread(&np,4,1,in)!=1||np!=9)return 4;
 int lengths[9];uint8_t targets[9][137];int total=0;
 for(int p=0;p<9;p++){uint32_t n;if(fread(&n,4,1,in)!=1||n>137)return 5;lengths[p]=n;total+=n;if(fread(targets[p],1,n,in)!=n)return 6;}
 fclose(in);init();int rank[512];for(int i=0;i<512;i++)rank[i]=-1;for(int i=0;i<84;i++)rank[masks[0][i]]=i;
 long first=strtol(argv[2],0,10),last=strtol(argv[3],0,10);if(first<0||last>1143408||last<first)return 7;
 FILE *out=fopen(argv[4],"wb");if(!out)return 8;int best=84;long minimizers=0;clock_t begun=clock();
 for(long key=first;key<last;key++){
  long v=key;int b=v%83;v/=83;int a=v%82+1;v/=82;int blank=v%84,order=v/84,chart[84];
  chart[0]=masks[order][blank];for(int c=0;c<83;c++){int r=(a*c+b)%83;chart[c+1]=masks[order][r+(r>=blank)];}
  uint8_t seen[84]={0};uint8_t count=0;uint16_t stop=total-1;int flat=0;
  for(int p=0;p<9;p++){
   int blocks[9]={chart[0],511^chart[0]},nb=2;
   for(int i=0;i<lengths[p];i++){
    int selected=chart[targets[p][i]],unique=1,position=0,offset=0;
    for(int j=0;j<nb;j++){
     int size=pc[blocks[j]],k=pc[blocks[j]&selected];
     if(k && k!=size)unique=0;
     if(k==size)position|=((1<<size)-1)<<offset;
     offset+=size;
    }
    if(unique){int code=rank[position];if(code<=0)return 9;if(!seen[code]){seen[code]=1;count++;}}
    if(count>best){stop=flat+i;goto recorded;}
    int next[9],n=0;for(int j=0;j<nb;j++)if(blocks[j]&selected)next[n++]=blocks[j]&selected;
    for(int j=0;j<nb;j++)if(blocks[j]&~selected)next[n++]=blocks[j]&~selected;
    nb=n;for(int j=0;j<n;j++)blocks[j]=next[j];
   }
   flat+=lengths[p];
  }
  if(count<best){best=count;minimizers=0;}if(count==best)minimizers++;
recorded:
  if(fwrite(&stop,2,1,out)!=1||fwrite(&count,1,1,out)!=1)return 10;
 }
 fclose(out);printf("{\"charts\":%ld,\"minimum\":%d,\"minimizers\":%ld,\"cpu_seconds\":%.6f}\n",last-first,best,minimizers,(double)(clock()-begun)/CLOCKS_PER_SEC);return 0;
}
