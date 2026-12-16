#include <algorithm>
#include <array>
#include <iostream>
#include <vector>

using Mask = unsigned __int128;
constexpr int N = 83;
constexpr Mask all = (Mask(1) << N) - 1;

Mask rotate(Mask bits, int step) {
    return ((bits << step) & all) | (bits >> (N - step));
}

struct Multiply {
    std::array<std::array<Mask, 256>, 11> chunks{};
    explicit Multiply(int u) {
        for (int i = 0; i < 11; ++i) {
            for (int b = 1; b < 256; ++b) {
                int slot = 8*i + __builtin_ctz(b);
                chunks[i][b] = chunks[i][b & (b-1)];
                if (slot < N) chunks[i][b] |= Mask(1) << ((u*slot) % N);
            }
        }
    }
    Mask apply(Mask bits) const {
        Mask image = 0;
        for (auto& row : chunks) {
            image |= row[bits & 255];
            bits >>= 8;
            if (!bits) break;
        }
        return image;
    }
};

using Rows = std::array<std::vector<int>, 9>;
struct Track {
    int panel, label;
    std::vector<int> times;
};

std::vector<Track> make_tracks(const Rows& rows) {
    std::vector<Track> tracks;
    for (int p = 0; p < 9; ++p) {
        for (int label = 0; label < N; ++label) {
            Track track{p, label, {}};
            for (int t = 0; t < int(rows[p].size()); ++t) {
                if (rows[p][t] == label) track.times.push_back(t);
            }
            if (!track.times.empty()) tracks.push_back(track);
        }
    }
    std::stable_sort(tracks.begin(), tracks.end(), [](auto& a, auto& b) {
        return a.times.size() > b.times.size();
    });
    return tracks;
}

bool matching(const std::array<Mask, N>& root) {
    std::array<int, N> order, owner;
    owner.fill(-1);
    for (int i = 0; i < N; ++i) order[i] = i;
    auto count = [](Mask m) {
        return __builtin_popcountll(static_cast<unsigned long long>(m))
             + __builtin_popcountll(static_cast<unsigned long long>(m >> 64));
    };
    std::sort(order.begin(), order.end(), [&](int a, int b) { return count(root[a]) < count(root[b]); });
    for (int label : order) {
        Mask seen = 0;
        auto place = [&](auto&& next, int a) -> bool {
            while (Mask available = root[a] & ~seen) {
                auto low = static_cast<unsigned long long>(available);
                int i = low ? __builtin_ctzll(low) :
                    64 + __builtin_ctzll(static_cast<unsigned long long>(available >> 64));
                seen |= Mask(1) << i;
                if (owner[i] < 0 || next(next, owner[i])) {
                    owner[i] = a;
                    return true;
                }
            }
            return false;
        };
        if (!place(place, label)) return false;
    }
    return true;
}

int scan(const std::vector<Track>& tracks, const Multiply& mult, int s, int v, int k, bool shared) {
    const Mask read = (Mask(1) << k) - 1;
    std::array<Mask, N> root;
    root.fill(all);
    for (auto& track : tracks) {
        Mask slots = read;
        int i = int(track.times.size()) - 2;
        for (int t = track.times.back() - 1; t >= (shared ? 0 : track.times.front()); --t) {
            const bool emit = i >= 0 && t == track.times[i];
            if (!emit && slots == all) continue;
            Mask plain = rotate(slots, s);
            Mask trigger = rotate(mult.apply(slots), v);
            if (emit) {
                slots = (plain & read & ~Mask(1)) | (trigger & 1);
                --i;
            } else {
                slots = plain | (trigger & ~Mask(1));
            }
            if (!slots) return false;
        }
        root[track.label] &= slots;
        if (shared && !root[track.label]) return false;
    }
    return shared && !matching(root) ? 1 : 2;
}

int main() {
    int calibration;
    std::cin >> calibration;
    Rows rows;
    for (auto& row : rows) {
        int n;
        std::cin >> n;
        row.resize(n);
        for (auto& c : row) std::cin >> c;
    }
    auto tracks = make_tracks(rows);
    if (calibration == 1) {
        int s, u, v, k;
        std::cin >> s >> u >> v >> k;
        std::cout << scan(tracks, Multiply(u), s, v, k, true) << '\n';
        return 0;
    }
    int fixed = 0;
    if (calibration == 2) std::cin >> fixed;
    #pragma omp parallel for schedule(dynamic)
    for (int u = 1; u < N; ++u) {
        Multiply mult(u);
        int inverse = 1;
        while (u*inverse % N != 1) ++inverse;
        for (int s = 1; s < N; ++s) {
            for (int v = 1; v < N; ++v) {
                const int trigger_departure = ((N - v) * inverse) % N;
                int k = std::min({s, N + 1 - s, trigger_departure});
                if (fixed && fixed > k) continue;
                if (fixed) k = fixed;
                bool local = scan(tracks, mult, s, v, k, false);
                int root = local ? scan(tracks, mult, s, v, k, true) : 0;
                #pragma omp critical
                std::cout << s << ' ' << u << ' ' << v << ' ' << k << ' '
                          << local << ' ' << root << '\n';
            }
        }
    }
}
