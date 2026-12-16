import hashlib
import itertools
import json
from pathlib import Path

from pysat.card import CardEnc
from pysat.solvers import Solver


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
LABELS = range(83)


def read(path):
    return json.loads(path.read_bytes())


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def injective(pairs):
    pairs = set(pairs)
    return len(dict(pairs)) == len(pairs) == len({value for _, value in pairs})


def branch_maps(triples):
    choices = [[((a, c),), ((a, b), (b, c))] for a, b, c in triples]
    for assignment in itertools.product(*choices):
        edges = frozenset(itertools.chain.from_iterable(assignment))
        if injective(edges):
            yield edges


def observed(p, a, b):
    output = p.get(a)
    return p.get(b) if output == b else output


def collision(p, q):
    for a in p.keys() & q.keys():
        own, other = p[a], q[a]
        probe = {own, other}
        probe.add(next(b for b in LABELS if b not in (a, own, other)))
        for b in probe - {a}:
            c = observed(p, a, b)
            if c is not None and c == observed(q, a, b):
                return a, b, c
    return None


def closure(selected):
    components = [(tuple([i]), p) for i, p in enumerate(selected)]
    rounds = []
    for _ in selected:
        bucket = {key: key for key, _ in components}

        def root(key):
            while bucket[key] != key:
                key = bucket[key]
            return key

        links = []
        for (p_ids, p), (q_ids, q) in itertools.combinations(components, 2):
            a, b = root(p_ids), root(q_ids)
            if a != b and (witness := collision(p, q)):
                bucket[b] = a
                links.append([p_ids, q_ids, witness])
        rounds.append(links)
        if not links:
            return dict(status="FIXED_POINT", groups=len(components), rounds=rounds,
                        largest=max(len(ids) for ids, _ in components))
        groups = {}
        for ids, mapping in components:
            edges, members = groups.setdefault(root(ids), (set(), []))
            edges.update(mapping.items())
            members.extend(ids)
        components = []
        for edges, members in groups.values():
            if not injective(edges):
                return dict(status="SELECTED_MODES_CONFLICT", rounds=rounds,
                            members=members, edges=sorted(edges))
            components.append((tuple(sorted(members)), dict(edges)))
    raise AssertionError("closure fails to decrease component count")


def audit():
    result_path = HERE / "result.json"
    result = read(result_path)
    assert all(sha(ROOT / path) == digest for path, digest in result["hashes"].items())
    corpus = read(ROOT / "data/corpus.json")
    sources = read(HERE.parent / "suffix_ring_landing_skip/sources.json")
    ties = read(HERE.parent / "suffix_ring_all_inside/result.json")["retained"]
    audited = []
    for rows, case in zip([*(x["rows"] for x in sources), corpus["full"]],
                          result["cases"], strict=True):
        triples = {(name, i): tuple(row[i-2:i+1]) for name, row in rows.items()
                   for i in range(3, len(row))}
        for bound in case["local"]:
            older, edges, cover = bound["older"], bound["edges"], set(bound["cover"])
            expected = {(min(b,c), max(b,c)) for a,b,c in triples.values() if a == older}
            for b in LABELS:
                children = sorted({c for a, middle, c in triples.values() if (a,middle) == (older,b)})
                expected.update(itertools.combinations(children, 2))
            assert edges == [list(e) for e in sorted(expected)]
            assert all(cover.intersection(edge) for edge in edges)
            variables = sorted({v+1 for edge in edges for v in edge})
            at_most = CardEnc.atmost(variables, bound=len(cover)-1)
            with Solver(name="g4", bootstrap_with=at_most.clauses) as solver:
                solver.append_formula([[v+1 for v in edge] for edge in edges])
                assert solver.solve() is False
        for projection in case["cases"]:
            classes = projection["classes"]
            inverse = {tuple(t): i for i, group in enumerate(classes) for t in group}
            assert len(inverse) == sum(map(len, classes))
            assert set(inverse) == set(triples.values())
            if projection["ties"]:
                assert all(inverse[triples[tuple(l)]] == inverse[triples[tuple(r)]]
                           for l, r in (t["cells"] for t in ties))
            else:
                assert all(len(group) == 1 for group in classes)
            options = [set(branch_maps(group)) for group in classes]
            assert list(map(len, options)) == projection["counts"]
            selected = [{int(k): v for k, v in mapping.items()} for mapping in projection["chosen"]]
            assert all(frozenset(p.items()) in choices for p, choices in zip(selected, options, strict=True))
            assert all(not collision(p, q) or injective([*p.items(), *q.items()])
                       for p, q in itertools.combinations(selected, 2))
            clique = projection["clique"]
            assert all(not injective(p | q) for i,j in itertools.combinations(clique, 2)
                       for p,q in itertools.product(options[i], options[j]))
            extended = closure(selected)
            audited.append(dict(ties=projection["ties"], clique=len(clique),
                                row_bound=max(len(r["cover"]) for r in case["local"]), **extended))
            print(len(audited), extended["status"], extended.get("groups"),
                  len(extended["rounds"]), flush=True)
    return dict(status="PASS", result_sha256=sha(result_path), cases=audited,
                hashes={file.name: sha(file) for file in (HERE/"CLOSURE_PLAN.md", Path(__file__))})


if __name__ == "__main__":
    result = audit()
    (HERE / "audit.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
