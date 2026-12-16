#include <stdint.h>
#include <windows.h>
typedef struct{uint64_t words,identities,nodouble,bad_formula,bad_pair,elapsed;int complete;}Result;
typedef struct{int p,deck[83],edge[4],read[4],stop;uint64_t deadline;Result*out;}Run;
static void visit(Run*r,int depth){
 if(r->stop)return;
 if(depth==4){
  uint64_t index=r->out->words++;
  if(!(index%65536)&&GetTickCount64()>=r->deadline){r->stop=1;return;}
  int identity=1;for(int i=0;i<4;i++){int a=r->edge[i],b=(a+1)%r->p;if(r->deck[a]!=a||r->deck[b]!=b){identity=0;break;}}
  int a=r->edge[0],b=r->edge[1],c=r->edge[2],d=r->edge[3];int disjoint=a!=b&&(a+1)%r->p!=b&&(b+1)%r->p!=a;
  int formula=(a==b&&c==d)||(a==d&&b==c)||(a==c&&b==d&&disjoint);if(identity!=formula)r->out->bad_formula++;
  if(identity){
   r->out->identities++;int*w=r->read;if(w[0]!=w[1]&&w[1]!=w[2]&&w[2]!=w[3]){
    r->out->nodouble++;int x=(w[0]+1)%r->p,y=(w[1]+1)%r->p,z=(w[2]+1)%r->p;
    int paired=(x==w[1]&&z==w[3])||(x==w[2]&&y==w[3])||(x==w[3]&&y==w[2]);if(!paired)r->out->bad_pair++;
   }
  }
  return;
 }
 for(int edge=0;edge<r->p;edge++){
  int other=(edge+1)%r->p,temp=r->deck[edge];r->edge[depth]=edge;r->read[depth]=temp;r->deck[edge]=r->deck[other];r->deck[other]=temp;visit(r,depth+1);temp=r->deck[edge];r->deck[edge]=r->deck[other];r->deck[other]=temp;
 }
}
__declspec(dllexport) int verify_identity(int p,Result*out){
 uint64_t begin=GetTickCount64();*out=(Result){0};Run run={.p=p,.deadline=begin+120000,.out=out};for(int i=0;i<p;i++)run.deck[i]=i;visit(&run,0);out->elapsed=GetTickCount64()-begin;out->complete=!run.stop;return out->complete&&!out->bad_formula&&!out->bad_pair;
}
