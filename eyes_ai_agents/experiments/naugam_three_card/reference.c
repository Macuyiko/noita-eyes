#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>

/* Independent transition construction: enumerate literal heads, swap each
   tracked coordinate, rotate; never use the producer's category formulas. */
__declspec(dllexport) long long check(int p,int d,int s,int k,int *labels,
    int *flat,int *lengths,int nr,const char *path,unsigned char *root,double budget){
    int n=p*p*p, bytes=(n+7)/8;
    int *wild=malloc((size_t)n*4*sizeof(int)),*tr=malloc((size_t)n*3*sizeof(int));
    unsigned char *count=calloc(n,1),*valid=calloc(n,1),*a=calloc(n,1),*b=calloc(n,1),*packed=malloc(bytes);
    FILE *f=fopen(path,"rb");long long checked=0,answer=-1;
    clock_t start=clock();
    if(!wild||!tr||!count||!valid||!a||!b||!packed||!f)goto end;
    for(int q=0;q<n*3;q++)tr[q]=-1;
    for(int x=0;x<p;x++)for(int y=0;y<p;y++)for(int z=0;z<p;z++){
        int q=(x*p+y)*p+z,v[3]={x,y,z};if(x==y||x==z||y==z)continue;
        valid[q]=root[q]=1;
        for(int h=0;h<k;h++){
            int w[3],j=-1,partner=(h+d)%p;
            for(int r=0;r<3;r++){
                if(v[r]==h)j=r;
                int t=v[r];if(t==h)t=partner;else if(t==partner)t=h;
                w[r]=(t+s)%p;
            }
            int dest=(w[0]*p+w[1])*p+w[2];
            if(j>=0)tr[q*3+j]=dest;
            else{
                int found=0;for(int r=0;r<count[q];r++)if(wild[q*4+r]==dest)found=1;
                if(!found){if(count[q]>=4){answer=-2;goto end;}wild[q*4+count[q]++]=dest;}
            }
        }
    }
    int offset=0;
    for(int row=0;row<nr;row++){
        memcpy(a,valid,n);
        for(int t=lengths[row]-1;t>=0;t--){
            if((double)(clock()-start)/CLOCKS_PER_SEC>budget){answer=-3;goto end;}
            int c=flat[offset+t],j=-1;for(int r=0;r<3;r++)if(c==labels[r])j=r;
            memset(b,0,n);
            for(int q=0;q<n;q++)if(valid[q]){
                if(j>=0){int dest=tr[q*3+j];b[q]=dest>=0?a[dest]:0;}
                else for(int r=0;r<count[q];r++)if(a[wild[q*4+r]]){b[q]=1;break;}
            }
            if(fread(packed,1,bytes,f)!=(size_t)bytes){answer=-4;goto end;}
            for(int q=0;q<n;q++)if(b[q]!=((packed[q/8]>>(q%8))&1)){answer=-5;goto end;}
            if(n%8&&(packed[bytes-1]>>(n%8))){answer=-6;goto end;}
            unsigned char *tmp=a;a=b;b=tmp;checked++;
        }
        for(int q=0;q<n;q++)root[q]&=a[q];offset+=lengths[row];
    }
    if(fgetc(f)!=EOF){answer=-7;goto end;}
    answer=checked;
end:
    if(f)fclose(f);free(wild);free(tr);free(count);free(valid);free(a);free(b);free(packed);return answer;
}
