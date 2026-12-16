import hashlib
import json
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def read(path):
    return json.loads(path.read_bytes())


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def values(mask):
    while mask:
        bit = mask & -mask
        yield bit.bit_length() - 1
        mask ^= bit


def tables():
    moves, inverses = [], []
    for h in range(83):
        deck = list(range(83))
        j = (h + 33) % 83
        deck[h], deck[j] = deck[j], deck[h]
        deck = deck[-8:] + deck[:-8]
        inverses.append(deck)
        moves.append([deck.index(p) for p in range(83)])
    return moves, inverses


def certificate_support(card, row, domain, root, edges, requested, motors):
    move, undo = motors
    allowed = [set(values(root))] + [set(values(layer[card])) for layer in domain[1:]]
    caps = [83] + [41] * (len(row)-1)
    forward = [[set(allowed[0]) for _ in range(83)]]
    output = []
    for t, cap in enumerate(caps):
        post = [allowed[t+1].intersection(move[h][q] for q in forward[t][h]
                if (q == h) == (row[t] == card)) for h in range(cap)]
        output.append(post)
        if t + 1 < len(row):
            new = [set() for _ in range(caps[t+1])]
            for h in range(cap):
                for j in values(edges[t][h]):
                    new[j].update(post[h])
            forward.append(new)
    future = [allowed[-1] for _ in range(caps[-1])]
    for t in range(len(row)-1, -1, -1):
        if t + 1 < len(row):
            for h, j in requested.get(t, []):
                assert not (output[t][h] & future[j])
            after = [set().union(*(future[j] for j in values(edge))) for edge in edges[t]]
        else:
            after = future
        future = [allowed[t].intersection(undo[h][q] for q in after[h]
                  if (undo[h][q] == h) == (row[t] == card)) for h in range(caps[t])]


def main():
    result = read(HERE / "result.json")
    for name, digest in result["hashes"].items():
        assert sha(ROOT / name) == digest
    old = read(HERE.parent / "naugam_layer_matching/result.json")
    pairs = read(HERE.parent / "naugam_adjacent_heads/result.json")
    sources = [read(ROOT / f"experiments/naugam_frequency_tempering/source{i}.json") for i in range(2)]
    raw = read(ROOT / "data/corpus.json")
    datasets = [s["rows"] for s in sources] + [[raw["full"][n] for n in raw["names"]]]
    motors = tables()
    keep_checks = 0
    checked = 0
    summary = []
    for i, (rows, outcome) in enumerate(zip(datasets, result["outcomes"], strict=True)):
        edge_domains = [[edge[:] for edge in p["chain"]] for p in pairs["results"][i]["panels"]]
        previous_root = old["outcomes"][i]["root"]
        rounds = []
        for record in outcome["rounds"]:
            assert previous_root == record["root_before"]
            assert record["root_removed"] == 0 and record["root_after"] == previous_root
            to_check = defaultdict(lambda: defaultdict(list))
            total = 0
            sampled = 0
            for panel, card, t, h, removed in record["removals"]:
                total += removed.bit_count()
                if i == 2 and sampled < 12:
                    for j in values(removed):
                        if sampled == 12:
                            break
                        to_check[panel, card][t].append((h, j))
                        sampled += 1
            for (panel, card), requested in to_check.items():
                domain = old["outcomes"][i]["domains"][panel]
                certificate_support(card, rows[panel], domain, previous_root[card],
                                    edge_domains[panel], requested, motors)
            checked += sampled
            for panel, _, t, h, removed in record["removals"]:
                assert removed & edge_domains[panel][t][h] == removed
                edge_domains[panel][t][h] &= ~removed
            assert total == record["removed_count"]
            rounds.append(total)
            if i < 2:
                for row, heads, edges in zip(rows, sources[i]["words"], edge_domains, strict=True):
                    deck = sources[i]["key"][:]
                    for t, (c,h) in enumerate(zip(row, heads, strict=True)):
                        assert deck[h] == c and 0 <= h < (83 if t == 0 else 41)
                        if t < len(edges):
                            assert edges[t][h] >> heads[t+1] & 1
                            keep_checks += 1
                        deck = [deck[q] for q in motors[1][h]]
        assert outcome["pairs"] == edge_domains and outcome["status"] == "FIXED_POINT"
        assert not rounds[-1]
        summary.append(dict(removed_per_round=rounds, total=sum(rounds),
                            remaining_heads=outcome["remaining_heads"], fixed_heads=outcome["fixed_heads"]))
    audit = dict(status="PASS", independently_checked_target_deletions=checked,
                 planted_pairs_checked=keep_checks, summaries=summary,
                 result_sha256=sha(HERE / "result.json"), checker_sha256=sha(HERE / "check.py"))
    (HERE / "audit.json").write_text(json.dumps(audit, indent=2))
    print(audit)


if __name__ == "__main__":
    main()
