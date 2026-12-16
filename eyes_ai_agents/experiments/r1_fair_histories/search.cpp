#include <algorithm>
#include <array>
#include <chrono>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <tuple>
#include <vector>

using Mask = __uint128_t;
using Clock = std::chrono::steady_clock;
constexpr int N = 83;
using Domain = std::array<Mask, N>;
using Phases = std::array<uint8_t, N>;
using Quartet = std::array<int, 4>;
constexpr Mask universe = (Mask(1) << N) - 1;
enum Status { no, fit, cap };

int wrap(int n) { return (n + N) % N; }
bool single(Mask x) { return x && !(x & (x - 1)); }
int index_of(Mask x) {
    auto low = static_cast<uint64_t>(x);
    return low ? __builtin_ctzll(low) : 64 + __builtin_ctzll(static_cast<uint64_t>(x >> 64));
}
int count(Mask x) {
    return __builtin_popcountll(uint64_t(x)) + __builtin_popcountll(uint64_t(x >> 64));
}
Mask bit(int slot) { return Mask(1) << slot; }

bool narrow(Domain& domain, int label, Mask supported) {
    Mask retained = domain[label] & supported;
    if (!retained) return false;
    if (domain[label] == retained) return true;
    domain[label] = retained;
    if (!single(retained)) return true;
    std::array<int, N> pending;
    int end = 0;
    pending[end++] = label;
    while (end) {
        int card = pending[--end];
        Mask taken = domain[card];
        for (int other = 0; other < N; ++other) {
            if (other == card || !(domain[other] & taken)) continue;
            domain[other] ^= taken;
            if (!domain[other]) return false;
            if (single(domain[other])) pending[end++] = other;
        }
    }
    return true;
}

int types(int mask) {
    int two = mask & 3, three = mask & 28;
    return (single(two) ? two : 0) | (single(three) ? three : 0);
}
bool add_phase(Phases& phases, int label, int phase) {
    phases[label] |= (1 << (phase % 2)) | (4 << (phase % 3));
    return types(phases[label]) != 0;
}

bool augment(const Domain& domains, int card, Mask& visited, std::array<int, N>& owners) {
    Mask remaining = domains[card];
    while (remaining) {
        Mask candidate = remaining & -remaining;
        remaining ^= candidate;
        if (visited & candidate) continue;
        visited |= candidate;
        int slot = index_of(candidate);
        if (owners[slot] < 0 || augment(domains, owners[slot], visited, owners)) {
            owners[slot] = card;
            return true;
        }
    }
    return false;
}

bool place(const Domain& domains, std::array<int, N>& deck) {
    deck.fill(-1);
    std::array<int, N> labels;
    for (int c = 0; c < N; ++c) labels[c] = c;
    std::stable_sort(labels.begin(), labels.end(), [&](int a, int b) {
        return count(domains[a]) < count(domains[b]);
    });
    for (int c : labels) {
        Mask visited = 0;
        if (!augment(domains, c, visited, deck)) return false;
    }
    return true;
}

struct Job {
    int id;
    int steps[2];
    std::vector<int> depths;
    std::vector<std::vector<int>> rows;
    std::vector<int> history;
    std::vector<Quartet> quartets;
};
struct Result {
    int depth;
    Status status;
    int64_t nodes;
    std::array<int, N> deck{};
};
struct Cursor {
    int panel, begin, shift, remaining;
};
struct Move {
    int end;
    Domain domains;
    Phases phases;
};

int fallback(const std::vector<int>& row, int start) {
    if (!start) return 0;
    int longest = 0;
    for (int size : {2, 3}) {
        std::array<int, 3> group{row[start-1], -1, -1};
        for (int i = start; i < int(row.size()); ++i) {
            int phase = (i - start + 1) % size, label = row[i];
            if (group[phase] >= 0) {
                if (group[phase] != label) break;
            } else {
                if (std::find(group.begin(), group.end(), label) != group.end()) break;
                group[phase] = label;
            }
            longest = std::max(longest, i - start + 1);
        }
    }
    return longest;
}

class Search {
    const Job& job;
    const int limit;
    const int64_t node_cap;
    const Clock::time_point deadline;
    int64_t nodes = 0;
    std::array<Phases, N> phases{};
    std::vector<int> used_shifts{0};
    std::vector<std::vector<int>> skip;
    std::array<int, N> witness;

    bool spent() const {
        return nodes >= node_cap || Clock::now() >= deadline;
    }

    bool types_match(const Domain& domains) const {
        std::array<int, N> allowed;
        allowed.fill(31);
        for (int c = 0; c < N; ++c) {
            if (!single(domains[c])) continue;
            int root = index_of(domains[c]);
            for (int shift : used_shifts) {
                int mask = phases[shift][c];
                if (!mask) continue;
                int slot = wrap(root - shift);
                allowed[slot] &= types(mask);
                if (!allowed[slot]) return false;
            }
        }
        return true;
    }

    std::vector<Move> choices(Cursor cursor, const Domain& domains) const {
        auto& row = job.rows[cursor.panel];
        int begin = cursor.begin, shift = cursor.shift;
        std::array<Mask, 4> alias;
        Mask ordinary_slots = universe;
        for (int i = 0; i < 4; ++i) {
            alias[i] = bit(wrap(shift+i));
            ordinary_slots ^= alias[i];
        }
        auto allowed = domains;
        auto seen = phases[shift];
        std::vector<Move> moves;
        for (int t = begin; t < int(row.size()); ++t) {
            int phase = t-begin, label = row[t];
            if (allowed[label] & alias[phase % 4]) {
                auto trial = allowed;
                if (narrow(trial, label, alias[phase % 4]))
                    moves.push_back({t, trial, seen});
            }
            if (!phase && (allowed[label] & alias[1]) && (allowed[row[t-1]] & alias[0])) {
                auto trial = allowed;
                if (narrow(trial, row[t-1], alias[0]) && narrow(trial, label, alias[1]))
                    moves.push_back({t, trial, seen});
            }
            if (!narrow(allowed, label, ordinary_slots)) return moves;
            if (phase >= skip[cursor.panel][begin] && !add_phase(seen, label, phase)) return moves;
        }
        moves.push_back({int(row.size()), allowed, seen});
        return moves;
    }

    Status finish(const Domain& domains) {
        unsigned i = 0;
        for (auto aliases : job.quartets) {
            if (!(i++ & 127) && spent()) return cap;
            if (std::any_of(aliases.begin(), aliases.end(), [&](int c) { return !(domains[c] & 15); }))
                continue;
            do {
                bool possible = true;
                for (int p = 0; p < 4; ++p)
                    possible &= bool(domains[aliases[p]] & bit(p));
                if (!possible) continue;
                auto trial = domains;
                for (int p = 0; p < 4 && possible; ++p)
                    possible = narrow(trial, aliases[p], bit(p));
                if (possible && types_match(trial) && place(trial, witness)) return fit;
            } while (std::next_permutation(aliases.begin(), aliases.end()));
        }
        return no;
    }

    Status visit(const std::vector<Cursor>& front, const Domain& domains) {
        if (nodes >= node_cap || (!(nodes & 127) && spent())) return cap;
        ++nodes;
        if (!types_match(domains)) return no;
        if (front.empty()) return finish(domains);
        std::vector<Move> selected;
        Cursor cursor{};
        for (auto scan : front) {
            auto options = choices(scan, domains);
            if (options.empty()) return no;
            if (selected.empty() || std::make_tuple(options.size(), scan.begin, scan.panel)
                 < std::make_tuple(selected.size(), cursor.begin, cursor.panel)) {
                selected = std::move(options);
                cursor = scan;
            }
        }
        std::vector<Cursor> rest;
        for (auto scan : front)
            if (scan.panel != cursor.panel) rest.push_back(scan);
        bool known_shift = std::find(used_shifts.begin(), used_shifts.end(), cursor.shift) != used_shifts.end();
        if (!known_shift) used_shifts.push_back(cursor.shift);
        Phases saved = phases[cursor.shift];
        for (auto move = selected.rbegin(); move != selected.rend(); ++move) {
            phases[cursor.shift] = move->phases;
            bool advance = cursor.remaining > 1 && move->end + 1 < int(job.rows[cursor.panel].size());
            if (advance) {
                int step = job.steps[(move->end - cursor.begin) % 2];
                rest.push_back({cursor.panel, move->end+1, wrap(cursor.shift+step), cursor.remaining-1});
            }
            Status status = visit(rest, move->domains);
            if (advance) rest.pop_back();
            if (status != no) return status;
        }
        phases[cursor.shift] = saved;
        if (!known_shift) used_shifts.pop_back();
        return no;
    }

  public:
    Search(const Job& input, int depth, int64_t budget, int seconds)
        : job(input), limit(depth), node_cap(budget), deadline(Clock::now()+std::chrono::seconds(seconds)) {
        for (auto& row : job.rows) {
            skip.emplace_back();
            for (int i = 0; i < int(row.size()); ++i) skip.back().push_back(fallback(row, i));
        }
    }

    Result run() {
        Domain domains;
        domains.fill(universe);
        std::vector<Cursor> front;
        for (int panel = 0; panel < int(job.rows.size()); ++panel) {
            auto& row = job.rows[panel];
            int end = job.history[panel];
            for (int t = 0; t < end; ++t) {
                if (!narrow(domains, row[t], universe ^ 15) || !add_phase(phases[0], row[t], t))
                    return {limit, no, 0};
            }
            if (end == int(row.size())) continue;
            if (!narrow(domains, row[end], bit(end % 4))) return {limit, no, 0};
            if (end+1 < int(row.size()))
                front.push_back({panel, end+1, wrap(job.steps[end % 2]), limit-1});
        }
        std::array<bool, N> aliases{};
        for (auto& q : job.quartets)
            for (int c : q) aliases[c] = true;
        for (int c = 0; c < N; ++c)
            if (!aliases[c] && !narrow(domains, c, universe ^ 15)) return {limit, no, 0};
        Status status = visit(front, domains);
        Result result{limit, status, nodes};
        if (status == fit) result.deck = witness;
        return result;
    }
};

int main(int argc, char** argv) {
    if (argc != 5) return 2;
    std::ifstream input(argv[1]);
    std::ofstream output(argv[2]);
    int64_t node_cap = std::stoll(argv[3]);
    int seconds = std::stoi(argv[4]), count;
    input >> count;
    std::vector<Job> jobs(count);
    for (auto& job : jobs) {
        int depths, rows, quartets;
        input >> job.id >> job.steps[0] >> job.steps[1] >> depths >> rows >> quartets;
        job.depths.resize(depths);
        job.rows.resize(rows);
        job.history.resize(rows);
        job.quartets.resize(quartets);
        for (auto& depth : job.depths) input >> depth;
        for (int p = 0; p < rows; ++p) {
            int n;
            input >> n >> job.history[p];
            job.rows[p].resize(n);
            for (auto& card : job.rows[p]) input >> card;
        }
        for (auto& q : job.quartets)
            for (auto& card : q) input >> card;
    }
    if (!input || !output) return 3;
    #pragma omp parallel for schedule(dynamic, 1)
    for (int p = 0; p < count; ++p) {
        auto& job = jobs[p];
        std::vector<Result> stages;
        for (int d : job.depths) {
            stages.push_back(Search(job, d, node_cap, seconds).run());
            if (stages.back().status != fit) break;
        }
        #pragma omp critical
        {
            for (auto& s : stages) {
                output << job.id << ' ' << s.depth << ' ' << s.status << ' ' << s.nodes;
                if (s.status == fit)
                    for (int c : s.deck) output << ' ' << c;
                output << '\n';
            }
            output.flush();
        }
    }
}
