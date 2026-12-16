#include <stdint.h>
#include <stdlib.h>
#include <string.h>

typedef unsigned __int128 Mask;
static Mask load(const uint64_t *v, int i) {
    return (Mask)v[2*i] | ((Mask)v[2*i+1] << 64);
}
static void store(uint64_t *v, int i, Mask m) {
    v[2*i] = (uint64_t)m;
    v[2*i+1] = (uint64_t)(m >> 64);
}
static Mask rotate(Mask m, int s, int n) {
    return ((m << s) | (m >> (n-s))) & (((Mask)1 << n)-1);
}
static Mask exchange(Mask m, int h, int d, int n) {
    Mask a = (Mask)1 << h, b = (Mask)1 << ((h+d)%n);
    return ((m&a) != 0) != ((m&b) != 0) ? m ^ (a|b) : m;
}

__declspec(dllexport) int card_paths(int n, int d, int s, int length,
    const int *caps, const int *emit, const uint64_t *positions,
    const uint64_t *pairs, uint64_t *supported, uint64_t *root) {
    Mask *forward = calloc((size_t)n*length, sizeof(Mask));
    if (!forward) return 0;
    Mask before[83] = {0}, next[83] = {0};
    Mask initial = load(positions, 0);
    for (int h=0; h<caps[0]; ++h) before[h] = initial;
    for (int t=0; t<length; ++t) {
        Mask *row = forward+t*n;
        int cap = caps[t];
        Mask pos = load(positions, t), post = load(positions, t+1);
        memset(next, 0, sizeof(next));
        for (int h=0; h<cap; ++h) {
            Mask flag = (Mask)1 << h;
            Mask m = before[h] & pos & (emit[t] ? flag : ~flag);
            row[h] = rotate(exchange(m,h,d,n),s,n) & post;
            if (!row[h] || t+1 == length) continue;
            Mask choices = load(pairs, t*n+h);
            for (int k=0; k<caps[t+1]; ++k) {
                if ((choices >> k) & 1) next[k] |= row[h];
            }
        }
        memcpy(before, next, sizeof(before));
    }
    Mask root_union=0;
    memset(next, 0, sizeof(next));
    for (int t=length-1; t>=0; --t) {
        Mask post = load(positions,t+1);
        Mask pos = load(positions,t);
        for (int h=0; h<caps[t]; ++h) {
            Mask reachable = 0, good = 0;
            if (t+1 == length) {
                reachable = post;
            } else {
                Mask choices = load(pairs,t*n+h);
                Mask f = forward[t*n+h];
                for (int k=0; k<caps[t+1]; ++k) {
                    if ((choices >> k) & 1) {
                        reachable |= next[k];
                        if (f & next[k]) good |= (Mask)1 << k;
                    }
                }
                store(supported,t*n+h,good);
            }
            Mask flag = (Mask)1 << h;
            before[h] = exchange(rotate(reachable, n-s, n),h,d,n)
                & pos & (emit[t] ? flag : ~flag);
            if (t==0) root_union |= before[h];
        }
        memcpy(next,before,sizeof(next));
    }
    store(root,0,root_union);
    free(forward);
    return 1;
}
