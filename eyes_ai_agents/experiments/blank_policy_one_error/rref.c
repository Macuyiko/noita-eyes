#include <stdint.h>
#include <string.h>

// RREF plus combinations of original rows; fixed84 coordinate columns.
__declspec(dllexport) int reduce(int p,int n,int drop,const int *input,
 uint8_t *basis,uint8_t *coeff,int *pivots){
    if((p!=2&&p!=3)||n<1||n>128||drop>=n||drop==0)return -1;
    uint8_t a[128][212];memset(a,0,sizeof(a));int rows=0,width=84+n;
    for(int r=0;r<n;r++){
        if(r==drop)continue;
        for(int c=0;c<84;c++){int v=input[r*84+c]%p;if(v<0)v+=p;a[rows][c]=(uint8_t)v;}
        a[rows][84+r]=1;rows++;
    }
    int rank=0;
    for(int col=0;col<84&&rank<rows;col++){
        int pivot=rank;while(pivot<rows&&!a[pivot][col])pivot++;
        if(pivot==rows)continue;
        if(pivot!=rank)for(int j=0;j<width;j++){uint8_t x=a[pivot][j];a[pivot][j]=a[rank][j];a[rank][j]=x;}
        int inverse=a[rank][col]==1?1:2;
        for(int j=0;j<width;j++)a[rank][j]=(uint8_t)((a[rank][j]*inverse)%p);
        for(int r=0;r<rows;r++){
            if(r==rank||!a[r][col])continue;int scale=a[r][col];
            for(int j=0;j<width;j++)a[r][j]=(uint8_t)((a[r][j]+p*p-scale*a[rank][j])%p);
        }
        pivots[rank]=col;rank++;
    }
    for(int r=0;r<rank;r++){memcpy(basis+r*84,a[r],84);memcpy(coeff+r*n,a[r]+84,n);}
    return rank;
}
