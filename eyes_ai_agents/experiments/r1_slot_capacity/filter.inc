    bool propagate_types(Domain& domains) const {
        int previous_fixed = -1;
        while (true) {
            std::array<int, N> slot_types;
            slot_types.fill(31);
            int fixed = 0;
            for (int card = 0; card < N; ++card) {
                if (!single(domains[card])) continue;
                ++fixed;
                int root = index_of(domains[card]);
                for (int shift : used_shifts) {
                    int mask = phases[shift][card];
                    if (!mask) continue;
                    int slot = wrap(root-shift);
                    if (slot < 4) return false;
                    slot_types[slot] &= types(mask);
                    if (!slot_types[slot]) return false;
                }
            }
            if (fixed == previous_fixed) return true;
            previous_fixed = fixed;
            std::array<int, 32> counts{};
            std::array<Mask, 5> slots{};
            for (int slot = 4; slot < N; ++slot) {
                ++counts[slot_types[slot]];
                for (int type = 0; type < 5; ++type)
                    if (slot_types[slot] & (1 << type)) slots[type] |= bit(slot);
            }
            if (!inventory_fits(counts, std::array<int, 5>{29, 29, 7, 7, 7})) return false;
            for (int shift : used_shifts) {
                std::array<Mask, 5> roots;
                for (int type = 0; type < 5; ++type) {
                    Mask mask = slots[type];
                    roots[type] = ((mask << shift) | (mask >> (N-shift))) & universe;
                }
                for (int card = 0; card < N; ++card) {
                    int mask = phases[shift][card];
                    if (!mask || single(domains[card])) continue;
                    Mask possible = 0;
                    int allowed = types(mask);
                    while (allowed) {
                        int type = __builtin_ctz(unsigned(allowed));
                        possible |= roots[type];
                        allowed &= allowed-1;
                    }
                    if (!narrow(domains, card, possible)) return false;
                }
            }
        }
    }

