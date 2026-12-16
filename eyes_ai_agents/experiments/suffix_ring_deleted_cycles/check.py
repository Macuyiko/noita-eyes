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


def check(rows, tie_positions):
    words = {(p,t):tuple(row[t-2:t+1]) for p,row in rows.items() for t in range(3,len(row))}
    tied = {words[tuple(cell)] for e in tie_positions for cell in e["cells"]}
    graphs = defaultdict(set)
    for a,b,c in words.values():
        graphs[b].add((a,c))
    cycle_count = 0
    cyclic_words = set()
    zero = set()
    for b, edges in graphs.items():
        vertices = {x for edge in edges for x in edge}
        components = {x:{x} for x in vertices}
        for a,c in edges:
            if components[a] == components[c]:
                cycle_count += 1
            else:
                group = components[a] | components[c]
                for x in group:
                    components[x] = group
        for a,c in edges:
            if a == c:
                zero.add((a,b,c))
            other = edges - {(a,c)}
            # A directed occurrence belongs to a closed signed path exactly
            # when its endpoints stay connected after removing that edge.
            reached = {a}
            while c not in reached:
                next_reached = reached | {y for x,y in other if x in reached}
                next_reached |= {x for x,y in other if y in reached}
                if next_reached == reached:
                    break
                reached = next_reached
            if c in reached:
                cyclic_words.add((a,b,c))
    # Intersect the cycle supports with the tie graph after allowing
    # any number of shared-unordered-endpoint links.
    by_arc = defaultdict(set)
    for a,b,c in set(words.values()):
        if a!=c:
            by_arc[tuple(sorted((a,c)))].add((a,b,c))
    near_cycles = set(cyclic_words)
    while True:
        expanded = near_cycles | {word for a,b,c in near_cycles
                                   for word in by_arc[tuple(sorted((a,c)))]}
        for tie in tie_positions:
            pair = {words[tuple(cell)] for cell in tie["cells"]}
            if pair & expanded:
                expanded |= pair
        if expanded == near_cycles:
            break
        near_cycles = expanded
    return dict(cycle_count=cycle_count, cycle_triples=len(cyclic_words),
                cycle_triples_used_by_ties=len(cyclic_words&tied),
                tied_triples_reachable_from_cycles=len(near_cycles&tied),
                structural_zero_triples=len(zero),
                structural_zero_cells=[list(cell) for cell,w in words.items() if w in zero])


def main():
    path = HERE/"result.json"
    result = read(path)
    for rel,digest in result["hashes"].items():
        assert sha(ROOT/rel) == digest
    corpus = read(ROOT/"data/corpus.json")["full"]
    sources = read(HERE.parent/"suffix_ring_jump/sources.json")
    loc = read(HERE.parent/"suffix_ring_all_inside/result.json")["retained"]
    cases = []
    for rows,policies in zip([p["rows"] for p in sources]+[corpus],result["cases"],strict=True):
        result_case = check(rows,loc)
        assert all(p["cycles"]==result_case["cycle_count"] for p in policies)
        cases.append(result_case)
    cipher = cases[-1]
    assert cipher["cycle_triples_used_by_ties"]==0
    assert cipher["cycle_count"]==8 and cipher["cycle_triples"]==14
    assert cipher["structural_zero_triples"]==5
    assert all(p["forced_jump_cells"]==len(cipher["structural_zero_cells"]) for p in result["cases"][-1])
    assert all(not p["forced_nonzero"] for p in result["cases"][-1])
    reverse_path = HERE/"reverse.json"
    reverse = read(reverse_path)
    for rel,digest in reverse["hashes"].items():
        assert sha(ROOT/rel)==digest
    assert all(not p["bounded"] for dataset in reverse["cases"] for p in dataset)
    audit = dict(status="PASS", result_sha256=sha(path), cases=cases,
                 reverse_sha256=sha(reverse_path),
                 checker_sha256=sha(Path(__file__).resolve()))
    (HERE/"audit.json").write_text(json.dumps(audit,indent=2)+"\n",encoding="ascii")
    print(audit)


if __name__ == "__main__":
    main()
