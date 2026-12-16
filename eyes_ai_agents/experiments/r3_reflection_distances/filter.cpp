#include <algorithm>
#include <array>
#include <cstdint>
#include <iostream>
#include <map>
#include <vector>

using Mask = unsigned __int128;
using Distances = uint64_t;
constexpr int N = 83;
constexpr Mask all = (Mask(1) << N) - 1;
constexpr Distances all_distances = (Distances(1) << 41) - 1;
using Pattern = std::vector<int>;

int mod(int x) {
    return (x % N + N) % N;
}

Mask rotate(Mask x, int k) {
    return ((x << k) & all) | (x >> (N - k));
}

std::map<Pattern, std::vector<Pattern>> group_windows(const std::vector<Pattern>& rows) {
    std::map<Pattern, std::vector<Pattern>> groups;
    for (auto& row : rows) {
        for (int start = 0; start + 1 < int(row.size()); ++start) {
            for (int length = 2; length <= 8 && start + length <= int(row.size()); ++length) {
                if (length > 2 && std::find(row.begin() + start + 1, row.begin() + start + length,
                                            row[start]) == row.begin() + start + length) continue;
                Pattern labels, shape;
                for (int i = start; i < start + length; ++i) {
                    auto iter = std::find(labels.begin(), labels.end(), row[i]);
                    shape.push_back(int(iter - labels.begin()));
                    if (iter == labels.end()) labels.push_back(row[i]);
                }
                groups[shape].push_back(std::move(labels));
            }
        }
    }
    return groups;
}

struct Window {
    using SmallDomains = std::array<Mask, 8>;
    int stride, v, k;
    const Pattern& shape;
    int labels;
    std::array<std::array<Mask, N>, 2> body{};
    SmallDomains domains;
    std::array<std::array<Distances, 8>, 8> possible{};
    bool any = false;

    Window(int stride, int v, int k, const Pattern& shape,
           const std::array<std::array<Mask, N>, 2>& body)
        : stride(stride), v(v), k(k), shape(shape),
          labels(*std::max_element(shape.begin(), shape.end()) + 1), body(body) {
        domains.fill(all);
    }

    bool assignable() const {
        std::array<int, N> used;
        used.fill(-1);
        for (int a = 0; a < labels; ++a) {
            Mask seen = 0;
            auto place = [&](auto&& recurse, int c) -> bool {
                while (Mask available = domains[c] & ~seen) {
                    auto left = static_cast<uint64_t>(available);
                    int i = left ? __builtin_ctzll(left) : 64 + __builtin_ctzll(uint64_t(available >> 64));
                    seen |= Mask(1) << i;
                    if (used[i] < 0 || recurse(recurse, used[i])) {
                        used[i] = c;
                        return true;
                    }
                }
                return false;
            };
            if (!place(place, a)) return false;
        }
        return true;
    }

    void finish() {
        if (!assignable()) return;
        any = true;
        for (int a = 0; a < labels; ++a) {
            for (int b = a + 1; b < labels; ++b) {
                auto& distances = possible[a][b];
                Distances untested = all_distances ^ distances;
                while (untested) {
                    int i = __builtin_ctzll(untested);
                    Distances bit = Distances(1) << i;
                    untested ^= bit;
                    int d = i + 1;
                    if (domains[a] & (rotate(domains[b], d) | rotate(domains[b], N - d))) {
                        distances |= bit;
                    }
                }
            }
        }
    }

    void search(int tick, int sign, int anchor) {
        int label = shape[tick];
        Mask saved = domains[label];
        Mask zero = Mask(1) << anchor;
        Mask normal = body[(sign + 1)/2][anchor];
        if (tick + 1 == int(shape.size())) {
            if ((domains[label] = saved & (zero | normal))) finish();
        } else {
            if ((domains[label] = saved & normal))
                search(tick + 1, sign, mod(anchor + stride*sign));
            if ((domains[label] = saved & zero))
                search(tick + 1, -sign, mod(anchor + v*sign));
        }
        domains[label] = saved;
    }
};

std::array<std::array<Mask, N>, 2> masks(int k) {
    std::array<std::array<Mask, N>, 2> result{};
    for (int sign : {-1, 1}) {
        for (int b = 0; b < N; ++b) {
            for (int slot = 1; slot < k; ++slot) result[(sign + 1)/2][b] |= Mask(1) << mod(b + sign*slot);
        }
    }
    return result;
}

using PairTable = std::array<std::array<Distances, N>, N>;

bool chart_possible(const PairTable& pairs) {
    struct Edge { int a, b; Mask offsets; };
    std::vector<Edge> edges;
    int anchor = 0, second = 1;
    Distances narrowest = all_distances;
    for (int a = 0; a < N; ++a) {
        for (int b = a + 1; b < N; ++b) {
            Distances d = pairs[a][b];
            if (__builtin_popcountll(d) < __builtin_popcountll(narrowest)) {
                anchor = a;
                second = b;
                narrowest = d;
            }
            if (d == all_distances) continue;
            Mask offsets = 0;
            while (d) {
                int shift = __builtin_ctzll(d) + 1;
                offsets |= (Mask(1) << shift) | (Mask(1) << (N - shift));
                d &= d - 1;
            }
            edges.push_back({a, b, offsets});
        }
    }
    auto support = [](Mask domain, Mask offsets) {
        Mask result = 0;
        // Interchanging the two operands leaves the cyclic sum unchanged.
        if (domain == all) return all;
        if (__builtin_popcountll(uint64_t(offsets)) + __builtin_popcountll(uint64_t(offsets >> 64)) <
            __builtin_popcountll(uint64_t(domain)) + __builtin_popcountll(uint64_t(domain >> 64))) {
            std::swap(domain, offsets);
        }
        while (domain) {
            auto low = static_cast<uint64_t>(domain);
            int i = low ? __builtin_ctzll(low) : 64 + __builtin_ctzll(uint64_t(domain >> 64));
            result |= rotate(offsets, i);
            if (result == all) break;
            domain &= domain - 1;
        }
        return result;
    };
    while (narrowest) {
        int d = __builtin_ctzll(narrowest) + 1;
        narrowest &= narrowest - 1;
        std::array<Mask, N> current;
        current.fill(all);
        current[anchor] = 1;
        current[second] = Mask(1) << d;
        bool changed = true, feasible = true;
        while (changed && feasible) {
            changed = false;
            Mask fixed = 0;
            for (auto domain : current) {
                if (!(domain & (domain - 1))) {
                    if (!domain || (domain & fixed)) { feasible = false; break; }
                    fixed |= domain;
                }
            }
            if (!feasible) break;
            for (auto& domain : current) {
                if (domain & (domain - 1)) {
                    Mask next = domain & ~fixed;
                    if (!next) { feasible = false; break; }
                    changed |= next != domain;
                    domain = next;
                }
            }
            if (!feasible) break;
            for (const auto& edge : edges) {
                auto& a = current[edge.a];
                auto& b = current[edge.b];
                Mask next_a = a & support(b, edge.offsets);
                Mask next_b = b & support(next_a, edge.offsets);
                if (!next_a || !next_b) { feasible = false; break; }
                changed |= next_a != a || next_b != b;
                a = next_a;
                b = next_b;
            }
        }
        if (feasible) return true;
    }
    return false;
}

// Independent reset at every window is permitted in this necessary test.
// For each pair the true distance survives every window containing it.
int compare(const std::map<Pattern, std::vector<Pattern>>& windows, int stride, int v, int k) {
    PairTable joint;
    for (auto& row : joint) row.fill(all_distances);
    auto body = masks(k);
    for (const auto& [shape, occurrences] : windows) {
        Window w(stride, v, k, shape, body);
        w.search(0, 1, 0);
        if (!w.any) return 0;
        for (auto& labels : occurrences) {
            for (int a = 0; a < w.labels; ++a) {
                for (int b = a + 1; b < w.labels; ++b) {
                    auto [x, y] = std::minmax(labels[a], labels[b]);
                    if (!(joint[x][y] &= w.possible[a][b])) return 1;
                }
            }
        }
    }
    return chart_possible(joint) ? 3 : 2;
}

int main() {
    std::vector<Pattern> rows(9);
    for (auto& row : rows) {
        int n;
        std::cin >> n;
        row.resize(n);
        for (int& c : row) std::cin >> c;
    }
    auto windows = group_windows(rows);
    std::vector<std::array<int, 3>> cases;
    int s, v, k;
    while (std::cin >> s >> v >> k) cases.push_back({s, v, k});
    std::vector<int> verdict(cases.size());
    #pragma omp parallel for schedule(dynamic)
    for (int i = 0; i < int(cases.size()); ++i) {
        auto [stride, offset, width] = cases[i];
        verdict[i] = compare(windows, stride, offset, width);
    }
    for (int value : verdict) std::cout << value << '\n';
}
