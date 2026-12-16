#include <algorithm>
#include <array>
#include <cstdint>
#include <iostream>
#include <numeric>
#include <vector>

constexpr int N = 83;
using Mask = unsigned __int128;
constexpr Mask all = (Mask(1) << N) - 1;
using Chart = std::array<int, N>;
using Axes = std::array<int, 3>;
using Digits = std::array<int, 5>;
using Rows = std::vector<std::vector<int>>;

int mod(int n) {
    return (n + N) % N;
}

int low(Mask m) {
    auto lo = static_cast<uint64_t>(m);
    return lo ? __builtin_ctzll(lo) : 64 + __builtin_ctzll(static_cast<uint64_t>(m >> 64));
}

Mask rotate(Mask m, int n) {
    return ((m << n) & all) | (m >> (N - n));
}

std::vector<Digits> directions(int n) {
    std::vector<Digits> result;
    Digits p{0, 1, 2, 3, 4};
    do {
        result.push_back(p);
    } while (std::next_permutation(p.begin(), p.begin() + n));
    return result;
}

std::array<int, 3> digits(int c) {
    return {c / 25, (c / 5) % 5, c % 5};
}

Chart build(const Axes& axes, const std::array<const Digits*, 3>& orders) {
    Chart q;
    std::array<int, N> values;
    for (int c = 0; c < N; ++c) {
        auto tuple = digits(c);
        int rank = 0;
        for (int axis : axes) rank = 5*rank + (*orders[axis])[tuple[axis]];
        values[c] = rank;
    }
    std::array<int, 125> rank{};
    for (int p : values) rank[p] = 1;
    int sum = 0;
    for (int& n : rank) {
        int present = n;
        n = sum;
        sum += present;
    }
    for (int c = 0; c < N; ++c) q[c] = rank[values[c]];
    return q;
}

struct Result {
    long long early = 0, physical = 0;
    int frontier = 0;
    std::vector<std::array<int, 7>> candidates;
};

struct Evaluator {
    Rows rows, columns;

    explicit Evaluator(Rows input) : rows(std::move(input)) {
        for (auto& row : rows) {
            columns.resize(std::max(columns.size(), row.size()));
            for (int t = 0; t < int(row.size()); ++t) columns[t].push_back(row[t]);
        }
        for (auto& col : columns) {
            std::sort(col.begin(), col.end());
            col.erase(std::unique(col.begin(), col.end()), col.end());
        }
        std::stable_sort(rows.begin(), rows.end(), [](auto& a, auto& b) { return a.size() < b.size(); });
    }

    int replay(const Chart& q, int s, int v, int shift, int width) const {
        int smallest = int(columns.size());
        for (auto& row : rows) {
            int sign = 1, b = shift;
            int t = 0;
            for (int c : row) {
                int i = mod(sign * (q[c] - b));
                if (i >= width) {
                    smallest = std::min(smallest, t);
                    break;
                }
                b = mod(b + sign * (i ? s : v));
                if (!i) sign = -sign;
                ++t;
            }
        }
        return smallest;
    }

    void scan(const Chart& q, const std::array<int, 4>& spec, Result& out) const {
        for (int s = 1; s < N; ++s) {
            int width = std::min(s, 84-s);
            Mask active = (Mask(1) << width) - 1;
            Mask live = all;
            int b = 0;
            for (int t = 0; t < int(columns.size()) && live; ++t) {
                Mask triggers = 0;
                for (int c : columns[t]) {
                    int off = mod(q[c]-b);
                    live &= rotate(active, mod(off - width + 1));
                    if (!live) break;
                    triggers |= Mask(1) << off;
                }
                if (!live) break;
                out.frontier = std::max(out.frontier, t+1);
                Mask starts = live & triggers;
                live &= ~triggers;
                while (starts) {
                    int shift = low(starts);
                    starts &= starts - 1;
                    ++out.early;
                    int trigger_anchor = mod(shift + b);
                    Mask offsets = all ^ 1;
                    for (auto& row : rows) {
                        if (t + 1 < int(row.size()) && q[row[t]] == trigger_anchor) {
                            int next = mod(q[row[t+1]] - trigger_anchor);
                            offsets &= rotate(active, next);
                        }
                    }
                    while (offsets) {
                        int v = low(offsets);
                        offsets &= offsets - 1;
                        int bound = std::min(width, v);
                        int status = replay(q, s, v, shift, bound);
                        if (status == int(columns.size())) {
                            ++out.physical;
                            out.candidates.push_back({spec[0], spec[1], spec[2], spec[3],
                                                      s, v, shift});
                        }
                    }
                }
                b = mod(b+s);
            }
            // With no trigger, every offset v >= the width gives the same trajectory.
            while (live) {
                int shift = low(live);
                live &= live - 1;
                for (int v = 1; v < N; ++v) {
                    if (replay(q, s, v, shift, std::min(width, v)) == int(columns.size())) {
                        ++out.physical;
                        out.candidates.push_back({spec[0], spec[1], spec[2], spec[3],
                                                  s, v, shift});
                    }
                }
            }
        }
    }
};

int main() {
    int n, full;
    std::cin >> n >> full;
    Rows rows(n);
    for (auto& row : rows) {
        int len;
        std::cin >> len;
        row.resize(len);
        for (int& i : row) std::cin >> i;
    }
    Evaluator eval(std::move(rows));
    std::vector<Axes> orders;
    Axes permutation{0, 1, 2};
    do {
        orders.push_back(permutation);
    } while (std::next_permutation(permutation.begin(), permutation.end()));
    std::array<std::vector<Digits>, 3> maps{directions(4), directions(5), directions(5)};
    std::vector<std::array<int, 5>> prefixes;
    if (full) {
        for (int a = 0; a < 6; ++a) {
            for (int i = 0; i < 24; ++i) {
                for (int j = 0; j < 120; ++j) prefixes.push_back({a, i, j, 0, 120});
            }
        }
    } else {
        int a, i, j, k;
        while (std::cin >> a >> i >> j >> k) prefixes.push_back({a, i, j, k, k+1});
    }
    long long scanned = 0, early = 0, physical = 0;
    int frontier = 0;
    #pragma omp parallel for schedule(dynamic) reduction(+:scanned,early,physical) reduction(max:frontier)
    for (int i = 0; i < int(prefixes.size()); ++i) {
        auto [a, x, y, start, stop] = prefixes[i];
        Result result;
        for (int z = start; z < stop; ++z) {
            Chart chart = build(orders[a], {&maps[0][x], &maps[1][y], &maps[2][z]});
            eval.scan(chart, {a, x, y, z}, result);
            ++scanned;
        }
        early += result.early;
        physical += result.physical;
        frontier = std::max(frontier, result.frontier);
        #pragma omp critical
        for (auto& c : result.candidates) {
            for (int a : c) std::cout << a << ' ';
            std::cout << '\n';
        }
    }
    std::cout << "TOTAL " << scanned << ' ' << early << ' ' << physical << ' ' << frontier << '\n';
}
