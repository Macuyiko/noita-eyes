import hashlib
import itertools
import json
from collections import Counter
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def sha(data):
    return hashlib.sha256(data).hexdigest()


def cycles(permutation):
    unused = set(range(len(permutation)))
    lengths = []
    while unused:
        state = min(unused)
        start = state
        length = 0
        while state in unused:
            length += 1
            unused.remove(state)
            state = permutation[state]
        assert state == start
        lengths.append(length)
    return lengths


def proper_coloring(perm, colors):
    return any(all(assign[i] != assign[j] for i, j in enumerate(perm))
               for assign in itertools.product(range(colors), repeat=len(perm)))


def verify_bound():
    checked = 0
    for state_count in range(2, 7):
        for perm in itertools.permutations(range(state_count)):
            if any(s == t for s, t in enumerate(perm)):
                continue
            lengths = cycles(perm)
            expected = 3 if any(length % 2 for length in lengths) else 2
            assert proper_coloring(perm, 3)
            assert proper_coloring(perm, 2) == (expected == 2)
            assert not proper_coloring(perm, 1)
            checked += 1
    return checked


def physical(control):
    table, moves = control["readout"], control["moves"]
    sources, exits, selector = [dict() for _ in range(3)]
    for p, transition in enumerate(moves):
        assert sorted(transition) == list(range(5))
        for s, t in enumerate(transition):
            c = table[s][p]
            assert selector.setdefault(c, p) == p
            sources.setdefault(c, set()).add(s)
            exits.setdefault(c, set()).add(t)
    assert len(sources) == 83
    assert all(len(d) == len(exits[c]) <= 2 and not d & exits[c] for c, d in sources.items())
    assert all(len(set(row)) == len(moves) for row in table)
    for row, seq in zip(control["rows"], control["inputs"], strict=True):
        state = 0
        for c, p in zip(row, seq, strict=True):
            assert table[state].index(c) == p
            state = moves[p][state]
            assert c not in table[state]
    return dict(alias_counts=sorted(Counter(Counter(selector.values()).values()).items()),
                sizes=sorted(Counter(map(len, sources.values())).items()))


def pairs(rows):
    return {(row[i], row[i+1]) for row in rows for i in range(len(row)-1)}


def component_sizes(edges):
    graph = [set() for _ in range(83)]
    for a, b in edges:
        graph[a].add(b)
        graph[b].add(a)
    unseen = set(range(83))
    sizes = Counter()
    while unseen:
        work = [unseen.pop()]
        for a in work:
            fresh = graph[a] & unseen
            work.extend(fresh)
            unseen -= fresh
        sizes[len(work)] += 1
    return sizes


def bound(sizes):
    single, double = sizes[1], sizes[2]
    at_least_two = sum(n for size, n in sizes.items() if size >= 2) + single // 2
    at_least_three = sum(n for size, n in sizes.items() if size >= 3)
    if single >= double:
        at_least_three += double + (single - double) // 3
    else:
        at_least_three += single + (double - single) // 2
    return [at_least_two, at_least_three]


def passage_constraints(raw):
    sheet = (HERE.parent / "large_eye_orbits" / "result.json").read_bytes()
    prior = json.loads(sheet)
    assert prior["corpus_sha256"] == sha(raw)
    rows = json.loads(raw)["full"]
    spans = prior["spans"][:8]
    output = []
    for trim in (0, 1):
        tables = [
            list(zip(rows[p][start+trim:start+n], rows[q][end+trim:end+n], strict=True))
            for p, start, q, end, n in spans
        ]
        h3 = tables[1]
        exact = component_sizes(h3)
        complete = component_sizes([edge for t in tables for edge in t])
        assert bound(exact) == [36, 26] and max(exact) == 7
        assert bound(complete) == [2, 2] and max(complete) == 80
        deletion = Counter(bound(component_sizes(h3[:i] + h3[i+1:]))[0] for i in range(len(h3)))
        output.append(dict(trim=trim, h3_span=spans[1], h3_sizes=sorted(exact.items()),
                           h3_limits=bound(exact), single_raw_pair_deletions=sorted(deletion.items()),
                           eight_map_sizes=sorted(complete.items()), eight_map_limits=bound(complete)))
    return dict(prior_sha256=sha(sheet), policies=output)


def main():
    raw = (ROOT / "data/corpus.json").read_bytes()
    payload = (HERE / "result.json").read_bytes()
    results = json.loads(payload)
    assert results["corpus_sha256"] == sha(raw)
    assert results["source_sha256"] == sha((HERE / "run.py").read_bytes())
    ciphertext = list(json.loads(raw)["full"].values())
    assert sum(map(len, ciphertext)) == 1036
    library = [(set(a), set(b)) for a, b in results["types"]]
    assert len(library) == len({(frozenset(d), frozenset(e)) for d, e in library}) == 30
    assert all(len(a) == len(b) == 2 and not a & b for a, b in library)
    two = [set(s) for s in itertools.combinations(range(5), 2)]
    for d in [set(s) for s in itertools.combinations(range(5), 1)] + two:
        for e in [set(s) for s in itertools.combinations(range(5), len(d))]:
            if not d & e:
                assert any(d <= a and e <= b for a, b in library)
    cases = {}
    marks = [physical(p) for p in results["controls"]]
    for tag, rows in [("ordinary", ciphertext), ("external", [r[1:] for r in ciphertext]),
                      ("plant0", results["controls"][0]["rows"]),
                      ("plant1", results["controls"][1]["rows"])]:
        record = results["results"][tag]
        p = pairs(rows)
        assert len(p) == record["bigrams"]
        if record["status"] is True:
            assert len(record["types"]) == 83 and record["types"][66] == 0
            assert all(library[record["types"][a]][1] & library[record["types"][b]][0] for a, b in p)
        if record.get("proof_artifacts"):
            assert all(sha((HERE / name).read_bytes()) == digest
                       for name, digest in record["proof_artifacts"].items())
        cases[tag] = dict(status=record["status"], bigrams=len(p))
    report = dict(status="PASS", result_sha256=sha(payload), source_sha256=sha(Path(__file__).read_bytes()),
                  derangement_controls=verify_bound(), physical_controls=marks, cases=cases,
                  conditional_passages=passage_constraints(raw),
                  complete83_limits=dict(max_selectors_odd_states=27, at_K37_min_total_odd=111,
                                         at_K37_max_odd_cycle_selectors_even_states=9))
    (HERE / "audit.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print("PASS", report["derangement_controls"], marks, cases)


if __name__ == "__main__":
    main()
