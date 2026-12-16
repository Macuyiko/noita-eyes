#include <stdint.h>
#include <stdlib.h>
#include <string.h>
#include <stdio.h>
#include <time.h>
#include <stdatomic.h>
#define P 83
#define R 9
typedef struct {int deck[R][P],pos[R][P],t[R],label[P],origin[P];} State;
typedef struct {
 int p,d,s,k,nr,job,jobs,enumerate,prune,T,offset[R],len[R],*rows;
 unsigned char *suffix,*mask; int *first; _Atomic int *stop;
 uint64_t nodes,failures,forced,found,cap; int capped,halted;
 double seconds; clock_t start;
} Ctx;
static size_t at(Ctx*c,int label,int r,int t,int q){return ((size_t)label*c->T+c->offset[r]+t)*c->p+q;}
static int rowval(Ctx*c,int r,int t){return c->rows[c->offset[r]-r+t];}
static void build(Ctx*c){
 int p=c->p,move[P][2],num[P]={0};
 for(int q=0;q<p;q++)for(int h=0;h<c->k;h++)if(h!=q){
  int next=((h+c->d)%p==q?h:q)+c->s;next%=p;
  if(!num[q]||move[q][0]!=next){if(num[q]<2)move[q][num[q]++]=next;}
 }
 c->suffix=calloc((size_t)p*c->T*p,1);
 for(int label=0;label<p;label++)for(int r=0;r<c->nr;r++){
  for(int q=0;q<p;q++)c->suffix[at(c,label,r,c->len[r],q)]=1;
  for(int t=c->len[r]-1;t>=0;t--)for(int q=0;q<p;q++){
   int ok=0;
   if(rowval(c,r,t)==label){if(q<c->k)ok=c->suffix[at(c,label,r,t+1,(q+c->d+c->s)%p)];}
   else for(int j=0;j<num[q];j++)if(c->suffix[at(c,label,r,t+1,move[q][j])])ok=1;
   c->suffix[at(c,label,r,t,q)]=ok;
  }
 }
}
static int permitted(Ctx*c,State*s,int label,int origin){
 for(int r=0;r<c->nr;r++){
  int q=(s->pos[r][origin]+s->t[r]*c->s)%c->p;
  if(!c->suffix[at(c,label,r,s->t[r],q)])return 0;
 }
 return 1;
}
static int augment(int a,int nd,int domains[R][P],int sizes[R],int *match,unsigned char*visited){
 for(int z=0;z<sizes[a];z++){
  int q=domains[a][z];if(visited[q])continue;visited[q]=1;
  if(match[q]<0||augment(match[q],nd,domains,sizes,match,visited)){match[q]=a;return 1;}
 }
 return 0;
}
static uint64_t rank_key(State*s,int p){
 uint64_t rank=0;
 for(int i=0;i<p;i++){int smaller=0;for(int j=i+1;j<p;j++)smaller+=s->label[j]<s->label[i];rank=rank*(p-i)+smaller;}
 return rank;
}
static void emit(Ctx*c,State*s){
 c->found++;
 if(c->found==1)memcpy(c->first,s->label,c->p*sizeof(int));
 if(c->mask)c->mask[rank_key(s,c->p)]=1;
 if(!c->enumerate)atomic_store(c->stop,1);
}
static void complete(Ctx*c,State*s,int q){
 while(q<c->p&&s->label[q]>=0)q++;
 if(q==c->p){emit(c,s);return;}
 for(int label=0;label<c->p;label++)if(s->origin[label]<0){
  s->label[q]=label;s->origin[label]=q;complete(c,s,q+1);
  s->label[q]=-1;s->origin[label]=-1;if(!c->enumerate&&c->found)return;
 }
}
static void dfs(Ctx*c,State*s,int depth){
 if(c->capped||(!c->enumerate&&atomic_load(c->stop))){c->halted=1;return;}
 c->nodes++;
 if(c->nodes>c->cap||(c->nodes%1024==1&&(double)(clock()-c->start)/CLOCKS_PER_SEC>c->seconds)){c->capped=1;return;}
 int done=1;
 for(int r=0;r<c->nr;r++){
  while(s->t[r]<c->len[r]){
   int label=rowval(c,r,s->t[r]),origin=s->origin[label];if(origin<0)break;
   int x=s->pos[r][origin],h=(x+s->t[r]*c->s)%c->p;
   if(h>=c->k){c->failures++;return;}
   int y=(x+c->d)%c->p,other=s->deck[r][y];
   s->deck[r][x]=other;s->deck[r][y]=origin;s->pos[r][origin]=y;s->pos[r][other]=x;
   s->t[r]++;c->forced++;
  }
  if(s->t[r]<c->len[r])done=0;
 }
 if(done){complete(c,s,0);return;}
 if(c->prune)for(int label=0;label<c->p;label++)if(s->origin[label]>=0&&!permitted(c,s,label,s->origin[label])){c->failures++;return;}
 int labels[R],domains[R][P],sizes[R],nd=0;
 for(int r=0;r<c->nr;r++)if(s->t[r]<c->len[r]){
  int label=rowval(c,r,s->t[r]),exists=0;for(int a=0;a<nd;a++)if(labels[a]==label)exists=1;
  if(exists)continue;labels[nd]=label;sizes[nd]=0;
  for(int origin=0;origin<c->p;origin++)if(s->label[origin]<0){
   int ok=1;
   for(int rr=0;rr<c->nr;rr++)if(s->t[rr]<c->len[rr]&&rowval(c,rr,s->t[rr])==label){
    int h=(s->pos[rr][origin]+s->t[rr]*c->s)%c->p;if(h>=c->k){ok=0;break;}
   }
   if(ok&&(!c->prune||permitted(c,s,label,origin)))domains[nd][sizes[nd]++]=origin;
  }
  if(!sizes[nd]){c->failures++;return;}nd++;
 }
 int match[P];for(int q=0;q<c->p;q++)match[q]=-1;
 for(int a=0;a<nd;a++){unsigned char visited[P]={0};if(!augment(a,nd,domains,sizes,match,visited)){c->failures++;return;}}
 int chosen=0;for(int a=1;a<nd;a++)if(sizes[a]<sizes[chosen]||(sizes[a]==sizes[chosen]&&labels[a]<labels[chosen]))chosen=a;
 int label=labels[chosen];
 for(int j=0;j<sizes[chosen];j++){
  if(depth==0&&j%c->jobs!=c->job)continue;
  State child=*s;int origin=domains[chosen][j];child.origin[label]=origin;child.label[origin]=label;
  dfs(c,&child,depth+1);
  if(c->capped||(!c->enumerate&&atomic_load(c->stop)))return;
 }
}
__declspec(dllexport) int solve(int p,int d,int shift,int k,int nr,int*lengths,int*rows,
 double seconds,uint64_t cap,int job,int jobs,int enumerate,int prune,_Atomic int*stop,
 unsigned char*mask,int*first,uint64_t*stats,const char*dump){
 if(p>P||nr>R||p<2||k<1||k>p)return -1;
 Ctx c={0};c.p=p;c.d=d;c.s=shift;c.k=k;c.nr=nr;c.rows=rows;c.seconds=seconds;c.cap=cap;
 c.job=job;c.jobs=jobs;c.enumerate=enumerate;c.prune=prune;c.stop=stop;c.mask=mask;c.first=first;c.start=clock();
 for(int r=0;r<nr;r++){c.offset[r]=c.T;c.len[r]=lengths[r];c.T+=lengths[r]+1;}
 build(&c);if(!c.suffix)return -2;
 if(dump){FILE*f=fopen(dump,"wb");if(!f){free(c.suffix);return -3;}fwrite(c.suffix,1,(size_t)p*c.T*p,f);fclose(f);}
 State s={0};for(int label=0;label<p;label++)s.label[label]=s.origin[label]=-1;
 for(int r=0;r<nr;r++)for(int q=0;q<p;q++)s.deck[r][q]=s.pos[r][q]=q;
 dfs(&c,&s,0);stats[0]=c.nodes;stats[1]=c.failures;stats[2]=c.forced;stats[3]=c.found;
 free(c.suffix);
 return c.found?1:c.capped?2:c.halted?3:0;
}
