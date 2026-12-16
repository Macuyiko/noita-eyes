#include "window_root_recovery.c"
__declspec(dllexport) void target(int first,int *lengths,int64_t *counts,int *saved,int capacity){
    memcpy(lens,lengths,sizeof(lens));
    for(int b=first+1;b<81;b++)for(int c=b+1;c<82;c++)for(int d=c+1;d<83;d++){
        int m[3][3]={{b,c,d},{c,b,d},{d,b,c}};
        for(int k=0;k<3;k++){
            ga=first;gb=m[k][0];gc=m[k][1];gd=m[k][2];ab=one(ga)|one(gb);cd=one(gc)|one(gd);
            Bits bad=blocked(ga,gb)|blocked(gc,gd);
            for(int small=0;small<=1;small++){
                int64_t *hist=counts+small*4;
                special=window(small);ordinary=head^special;
                if(bad&special){hist[0]++;continue;}
                CSP state;int n=0;
                for(;n<83;n++){
                    int x=n==0?60:n<=60?n-1:n;
                    state.roots[x]=domain(x,ga,gb,gc,gd,special);
                    if(!state.roots[x])break;
                }
                if(n<83 || !matching(state.roots)){hist[1]++;continue;}
                memset(state.gate,3,sizeof(state.gate));
                if(!propagate(&state)){hist[2]++;continue;}
                int64_t index=counts[3]+counts[7];
                if(index<capacity){
                    int *key=saved+index*5;
                    key[0]=ga;key[1]=gb;key[2]=gc;key[3]=gd;key[4]=small;
                }
                hist[3]++;
            }
        }
    }
}
