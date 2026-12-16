#include <stdint.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>

static uint32_t random_word(uint64_t *state) {
    *state ^= *state >> 12;
    *state ^= *state << 25;
    *state ^= *state >> 27;
    return (uint32_t)((*state * UINT64_C(2685821657736338717)) >> 32);
}

static void change_bad(int v, int conflicted, int *bad, int *pos, int *count) {
    if (conflicted && pos[v] < 0) {
        pos[v] = *count;
        bad[(*count)++] = v;
    } else if (!conflicted && pos[v] >= 0) {
        int index = pos[v];
        int last = bad[--(*count)];
        bad[index] = last;
        pos[last] = index;
        pos[v] = -1;
    }
}

__declspec(dllexport) int color_search(
    int n, int k, const int *offsets, const int *edges, const int *pins,
    uint64_t seed, int budget, int seconds, int *best_colors, int *record
) {
    int *colors = malloc((size_t)n * sizeof(int));
    int *order = malloc((size_t)n * sizeof(int));
    int *bad = malloc((size_t)n * sizeof(int));
    int *pos = malloc((size_t)n * sizeof(int));
    int *tabu = malloc((size_t)n*k * sizeof(int));
    uint16_t *delta = malloc((size_t)n*k * sizeof(uint16_t));
    if (!colors || !order || !bad || !pos || !tabu || !delta) abort();
    int best = offsets[n] / 2 + 1;
    int best_at = 0, steps = 0, restarts = 0, checks = 0;
    time_t limit = time(NULL) + seconds;
    while (steps < budget && best > 0 && time(NULL) < limit) {
        memset(delta, 0, (size_t)n*k * sizeof(uint16_t));
        memset(tabu, 0, (size_t)n*k * sizeof(int));
        int variable_count = 0, total = 0, bad_count = 0;
        for (int v = 0; v < n; ++v) {
            colors[v] = pins[v];
            pos[v] = -1;
            if (pins[v] < 0) order[variable_count++] = v;
        }
        for (int v = 0; v < n; ++v) {
            if (pins[v] < 0) continue;
            for (int p = offsets[v]; p < offsets[v+1]; ++p) {
                int u = edges[p];
                ++delta[u*k+pins[v]];
                if (u < v && pins[u] == pins[v]) ++total;
            }
        }
        for (int i = variable_count-1; i > 0; --i) {
            int j = random_word(&seed) % (i+1);
            int swap = order[j];
            order[j] = order[i];
            order[i] = swap;
        }
        for (int i = 0; i < variable_count; ++i) {
            int v = order[i];
            int best_c = 0, count = 1;
            for (int c = 1; c < k; ++c) {
                if (delta[v*k+c] < delta[v*k+best_c]) {
                    best_c = c;
                    count = 1;
                } else if (delta[v*k+c] == delta[v*k+best_c] && random_word(&seed) % ++count == 0) {
                    best_c = c;
                }
            }
            colors[v] = best_c;
            total += delta[v*k+best_c];
            for (int p = offsets[v]; p < offsets[v+1]; ++p)
                ++delta[edges[p]*k+best_c];
        }
        for (int i = 0; i < variable_count; ++i) {
            int v = order[i];
            change_bad(v, delta[v*k+colors[v]] != 0, bad, pos, &bad_count);
        }
        if (total < best) {
            best = total;
            best_at = steps;
            memcpy(best_colors, colors, (size_t)n * sizeof(int));
        }
        int run_best = total, improved = steps;
        ++restarts;
        while (bad_count > 0 && total > 0 && steps < budget && steps-improved < 8192) {
            if ((steps & 1023) == 0) {
                if (time(NULL) >= limit) break;
                int recomputed = 0, movable_bad = 0;
                for (int v = 0; v < n; ++v) {
                    int same = 0;
                    for (int p = offsets[v]; p < offsets[v+1]; ++p)
                        same += colors[edges[p]] == colors[v];
                    if (same != delta[v*k+colors[v]]) abort();
                    if (pins[v] < 0) {
                        if ((same > 0) != (pos[v] >= 0)) abort();
                        movable_bad += same > 0;
                    }
                    recomputed += same;
                }
                if (recomputed != 2*total || movable_bad != bad_count) abort();
                ++checks;
            }
            int selected = -1, next_color = -1, best_delta = n+1, count = 0;
            int candidates = bad_count < 24 ? bad_count : 24;
            for (int i = 0; i < candidates; ++i) {
                int v = bad[bad_count <= 24 ? i : random_word(&seed) % bad_count];
                int old = colors[v];
                for (int c = 0; c < k; ++c) {
                    if (c == old) continue;
                    int change = (int)delta[v*k+c] - delta[v*k+old];
                    if (tabu[v*k+c] > steps && total+change >= best) continue;
                    if (change < best_delta) {
                        selected = v;
                        next_color = c;
                        best_delta = change;
                        count = 1;
                    } else if (change == best_delta && random_word(&seed) % ++count == 0) {
                        selected = v;
                        next_color = c;
                    }
                }
            }
            if (selected < 0) break;
            int old = colors[selected];
            tabu[selected*k+old] = steps + 8 + total/3 + random_word(&seed)%11;
            colors[selected] = next_color;
            total += best_delta;
            for (int p = offsets[selected]; p < offsets[selected+1]; ++p) {
                int u = edges[p];
                --delta[u*k+old];
                ++delta[u*k+next_color];
                if (pins[u] < 0) change_bad(u, delta[u*k+colors[u]] != 0, bad, pos, &bad_count);
            }
            change_bad(selected, delta[selected*k+next_color] != 0, bad, pos, &bad_count);
            ++steps;
            if (total < run_best) {
                run_best = total;
                improved = steps;
            }
            if (total < best) {
                best = total;
                best_at = steps;
                memcpy(best_colors, colors, (size_t)n * sizeof(int));
            }
        }
        if (variable_count == 0 || bad_count == 0) break;
    }
    record[0] = steps;
    record[1] = best_at;
    record[2] = restarts;
    record[3] = checks;
    free(colors); free(order); free(bad); free(pos); free(tabu); free(delta);
    return best;
}
