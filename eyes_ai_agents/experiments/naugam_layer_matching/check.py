import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
N = 83
FULL = (1 << N) - 1


def read(path):
    return json.loads(path.read_bytes())


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def map_masks(mask, destinations):
    result = 0
    while mask:
        bit = mask & -mask
        result |= destinations[bit.bit_length() - 1]
        mask ^= bit
    return result


def tables(cap):
    relation = [[[0] * N for _ in range(2)] for _ in range(2)]
    for h in range(cap):
        swap = list(range(N))
        j = (h + 33) % N
        swap[h], swap[j] = swap[j], swap[h]
        for p, dest in enumerate(swap):
            q = (dest + 8) % N
            relation[0][p == h][p] |= 1 << q
            relation[1][p == h][q] |= 1 << p
    return relation


def stationary_support(domains):
    owner = {}

    def insert(card, seen):
        for q in range(N - 1, -1, -1):
            if q in seen or not (domains[card] >> q & 1):
                continue
            seen.add(q)
            if q not in owner or insert(owner[q], seen):
                owner[q] = card
                return True
        return False

    # Install the fast greedy portion separately, then find augmenting paths.
    unoccupied = FULL
    for card in range(N):
        candidates = unoccupied & domains[card]
        if candidates:
            q = candidates.bit_length() - 1
            owner[q] = card
            unoccupied ^= 1 << q
        else:
            assert insert(card, set())
            unoccupied = FULL ^ sum(1 << q for q in owner)
    # Prove every edge belongs to a cycle by checking strong connectivity.
    graph = [domains[owner[q]] for q in range(N)]
    reached = 1
    while True:
        expanded = reached | map_masks(reached, graph)
        if expanded == reached:
            break
        reached = expanded
    assert reached == FULL
    reached = 1
    while True:
        expanded = reached | sum(1 << q for q, adj in enumerate(graph) if adj & reached)
        if expanded == reached:
            break
        reached = expanded
    assert reached == FULL


def main():
    result = read(HERE / "result.json")
    for name, digest in result["hashes"].items():
        assert sha(ROOT / name) == digest
    sources = [read(ROOT / f"experiments/naugam_frequency_tempering/source{i}.json") for i in range(2)]
    raw = read(ROOT / "data/corpus.json")
    sets = [s["rows"] for s in sources] + [[raw["full"][name] for name in raw["names"]]]
    relations = [tables(83), tables(41)]
    snapshots = masks = 0
    summaries = []
    for rows, result_case in zip(sets, result["outcomes"], strict=True):
        roots = []
        assert result_case["status"] == "FIXED_POINT"
        for row, stored in zip(rows, result_case["domains"], strict=True):
            layers = [[FULL] * N for t in range(len(row) + 1)]
            for direction in range(2):
                steps = range(len(row)) if direction == 0 else range(len(row)-1, -1, -1)
                for t in steps:
                    before, after = layers[t + direction], layers[t + 1 - direction]
                    paths = relations[t != 0][direction]
                    cache = {}
                    for card, domain in enumerate(before):
                        key = (domain, card == row[t])
                        if key not in cache:
                            cache[key] = map_masks(domain, paths[key[1]])
                        after[card] &= cache[key]
            assert layers == stored
            for layer in layers:
                stationary_support(layer)
                snapshots += 1
            masks += len(layers) * N
            roots.append(layers[0])
        assert all(root == result_case["root"] for root in roots)
        exclusions = [[c, q] for c, mask in enumerate(roots[0]) for q in range(N) if not (mask >> q & 1)]
        summaries.append(dict(root_exclusions=exclusions, snapshot_removed_edges=0))
    audit = dict(status="PASS", snapshot_assignments=snapshots, exact_domains_compared=masks,
                 summaries=summaries, result_sha256=sha(HERE / "result.json"), checker_sha256=sha(HERE / "check.py"))
    (HERE / "audit.json").write_text(json.dumps(audit, indent=2))
    print(audit)


if __name__ == "__main__":
    main()
