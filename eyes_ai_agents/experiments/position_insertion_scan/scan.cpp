#include <algorithm>
#include <array>
#include <cstdint>
#include <cstring>
#include <iostream>
#include <numeric>
#include <vector>

constexpr int SIZE = 83;
struct Key { int a, b, k; };
struct Candidate { Key key; int score; };
struct Panel {
    std::vector<int> raw;
    std::vector<int> count_pair;
};

int score(const std::vector<Panel>& panels, Key key) {
    std::array<std::uint16_t, SIZE * SIZE> count{};
    std::array<std::uint8_t, SIZE> position;
    for (int x = 0; x < SIZE; ++x) position[x] = (key.a*x + key.b) % SIZE;
    int collisions = 0;
    for (const auto& panel : panels) {
        std::array<std::uint8_t, SIZE> deck;
        std::iota(deck.begin(), deck.end(), 0);
        int prev = -1;
        for (std::size_t t = 0; t < panel.raw.size(); ++t) {
            const int r = position[panel.raw[t]];
            const int card = deck[r];
            if (panel.count_pair[t] && card != prev) {
                collisions += count[prev*SIZE+card]++;
            }
            if (r < key.k) {
                std::memmove(&deck[r], &deck[r+1], key.k-r);
            } else if (r > key.k) {
                std::memmove(&deck[key.k+1], &deck[key.k], r-key.k);
            }
            deck[key.k] = card;
            prev = card;
        }
    }
    return collisions;
}

int main() {
    int case_count;
    std::cin >> case_count;
    std::vector<Candidate> keys;
    for (int k=0; k<=41; ++k)
        for (int a=1; a<=(k==41 ? 41 : 82); ++a)
            for (int b=0; b<SIZE; ++b) keys.push_back({{a,b,k},0});
    for (int c=0; c<case_count; ++c) {
        std::vector<Panel> panels(7);
        for (auto& panel : panels) {
            int n;
            std::cin >> n;
            panel.raw.resize(n);
            panel.count_pair.resize(n);
            for (int& x : panel.raw) std::cin >> x;
            for (int& x : panel.count_pair) std::cin >> x;
        }
        #pragma omp parallel for schedule(static)
        for (int i=0; i<static_cast<int>(keys.size()); ++i) keys[i].score=score(panels,keys[i].key);
        auto order=keys;
        std::stable_sort(order.begin(),order.end(),[](const Candidate& a,const Candidate& b) {
            return a.score>b.score;
        });
        const int top=order[0].score;
        std::cout << "count " << c << ' ' << keys.size() << ' ' << std::count_if(
            order.begin(),order.end(),[top](const Candidate& x) {return x.score==top;}) << '\n';
        for (int i=0;i<32;++i) {
            const auto [a,b,k]=order[i].key;
            std::cout << "key " << c << ' ' << a << ' ' << b << ' ' << k << ' '
                      << order[i].score << '\n';
        }
    }
}
