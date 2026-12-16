// Arbitrary-deck (S_83) Cluster-1 (W1/E2) R3 rule screen.
// Model: c_t = P_t[h_t], h_t in [0, K); P_{t+1} = P_t o (B if h_t==0 else R_s).
// Convention: new[i] = old[U[i]].
// Modes:
//   mode=1 (P1): H5 only (W1[29:57) ~ E2[34:62)), common fork Q=P_25 (+ opening).
//   mode=2 (P2): H5 + W1S (W1[33:66) ~ W1[63:96), gap W1[57:63)), common raw-1 deck.
#include <algorithm>
#include <array>
#include <atomic>
#include <chrono>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <numeric>
#include <sstream>
#include <string>
#include <vector>
#include <omp.h>
using namespace std;

constexpr int N = 83;
using U64 = uint64_t;
using M = __uint128_t;
using Perm = array<uint8_t, N>;
using Doms = array<M, N>;

static inline M bit(int i) { return M(1) << i; }
constexpr M ALL = (M(1) << N) - 1;
static inline int low(M m) { return U64(m) ? __builtin_ctzll(U64(m)) : 64 + __builtin_ctzll(U64(m >> 64)); }
static inline int pop(M m) { return __builtin_popcountll(U64(m)) + __builtin_popcountll(U64(m >> 64)); }

static inline Perm mul(const Perm &a, const Perm &b) {
    Perm c;
    for (int i = 0; i < N; i++) c[i] = a[b[i]];
    return c;
}
static inline Perm inv(const Perm &a) {
    Perm b;
    for (int i = 0; i < N; i++) b[a[i]] = i;
    return b;
}
static inline M img(const Perm &a, M u) {
    M v = 0;
    while (u) { int j = low(u); u &= u - 1; v |= bit(a[j]); }
    return v;
}

struct Corpus {
    int opLen, pwLen, peLen, h5Len, gapLen, w1sLen, w1sOff, tailWLen, tailELen;
    vector<int> op, privW, privE, h5W, h5E, gapW, w1sA, w1sB, tailW, tailE;
    vector<int> fullW, fullE;
    vector<pair<int, int>> h5Edges, w1sEdges;
    vector<int> active, coreCards; // coreCards = cards in H5 + gapW (tracked in fast DFS)
    int h5To[N], h5From[N], w1To[N], w1From[N];

    bool load(const string &path) {
        ifstream in(path);
        auto rd = [&](vector<int> &v, int &len) {
            in >> len; v.resize(len);
            for (int &x : v) in >> x;
        };
        rd(op, opLen); rd(privW, pwLen); rd(privE, peLen);
        rd(h5W, h5Len); rd(h5E, h5Len);
        in >> w1sOff;
        rd(gapW, gapLen); rd(w1sB, w1sLen);
        rd(tailW, tailWLen); rd(tailE, tailELen);
        if (!in) return false;

        w1sA.clear();
        for (int i = w1sOff; i < h5Len; i++) w1sA.push_back(h5W[i]);
        for (int x : gapW) w1sA.push_back(x);
        for (int i = 0; (int)w1sA.size() < w1sLen; i++) w1sA.push_back(w1sB[i]);

        fullW.clear();
        for (int x : h5W) fullW.push_back(x);
        for (int x : gapW) fullW.push_back(x);
        for (int x : w1sB) fullW.push_back(x);
        for (int x : tailW) fullW.push_back(x);

        fullE.clear();
        for (int x : h5E) fullE.push_back(x);
        for (int x : tailE) fullE.push_back(x);

        auto addUniq = [](const vector<int> &a, const vector<int> &b, vector<pair<int, int>> &out,
                          int *to, int *fr) {
            out.clear();
            fill(to, to + N, -1); fill(fr, fr + N, -1);
            for (size_t i = 0; i < a.size(); i++) {
                if ((to[a[i]] >= 0 && to[a[i]] != b[i]) || (fr[b[i]] >= 0 && fr[b[i]] != a[i])) return false;
                to[a[i]] = b[i]; fr[b[i]] = a[i];
            }
            for (int x = 0; x < N; x++) if (to[x] >= 0) out.emplace_back(x, to[x]);
            return true;
        };
        if (!addUniq(h5W, h5E, h5Edges, h5To, h5From)) return false;
        fill(w1To, w1To + N, -1); fill(w1From, w1From + N, -1);
        if (w1sLen > 0 && !addUniq(w1sA, w1sB, w1sEdges, w1To, w1From)) return false;

        bool act[N]{}, cor[N]{};
        for (int x : op) act[x] = true;
        for (int x : privW) act[x] = true;
        for (int x : privE) act[x] = true;
        for (int x : h5W) act[x] = cor[x] = true;
        for (int x : h5E) act[x] = cor[x] = true;
        for (int x : gapW) act[x] = cor[x] = true;
        for (int x : w1sB) act[x] = true;
        active.clear(); coreCards.clear();
        for (int c = 0; c < N; c++) {
            if (act[c]) active.push_back(c);
            if (cor[c]) coreCards.push_back(c);
        }
        return true;
    }
};

// Component chart over a set of cards and 1 or 2 edge families.
struct Charts {
    int n = 0, group[N];
    vector<int> vars[N];
    Perm pos[N], base[N];
    M occ[N][N];
    Doms starts{};

    bool init(const vector<pair<int, int>> &e1, const Perm &m1,
              const vector<pair<int, int>> &e2, const Perm &m2,
              const Doms &allowed, const vector<int> &cards) {
        Perm im1 = inv(m1), im2 = inv(m2), I;
        iota(I.begin(), I.end(), 0);
        vector<pair<int, Perm>> adj[N];
        for (auto [x, y] : e1) { adj[x].push_back({y, m1}); adj[y].push_back({x, im1}); }
        for (auto [x, y] : e2) { adj[x].push_back({y, m2}); adj[y].push_back({x, im2}); }
        fill(group, group + N, -1);
        n = 0;
        for (int root : cards) {
            if (group[root] >= 0) continue;
            int k = n++;
            auto &vs = vars[k]; vs.clear();
            vs.push_back(root); pos[root] = I; group[root] = k;
            M ok = allowed[root];
            for (size_t t = 0; t < vs.size(); t++) {
                int x = vs[t];
                for (auto &[y, mp] : adj[x]) {
                    if (group[y] < 0) {
                        group[y] = k; vs.push_back(y); pos[y] = mul(mp, pos[x]);
                    } else {
                        M use = 0;
                        for (M u = ok; u; u &= u - 1) {
                            int s = low(u);
                            if (pos[y][s] == mp[pos[x][s]]) use |= bit(s);
                        }
                        ok = use;
                    }
                    if (!ok) return false;
                }
            }
            for (int s = 0; s < N; s++) occ[k][s] = 0;
            for (int x : vs) {
                base[x] = inv(pos[x]);
                M keep = 0;
                for (M u = ok; u; u &= u - 1) {
                    int s = low(u);
                    M b = bit(pos[x][s]);
                    if ((allowed[x] & b) && !(occ[k][s] & b)) { keep |= bit(s); occ[k][s] |= b; }
                }
                if (!(ok = keep)) return false;
            }
            starts[k] = ok;
        }
        return true;
    }

    inline bool narrow(Doms &d, int c, M slots) const {
        int k = group[c];
        M dk = d[k];
        if (pop(dk) < pop(slots)) {
            M keep = 0;
            for (M u = dk; u; u &= u - 1) {
                int s = low(u);
                if (slots & bit(pos[c][s])) keep |= bit(s);
            }
            return bool(d[k] = keep);
        }
        return bool(d[k] = dk & img(base[c], slots));
    }

    bool singles(Doms &d, M fixedOcc = 0) const {
        bool again = true;
        while (again) {
            again = false;
            M taken = fixedOcc;
            for (int k = 0; k < n; k++) {
                M v = d[k]; if (!v) return false;
                if (!(v & (v - 1))) {
                    M f = occ[k][low(v)];
                    if (taken & f) return false;
                    taken |= f;
                }
            }
            for (int k = 0; k < n; k++) if (d[k] & (d[k] - 1)) {
                M keep = 0;
                for (M u = d[k]; u; u &= u - 1) {
                    int s = low(u);
                    if (!(taken & occ[k][s])) keep |= bit(s);
                }
                if (!keep) return false;
                if (!(keep & (keep - 1))) again = true;
                d[k] = keep;
            }
        }
        return true;
    }
};

// Compact component state for fast H5+gap DFS (<= 32 components).
struct FastH5 {
    int n = 0, group[N];
    vector<int> vars[32];
    Perm pos[N], base[N];
    M occ[32][N];
    array<M, 32> starts{};
    M extPinned = 0;

    bool init(const Corpus &C, const Perm &h5Map, const Doms &allowed) {
        Perm im = inv(h5Map), I;
        iota(I.begin(), I.end(), 0);
        fill(group, group + N, -1);
        n = 0;
        extPinned = 0;
        for (int c : C.active) {
            bool inCore = false;
            for (int u : C.coreCards) if (u == c) { inCore = true; break; }
            if (!inCore) {
                M q = allowed[c];
                if (!q) return false;
                if (!(q & (q - 1))) {
                    if (extPinned & q) return false;
                    extPinned |= q;
                }
            }
        }
        // Build components over coreCards using h5Edges only.
        for (int root : C.coreCards) {
            if (group[root] >= 0) continue;
            // Start at path head if possible (optional, BFS handles any graph).
            int k = n++;
            if (k >= 32) return false; // coreCards has <= 20 components on Eyes/plants
            auto &vs = vars[k]; vs.clear();
            vs.push_back(root); pos[root] = I; group[root] = k;
            M ok = allowed[root] & ~extPinned;
            for (size_t t = 0; t < vs.size(); t++) {
                int x = vs[t];
                int nb[2] = { C.h5To[x], C.h5From[x] };
                const Perm *mp[2] = { &h5Map, &im };
                for (int dir = 0; dir < 2; dir++) {
                    int y = nb[dir];
                    if (y < 0) continue;
                    if (group[y] < 0) {
                        group[y] = k; vs.push_back(y); pos[y] = mul(*mp[dir], pos[x]);
                    } else {
                        M use = 0;
                        for (M u = ok; u; u &= u - 1) {
                            int s = low(u);
                            if (pos[y][s] == (*mp[dir])[pos[x][s]]) use |= bit(s);
                        }
                        ok = use;
                    }
                    if (!ok) return false;
                }
            }
            for (int s = 0; s < N; s++) occ[k][s] = 0;
            for (int x : vs) {
                base[x] = inv(pos[x]);
                M keep = 0;
                M ax = allowed[x] & ~extPinned;
                for (M u = ok; u; u &= u - 1) {
                    int s = low(u);
                    M b = bit(pos[x][s]);
                    if ((ax & b) && !(occ[k][s] & b)) { keep |= bit(s); occ[k][s] |= b; }
                }
                if (!(ok = keep)) return false;
            }
            starts[k] = ok;
        }
        return singles(starts);
    }

    inline bool narrow(array<M, 32> &d, int c, M slots) const {
        int k = group[c];
        M dk = d[k];
        if (pop(dk) < pop(slots)) {
            M keep = 0;
            for (M u = dk; u; u &= u - 1) {
                int s = low(u);
                if (slots & bit(pos[c][s])) keep |= bit(s);
            }
            return bool(d[k] = keep);
        }
        return bool(d[k] = dk & img(base[c], slots));
    }

    inline bool singles(array<M, 32> &d) const {
        bool again = true;
        while (again) {
            again = false;
            M taken = extPinned;
            for (int k = 0; k < n; k++) {
                M v = d[k]; if (!v) return false;
                if (!(v & (v - 1))) {
                    M f = occ[k][low(v)];
                    if (taken & f) return false;
                    taken |= f;
                }
            }
            for (int k = 0; k < n; k++) if (d[k] & (d[k] - 1)) {
                M keep = 0;
                for (M u = d[k]; u; u &= u - 1) {
                    int s = low(u);
                    if (!(taken & occ[k][s])) keep |= bit(s);
                }
                if (!keep) return false;
                if (!(keep & (keep - 1))) again = true;
                d[k] = keep;
            }
        }
        return true;
    }

    void unpack(const array<M, 32> &d, const Doms &baseDom, Doms &out) const {
        out = baseDom;
        M taken = extPinned;
        for (int k = 0; k < n; k++) {
            M dk = d[k];
            if (!(dk & (dk - 1))) taken |= occ[k][low(dk)];
            for (int x : vars[k]) out[x] = img(pos[x], dk);
        }
        for (int c = 0; c < N; c++) if (group[c] < 0 && (out[c] & (out[c] - 1))) out[c] &= ~taken;
    }
};

struct Rule {
    int id, K, s;
    Perm U[2], V[2];
    M ORD;
};

struct RuleResult {
    int id = 0, status = 0; // 0=NO, 1=SAT, 2=CAP
    long long forkSurv = 0, nodes = 0, leaves = 0, checks = 0;
    double seconds = 0;
    int mw = -1, me = -1;
    uint64_t h5Flags = 0;
    int gapFlags = 0;
    Perm forkDeck{}, initDeck{};
};

static RuleResult solveRule(const Corpus &C, const Rule &R, int mode, int useOpen, int useTail,
                            long long nodeCap, double secCap, const pair<int, int> *onlyFork = nullptr) {
    using Clk = chrono::steady_clock;
    auto t0 = Clk::now();
    RuleResult out; out.id = R.id;
    Perm I; iota(I.begin(), I.end(), 0);
    const M ORD = R.ORD;

    // 1. Precompute 1-card forward opening domains and backward future domains.
    Doms openD;
    openD.fill(ALL);
    if (useOpen) {
        for (int c : C.active) {
            M m = ALL;
            for (int x : C.op) {
                M u = m & (x == c ? ORD : ALL);
                M v = m & (x == c ? bit(0) : (ALL ^ bit(0)));
                m = img(R.V[0], u) | img(R.V[1], v);
            }
            openD[c] = m;
        }
    }

    int nW = C.fullW.size(), nE = C.fullE.size();
    int wKeep = C.h5Len + C.gapLen + 1;
    int eKeep = C.h5Len + 1;
    vector<Doms> remW(wKeep), remE(eKeep);
    for (int t = 0; t < wKeep; t++) remW[t].fill(ALL);
    for (int t = 0; t < eKeep; t++) remE[t].fill(ALL);

    auto bwdStep = [&](M m, int x, int c) -> M {
        M a0 = img(R.U[0], m) & (x == c ? ORD : ALL);
        M a1 = img(R.U[1], m) & (x == c ? bit(0) : (ALL ^ bit(0)));
        return a0 | a1;
    };

    for (int c : C.active) {
        M m = ALL;
        int wEnd = useTail ? nW : (mode == 2 ? C.h5Len + C.gapLen + C.w1sLen : C.h5Len);
        for (int t = wEnd - 1; t >= 0; t--) {
            if (t + 1 < wKeep) remW[t + 1][c] = m;
            m = bwdStep(m, C.fullW[t], c);
        }
        remW[0][c] = m;

        m = ALL;
        int eEnd = useTail ? nE : C.h5Len;
        for (int t = eEnd - 1; t >= 0; t--) {
            if (t + 1 < eKeep) remE[t + 1][c] = m;
            m = bwdStep(m, C.fullE[t], c);
        }
        remE[0][c] = m;
    }

    // 2. Precompute W and E private arms.
    struct Arm { int code; Perm f; Doms d; };
    vector<Arm> armsW, armsE;
    auto buildArms = [&](const vector<int> &priv, const Doms &rem0, vector<Arm> &dst, int filterCode) {
        int L = priv.size();
        for (int m = 0; m < (1 << L); m++) {
            if (filterCode >= 0 && m != filterCode) continue;
            Arm a; a.code = m; a.f = I; a.d = openD;
            bool ok = true;
            for (int i = 0; i < L; i++) {
                int z = (m >> i) & 1;
                M win = z ? bit(a.f[0]) : img(a.f, ORD);
                if (!(a.d[priv[i]] &= win)) { ok = false; break; }
                a.f = mul(a.f, R.U[z]);
            }
            if (!ok) continue;
            M pinned = 0;
            for (int c : C.active) {
                M q = a.d[c] &= img(a.f, rem0[c]);
                if (!q) { ok = false; break; }
                if (!(q & (q - 1))) {
                    if (pinned & q) { ok = false; break; }
                    pinned |= q;
                }
            }
            if (ok) dst.push_back(a);
        }
    };
    buildArms(C.privW, remW[0], armsW, onlyFork ? onlyFork->first : -1);
    buildArms(C.privE, remE[0], armsE, onlyFork ? onlyFork->second : -1);

    // Precompute reverse-opening masks.
    M preOpenOrd = img(R.V[0], ORD);
    int preOpenTrig = R.V[1][0];

    auto finishPhysical = [&](const Doms &d, const Perm &h5Map, const Perm &hW1, bool hasW1S,
                              long long &pnodes, bool &pcapped, Perm &forkDeck, Perm &initDeck) -> bool {
        Charts ch;
        vector<pair<int, int>> emptyEdges;
        if (!ch.init(C.h5Edges, h5Map, hasW1S ? C.w1sEdges : emptyEdges, hasW1S ? hW1 : I, d, C.active))
            return false;
        auto pack = [&](auto &self, Doms cd) -> bool {
            if (++pnodes > nodeCap) { pcapped = true; return false; }
            if (!ch.singles(cd)) return false;
            int pick = -1, best = 84;
            for (int k = 0; k < ch.n; k++) {
                int sz = pop(cd[k]);
                if (sz > 1 && sz < best) { best = sz; pick = k; }
            }
            if (pick < 0) {
                forkDeck.fill(N); M free = ALL;
                for (int k = 0; k < ch.n; k++) {
                    int s0 = low(cd[k]);
                    for (int x : ch.vars[k]) { forkDeck[ch.pos[x][s0]] = x; free ^= bit(x); }
                }
                for (auto &x : forkDeck) if (x == N) { x = low(free); free &= free - 1; }
                return true;
            }
            for (M u = cd[pick]; u && !pcapped; u &= u - 1) {
                Doms nxt = cd; nxt[pick] = bit(low(u));
                if (self(self, nxt)) return true;
            }
            return false;
        };
        auto revOpen = [&](auto &self, int o, const Perm &revF, Doms cd) -> bool {
            if (++pnodes > nodeCap) { pcapped = true; return false; }
            if (!ch.singles(cd)) return false;
            if (!useOpen || o == C.opLen) {
                if (!pack(pack, cd)) return false;
                if (!useOpen) { initDeck = forkDeck; return true; }
                for (int i = 0; i < N; i++) initDeck[i] = forkDeck[revF[i]];
                return true;
            }
            int x = C.op[C.opLen - 1 - o];
            int k = ch.group[x];
            M a0 = img(revF, preOpenOrd);
            M a1 = bit(revF[preOpenTrig]);
            M b0 = cd[k] & img(ch.base[x], a0);
            M b1 = cd[k] & img(ch.base[x], a1);
            for (int z = 0; z < 2 && !pcapped; z++) {
                M b = z ? b1 : b0;
                if (!b) continue;
                Doms nxt = cd; nxt[k] = b;
                if (self(self, o + 1, mul(revF, R.V[z]), nxt)) return true;
            }
            return false;
        };
        Doms cd = ch.starts;
        return revOpen(revOpen, 0, I, cd);
    };

    bool capped = false;
    bool hit = false;
    long long nodes = 0, leaves = 0, checks = 0;
    FastH5 fh;

    for (const auto &aw : armsW) {
        if (hit || capped) break;
        for (const auto &ae : armsE) {
            if (hit || capped) break;
            if (C.privW[0] != C.privE[0] && (aw.code & ae.code & 1)) continue;
            Doms d0; d0.fill(ALL);
            M occ = 0; bool ok = true;
            for (int c : C.active) {
                M q = d0[c] = aw.d[c] & ae.d[c];
                if (!q) { ok = false; break; }
                if (!(q & (q - 1))) {
                    if (occ & q) { ok = false; break; }
                    occ |= q;
                }
            }
            if (!ok) continue;
            Perm h5Map = mul(ae.f, inv(aw.f));
            if (!fh.init(C, h5Map, d0)) continue;
            out.forkSurv++;

            Perm f33{}, fE28{};
            uint64_t curH5 = 0;
            int curGap = 0;
            // Cache W1S overlap flags (at t = w1sOff, w1sOff+1, w1sOff+2).
            int ovFlags[3]{};
            int ovLen = C.w1sLen - (C.h5Len - C.w1sOff + C.gapLen);

            auto dfsGap = [&](auto &self, int g, const Perm &fW, const array<M, 32> &cd) -> bool {
                if ((++nodes & 1023) == 0) {
                    if (nodes > nodeCap || chrono::duration<double>(Clk::now() - t0).count() > secCap) {
                        capped = true; return false;
                    }
                }
                if (g == C.gapLen) {
                    leaves++;
                    // Quick 3-cell overlap check on W1[63:66) before unpacking all 83 domains!
                    Perm fWov = fW;
                    Perm hW1 = mul(fW, inv(f33));
                    // Fast edge check on all W1S edges whose BOTH endpoints are in coreCards!
                    for (auto [u, v] : C.w1sEdges) {
                        int gu = fh.group[u], gv = fh.group[v];
                        if (gu >= 0 && gv >= 0) {
                            M mu = cd[gu], mv = cd[gv];
                            bool pairOk = false;
                            if (gu == gv) {
                                for (M m = mu; m; m &= m - 1) {
                                    int s = low(m);
                                    if (hW1[fh.pos[u][s]] == fh.pos[v][s]) { pairOk = true; break; }
                                }
                            } else {
                                M imgU = 0;
                                for (M m = mu; m; m &= m - 1) imgU |= bit(hW1[fh.pos[u][low(m)]]);
                                for (M m = mv; m; m &= m - 1) {
                                    if (imgU & bit(fh.pos[v][low(m)])) { pairOk = true; break; }
                                }
                            }
                            if (!pairOk) return false;
                        }
                    }
                    Doms fullD;
                    fh.unpack(cd, d0, fullD);
                    for (int c : C.active) {
                        M q = fullD[c] & img(fW, remW[C.h5Len + C.gapLen][c]) & img(fE28, remE[C.h5Len][c]);
                        if (!q) return false;
                        fullD[c] = q;
                    }
                    // Also enforce exact overlap reads W1[63:63+ovLen) with their forced flags ovFlags!
                    for (int j = 0; j < ovLen; j++) {
                        int z = ovFlags[j];
                        int x = C.w1sB[j];
                        M win = z ? bit(fWov[0]) : img(fWov, ORD);
                        if (!(fullD[x] &= win)) return false;
                        fWov = mul(fWov, R.U[z]);
                    }
                    checks++;
                    return finishPhysical(fullD, h5Map, hW1, true, nodes, capped, out.forkDeck, out.initDeck);
                }
                int x = C.gapW[g];
                for (int z = 0; z < 2 && !capped; z++) {
                    array<M, 32> nxt = cd;
                    M win = z ? bit(fW[0]) : img(fW, ORD);
                    if (!fh.narrow(nxt, x, win)) continue;
                    Perm fWn = mul(fW, R.U[z]);
                    if (!fh.narrow(nxt, x, img(fWn, remW[C.h5Len + g + 1][x]))) continue;
                    if (!fh.singles(nxt)) continue;
                    if (self(self, g + 1, fWn, nxt)) {
                        curGap |= (z << g);
                        return true;
                    }
                }
                return false;
            };

            auto dfsH5 = [&](auto &self, int t, const Perm &fW, const Perm &fE, const array<M, 32> &cd) -> bool {
                if ((++nodes & 1023) == 0) {
                    if (nodes > nodeCap || chrono::duration<double>(Clk::now() - t0).count() > secCap) {
                        capped = true; return false;
                    }
                }
                if (t == C.w1sOff) f33 = fW;
                if (t == C.h5Len) {
                    fE28 = fE;
                    if (mode == 1) {
                        leaves++; checks++;
                        Doms fullD;
                        fh.unpack(cd, d0, fullD);
                        for (int c : C.active) {
                            M q = fullD[c] & img(fW, remW[C.h5Len][c]) & img(fE, remE[C.h5Len][c]);
                            if (!q) return false;
                            fullD[c] = q;
                        }
                        return finishPhysical(fullD, h5Map, I, false, nodes, capped, out.forkDeck, out.initDeck);
                    }
                    return dfsGap(dfsGap, 0, fW, cd);
                }
                int x = C.h5W[t], y = C.h5E[t];
                for (int z = 0; z < 2 && !capped; z++) {
                    array<M, 32> nxt = cd;
                    M winW = z ? bit(fW[0]) : img(fW, ORD);
                    if (!fh.narrow(nxt, x, winW)) continue;
                    Perm fWn = mul(fW, R.U[z]), fEn = mul(fE, R.U[z]);
                    if (!fh.narrow(nxt, x, img(fWn, remW[t + 1][x]))) continue;
                    if (!fh.narrow(nxt, y, img(fEn, remE[t + 1][y]))) continue;
                    if (!fh.singles(nxt)) continue;
                    if (t >= C.w1sOff && t < C.w1sOff + ovLen) ovFlags[t - C.w1sOff] = z;
                    if (self(self, t + 1, fWn, fEn, nxt)) {
                        curH5 |= (uint64_t(z) << t);
                        return true;
                    }
                }
                return false;
            };

            if (dfsH5(dfsH5, 0, aw.f, ae.f, fh.starts)) {
                hit = true;
                out.mw = aw.code; out.me = ae.code;
                out.h5Flags = curH5; out.gapFlags = curGap;
            }
        }
    }

    out.status = hit ? 1 : (capped ? 2 : 0);
    out.nodes = nodes; out.leaves = leaves; out.checks = checks;
    out.seconds = chrono::duration<double>(Clk::now() - t0).count();
    return out;
}

int main(int argc, char **argv) {
    if (argc < 10) {
        cerr << "usage: c1scan corpus rules out mode useOpen useTail nodeCap secCap threads [mw me]\n";
        return 2;
    }
    Corpus C;
    if (!C.load(argv[1])) { cerr << "corpus load failed\n"; return 3; }
    int mode = atoi(argv[4]), useOpen = atoi(argv[5]), useTail = atoi(argv[6]);
    long long nodeCap = atoll(argv[7]);
    double secCap = atof(argv[8]);
    int threads = atoi(argv[9]);
    pair<int, int> onlyFork{-1, -1};
    bool hasOnly = (argc >= 12);
    if (hasOnly) { onlyFork = {atoi(argv[10]), atoi(argv[11])}; }

    vector<Rule> rules;
    {
        ifstream rf(argv[2]);
        int id, K, s;
        while (rf >> id >> K >> s) {
            Rule r; r.id = id; r.K = K; r.s = s;
            for (int i = 0; i < N; i++) r.U[0][i] = (i + s) % N;
            for (int i = 0; i < N; i++) { int v; rf >> v; r.U[1][i] = v; }
            r.V[0] = inv(r.U[0]); r.V[1] = inv(r.U[1]);
            r.ORD = (bit(K) - 1) ^ bit(0);
            rules.push_back(r);
        }
    }
    vector<RuleResult> results(rules.size());
    #pragma omp parallel for schedule(dynamic, 1) num_threads(threads)
    for (int i = 0; i < (int)rules.size(); i++) {
        results[i] = solveRule(C, rules[i], mode, useOpen, useTail, nodeCap, secCap,
                               hasOnly ? &onlyFork : nullptr);
    }
    ofstream out(argv[3]);
    int cnt[3]{};
    for (const auto &r : results) {
        cnt[r.status]++;
        out << r.id << ' ' << r.status << ' ' << r.forkSurv << ' ' << r.nodes << ' '
            << r.leaves << ' ' << r.checks << ' ' << r.seconds;
        if (r.status == 1) {
            out << ' ' << r.mw << ' ' << r.me << ' ' << r.h5Flags << ' ' << r.gapFlags;
            for (int i = 0; i < N; i++) out << ' ' << int(r.initDeck[i]);
            for (int i = 0; i < N; i++) out << ' ' << int(r.forkDeck[i]);
        }
        out << '\n';
    }
    cout << "total=" << rules.size() << " NO=" << cnt[0] << " SAT=" << cnt[1] << " CAP=" << cnt[2] << endl;
    return 0;
}
