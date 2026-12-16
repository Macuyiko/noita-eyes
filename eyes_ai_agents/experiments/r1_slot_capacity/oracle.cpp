#include <array>
#include <iostream>
#include "slot_inventory.h"

int main() {
    int tests;
    std::cin >> tests;
    for (int i = 0; i < tests; ++i) {
        int size;
        std::array<int, 5> capacities;
        std::array<int, 32> counts{};
        std::cin >> size;
        for (int& cap : capacities) std::cin >> cap;
        for (int j = 0; j < size; ++j) {
            int mask;
            std::cin >> mask;
            ++counts[mask];
        }
        std::cout << inventory_fits(counts, capacities) << '\n';
    }
    return !std::cin;
}
