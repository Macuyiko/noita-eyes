// Arbitrary-deck (S_83) Cluster-1 (H5 + W1S) solver for OMIT_PREV R3.
// Model: on t=0, q=83; on t>=1, q=pos(c_{t-1}) in P_t.
// Plaintext p in [0, K) picks slot = (p < q ? p : p+1), emits P_t[slot],
// then P_{t+1} = P_t o (B if p==0 else R_s).
// Exact forward OMIT_PREV verification is run on every packed candidate deck.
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
constexpr int MAXC = N;
using U64 = uint64_t;
using M = __uint128_t;
using Perm = array<uint8_t, N>;
using Doms = array<M, N>;

static inline M bit(int i) { return M(1) << i; }
constexpr M ALL = (M(1) << N) - 1;
static inline int low(M m) { return U64(m) ? __builtin_ctzll(U64(m)) : 64 + __builtin_ctzll(U64(m >> 64)); }
static inline int pop(M m) { return __builtin_popcountll(U64(m)) + __builtin_popcountll(U64(m >> 64)); }

static inline Perm mul(const Perm &a, const Perm &b) {
    Perm c; for (int i = 0; i < N; i++) c[i] = a[b[i]]; return c;
}
static inline Perm inv(const Perm &a) {
    Perm b; for (int i = 0; i < N; i++) b[a[i]] = i; return b;
}
static inline M img(const Perm &a, M u) {
    M v = 0; while (u) { int j = low(u); u &= u - 1; v |= bit(a[j]); } return v;
}

struct Corpus {
    int opLen, pwLen, peLen, h5Len, gapLen, w1sLen, w1sOff, tailWLen, tailELen;
    vector<int> op, privW, privE, h5W, h5E, gapW, w1sA, w1sB, tailW, tailE;
    vector<int> fullW, fullE;       // from raw 29 / raw 34 onward
    vector<int> bodyW, bodyE;       // full bodies from raw 1 onward (for exact literal check)
    vector<pair<int, int>> h5Edges, w1sEdges;
    vector<int> active, coreCards;
    int h5To[N], h5From[N], w1To[N], w1From[N];

    bool load(const string &path, int h5Skip, int w1sSkip) {
        ifstream in(path);
        auto rd = [&](vector<int> &v, int &len) { in >> len; v.resize(len); for (int &x : v) in >> x; };
        rd(op, opLen); rd(privW, pwLen); rd(privE, peLen);
        rd(h5W, h5Len); rd(h5E, h5Len);
        in >> w1sOff;
        rd(gapW, gapLen); rd(w1sB, w1sLen);
        rd(tailW, tailWLen); rd(tailE, tailELen);
        if (!in) return false;

        w1sA.clear();
        for (int i = w1sOff; i < h5Len && (int)w1sA.size() < w1sLen; i++) w1sA.push_back(h5W[i]);
        for (int x : gapW) if ((int)w1sA.size() < w1sLen) w1sA.push_back(x);
        for (int i = 0; (int)w1sA.size() < w1sLen; i++) w1sA.push_back(w1sB[i]);

        fullW.clear();
        for (int x : h5W) fullW.push_back(x);
        for (int x : gapW) fullW.push_back(x);
        for (int x : w1sB) fullW.push_back(x);
        for (int x : tailW) fullW.push_back(x);

        fullE.clear();
        for (int x : h5E) fullE.push_back(x);
        for (int x : tailE) fullE.push_back(x);

        bodyW = op; bodyW.insert(bodyW.end(), privW.begin(), privW.end()); bodyW.insert(bodyW.end(), fullW.begin(), fullW.end());
        bodyE = op; bodyE.insert(bodyE.end(), privE.begin(), privE.end()); bodyE.insert(bodyE.end(), fullE.begin(), fullE.end());

        auto addUniq = [](const vector<int> &a, const vector<int> &b, vector<pair<int, int>> &out, int *to, int *fr, int skip) {
            out.clear(); fill(to, to + N, -1); fill(fr, fr + N, -1);
            if (skip < 0 || size_t(skip) > a.size()) return false;
            for (size_t i = skip; i < a.size(); i++) {
                if ((to[a[i]] >= 0 && to[a[i]] != b[i]) || (fr[b[i]] >= 0 && fr[b[i]] != a[i])) return false;
                to[a[i]] = b[i]; fr[b[i]] = a[i];
            }
            for (int x = 0; x < N; x++) if (to[x] >= 0) out.emplace_back(x, to[x]);
            return true;
        };
        if (!addUniq(h5W, h5E, h5Edges, h5To, h5From, h5Skip)) return false;
        fill(w1To, w1To + N, -1); fill(w1From, w1From + N, -1);
        if (w1sLen > 0 && !addUniq(w1sA, w1sB, w1sEdges, w1To, w1From, w1sSkip)) return false;

        bool act[N]{}, cor[N]{};
        for (int x : op) act[x] = true;
        for (int x : privW) act[x] = true;
        for (int x : privE) act[x] = true;
        for (int x : h5W) act[x] = cor[x] = true;
        for (int x : h5E) act[x] = cor[x] = true;
        for (int x : gapW) act[x] = cor[x] = true;
        for (int x : w1sB) act[x] = true;
        // Include immediate predecessor of h5W[0] (privW.back()) in coreCards for exact OMIT_PREV trigger check
        if (!privW.empty()) cor[privW.back()] = true;
        active.clear(); coreCards.clear();
        for (int c = 0; c < N; c++) { if (act[c]) active.push_back(c); if (cor[c]) coreCards.push_back(c); }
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
        Perm im1 = inv(m1), im2 = inv(m2), I; iota(I.begin(), I.end(), 0);
        vector<pair<int, Perm>> adj[N];
        for (auto [x, y] : e1) { adj[x].push_back({y, m1}); adj[y].push_back({x, im1}); }
        for (auto [x, y] : e2) { adj[x].push_back({y, m2}); adj[y].push_back({x, im2}); }
        fill(group, group + N, -1); n = 0;
        for (int root : cards) {
            if (group[root] >= 0) continue;
            int k = n++; auto &vs = vars[k]; vs.clear();
            vs.push_back(root); pos[root] = I; group[root] = k;
            M ok = allowed[root];
            for (size_t t = 0; t < vs.size(); t++) {
                int x = vs[t];
                for (auto &[y, mp] : adj[x]) {
                    if (group[y] < 0) { group[y] = k; vs.push_back(y); pos[y] = mul(mp, pos[x]); }
                    else {
                        M use = 0;
                        for (M u = ok; u; u &= u - 1) { int s = low(u); if (pos[y][s] == mp[pos[x][s]]) use |= bit(s); }
                        ok = use;
                    }
                    if (!ok) return false;
                }
            }
            for (int s = 0; s < N; s++) occ[k][s] = 0;
            for (int x : vs) {
                base[x] = inv(pos[x]); M keep = 0;
                for (M u = ok; u; u &= u - 1) {
                    int s = low(u); M b = bit(pos[x][s]);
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
            again = false; M taken = 0;
            for (int k = 0; k < n; k++) {
                M v = d[k]; if (!v) return false;
                if (!(v & (v - 1))) { M f = occ[k][low(v)]; if (taken & f) return false; taken |= f; }
            }
            for (int k = 0; k < n; k++) if (d[k] & (d[k] - 1)) {
                M keep = 0;
                for (M u = d[k]; u; u &= u - 1) { int s = low(u); if (!(taken & occ[k][s])) keep |= bit(s); }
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
    vector<int> vars[MAXC];
    Perm pos[N], base[N];
    M occ[MAXC][N];
    array<M, MAXC> starts{};
    M extPinned = 0;

    bool init(const Corpus &C, const Perm &h5Map, const Doms &allowed) {
        Perm im = inv(h5Map), I; iota(I.begin(), I.end(), 0);
        fill(group, group + N, -1); n = 0; extPinned = 0;
        for (int c : C.active) {
            bool inCore = false;
            for (int u : C.coreCards) if (u == c) { inCore = true; break; }
            if (!inCore) {
                M q = allowed[c]; if (!q) return false;
                if (!(q & (q - 1))) { if (extPinned & q) return false; extPinned |= q; }
            }
        }
        for (int root : C.coreCards) {
            if (group[root] >= 0) continue;
            int k = n++; if (k >= MAXC) return false;
            auto &vs = vars[k]; vs.clear();
            vs.push_back(root); pos[root] = I; group[root] = k;
            M ok = allowed[root] & ~extPinned;
            for (size_t t = 0; t < vs.size(); t++) {
                int x = vs[t];
                int nb[2] = { C.h5To[x], C.h5From[x] };
                const Perm *mp[2] = { &h5Map, &im };
                for (int dir = 0; dir < 2; dir++) {
                    int y = nb[dir]; if (y < 0) continue;
                    if (group[y] < 0) { group[y] = k; vs.push_back(y); pos[y] = mul(*mp[dir], pos[x]); }
                    else {
                        M use = 0;
                        for (M u = ok; u; u &= u - 1) { int s = low(u); if (pos[y][s] == (*mp[dir])[pos[x][s]]) use |= bit(s); }
                        ok = use;
                    }
                    if (!ok) return false;
                }
            }
            for (int s = 0; s < N; s++) occ[k][s] = 0;
            for (int x : vs) {
                base[x] = inv(pos[x]); M keep = 0; M ax = allowed[x] & ~extPinned;
                for (M u = ok; u; u &= u - 1) {
                    int s = low(u); M b = bit(pos[x][s]);
                    if ((ax & b) && !(occ[k][s] & b)) { keep |= bit(s); occ[k][s] |= b; }
                }
                if (!(ok = keep)) return false;
            }
            starts[k] = ok;
        }
        return singles(starts);
    }

    inline bool narrow(array<M, MAXC> &d, int c, M slots) const {
        int k = group[c]; M dk = d[k];
        if (pop(dk) < pop(slots)) {
            M keep = 0;
            for (M u = dk; u; u &= u - 1) { int s = low(u); if (slots & bit(pos[c][s])) keep |= bit(s); }
            d[k] = keep; return keep != 0;
        }
        d[k] = dk & img(base[c], slots); return d[k] != 0;
    }

    inline bool singles(array<M, MAXC> &d) const {
        bool again = true;
        while (again) {
            again = false; M taken = extPinned;
            for (int k = 0; k < n; k++) {
                M v = d[k]; if (!v) return false;
                if (!(v & (v - 1))) { M f = occ[k][low(v)]; if (taken & f) return false; taken |= f; }
            }
            for (int k = 0; k < n; k++) if (d[k] & (d[k] - 1)) {
                M keep = 0;
                for (M u = d[k]; u; u &= u - 1) { int s = low(u); if (!(taken & occ[k][s])) keep |= bit(s); }
                if (!keep) return false;
                if (!(keep & (keep - 1))) again = true;
                d[k] = keep;
            }
        }
        return true;
    }

    void unpack(const array<M, MAXC> &d, const Doms &baseDom, Doms &out) const {
        out = baseDom; M taken = extPinned;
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
    M ORD_FIRST, ORD_OMIT, TRIG_OMIT; // ORD_FIRST = 1..K-1, ORD_OMIT = 1..K, TRIG_OMIT = {0,1}
};

struct RuleResult {
    int id = 0, status = 0;
    long long forkSurv = 0, nodes = 0, leaves = 0, checks = 0;
    double seconds = 0;
    int mw = -1, me = -1;
    uint64_t h5Flags = 0;
    int gapFlags = 0;
    Perm forkDeck{}, initDeck{};
};

// Exact literal forward OMIT_PREV check on a packed raw-1 deck.
static bool literalVerify(const Corpus &C, const Rule &R, const Perm &initDeck) {
    auto runOne = [&](const vector<int> &ct, int len, vector<int> &hs) -> bool {
        Perm pos = inv(initDeck);
        hs.resize(len);
        for (int t = 0; t < len; t++) {
            int sl = pos[ct[t]];
            int q = (t == 0) ? N : pos[ct[t - 1]];
            if (sl == q) return false;
            int p = (sl < q) ? sl : sl - 1;
            if (p >= R.K) return false;
            hs[t] = p;
            const Perm &st = (p == 0) ? R.V[1] : R.V[0];
            for (int c = 0; c < N; c++) pos[c] = st[pos[c]];
        }
        return true;
    };
    vector<int> hsW, hsE;
    int wNeed = C.opLen + C.pwLen + C.h5Len + C.gapLen + C.w1sLen;
    int eNeed = C.opLen + C.peLen + C.h5Len;
    if (!runOne(C.bodyW, wNeed, hsW) || !runOne(C.bodyE, eNeed, hsE)) return false;
    for (int i = 0; i < C.opLen; i++) if (hsW[i] != hsE[i]) return false;
    for (int i = 0; i < C.h5Len; i++) if (hsW[C.opLen + C.pwLen + i] != hsE[C.opLen + C.peLen + i]) return false;
    int s1 = C.opLen + C.pwLen + C.w1sOff;
    int s2 = C.opLen + C.pwLen + C.h5Len + C.gapLen;
    for (int i = 0; i < C.w1sLen; i++) if (hsW[s1 + i] != hsW[s2 + i]) return false;
    return true;
}

static RuleResult solveRule(const Corpus &C, const Rule &R, int useOpen, int useTail,
                            long long nodeCap, double secCap) {
    using Clk = chrono::steady_clock;
    auto t0 = Clk::now();
    RuleResult out; out.id = R.id;
    Perm I; iota(I.begin(), I.end(), 0);

    // 1. Sound 1-card OMIT_PREV forward opening & backward future domains.
    Doms openD; openD.fill(ALL);
    if (useOpen) {
        for (int c : C.active) {
            M m = ALL;
            for (int t = 0; t < C.opLen; t++) {
                int x = C.op[t], prev = (t == 0) ? -1 : C.op[t - 1];
                M a0 = (x == c) ? (t == 0 ? R.ORD_FIRST : R.ORD_OMIT) : ALL;
                M a1 = (x == c) ? (t == 0 ? bit(0) : R.TRIG_OMIT) : ((c == prev) ? ALL : (ALL ^ bit(0)));
                m = img(R.V[0], m & a0) | img(R.V[1], m & a1);
            }
            openD[c] = m;
        }
    }

    auto bwdOmit = [&](M m, int x, int prev, int c) -> M {
        M a0 = (x == c) ? R.ORD_OMIT : ALL;
        M a1 = (x == c) ? R.TRIG_OMIT : ((c == prev) ? ALL : (ALL ^ bit(0)));
        return (img(R.U[0], m) & a0) | (img(R.U[1], m) & a1);
    };

    int nW = C.fullW.size(), nE = C.fullE.size();
    int wKeep = C.h5Len + C.gapLen + 1;
    int eKeep = C.h5Len + 1;
    vector<Doms> remW(wKeep), remE(eKeep);
    for (int t = 0; t < wKeep; t++) remW[t].fill(ALL);
    for (int t = 0; t < eKeep; t++) remE[t].fill(ALL);

    for (int c : C.active) {
        M m = ALL;
        int wEnd = useTail ? nW : (C.h5Len + C.gapLen + C.w1sLen);
        for (int t = wEnd - 1; t >= 0; t--) {
            if (t + 1 < wKeep) remW[t + 1][c] = m;
            int prev = (t == 0) ? C.privW.back() : C.fullW[t - 1];
            m = bwdOmit(m, C.fullW[t], prev, c);
        }
        remW[0][c] = m;

        m = ALL;
        int eEnd = useTail ? nE : C.h5Len;
        for (int t = eEnd - 1; t >= 0; t--) {
            if (t + 1 < eKeep) remE[t + 1][c] = m;
            int prev = (t == 0) ? C.privE.back() : C.fullE[t - 1];
            m = bwdOmit(m, C.fullE[t], prev, c);
        }
        remE[0][c] = m;
    }

    // 2. Private arms (exact OMIT_PREV slot bounds; on z=1 use sound TRIG_OMIT={0,1}).
    struct Arm { int code; Perm f; Doms d; };
    vector<Arm> armsW, armsE;
    auto buildArms = [&](const vector<int> &priv, const Doms &rem0, vector<Arm> &dst) {
        int L = priv.size();
        for (int m = 0; m < (1 << L); m++) {
            Arm a; a.code = m; a.f = I; a.d = openD;
            bool ok = true;
            for (int i = 0; i < L; i++) {
                int z = (m >> i) & 1;
                int prev = (i == 0) ? C.op.back() : priv[i - 1];
                bool prevCanBe0 = (a.d[prev] & bit(a.f[0])) != 0;
                M win = z ? (prevCanBe0 ? img(a.f, R.TRIG_OMIT) : bit(a.f[0])) : img(a.f, R.ORD_OMIT);
                if (!(a.d[priv[i]] &= win)) { ok = false; break; }
                a.f = mul(a.f, R.U[z]);
            }
            if (!ok) continue;
            M pinned = 0;
            for (int c : C.active) {
                M q = a.d[c] &= img(a.f, rem0[c]);
                if (!q) { ok = false; break; }
                if (!(q & (q - 1))) { if (pinned & q) { ok = false; break; } pinned |= q; }
            }
            if (ok) dst.push_back(a);
        }
    };
    buildArms(C.privW, remW[0], armsW);
    buildArms(C.privE, remE[0], armsE);

    M preOpenOrdFirst = img(R.V[0], R.ORD_FIRST);
    M preOpenOrdOmit = img(R.V[0], R.ORD_OMIT);
    M preOpenTrigOmit = img(R.V[1], R.TRIG_OMIT);
    int preOpenTrig0 = R.V[1][0];
    long long forkStart = 0;
    bool incomplete = false;
    auto limitHit = [&](long long nodes) {
        return nodes > nodeCap || nodes - forkStart >= 24000 ||
               ((nodes & 1023) == 0 && chrono::duration<double>(Clk::now() - t0).count() > secCap);
    };

    auto finishPhysical = [&](const Doms &d, const Perm &h5Map, const Perm &hW1,
                              long long &pnodes, bool &pcapped, Perm &forkDeck, Perm &initDeck) -> bool {
        Charts ch;
        if (!ch.init(C.h5Edges, h5Map, C.w1sEdges, hW1, d, C.active)) return false;
        auto pack = [&](auto &self, Doms cd, const Perm &revF) -> bool {
            if (limitHit(++pnodes)) { pcapped = true; return false; }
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
                for (int i = 0; i < N; i++) initDeck[i] = useOpen ? forkDeck[revF[i]] : forkDeck[i];
                return literalVerify(C, R, initDeck);
            }
            for (M u = cd[pick]; u && !pcapped; u &= u - 1) {
                Doms nxt = cd; nxt[pick] = bit(low(u));
                if (self(self, nxt, revF)) return true;
            }
            return false;
        };
        auto revOpen = [&](auto &self, int o, const Perm &revF, Doms cd) -> bool {
            if (limitHit(++pnodes)) { pcapped = true; return false; }
            if (!ch.singles(cd)) return false;
            if (!useOpen || o == C.opLen) return pack(pack, cd, revF);
            int idx = C.opLen - 1 - o;
            int x = C.op[idx];
            int k = ch.group[x];
            bool prevCanBe0 = (idx > 0);
            if (idx > 0) {
                int pr = C.op[idx - 1], kp = ch.group[pr];
                if (kp >= 0 && !(cd[kp] & bit(ch.base[pr][revF[preOpenTrig0]]))) prevCanBe0 = false;
            }
            M a0 = img(revF, idx == 0 ? preOpenOrdFirst : preOpenOrdOmit);
            M a1 = (!prevCanBe0) ? bit(revF[preOpenTrig0]) : img(revF, preOpenTrigOmit);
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

    bool capped = false, hit = false;
    long long nodes = 0, leaves = 0, checks = 0;
    FastH5 fh;

    vector<pair<int,int>> forks;
    for (int w = 0; w < int(armsW.size()); ++w)
        for (int e = 0; e < int(armsE.size()); ++e) forks.emplace_back(w,e);
    stable_sort(forks.begin(),forks.end(),[&](const auto &a,const auto &b) {
        auto marks = [&](const auto &q) {
            return __builtin_popcount(armsW[q.first].code) + __builtin_popcount(armsE[q.second].code);
        };
        return marks(a)<marks(b);
    });
    for (auto [w,e] : forks) {
            if (hit) break;
            if (nodes >= nodeCap || chrono::duration<double>(Clk::now()-t0).count() >= secCap) {
                incomplete = true;
                break;
            }
            capped = false;
            forkStart = nodes;
            const auto &aw = armsW[w], &ae = armsE[e];
            if (C.privW[0] != C.privE[0] && (aw.code & ae.code & 1)) continue;
            Doms d0; d0.fill(ALL);
            M occ = 0; bool ok = true;
            for (int c : C.active) {
                M q = d0[c] = aw.d[c] & ae.d[c];
                if (!q) { ok = false; break; }
                if (!(q & (q - 1))) { if (occ & q) { ok = false; break; } occ |= q; }
            }
            if (!ok) continue;
            Perm h5Map = mul(ae.f, inv(aw.f));
            if (!fh.init(C, h5Map, d0)) continue;
            out.forkSurv++;

            Perm f33{}, fE28{};
            uint64_t curH5 = 0;
            int curGap = 0;
            vector<int> h5Flags(C.h5Len), gapFlags(C.gapLen);

            // Exact OMIT_PREV trigger narrowing: either x at fW[0], OR (x at fW[1] AND prev at fW[0]).
            auto applyTrigger = [&](const array<M, MAXC> &cd, int x, int prev, const Perm &fW,
                                    array<M, MAXC> sub[2], int &nsub) {
                nsub = 0;
                // Branch 0: x at fW[0]
                {
                    array<M, MAXC> nxt = cd;
                    if (fh.narrow(nxt, x, bit(fW[0])) && fh.singles(nxt)) sub[nsub++] = nxt;
                }
                // Branch 1: x at fW[1] AND prev at fW[0]
                {
                    array<M, MAXC> nxt = cd;
                    if (fh.narrow(nxt, x, bit(fW[1])) && fh.narrow(nxt, prev, bit(fW[0])) && fh.singles(nxt))
                        sub[nsub++] = nxt;
                }
            };

            auto dfsGap = [&](auto &self, int g, const Perm &fW, const array<M, MAXC> &cd) -> bool {
                if (limitHit(++nodes)) { capped = true; return false; }
                if (g == C.gapLen) {
                    leaves++;
                    Perm hW1 = mul(fW, inv(f33));
                    for (auto [u, v] : C.w1sEdges) {
                        int gu = fh.group[u], gv = fh.group[v];
                        if (gu >= 0 && gv >= 0) {
                            M mu = cd[gu], mv = cd[gv];
                            bool pairOk = false;
                            if (gu == gv) {
                                for (M m = mu; m; m &= m - 1) { int s = low(m); if (hW1[fh.pos[u][s]] == fh.pos[v][s]) { pairOk = true; break; } }
                            } else {
                                M imgU = 0;
                                for (M m = mu; m; m &= m - 1) imgU |= bit(hW1[fh.pos[u][low(m)]]);
                                for (M m = mv; m; m &= m - 1) { if (imgU & bit(fh.pos[v][low(m)])) { pairOk = true; break; } }
                            }
                            if (!pairOk) return false;
                        }
                    }
                    Doms fullD; fh.unpack(cd, d0, fullD);
                    for (int c : C.active) {
                        M q = fullD[c] & img(fW, remW[C.h5Len + C.gapLen][c]) & img(fE28, remE[C.h5Len][c]);
                        if (!q) return false;
                        fullD[c] = q;
                    }
                    vector<int> repeat;
                    repeat.reserve(C.w1sLen);
                    for (int t = C.w1sOff; t < C.h5Len && int(repeat.size()) < C.w1sLen; ++t)
                        repeat.push_back(h5Flags[t]);
                    for (int z : gapFlags) {
                        if (int(repeat.size()) == C.w1sLen) break;
                        repeat.push_back(z);
                    }
                    const int period = int(repeat.size());
                    if (C.w1sLen && !period) return false;
                    while (int(repeat.size()) < C.w1sLen)
                        repeat.push_back(repeat[repeat.size() % period]);
                    Perm rstate = fW;
                    const int start = C.opLen + C.pwLen + C.h5Len + C.gapLen;
                    for (int k = 0; k < C.w1sLen; ++k) {
                        const int z = repeat[k], current = C.w1sB[k], prev = C.bodyW[start + k - 1];
                        const M zero = bit(rstate[0]);
                        const M low = img(rstate, bit(R.K) - 1);
                        const bool prevLow = (fullD[prev] & low) != 0;
                        const bool prevZero = (fullD[prev] & zero) != 0;
                        M wins = z ? (prevZero ? img(rstate,R.TRIG_OMIT) : zero)
                                   : img(rstate,prevLow ? R.ORD_OMIT : R.ORD_FIRST);
                        if (!(fullD[current] &= wins)) return false;
                        if (z && !(fullD[current] & zero) && !(fullD[prev] &= zero)) return false;
                        if (!z && !(fullD[current] & low) && !(fullD[prev] &= low)) return false;
                        rstate = mul(rstate,R.U[z]);
                    }
                    checks++;
                    return finishPhysical(fullD, h5Map, hW1, nodes, capped, out.forkDeck, out.initDeck);
                }
                int x = C.gapW[g];
                int prev = (g == 0) ? C.h5W.back() : C.gapW[g - 1];
                int gprev = fh.group[prev];
                // z = 0: x is in 1..K-1 unless prev can be in 0..K-1 (then x can also be at K)
                {
                    bool prevInWin = (gprev < 0) || ((cd[gprev] & img(fh.base[prev], img(fW, bit(R.K) - 1))) != 0);
                    M ordWin = prevInWin ? img(fW, R.ORD_OMIT) : img(fW, R.ORD_FIRST);
                    array<M, MAXC> nxt = cd;
                    if (fh.narrow(nxt, x, ordWin)) {
                        Perm fWn = mul(fW, R.U[0]);
                        if (fh.narrow(nxt, x, img(fWn, remW[C.h5Len + g + 1][x])) && fh.singles(nxt)) {
                            gapFlags[g] = 0;
                            if (self(self, g + 1, fWn, nxt)) return true;
                        }
                    }
                }
                // z = 1: x MUST be at fW[0], UNLESS fW[0] is still in prev's domain (then x can be at fW[1])!
                if (!capped) {
                    bool prevCanBe0 = (gprev < 0) || ((cd[gprev] & bit(fh.base[prev][fW[0]])) != 0);
                    M trigWin = prevCanBe0 ? img(fW, R.TRIG_OMIT) : bit(fW[0]);
                    array<M, MAXC> nxt = cd;
                    if (fh.narrow(nxt, x, trigWin)) {
                        Perm fWn = mul(fW, R.U[1]);
                        if (fh.narrow(nxt, x, img(fWn, remW[C.h5Len + g + 1][x])) && fh.singles(nxt)) {
                            gapFlags[g] = 1;
                            if (self(self, g + 1, fWn, nxt)) { curGap |= (1 << g); return true; }
                        }
                    }
                }
                return false;
            };

            auto dfsH5 = [&](auto &self, int t, const Perm &fW, const Perm &fE, const array<M, MAXC> &cd) -> bool {
                if (limitHit(++nodes)) { capped = true; return false; }
                if (t == C.w1sOff) f33 = fW;
                if (t == C.h5Len) { fE28 = fE; return dfsGap(dfsGap, 0, fW, cd); }
                int x = C.h5W[t], y = C.h5E[t];
                int prev = (t == 0) ? C.privW.back() : C.h5W[t - 1];
                int gprev = fh.group[prev];
                // z = 0
                {
                    bool prevInWin = (gprev < 0) || ((cd[gprev] & img(fh.base[prev], img(fW, bit(R.K) - 1))) != 0);
                    M ordWin = prevInWin ? img(fW, R.ORD_OMIT) : img(fW, R.ORD_FIRST);
                    array<M, MAXC> nxt = cd;
                    if (fh.narrow(nxt, x, ordWin)) {
                        Perm fWn = mul(fW, R.U[0]), fEn = mul(fE, R.U[0]);
                        if (fh.narrow(nxt, x, img(fWn, remW[t + 1][x])) &&
                            fh.narrow(nxt, y, img(fEn, remE[t + 1][y])) && fh.singles(nxt)) {
                            h5Flags[t] = 0;
                            if (self(self, t + 1, fWn, fEn, nxt)) return true;
                        }
                    }
                }
                // z = 1: x MUST be at fW[0], UNLESS fW[0] is still in prev's domain!
                if (!capped) {
                    bool prevCanBe0 = (gprev < 0) || ((cd[gprev] & bit(fh.base[prev][fW[0]])) != 0);
                    M trigWin = prevCanBe0 ? img(fW, R.TRIG_OMIT) : bit(fW[0]);
                    array<M, MAXC> nxt = cd;
                    if (fh.narrow(nxt, x, trigWin)) {
                        Perm fWn = mul(fW, R.U[1]), fEn = mul(fE, R.U[1]);
                        if (fh.narrow(nxt, x, img(fWn, remW[t + 1][x])) &&
                            fh.narrow(nxt, y, img(fEn, remE[t + 1][y])) && fh.singles(nxt)) {
                            h5Flags[t] = 1;
                            if (self(self, t + 1, fWn, fEn, nxt)) { curH5 |= (uint64_t(1) << t); return true; }
                        }
                    }
                }
                return false;
            };

            if (dfsH5(dfsH5, 0, aw.f, ae.f, fh.starts)) {
                hit = true; out.mw = aw.code; out.me = ae.code; out.h5Flags = curH5; out.gapFlags = curGap;
            }
            incomplete = incomplete || capped;
    }

    out.status = hit ? 1 : (incomplete ? 2 : 0);
    out.nodes = nodes; out.leaves = leaves; out.checks = checks;
    out.seconds = chrono::duration<double>(Clk::now() - t0).count();
    return out;
}

int main(int argc, char **argv) {
    if (argc != 11) { cerr << "usage: c1rank corpus rules out useOpen useTail nodeCap secCap threads h5Skip w1sSkip\n"; return 2; }
    Corpus C; if (!C.load(argv[1], atoi(argv[9]), atoi(argv[10]))) { cerr << "corpus load failed\n"; return 3; }
    int useOpen = atoi(argv[4]), useTail = atoi(argv[5]);
    long long nodeCap = atoll(argv[6]); double secCap = atof(argv[7]); int threads = atoi(argv[8]);

    vector<Rule> rules;
    {
        ifstream rf(argv[2]);
        int id, K, s;
        while (rf >> id >> K >> s) {
            Rule r; r.id = id; r.K = K; r.s = s;
            for (int i = 0; i < N; i++) r.U[0][i] = (i + s) % N;
            for (int i = 0; i < N; i++) { int v; rf >> v; r.U[1][i] = v; }
            r.V[0] = inv(r.U[0]); r.V[1] = inv(r.U[1]);
            r.ORD_FIRST = (bit(K) - 1) ^ bit(0);
            r.ORD_OMIT = (bit(min(N, K + 1)) - 1) ^ bit(0);
            r.TRIG_OMIT = bit(0) | bit(1);
            rules.push_back(r);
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
            out << ' ' << r.mw << ' ' << r.me << ' ' << r.h5Flags << ' ' << r.gapFlags;
            for (int i = 0; i < N; i++) out << ' ' << int(r.initDeck[i]);
            for (int i = 0; i < N; i++) out << ' ' << int(r.forkDeck[i]);
        }
        out << '\n';
    }
    cout << "total=" << rules.size() << " NO=" << cnt[0] << " SAT=" << cnt[1] << " CAP=" << cnt[2] << endl;
    return 0;
}
