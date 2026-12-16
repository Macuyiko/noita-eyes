#include <math.h>
#include <stdint.h>
#include <string.h>

#define LABELS 83
#define TERMS 1009

static uint64_t next(uint64_t *seed) {
    uint64_t x = *seed;
    x ^= x >> 12;
    x ^= x << 25;
    x ^= x >> 27;
    *seed = x;
    return x * UINT64_C(2685821657736338717);
}

static int modulo(int x) {
    return x < 0 ? x + LABELS : x;
}

static int bad(const int *word, const int *rank, const int *codes) {
    int a = rank[word[0]], b = rank[word[1]], c = rank[word[2]];
    int direct = modulo(c - a), first = modulo(b - a);
    return !codes[direct] && !(first == modulo(c - b) && codes[first]);
}

__declspec(dllexport) int score(const int *words, const int *ring, const int *codes) {
    int rank[LABELS], total = 0;
    for (int i = 0; i < LABELS; ++i)
        rank[ring[i]] = i;
    for (int i = 0; i < TERMS; ++i)
        total += bad(words + 3 * i, rank, codes);
    return total;
}

__declspec(dllexport) int batch(const int *words, int *ring, const int *codes,
    double temperature, int attempts, uint64_t *seed, int *best,
    int *best_cost, int *counts) {
    int rank[LABELS], costs[TERMS], degree[LABELS] = {0}, edges[LABELS][TERMS];
    for (int i = 0; i < LABELS; ++i)
        rank[ring[i]] = i;
    int total = 0;
    for (int i = 0; i < TERMS; ++i) {
        const int *word = words + 3 * i;
        costs[i] = bad(word, rank, codes);
        total += costs[i];
        edges[word[0]][degree[word[0]]++] = i;
        edges[word[1]][degree[word[1]]++] = i;
        if (word[2] != word[0])
            edges[word[2]][degree[word[2]]++] = i;
    }
    int stamp[TERMS] = {0};
    *best_cost = total;
    memcpy(best, ring, sizeof(int) * LABELS);
    counts[0] = counts[1] = 0;
    for (int iteration = 1; iteration <= attempts && *best_cost; ++iteration) {
        int n = next(seed) % 10 ? 2 : 3;
        int slots[3], labels[3], direction = n == 3 && (next(seed) & 1) ? 2 : 1;
        for (int i = 0; i < n; ++i) {
            int position, overlap;
            do {
                overlap = 0;
                position = 2 + (int)(next(seed) % (LABELS - 2));
                for (int j = 0; j < i; ++j)
                    overlap |= slots[j] == position;
            } while (overlap);
            slots[i] = position;
            labels[i] = ring[position];
        }
        for (int i = 0; i < n; ++i) {
            int destination = slots[(i + direction) % n];
            ring[destination] = labels[i];
            rank[labels[i]] = destination;
        }
        int updated[TERMS], affected[TERMS], changes = 0, delta = 0;
        for (int i = 0; i < n; ++i) {
            int label = labels[i];
            for (int j = 0; j < degree[label]; ++j) {
                int e = edges[label][j];
                if (stamp[e] == iteration)
                    continue;
                stamp[e] = iteration;
                affected[changes] = e;
                updated[changes] = bad(words + 3 * e, rank, codes);
                delta += updated[changes++] - costs[e];
            }
        }
        ++counts[0];
        if (delta <= 0 || ((next(seed) >> 11) + 0.5) * 0x1.0p-53 < exp(-delta / temperature)) {
            ++counts[1];
            total += delta;
            for (int i = 0; i < changes; ++i)
                costs[affected[i]] = updated[i];
            if (total < *best_cost) {
                *best_cost = total;
                memcpy(best, ring, sizeof(int) * LABELS);
            }
        } else {
            for (int i = 0; i < n; ++i) {
                ring[slots[i]] = labels[i];
                rank[labels[i]] = slots[i];
            }
        }
    }
    return score(words, ring, codes) == total && score(words, best, codes) == *best_cost ? total : -1;
}
