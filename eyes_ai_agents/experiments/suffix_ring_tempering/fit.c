#include <stdint.h>
#include <string.h>
#include <math.h>

#define N 83
#define M 93

static uint64_t next(uint64_t *seed) {
    uint64_t x=*seed;
    x^=x>>12; x^=x<<25; x^=x>>27;
    *seed=x;
    return x*UINT64_C(2685821657736338717);
}
static int arc(int x) {
    return x<0 ? x+N : x;
}
static int jump(const int *word, const int *rank) {
    int left=rank[word[0]], omitted=rank[word[1]], right=rank[word[2]];
    int amount=arc(right-left);
    int deletion=arc(omitted-left);
    return amount-(deletion>0 && deletion<amount);
}
static int term(const int *pair, const int *rank) {
    int diff=jump(pair,rank)-jump(pair+3,rank);
    if (diff>41) diff-=N;
    if (diff< -41) diff+=N;
    return diff*diff;
}

__declspec(dllexport) int score(const int *rows,const int *ring) {
    int rank[N], total=0;
    for (int i=0;i<N;i++) rank[ring[i]]=i;
    for (int i=0;i<M;i++) total+=term(rows+6*i,rank);
    return total;
}

__declspec(dllexport) int batch(const int *rows,int *ring,double temperature,
    int attempts,uint64_t *seed,int *best,int *best_cost,int *counts) {
    int rank[N], costs[M], degree[N]={0}, incident[N][M];
    int total=0;
    for (int i=0;i<N;i++) rank[ring[i]]=i;
    for (int i=0;i<M;i++) {
        costs[i]=term(rows+6*i,rank);
        total+=costs[i];
        for (int j=0;j<6;j++) {
            int label=rows[6*i+j], first=1;
            for (int k=0;k<j;k++) if(rows[i*6+k]==label) first=0;
            if (first) incident[label][degree[label]++]=i;
        }
    }
    *best_cost=total;
    memcpy(best,ring,sizeof(int)*N);
    memset(counts,0,5*sizeof(int));
    int stamp[M]={0};
    for (int k=1;k<=attempts && *best_cost;k++) {
        int slots[8], old[8], n, direction=1;
        if (next(seed)%5) {
            n=2;
            slots[0]=(int)(next(seed)%N);
            slots[1]=(int)(next(seed)%(N-1));
            slots[1]+=slots[1]>=slots[0];
        } else {
            n=2+(int)(next(seed)%7);
            int start=(int)(next(seed)%N);
            direction=next(seed)&1 ? 1 : n-1;
            for (int i=0;i<n;i++) slots[i]=(start+i)%N;
        }
        for (int i=0;i<n;i++) old[i]=ring[slots[i]];
        for (int i=0;i<n;i++) {
            int label=old[i], slot=slots[(i+direction)%n];
            ring[slot]=label;
            rank[label]=slot;
        }
        int affected[M], updated[M], count=0, delta=0;
        for (int i=0;i<n;i++) {
            int label=old[i];
            for (int j=0;j<degree[label];j++) {
                int e=incident[label][j];
                if (stamp[e]==k) continue;
                stamp[e]=k;
                affected[count]=e;
                updated[count]=term(rows+6*e,rank);
                delta+=updated[count++]-costs[e];
            }
        }
        counts[0]++;
        if (delta<=0 || (((next(seed)>>11)+0.5)*0x1.0p-53)<exp(-delta/temperature)) {
            counts[1]++;
            counts[delta>0 ? 2 : delta<0 ? 3 : 4]++;
            total+=delta;
            for (int i=0;i<count;i++) costs[affected[i]]=updated[i];
            if (total<*best_cost) {
                *best_cost=total;
                memcpy(best,ring,sizeof(int)*N);
            }
        } else {
            for (int i=0;i<n;i++) {
                ring[slots[i]]=old[i];
                rank[old[i]]=slots[i];
            }
        }
    }
    if (score(rows,ring)!=total || score(rows,best)!=*best_cost) return -1;
    return total;
}
