// Arbitrary-deck (S_83) Cluster-1 (W1/E2) extended R3 rule screen.
// Supports:
//   - arbitrary trigger slot j in [0, K)           (Track A)
//   - arbitrary normal step permutation U0 in S_83 (Track B)
//   - kind=0: single trigger B                     (Tracks A & B)
//   - kind=1: alternating 2-phase (B_0, B_1)       (Track C2)
//   - kind=2: counter/word-length B(min(wlen,M-1)) (Track C1)
// Convention: new[i] = old[U[i]].
#include <algorithm>
#include <array>
#include <chrono>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <numeric>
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
static inline M imgUnion(const array<M, N> &uMap, M u) {
    M v = 0;
    while (u) { int j = low(u); u &= u - 1; v |= uMap[j]; }
    return v;
}

struct Corpus {
    int opLen, pwLen, peLen, h5Len, gapLen, w1sLen, w1sOff, tailWLen, tailELen;
    vector<int> op, privW, privE, h5W, h5E, gapW, w1sA, w1sB, tailW, tailE;
    vector<int> fullW, fullE;
    vector<pair<int, int>> h5Edges, w1sEdges;
    vector<int> active, coreCards;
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

    bool singles(Doms &d) const {
        bool again = true;
        while (again) {
            again = false;
            M taken = 0;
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
        for (int root : C.coreCards) {
            if (group[root] >= 0) continue;
            int k = n++;
            if (k >= 32) return false;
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
            d[k] = keep;
            return keep != 0;
        }
        d[k] = dk & img(base[c], slots);
        return d[k] != 0;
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
    int id, kind, K, trigSlot, nB;
    Perm U0, V0;
    vector<Perm> Btab, Vtab;
    array<M, N> Bunion{}, Vunion{};
    vector<vector<uint8_t>> eqB;
    M ORD, TRIG;

    inline int nextState(int st, int z) const {
        if (kind == 0) return 0;
        if (kind == 1) return z ? (st ^ 1) : st;
        // kind == 2: counter resets to 0 on trigger, increments up to nB-1 on ordinary read.
        return z ? 0 : min(st + 1, nB - 1);
    }
};

struct RuleResult {
    int id = 0, status = 0; // 0=NO, 1=SAT, 2=CAP
    long long forkSurv = 0, nodes = 0, leaves = 0, checks = 0;
    double seconds = 0;
    int st0 = -1, mw = -1, me = -1;
    uint64_t h5Flags = 0;
    int gapFlags = 0;
    Perm forkDeck{}, initDeck{};
};

static RuleResult solveRule(const Corpus &C, const Rule &R, int useOpen, int useTail,
                            long long nodeCap, double secCap) {
    using Clk = chrono::steady_clock;
    auto t0 = Clk::now();
    RuleResult out; out.id = R.id;
    Perm I; iota(I.begin(), I.end(), 0);
    const M ORD = R.ORD, TRIG = R.TRIG;
    const int J = R.trigSlot;
    // Note: reverse opening uses single-trigger Vtab[0], so require useOpen==0 when kind!=0.
    const bool doOpen = (useOpen != 0 && R.kind == 0);

    // 1. Precompute 1-card forward opening domains (exact for kind=0) and backward future domains (sound union over Btab).
    Doms openD;
    openD.fill(ALL);
    if (useOpen) {
        for (int c : C.active) {
            M m = ALL;
            for (int x : C.op) {
                M u = m & (x == c ? ORD : ALL);
                M v = m & (x == c ? TRIG : (ALL ^ TRIG));
                m = img(R.V0, u) | imgUnion(R.Vunion, v);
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
        M a0 = img(R.U0, m) & (x == c ? ORD : ALL);
        M a1 = imgUnion(R.Bunion, m) & (x == c ? TRIG : (ALL ^ TRIG));
        return a0 | a1;
    };

    for (int c : C.active) {
        M m = ALL;
        int wEnd = useTail ? nW : (C.h5Len + C.gapLen + C.w1sLen);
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

    M preOpenOrd = img(R.V0, ORD);
    int preOpenTrig = R.Vtab[0][J];

    auto finishPhysical = [&](const Doms &d, const Perm &h5Map, const Perm &hW1,
                              long long &pnodes, bool &pcapped, Perm &forkDeck, Perm &initDeck) -> bool {
        Charts ch;
        if (!ch.init(C.h5Edges, h5Map, C.w1sEdges, hW1, d, C.active)) return false;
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
            if (!doOpen || o == C.opLen) {
                if (!pack(pack, cd)) return false;
                if (!doOpen) { initDeck = forkDeck; return true; }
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
                if (self(self, o + 1, mul(revF, z ? R.Vtab[0] : R.V0), nxt)) return true;
            }
            return false;
        };
        Doms cd = ch.starts;
        return revOpen(revOpen, 0, I, cd);
    };

    int nSt0 = (R.kind == 0) ? 1 : (R.kind == 1 ? 2 : min(R.nB, C.opLen + 1));
    bool capped = false, hit = false;
    long long nodes = 0, leaves = 0, checks = 0;
    FastH5 fh;

    struct Arm { int code, endSt; Perm f; Doms d; };
    vector<Arm> armsW, armsE;

    for (int st0 = 0; st0 < nSt0 && !hit && !capped; st0++) {
        armsW.clear(); armsE.clear();
        auto buildArms = [&](const vector<int> &priv, const Doms &rem0, vector<Arm> &dst) {
            int L = priv.size();
            for (int m = 0; m < (1 << L); m++) {
                Arm a; a.code = m; a.f = I; a.d = openD;
                int st = st0;
                bool ok = true;
                for (int i = 0; i < L; i++) {
                    int z = (m >> i) & 1;
                    M win = z ? bit(a.f[J]) : img(a.f, ORD);
                    if (!(a.d[priv[i]] &= win)) { ok = false; break; }
                    a.f = mul(a.f, z ? R.Btab[st] : R.U0);
                    st = R.nextState(st, z);
                }
                if (!ok) continue;
                a.endSt = st;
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
        buildArms(C.privW, remW[0], armsW);
        buildArms(C.privE, remE[0], armsE);

        int ovLen = C.w1sLen - (C.h5Len - C.w1sOff + C.gapLen);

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
                int st33 = 0;
                uint64_t curH5 = 0;
                int curGap = 0;
                int ovFlags[4]{};

                auto dfsGap = [&](auto &self, int g, const Perm &fW, int stW, int fTrig,
                                  const array<M, 32> &cd) -> bool {
                    if ((++nodes & 1023) == 0) {
                        if (nodes > nodeCap || chrono::duration<double>(Clk::now() - t0).count() > secCap) {
                            capped = true; return false;
                        }
                    }
                    if (g == C.gapLen) {
                        leaves++;
                        // Check W1S state synchronization across the first trigger inside W1S (i in 0..w1sLen-2):
                        // Note: overlap cells W1[63..63+ovLen) have flags ovFlags[0..ovLen-1], which are already in
                        // fTrig if any of ovFlags[0..min(ovLen, w1sLen-1-30)-1] == 1 (since ovFlags == W1[33..33+ovLen)).
                        if (R.kind != 0) {
                            int ft = fTrig;
                            if (ft < 0) {
                                // Check if any overlap cell (excluding the very last cell of W1S) triggers
                                int period = C.h5Len - C.w1sOff + C.gapLen;
                                for (int k = 0; k < ovLen && period + k < C.w1sLen - 1; k++) {
                                    if (ovFlags[k]) { ft = period + k; break; }
                                }
                            }
                            if (ft >= 0) {
                                int sA = st33, sB = stW;
                                if (R.kind == 2) {
                                    sA = min(st33 + ft, R.nB - 1);
                                    sB = min(stW + ft, R.nB - 1);
                                }
                                if (!R.eqB[sA][sB]) return false;
                            }
                        }
                        Perm hW1 = mul(fW, inv(f33));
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
                        Perm fWov = fW;
                        int stOv = stW;
                        for (int k = 0; k < ovLen; k++) {
                            int z = ovFlags[k];
                            int x = C.w1sB[k];
                            M win = z ? bit(fWov[J]) : img(fWov, ORD);
                            if (!(fullD[x] &= win)) return false;
                            fWov = mul(fWov, z ? R.Btab[stOv] : R.U0);
                            stOv = R.nextState(stOv, z);
                        }
                        checks++;
                        return finishPhysical(fullD, h5Map, hW1, nodes, capped, out.forkDeck, out.initDeck);
                    }
                    int x = C.gapW[g];
                    int w1sIdx = (C.h5Len - C.w1sOff) + g;
                    for (int z = 0; z < 2 && !capped; z++) {
                        array<M, 32> nxt = cd;
                        M win = z ? bit(fW[J]) : img(fW, ORD);
                        if (!fh.narrow(nxt, x, win)) continue;
                        Perm fWn = mul(fW, z ? R.Btab[stW] : R.U0);
                        if (!fh.narrow(nxt, x, img(fWn, remW[C.h5Len + g + 1][x]))) continue;
                        if (!fh.singles(nxt)) continue;
                        int nfTrig = (fTrig >= 0) ? fTrig : (z && w1sIdx < C.w1sLen - 1 ? w1sIdx : -1);
                        if (self(self, g + 1, fWn, R.nextState(stW, z), nfTrig, nxt)) {
                            curGap |= (z << g);
                            return true;
                        }
                    }
                    return false;
                };

                auto dfsH5 = [&](auto &self, int t, const Perm &fW, const Perm &fE, int stW, int stE,
                                 int fTrig, const array<M, 32> &cd) -> bool {
                    if ((++nodes & 1023) == 0) {
                        if (nodes > nodeCap || chrono::duration<double>(Clk::now() - t0).count() > secCap) {
                            capped = true; return false;
                        }
                    }
                    if (t == C.w1sOff) { f33 = fW; st33 = stW; }
                    if (t == C.h5Len) {
                        fE28 = fE;
                        return dfsGap(dfsGap, 0, fW, stW, fTrig, cd);
                    }
                    int x = C.h5W[t], y = C.h5E[t];
                    for (int z = 0; z < 2 && !capped; z++) {
                        // For H5 to stay a single relative map across a trigger before the final cell,
                        // both streams must apply the same trigger permutation Btab[stW] == Btab[stE].
                        if (z == 1 && t < C.h5Len - 1 && !R.eqB[stW][stE]) continue;
                        array<M, 32> nxt = cd;
                        M winW = z ? bit(fW[J]) : img(fW, ORD);
                        if (!fh.narrow(nxt, x, winW)) continue;
                        Perm fWn = mul(fW, z ? R.Btab[stW] : R.U0);
                        Perm fEn = mul(fE, z ? R.Btab[stE] : R.U0);
                        if (!fh.narrow(nxt, x, img(fWn, remW[t + 1][x]))) continue;
                        if (!fh.narrow(nxt, y, img(fEn, remE[t + 1][y]))) continue;
                        if (!fh.singles(nxt)) continue;
                        if (t >= C.w1sOff && t < C.w1sOff + ovLen) ovFlags[t - C.w1sOff] = z;
                        int nfTrig = fTrig;
                        if (nfTrig < 0 && z && t >= C.w1sOff && (t - C.w1sOff) < C.w1sLen - 1)
                            nfTrig = t - C.w1sOff;
                        if (self(self, t + 1, fWn, fEn, R.nextState(stW, z), R.nextState(stE, z), nfTrig, nxt)) {
                            curH5 |= (uint64_t(z) << t);
                            return true;
                        }
                    }
                    return false;
                };

                if (dfsH5(dfsH5, 0, aw.f, ae.f, aw.endSt, ae.endSt, -1, fh.starts)) {
                    hit = true;
                    out.st0 = st0;
                    out.mw = aw.code; out.me = ae.code;
                    out.h5Flags = curH5; out.gapFlags = curGap;
                }
            }
        }
    }

    out.status = hit ? 1 : (capped ? 2 : 0);
    out.nodes = nodes; out.leaves = leaves; out.checks = checks;
    out.seconds = chrono::duration<double>(Clk::now() - t0).count();
    return out;
}

int main(int argc, char **argv) {
    // Args: corpus rules out useOpen useTail nodeCap secCap threads
    if (argc < 9) {
        cerr << "usage: c1ext corpus rules out useOpen useTail nodeCap secCap threads\n";
        return 2;
    }
    Corpus C;
    if (!C.load(argv[1])) { cerr << "corpus load failed\n"; return 3; }
    int useOpen = atoi(argv[4]), useTail = atoi(argv[5]);
    long long nodeCap = atoll(argv[6]);
    double secCap = atof(argv[7]);
    int threads = atoi(argv[8]);

    vector<Rule> rules;
    {
        ifstream rf(argv[2]);
        int id, kind, K, trigSlot, nB;
        while (rf >> id >> kind >> K >> trigSlot >> nB) {
            Rule r; r.id = id; r.kind = kind; r.K = K; r.trigSlot = trigSlot; r.nB = nB;
            for (int i = 0; i < N; i++) { int v; rf >> v; r.U0[i] = v; }
            r.V0 = inv(r.U0);
            r.Btab.resize(nB); r.Vtab.resize(nB);
            for (int k = 0; k < nB; k++) {
                for (int i = 0; i < N; i++) { int v; rf >> v; r.Btab[k][i] = v; }
                r.Vtab[k] = inv(r.Btab[k]);
            }
            for (int i = 0; i < N; i++) {
                M bu = 0, vu = 0;
                for (int k = 0; k < nB; k++) { bu |= bit(r.Btab[k][i]); vu |= bit(r.Vtab[k][i]); }
                r.Bunion[i] = bu; r.Vunion[i] = vu;
            }
            r.eqB.assign(nB, vector<uint8_t>(nB, 0));
            for (int a = 0; a < nB; a++)
                for (int b = 0; b < nB; b++)
                    r.eqB[a][b] = (r.Btab[a] == r.Btab[b]);
            r.TRIG = bit(trigSlot);
            r.ORD = (bit(K) - 1) ^ r.TRIG;
            rules.push_back(move(r));
        }
    }
    vector<RuleResult> results(rules.size());
    #pragma omp parallel for schedule(dynamic, 1) num_threads(threads)
    for (int i = 0; i < (int)rules.size(); i++) {
        results[i] = solveRule(C, rules[i], useOpen, useTail, nodeCap, secCap);
    }
    ofstream out(argv[3]);
    int cnt[3]{};
    for (const auto &r : results) {
        cnt[r.status]++;
        out << r.id << ' ' << r.status << ' ' << r.forkSurv << ' ' << r.nodes << ' '
            << r.leaves << ' ' << r.checks << ' ' << r.seconds;
        if (r.status == 1) {
            out << ' ' << r.st0 << ' ' << r.mw << ' ' << r.me << ' ' << r.h5Flags << ' ' << r.gapFlags;
            for (int i = 0; i < N; i++) out << ' ' << int(r.initDeck[i]);
            for (int i = 0; i < N; i++) out << ' ' << int(r.forkDeck[i]);
        }
        out << '\n';
    }
    cout << "total=" << rules.size() << " NO=" << cnt[0] << " SAT=" << cnt[1] << " CAP=" << cnt[2] << endl;
    return 0;
}
