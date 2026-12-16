#include <cstdio>
#include <cassert>
#include <cstdlib>
#include <vector>
#include <array>
using namespace std;
using mask=unsigned __int128;
inline int m(int x){return x<0?x+83:x>=83?x-83:x;}
bool ok(int*p){
 int q[83];for(int i=0;i<83;i++)q[p[i]]=i;
 #include "packet_components.inc"
}
int main(){
 int p[83];while(scanf("%d",p)==1){for(int i=1;i<83;i++)assert(scanf("%d",&p[i])==1);assert(ok(p));}
 FILE*fp=fopen("experiments/packet_core.json","rb");assert(fp);
 char s[200];assert(fgets(s,200,fp));assert(strstr(s,"\"survivors\": [["));
 fseek(fp,0,SEEK_SET);
 int b;do{b=getc(fp);}while(b!='[');do{b=getc(fp);}while(b!=']');
 vector<array<unsigned char,83>> data;
 data.reserve(8401251);
 for(int i=0;i<8401251;i++){
   array<unsigned char,83> d;
   mask u=0;
   for(int j=0;j<83;j++){
     do{b=getc(fp);assert(b!=EOF);}while(b<'0'||b>'9');
     int x=b-'0';while((b=getc(fp))>='0'&&b<='9')x=10*x+b-'0';
     assert(x<83 && !(u>>x&1));u|=mask(1)<<x;d[j]=x;
   }
   data.push_back(d);
 }
 assert(getc(fp)==']');fclose(fp);
 #pragma omp parallel for schedule(dynamic,512) num_threads(10)
 for(int i=0;i<(int)data.size();i++){
    int a[83];for(int j=0;j<83;j++)a[j]=data[i][j];
    if(ok(a)){
      #pragma omp critical
      {for(int j:a)printf("%d ",j);puts("");}
    }
 }
}
