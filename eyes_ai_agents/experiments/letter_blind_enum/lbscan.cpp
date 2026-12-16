// Exact enumeration of letter-blind deck ciphers. See PLAN.md for the model.
//   c = P[p], p in [0,K);  P <- P o A (p != j)  or  P o B (p == j);  new[i] = old[G[i]]
// B is one of X, A o X, X o A for X in the operation table. j is read off the decode.
#include <bits/stdc++.h>
#include <omp.h>
using namespace std;
typedef unsigned char u8;
typedef uint32_t u32;
typedef uint64_t u64;
static const int N = 83;

static int K = 42, EXT = 0, M = 16, LOOK = 8, NT = 0, VARMASK = 7, WORDS = 0, NP = 0, THREADS = 12, MAXD = 0;
static u32 ALLMASK = 0;
static vector<vector<int>> rows;
static vector<int> hdr;
static vector<int> tsym, tdepth;
static vector<u32> tmask;
static vector<vector<int>> tch, byDepth;
static vector<int> rootCh;
static int maxDepth = 0;
static vector<array<u8, N>> opF, opI;
static vector<u64> EqX, VXrot;
static bool haveVX = false;
static FILE *hitFile = nullptr;
static long long hitCap = 2000000;

static inline const u64 *eqp(int x, int y) { return &EqX[((size_t)x * N + y) * WORDS]; }

struct Clock {
    bool rot = false;
    int s = 0, id = 0;
    vector<array<u8, N>> AP, AF;  // AP[n] = A^-n, AF[n] = A^n as slot maps
    void build(const u8 *g) {
        u8 inv[N];
        for (int i = 0; i < N; i++) inv[g[i]] = i;
        AP.assign(MAXD + 1, {});
        AF.assign(MAXD + 1, {});
        for (int i = 0; i < N; i++) AP[0][i] = AF[0][i] = i;
        for (int n = 1; n <= MAXD; n++)
            for (int i = 0; i < N; i++) {
                AP[n][i] = inv[AP[n - 1][i]];
                AF[n][i] = g[AF[n - 1][i]];
            }
    }
};

struct DeckDesc {
    int kind;
    long long a;
    int b, c;
};
struct Root {
    int node, e;
    u32 mask;
};
struct Stats {
    long long decks = 0, deckPass = 0, pairs = 0, hyps = 0, passes = 0, dispatch = 0, verifies = 0, hits = 0;
    int best = -1;
    string bestKey;
};
struct Work {
    vector<u64> R, TQ, VA;
    vector<int> vstamp;
    int stamp = 1;
    vector<u8> slot;
    vector<Root> roots;
    Stats st;
    void init() {
        R.assign(WORDS, 0);
        TQ.assign(WORDS, 0);
        VA.assign((size_t)(M + 2) * N * WORDS, 0);
        vstamp.assign((M + 2) * N, 0);
        slot.assign(tsym.size(), 0);
    }
};

static const u64 *getC(Work &w, const Clock &ck, int p, int x) {
    if (ck.rot && haveVX) return &VXrot[((size_t)x * N + (p * ck.s) % N) * WORDS];
    int idx = p * N + x;
    u64 *dst = &w.VA[(size_t)idx * WORDS];
    if (w.vstamp[idx] != w.stamp) {
        for (int i = 0; i < WORDS; i++) dst[i] = 0;
        for (int k = 0; k < K; k++) {
            const u64 *src = eqp(x, ck.AF[p][k]);
            for (int i = 0; i < WORDS; i++) dst[i] |= src[i];
        }
        w.vstamp[idx] = w.stamp;
    }
    return dst;
}

static inline int binv(const Clock &ck, int var, const u8 *xinv, int x) {
    if (var == 0) return xinv[x];
    if (var == 1) return xinv[ck.AP[1][x]];
    return ck.AP[1][xinv[x]];
}

static string keyString(const u8 *pos0, const Clock &ck, const DeckDesc &dd, int var, int xi, int j) {
    char buf[256];
    snprintf(buf, sizeof buf, "%d %lld %d %d | %d | %d %d %d", dd.kind, dd.a, dd.b, dd.c, ck.id, var, xi, j);
    string s = buf;
    s += " |";
    for (int i = 0; i < N; i++) s += " " + to_string((int)pos0[i]);
    return s;
}

// Literal decode of every panel. var < 0 means no trigger at all.
static bool verify(const u8 *pos0, const Clock &ck, int var, int xi, int j, Work &w, const DeckDesc &dd) {
    w.st.verifies++;
    const u8 *xinv = var >= 0 ? opI[xi].data() : nullptr;
    int total = 0, kused = 0, ntrig = 0;
    u8 bufA[N], bufB[N];
    for (int p = 0; p < NP; p++) {
        const u8 *base = pos0;
        int segn[8], nseg = 0, cur = 0;
        const vector<int> &row = rows[p];
        for (int t = EXT; t < (int)row.size(); t++) {
            int x = base[row[t]];
            for (int i = 0; i < nseg; i++) x = binv(ck, var, xinv, ck.AP[segn[i]][x]);
            int q = ck.AP[cur][x];
            if (q >= K) {
                if (total > w.st.best) {
                    w.st.best = total;
                    w.st.bestKey = keyString(pos0, ck, dd, var, xi, j);
                }
                return false;
            }
            total++;
            if (q + 1 > kused) kused = q + 1;
            if (var >= 0 && q == j) {
                ntrig++;
                segn[nseg++] = cur;
                cur = 0;
                if (nseg == 6) {
                    u8 *nb = (base == bufA) ? bufB : bufA;
                    for (int c = 0; c < N; c++) {
                        int y = base[c];
                        for (int i = 0; i < nseg; i++) y = binv(ck, var, xinv, ck.AP[segn[i]][y]);
                        nb[c] = y;
                    }
                    base = nb;
                    nseg = 0;
                }
            } else
                cur++;
        }
    }
    if (var >= 0 && ntrig == 0) return false;  // same cipher as the trigger-free key
    w.st.hits++;
    #pragma omp critical(hitout)
    {
        if (hitFile && hitCap-- > 0) {
            fprintf(hitFile, "HIT %s | %d %d\n", keyString(pos0, ck, dd, var, xi, j).c_str(), kused, ntrig);
            fflush(hitFile);
        }
    }
    return true;
}

static bool lookahead(int u, int limit, int j, u32 mask, const u8 *pos0, const Clock &ck, vector<Root> &roots) {
    int q = ck.AP[tdepth[u] - EXT][pos0[tsym[u]]];
    if (q >= K) return false;
    if (q == j) {
        roots.push_back({u, tdepth[u] - EXT, mask & tmask[u]});
        return true;
    }
    if (tdepth[u] >= limit) return true;
    for (int v : tch[u])
        if ((tmask[v] & mask) && !lookahead(v, limit, j, mask, pos0, ck, roots)) return false;
    return true;
}

struct Hyp {
    const u8 *pos0;
    const Clock *ck;
    Work *w;
    const DeckDesc *dd;
    int j, var;
    bool alive;
};

// Cells below a second trigger at tree node u (level lvl under root r), i steps after it.
// Returns false as soon as a cell leaves the window. A third trigger ends the cheap check
// on that branch; the literal decode decides.
static bool afterSecond(const Hyp &h, const u8 *xinv, int v, int i, int lvl, const Root &r) {
    const Clock &ck = *h.ck;
    int y = binv(ck, h.var, xinv, ck.AP[r.e][h.pos0[tsym[v]]]);
    int q = ck.AP[i - 1][binv(ck, h.var, xinv, ck.AP[lvl - 1][y])];
    if (q >= K) return false;
    if (q == h.j || i >= 6) return true;
    for (int c : tch[v])
        if ((tmask[c] & r.mask) && !afterSecond(h, xinv, c, i + 1, lvl, r)) return false;
    return true;
}

static void dispatch(Hyp &h, int xi, int u, int lvl, const Root &r) {
    const u8 *xinv = opI[xi].data();
    h.w->st.dispatch++;
    for (int v : tch[u])
        if ((tmask[v] & r.mask) && !afterSecond(h, xinv, v, 1, lvl, r)) return;
    verify(h.pos0, *h.ck, h.var, xi, h.j, *h.w, *h.dd);
}

static void dfsNode(Hyp &h, int u, int lvl, const Root &r) {
    const Clock &ck = *h.ck;
    Work &w = *h.w;
    int x = ck.AP[r.e][h.pos0[tsym[u]]];
    const u64 *C, *Q;
    if (h.var == 0) {
        C = getC(w, ck, lvl - 1, x);
        Q = eqp(x, ck.AF[lvl - 1][h.j]);
    } else if (h.var == 1) {
        int x1 = ck.AP[1][x];
        C = getC(w, ck, lvl - 1, x1);
        Q = eqp(x1, ck.AF[lvl - 1][h.j]);
    } else {
        C = getC(w, ck, lvl, x);
        Q = eqp(x, ck.AF[lvl][h.j]);
    }
    u64 *R = w.R.data(), *TQ = w.TQ.data();
    u64 any = 0, qany = 0;
    for (int i = 0; i < WORDS; i++) {
        u64 r_ = R[i] & C[i];
        u64 q_ = r_ & Q[i];
        r_ &= ~Q[i];
        R[i] = r_;
        TQ[i] = q_;
        any |= r_;
        qany |= q_;
    }
    w.st.passes++;
    if (qany) {
        for (int i = 0; i < WORDS; i++) {
            u64 q_ = TQ[i];
            while (q_) {
                int b = __builtin_ctzll(q_);
                q_ &= q_ - 1;
                dispatch(h, i * 64 + b, u, lvl, r);
            }
        }
    }
    if (!any) {
        h.alive = false;
        return;
    }
    if (lvl < M)
        for (int v : tch[u])
            if (tmask[v] & r.mask) {
                dfsNode(h, v, lvl + 1, r);
                if (!h.alive) return;
            }
}

static void runHyp(const u8 *pos0, const Clock &ck, Work &w, const DeckDesc &dd, int j) {
    w.st.hyps++;
    for (int var = 0; var < 3; var++) {
        if (!((VARMASK >> var) & 1)) continue;
        for (int i = 0; i < WORDS; i++) w.R[i] = ~0ULL;
        if (NT % 64) w.R[WORDS - 1] = (1ULL << (NT % 64)) - 1;
        Hyp h{pos0, &ck, &w, &dd, j, var, true};
        for (size_t ri = 0; ri < w.roots.size() && h.alive; ri++) {
            Root r = w.roots[ri];
            const vector<int> &kids = r.node < 0 ? rootCh : tch[r.node];
            for (int v : kids)
                if (tmask[v] & r.mask) {
                    dfsNode(h, v, 1, r);
                    if (!h.alive) break;
                }
        }
        if (!h.alive) continue;
        for (int i = 0; i < WORDS; i++) {
            u64 q_ = w.R[i];
            while (q_) {
                int b = __builtin_ctzll(q_);
                q_ &= q_ - 1;
                verify(pos0, ck, var, i * 64 + b, j, w, dd);
            }
        }
    }
}

static void scan(const u8 *pos0, const Clock &ck, Work &w, const DeckDesc &dd) {
    w.st.pairs++;
    u64 seen0 = 0, seen1 = 0;
    auto has = [&](int q) -> bool { return q < 64 ? (seen0 >> q) & 1 : (seen1 >> (q - 64)) & 1; };
    auto setb = [&](int q) {
        if (q < 64) seen0 |= 1ULL << q;
        else seen1 |= 1ULL << (q - 64);
    };
    if (!EXT) {
        int hs[32];
        for (int p = 0; p < NP; p++) {
            hs[p] = pos0[hdr[p]];
            if (hs[p] >= K) return;
        }
        for (int p = 0; p < NP; p++) setb(hs[p]);
        for (int p = 0; p < NP; p++) {
            int j = hs[p];
            u32 other = ALLMASK & ~(1u << p);
            w.roots.clear();
            w.roots.push_back({-1, 0, 1u << p});
            bool ok = true;
            for (int u : rootCh)
                if ((tmask[u] & other) && !lookahead(u, LOOK, j, other, pos0, ck, w.roots)) {
                    ok = false;
                    break;
                }
            if (ok) runHyp(pos0, ck, w, dd, j);
        }
    }
    for (int t = 1; t <= maxDepth; t++) {
        int e = t - EXT;
        const vector<int> &nodes = byDepth[t];
        for (int u : nodes) {
            int q = ck.AP[e][pos0[tsym[u]]];
            if (q >= K) return;
            w.slot[u] = q;
        }
        int cand[64], nc = 0;
        for (int u : nodes) {
            int q = w.slot[u];
            if (has(q)) continue;
            bool dup = false;
            for (int i = 0; i < nc; i++) dup |= cand[i] == q;
            if (!dup && nc < 64) cand[nc++] = q;
        }
        for (int ci = 0; ci < nc; ci++) {
            int j = cand[ci];
            w.roots.clear();
            bool ok = true;
            for (int u : nodes) {
                if (w.slot[u] == j) {
                    w.roots.push_back({u, e, tmask[u]});
                } else {
                    for (int v : tch[u])
                        if (!lookahead(v, t + LOOK, j, ALLMASK, pos0, ck, w.roots)) {
                            ok = false;
                            break;
                        }
                }
                if (!ok) break;
            }
            if (ok) runHyp(pos0, ck, w, dd, j);
        }
        for (int u : nodes) setb(w.slot[u]);
    }
    verify(pos0, ck, -1, -1, -1, w, dd);
}

// ---------------------------------------------------------------- deck generators
struct Rng {
    int kind;  // 0 Park-Miller, 1 MSVC, 2 ANSI, 3 MT
    u64 st;
    u32 mt[624];
    int mti;
    inline u32 lcg15() {
        if (kind == 1) st = (u32)(st * 214013u + 2531011u);
        else st = (u32)(st * 1103515245u + 12345u);
        return (u32)((st >> 16) & 0x7fff);
    }
    inline double pm() {
        st = st * 16807ULL % 2147483647ULL;
        return (double)st * 4.656612875e-10;
    }
    void mtInit(u32 s) {
        mt[0] = s;
        for (int i = 1; i < 624; i++) mt[i] = 1812433253u * (mt[i - 1] ^ (mt[i - 1] >> 30)) + i;
        mti = 624;
    }
    void mtInitArray1(u32 key) {  // Python random.seed(int) for 0 <= int < 2^32
        mtInit(19650218u);
        int i = 1;
        for (int k = 624; k; k--) {
            mt[i] = (mt[i] ^ ((mt[i - 1] ^ (mt[i - 1] >> 30)) * 1664525u)) + key + 0;
            i++;
            if (i >= 624) {
                mt[0] = mt[623];
                i = 1;
            }
        }
        for (int k = 623; k; k--) {
            mt[i] = (mt[i] ^ ((mt[i - 1] ^ (mt[i - 1] >> 30)) * 1566083941u)) - i;
            i++;
            if (i >= 624) {
                mt[0] = mt[623];
                i = 1;
            }
        }
        mt[0] = 0x80000000u;
        mti = 624;
    }
    u32 mtNext() {
        if (mti >= 624) {
            for (int k = 0; k < 624; k++) {
                u32 y = (mt[k] & 0x80000000u) | (mt[(k + 1) % 624] & 0x7fffffffu);
                mt[k] = mt[(k + 397) % 624] ^ (y >> 1) ^ ((y & 1) ? 0x9908b0dfu : 0u);
            }
            mti = 0;
        }
        u32 y = mt[mti++];
        y ^= y >> 11;
        y ^= (y << 7) & 0x9d2c5680u;
        y ^= (y << 15) & 0xefc60000u;
        y ^= y >> 18;
        return y;
    }
};

// draw an integer in [0, n) with the method named by `how`
static inline int drawN(Rng &g, int n, char how) {
    switch (how) {
        case 'f': return (int)(n * g.pm());                 // (int)((hi-lo+1)*Next())
        case 'r': return (int)((n - 1) * g.pm() + 0.5);     // pre-2014 rounding form
        case 'm': return g.kind == 3 ? (int)(g.mtNext() % (u32)n) : (int)(g.lcg15() % (u32)n);
        case 'j': {                                          // MSVC _Rng_from_urng, 15-bit source (from memory)
            for (;;) {
                u32 ret = g.lcg15(), mask = 32767u;
                if (ret / n < mask / n || mask % n == (u32)(n - 1)) return ret % n;
            }
        }
        case '3': {                                          // Python 3 _randbelow
            int k = 32 - __builtin_clz((u32)n);
            u32 r = g.mtNext() >> (32 - k);
            while (r >= (u32)n) r = g.mtNext() >> (32 - k);
            return (int)r;
        }
        case '2': {                                          // int(random() * n)
            u32 a = g.mtNext() >> 5, b = g.mtNext() >> 6;
            double u = (a * 67108864.0 + b) * (1.0 / 9007199254740992.0);
            return (int)(u * n);
        }
    }
    return 0;
}

// shape: d downward, u upward, i inside-out (MSVC random_shuffle order), n naive
static void shuffleOnce(Rng &g, u8 *a, char shape, char how) {
    if (shape == 'd') {
        for (int i = N - 1; i >= 1; i--) swap(a[i], a[drawN(g, i + 1, how)]);
    } else if (shape == 'u') {
        for (int i = 0; i < N - 1; i++) swap(a[i], a[i + drawN(g, N - i, how)]);
    } else if (shape == 'i') {
        for (int i = 1; i < N; i++) swap(a[i], a[drawN(g, i + 1, how)]);
    } else {
        for (int i = 0; i < N; i++) swap(a[i], a[drawN(g, N, how)]);
    }
}

struct Variant {
    char shape, how;
    int times;
};
static vector<Variant> variants;
static int genKind = 0, ORIENT = 4;

static void makeSigma(u64 seed, const Variant &v, u8 *a) {
    Rng g;
    g.kind = genKind;
    g.st = seed;
    if (genKind == 3) {
        if (v.how == '3' || v.how == '2') g.mtInitArray1((u32)seed);
        else g.mtInit((u32)seed);
    }
    for (int i = 0; i < N; i++) a[i] = i;
    for (int t = 0; t < v.times; t++) shuffleOnce(g, a, v.shape, v.how);
}

static inline void orient(const u8 *sig, int o, u8 *pos0) {
    switch (o) {
        case 0: for (int i = 0; i < N; i++) pos0[sig[i]] = i; break;
        case 1: for (int i = 0; i < N; i++) pos0[sig[i]] = N - 1 - i; break;
        case 2: for (int c = 0; c < N; c++) pos0[c] = sig[c]; break;
        default: for (int c = 0; c < N; c++) pos0[c] = N - 1 - sig[c]; break;
    }
}

// ---------------------------------------------------------------- setup
static map<string, string> args;
static string arg(const string &k, const string &d) { return args.count(k) ? args[k] : d; }
static long long argi(const string &k, long long d) { return args.count(k) ? atoll(args[k].c_str()) : d; }

static vector<u8> readFile(const string &path) {
    FILE *f = fopen(path.c_str(), "rb");
    if (!f) { fprintf(stderr, "cannot open %s\n", path.c_str()); exit(2); }
    vector<u8> out;
    u8 buf[65536];
    size_t n;
    while ((n = fread(buf, 1, sizeof buf, f)) > 0) out.insert(out.end(), buf, buf + n);
    fclose(f);
    return out;
}

static void loadCorpus(const string &path) {
    ifstream in(path);
    int n;
    while (in >> n) {
        vector<int> row(n);
        for (int &v : row) in >> v;
        rows.push_back(row);
    }
    NP = rows.size();
    ALLMASK = (NP == 32) ? ~0u : ((1u << NP) - 1);
    size_t longest = 0;
    for (auto &r : rows) {
        hdr.push_back(r[0]);
        longest = max(longest, r.size());
    }
    MAXD = longest + 2;
    byDepth.assign(longest + 1, {});
    for (int p = 0; p < NP; p++) {
        int cur = -1;
        for (int t = 1; t < (int)rows[p].size(); t++) {
            const vector<int> &kids = cur < 0 ? rootCh : tch[cur];
            int found = -1;
            for (int v : kids)
                if (tsym[v] == rows[p][t]) found = v;
            if (found < 0) {
                found = tsym.size();
                tsym.push_back(rows[p][t]);
                tdepth.push_back(t);
                tmask.push_back(0);
                tch.push_back({});
                (cur < 0 ? rootCh : tch[cur]).push_back(found);
                byDepth[t].push_back(found);
            }
            tmask[found] |= 1u << p;
            cur = found;
        }
    }
    maxDepth = longest - 1;
}

static void buildTables(bool rotTable) {
    WORDS = (NT + 63) / 64;
    EqX.assign((size_t)N * N * WORDS, 0);
    for (int xi = 0; xi < NT; xi++)
        for (int x = 0; x < N; x++) EqX[((size_t)x * N + opI[xi][x]) * WORDS + xi / 64] |= 1ULL << (xi % 64);
    if (rotTable) {
        VXrot.assign((size_t)N * N * WORDS, 0);
        #pragma omp parallel for schedule(dynamic)
        for (int x = 0; x < N; x++)
            for (int o = 0; o < N; o++) {
                u64 *dst = &VXrot[((size_t)x * N + o) * WORDS];
                for (int k = 0; k < K; k++) {
                    const u64 *src = eqp(x, (o + k) % N);
                    for (int i = 0; i < WORDS; i++) dst[i] |= src[i];
                }
            }
        haveVX = true;
    }
}

static void addStats(Stats &a, const Stats &b) {
    a.decks += b.decks; a.deckPass += b.deckPass; a.pairs += b.pairs; a.hyps += b.hyps;
    a.passes += b.passes; a.dispatch += b.dispatch; a.verifies += b.verifies; a.hits += b.hits;
    if (b.best > a.best) { a.best = b.best; a.bestKey = b.bestKey; }
}

static inline bool headerOk(const u8 *pos0) {
    if (EXT) {
        for (int u : byDepth[1])
            if (pos0[tsym[u]] >= K) return false;
        return true;
    }
    for (int p = 0; p < NP; p++)
        if (pos0[hdr[p]] >= K) return false;
    return true;
}

int main(int argc, char **argv) {
    for (int i = 1; i < argc; i++) {
        string a = argv[i];
        size_t e = a.find('=');
        if (e != string::npos) args[a.substr(0, e)] = a.substr(e + 1);
    }
    K = argi("K", 42); EXT = argi("ext", 0); M = argi("M", 16); LOOK = argi("look", 8);
    VARMASK = argi("variants", 7); THREADS = argi("threads", 12); ORIENT = argi("orient", 4);
    omp_set_num_threads(THREADS);
    string mode = arg("mode", "A");

    if (mode == "dump") {  // print raw shuffle results for generator validation
        string g = arg("gen", "pm");
        genKind = g == "pm" ? 0 : g == "msvc" ? 1 : g == "ansi" ? 2 : 3;
        string sh = arg("shuf", "df");
        Variant v{sh[0], sh[1], sh.size() > 2 ? sh[2] - '0' : 1};
        for (u64 s = argi("seed_lo", 1); s < (u64)argi("seed_hi", 2); s++) {
            u8 a[N];
            makeSigma(s, v, a);
            printf("%llu", (unsigned long long)s);
            for (int i = 0; i < N; i++) printf(" %d", a[i]);
            printf("\n");
        }
        return 0;
    }

    loadCorpus(arg("corpus", "corpus.txt"));
    vector<u8> ob = readFile(arg("ops", "ops.bin"));
    int nops = ob.size() / N;
    opF.resize(nops); opI.resize(nops);
    for (int i = 0; i < nops; i++)
        for (int x = 0; x < N; x++) {
            opF[i][x] = ob[(size_t)i * N + x];
            opI[i][opF[i][x]] = x;
        }
    NT = min<long long>(argi("tn", nops), nops);
    string clocksArg = arg("clocks", "rot");
    bool rotClocks = clocksArg == "rot";
    buildTables(rotClocks);
    hitFile = fopen(arg("out", "hits.txt").c_str(), "w");

    // clock list
    vector<array<u8, N>> clockPerm;
    vector<int> clockId;
    vector<int> pick;
    {
        string cl = arg("clock_list", "");
        stringstream ss(cl);
        string tok;
        while (getline(ss, tok, ',')) if (!tok.empty()) pick.push_back(atoi(tok.c_str()));
    }
    if (rotClocks) {
        if (pick.empty()) for (int s = 0; s < N; s++) pick.push_back(s);
        for (int s : pick) {
            array<u8, N> g;
            for (int i = 0; i < N; i++) g[i] = (i + s) % N;
            clockPerm.push_back(g); clockId.push_back(s);
        }
    } else {
        if (pick.empty()) {
            pick.push_back(-1);
            int nc = min<long long>(argi("nc", nops), nops);
            for (int i = 0; i < nc; i++) pick.push_back(i);
        }
        for (int id : pick) {
            array<u8, N> g;
            for (int i = 0; i < N; i++) g[i] = id < 0 ? i : opF[id][i];
            clockPerm.push_back(g); clockId.push_back(id);
        }
    }
    int NC = clockPerm.size();
    Stats total;
    double t0 = omp_get_wtime();

    if (mode == "A") {
        string decks = arg("decks", "affine");
        vector<u8> fileDecks;
        long long nd = 0;
        if (decks == "affine") nd = 82LL * N;
        else if (decks == "opsdecks") nd = (long long)(nops + 1) * 2 * N;
        else { fileDecks = readFile(decks); nd = fileDecks.size() / N; }
        auto getDeck = [&](long long di, u8 *pos0, DeckDesc &dd) {
            if (decks == "affine") {
                int a = 1 + di / N, b = di % N;
                for (int i = 0; i < N; i++) pos0[(a * i + b) % N] = i;
                dd = {0, a, b, 0};
            } else if (decks == "opsdecks") {
                int k = di % N, inv = (di / N) % 2, op = (int)(di / (2 * N)) - 1;
                for (int i = 0; i < N; i++) {
                    int src = (i + k) % N;
                    int card = op < 0 ? src : (inv ? opI[op][src] : opF[op][src]);
                    pos0[card] = i;
                }
                dd = {1, op, inv, k};
            } else {
                for (int i = 0; i < N; i++) pos0[fileDecks[(size_t)di * N + i]] = i;
                dd = {2, di, 0, 0};
            }
        };
        const long long DBLOCK = 2048;
        long long nblk = (nd + DBLOCK - 1) / DBLOCK;
        #pragma omp parallel
        {
            Work w;
            w.init();
            Clock ck;
            int built = -1;
            #pragma omp for schedule(dynamic, 1)
            for (long long task = 0; task < NC * nblk; task++) {
                int ci = task / nblk;
                long long d0 = (task % nblk) * DBLOCK, d1 = min(nd, d0 + DBLOCK);
                if (built != ci) {
                    ck.build(clockPerm[ci].data());
                    ck.rot = rotClocks; ck.s = rotClocks ? clockId[ci] : 0; ck.id = clockId[ci];
                    w.stamp++;
                    built = ci;
                }
                u8 pos0[N];
                DeckDesc dd;
                for (long long di = d0; di < d1; di++) {
                    getDeck(di, pos0, dd);
                    w.st.decks++;
                    if (!headerOk(pos0)) continue;
                    w.st.deckPass++;
                    scan(pos0, ck, w, dd);
                }
            }
            #pragma omp critical(statsum)
            addStats(total, w.st);
        }
    } else {  // mode B: seeded decks, all listed clocks
        string g = arg("gen", "pm");
        genKind = g == "pm" ? 0 : g == "msvc" ? 1 : g == "ansi" ? 2 : 3;
        {
            stringstream ss(arg("shuf", "df"));
            string tok;
            while (getline(ss, tok, ',')) variants.push_back({tok[0], tok[1], tok.size() > 2 ? tok[2] - '0' : 1});
        }
        vector<Clock> clocks(NC);
        for (int ci = 0; ci < NC; ci++) {
            clocks[ci].build(clockPerm[ci].data());
            clocks[ci].rot = rotClocks; clocks[ci].s = rotClocks ? clockId[ci] : 0; clocks[ci].id = clockId[ci];
        }
        u64 lo = argi("seed_lo", 1), hi = argi("seed_hi", 2);
        const u64 BLOCK = 4096;
        long long nblocks = (hi - lo + BLOCK - 1) / BLOCK;
        #pragma omp parallel
        {
            Work w;
            w.init();
            #pragma omp for schedule(dynamic, 16)
            for (long long bi = 0; bi < nblocks; bi++) {
                u64 a = lo + bi * BLOCK, b = min(hi, a + BLOCK);
                u8 sig[N], pos0[N];
                for (u64 seed = a; seed < b; seed++)
                    for (size_t vi = 0; vi < variants.size(); vi++) {
                        makeSigma(seed, variants[vi], sig);
                        for (int o = 0; o < ORIENT; o++) {
                            orient(sig, o, pos0);
                            w.st.decks++;
                            if (!headerOk(pos0)) continue;
                            w.st.deckPass++;
                            DeckDesc dd{10 + genKind, (long long)seed, (int)vi, o};
                            for (int ci = 0; ci < NC; ci++) {
                                if (!rotClocks) w.stamp++;
                                scan(pos0, clocks[ci], w, dd);
                            }
                        }
                    }
            }
            #pragma omp critical(statsum)
            addStats(total, w.st);
        }
    }
    double dt = omp_get_wtime() - t0;
    fprintf(hitFile, "STATS decks=%lld deckPass=%lld pairs=%lld hyps=%lld passes=%lld dispatch=%lld verifies=%lld hits=%lld best=%d seconds=%.2f clocks=%d tn=%d K=%d ext=%d variants=%d\n",
            total.decks, total.deckPass, total.pairs, total.hyps, total.passes, total.dispatch, total.verifies, total.hits, total.best, dt, NC, NT, K, EXT, VARMASK);
    fprintf(hitFile, "BEST %d | %s\n", total.best, total.bestKey.c_str());
    fclose(hitFile);
    printf("decks=%lld deckPass=%lld pairs=%lld hyps=%lld passes=%lld dispatch=%lld verifies=%lld hits=%lld best=%d seconds=%.2f\n",
           total.decks, total.deckPass, total.pairs, total.hyps, total.passes, total.dispatch, total.verifies, total.hits, total.best, dt);
    return 0;
}
