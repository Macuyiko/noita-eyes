// Exhaust every shared layout/collation and every panel marker position.
#include <algorithm>
#include <array>
#include <cstdint>
#include <iostream>
#include <vector>

using Digits = std::vector<int>;
using Mask = std::uint32_t;
constexpr Mask ALL = (1u << 20) - 1;

struct Printable {
    std::array<Mask, 5> first{};
    std::array<std::array<Mask, 5>, 5> second{};
    Printable() {
        int bit = 0;
        for (int high = 0; high < 5; ++high) {
            for (int next = 0; next < 5; ++next) {
                if (next == high) continue;
                first[high] |= 1u << bit;
                second[next][high] |= 1u << bit;
                ++bit;
            }
        }
    }
};

Digits expand(const Digits& row, const std::array<int, 3>& axes, bool reverse) {
    Digits out;
    for (int at = 0, n = static_cast<int>(row.size()); at < n; ++at) {
        const int raw = row[reverse ? n - 1 - at : at];
        const std::array<int, 3> digits{raw / 25, (raw / 5) % 5, raw % 5};
        for (int axis : axes) out.push_back(digits[axis]);
    }
    return out;
}

Mask valid_names(const Digits& col, const std::array<int, 6>& order, Mask names) {
    static const Printable forbidden;
    const int n = static_cast<int>(col.size());
    std::array<int, 6> sizes{};
    for (int x : col) ++sizes[x];
    sizes[5] = 1;
    Digits first, original(n+1, -1);
    std::array<int, 6> cursor{};
    for (int x : order) {
        cursor[x] = static_cast<int>(first.size());
        first.insert(first.end(), sizes[x], x);
    }
    int sent = cursor[5];
    for (int i = 0; i < n; ++i) original[cursor[col[i]]++] = i;
    Mask valid = 0;
    for (int k = 0; k <= n && names; ++k) {
        int row = k;
        Mask remaining = names;
        int lead = 0;
        for (int i = 0; i < n && remaining; ++i) {
            const int x = first[row];
            if (x == 5) {
                remaining = 0;
                break;
            }
            if (i % 3 == 0) {
                lead = x;
                remaining &= ~forbidden.first[x];
            } else if (i % 3 == 1) {
                remaining &= ~forbidden.second[lead][x];
            }
            const int j = original[row];
            row = j + (j >= k);
        }
        if (row == sent) {
            valid |= remaining;
            names &= ~remaining;
        }
    }
    return valid;
}

int main() {
    int cases;
    std::cin >> cases;
    for (int c = 0; c < cases; ++c) {
        std::array<Digits, 9> panels;
        for (auto& panel : panels) {
            int n;
            std::cin >> n;
            panel.resize(n);
            for (auto& x : panel) std::cin >> x;
        }
        std::array<unsigned, 9> counts{};
        std::array<int, 3> axes{0, 1, 2};
        int layout = 0;
        do {
            for (bool reverse : {false, true}) {
                std::array<Digits, 9> digits;
                for (int j = 0; j < 9; ++j) digits[j] = expand(panels[j], axes, reverse);
                std::array<int, 6> order{0, 1, 2, 3, 4, 5};
                int rank = 0;
                do {
                    Mask names = ALL;
                    for (int j = 0; j < 9 && names; ++j) {
                        names = valid_names(digits[j], order, names);
                        counts[j] += __builtin_popcount(names);
                        if (j >= 6 && names) {
                            std::cout << "key " << c << ' ' << j+1 << ' ' << layout << ' '
                                      << rank << ' ' << names << '\n';
                        }
                    }
                    ++rank;
                } while (std::next_permutation(order.begin(), order.end()));
                ++layout;
            }
        } while (std::next_permutation(axes.begin(), axes.end()));
        std::cout << "counts " << c;
        for (unsigned n : counts) std::cout << ' ' << n;
        std::cout << '\n';
    }
}
