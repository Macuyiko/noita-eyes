#pragma once

template <class Counts, class Capacities>
bool inventory_fits(Counts counts, const Capacities& capacities) {
    for (int type = 0; type < 5; ++type)
        for (int mask = 1; mask < 32; ++mask)
            if (mask & (1 << type)) counts[mask] += counts[mask ^ (1 << type)];
    for (int mask = 1; mask < 32; ++mask) {
        int capacity = 0;
        for (int type = 0; type < 5; ++type)
            if (mask & (1 << type)) capacity += capacities[type];
        if (counts[mask] > capacity) return false;
    }
    return true;
}
