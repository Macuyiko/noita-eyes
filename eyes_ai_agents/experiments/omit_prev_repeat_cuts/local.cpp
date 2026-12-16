#include <algorithm>
#include <array>
#include <chrono>
#include <fstream>
#include <iostream>
#include <numeric>
#include <vector>

constexpr int N = 83;
using Deck = std::array<int,N>;
using Rows = std::array<std::vector<int>,2>;
using Clock = std::chrono::steady_clock;

struct Rule {
    int width, stride;
    Deck trigger;
};

struct Result {
    int status, depth;
    long long nodes;
    std::vector<int> word;
    int orientation;
};

class Search {
    const Rows &rows;
    int width;
    std::array<Deck,2> forward, backward;
    std::array<Deck,2> bindings, taken;
    int depth = 0;
    long long nodes = 0;
    bool capped = false;
    const Clock::time_point until = Clock::now() + std::chrono::seconds(6);
    std::vector<int> word;

    bool visit(const Deck &deck, int t, int rank, int orient) {
        if (++nodes > 10000000 || ((nodes & 4095) == 0 && Clock::now() >= until)) {
            capped = true;
            return false;
        }
        const int slots[2] = {rank + orient, rank + 1 - orient};
        int tokens[2], labels[2];
        bool fresh[2];
        for (int side = 0; side < 2; ++side) {
            tokens[side] = deck[slots[side]];
            labels[side] = rows[side][t];
            int token = tokens[side];
            int label = labels[side];
            fresh[side] = bindings[side][label] < 0;
            if (fresh[side] ? (taken[side][token] >= 0) : (bindings[side][label] != token)) {
                return false;
            }
        }
        depth = std::max(depth, t+1);
        word.push_back(rank);
        if (t+1 == int(rows[0].size())) return true;
        for (int side = 0; side < 2; ++side) {
            if (fresh[side]) {
                bindings[side][labels[side]] = tokens[side];
                taken[side][tokens[side]] = labels[side];
            }
        }
        int type = rank == 0 ? 0 : 1;
        int q0 = backward[type][slots[0]], q1 = backward[type][slots[1]];
        int stop = std::min(width, std::max(q0,q1));
        if (std::min(q0,q1) < stop) {
            Deck next;
            for (int i = 0; i < N; ++i) next[i] = deck[forward[type][i]];
            for (int p = std::min(q0,q1); p < stop && !capped; ++p) {
                if (visit(next,t+1,p,q0<q1)) return true;
            }
        }
        for (int side = 0; side < 2; ++side) {
            if (fresh[side]) {
                bindings[side][labels[side]] = -1;
                taken[side][tokens[side]] = -1;
            }
        }
        word.pop_back();
        return false;
    }
public:
    Search(const Rule &r, const Rows &data) : rows(data), width(r.width) {
        forward[0] = r.trigger;
        for (int i = 0; i < N; ++i) forward[1][i] = (i+r.stride)%N;
        for (int side = 0; side < 2; ++side) {
            bindings[side].fill(-1);
            taken[side].fill(-1);
            for (int i = 0; i < N; ++i) backward[side][forward[side][i]]=i;
        }
    }
    Result run() {
        Deck root;
        std::iota(root.begin(),root.end(),0);
        for (int rank = 0; rank < width && !capped; ++rank) {
            for (int orient = 0; orient < 2 && !capped; ++orient) {
                if (visit(root,0,rank,orient)) return {1,depth,nodes,word,orient};
            }
        }
        return {capped ? 2 : 0,depth,nodes,{},-1};
    }
};

int main(int argc,char **argv) {
    if (argc != 3) return 2;
    std::ifstream in(argv[1]);
    int count = 0;
    in >> count;
    if (!in || count < 1) return 3;
    std::vector<Rows> rows(count);
    std::vector<Rule> rules(count);
    for (int i = 0; i < count; ++i) {
        int length;
        in >> length >> rules[i].width >> rules[i].stride;
        for (auto &x : rules[i].trigger) in >> x;
        for (auto &r : rows[i]) {
            r.resize(length);
            for (auto &x : r) in >> x;
        }
    }
    if (!in) return 3;
    std::vector<Result> results(count);
    #pragma omp parallel for schedule(dynamic, 1) num_threads(8)
    for (int i = 0; i < count; ++i) results[i] = Search(rules[i], rows[i]).run();
    std::ofstream out(argv[2]);
    for (int i = 0; i < count; ++i) {
        const auto &r = results[i];
        out << i << ' ' << r.status << ' ' << r.depth << ' ' << r.nodes << ' ' << r.orientation;
        for (int p : r.word) out << ' ' << p;
        out << '\n';
    }
}
