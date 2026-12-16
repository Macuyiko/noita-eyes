"""Exact feasibility for a frozen BPE grammar, with independent prose controls."""
import hashlib
import json
import math
import random
import re
from collections import Counter, defaultdict
from pathlib import Path

from pysat.card import CardEnc, EncType
from pysat.formula import IDPool
from pysat.solvers import Glucose4


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
CORPUS = ROOT / "data/corpus.json"
GRAMMAR = ROOT / "experiments/natural_bpe/grammar.json"
PROSE = ROOT / "experiments/english_grimm_source/en_space.txt"
SIZE = 83
BUDGET = 100_000


def sha(data):
    return hashlib.sha256(data).hexdigest()


def encode(text, rules):
    tokens = [26 if c == " " else ord(c) - 65 for c in text]
    for a, b, new in rules:
        result = []
        i = 0
        while i < len(tokens):
            if tokens[i] == a and i + 1 < len(tokens) and tokens[i + 1] == b:
                result.append(new)
                i += 2
            else:
                result.append(tokens[i])
                i += 1
        tokens = result
    return tokens


def pairs(panels):
    return Counter((a, b) for panel in panels for a, b in zip(panel, panel[1:]))


def structure(words, rules):
    forbidden = {(a, b) for a in range(SIZE) for b in range(SIZE)
                 if encode(words[a] + words[b], rules) != [a, b]}
    groups = defaultdict(list)
    for i in range(SIZE):
        signature = tuple((i, j) in forbidden for j in range(SIZE))
        signature += tuple((j, i) in forbidden for j in range(SIZE))
        groups[signature].append(i)
    return forbidden, list(groups.values())


def formula(panels, classes, forbidden):
    pool = IDPool()
    variables = [[pool.id((raw, c)) for c in range(len(classes))]
                 for raw in range(SIZE)]
    clauses = []
    for row in variables:
        clauses.extend(CardEnc.equals(row, 1, vpool=pool, encoding=EncType.seqcounter).clauses)
    for index, members in enumerate(classes):
        column = [row[index] for row in variables]
        clauses.extend(CardEnc.equals(column, len(members), vpool=pool,
                                      encoding=EncType.seqcounter).clauses)
    bad = [(u, v) for u, left in enumerate(classes) for v, right in enumerate(classes)
           if (left[0], right[0]) in forbidden]
    for a, b in sorted(pairs(panels)):
        clauses.extend([-variables[a][u], -variables[b][v]] for u, v in bad)
    return variables, clauses


def solve(panels, classes, forbidden, truth, name, split):
    variables, clauses = formula(panels, classes, forbidden)
    results = []
    with Glucose4(bootstrap_with=clauses) as solver:
        if truth is not None:
            token_class = {token: i for i, members in enumerate(classes) for token in members}
            assert solver.solve(assumptions=[row[token_class[truth[a]]]
                                             for a, row in enumerate(variables)])
            solver.clear_interrupt()
    with Glucose4(bootstrap_with=clauses) as solver:
        for _ in range(2):
            solver.conf_budget(BUDGET)
            status = solver.solve_limited()
            result = {"status": {True: "SAT", False: "UNSAT", None: "UNKNOWN"}[status],
                      "stats": solver.accum_stats()}
            if status is True:
                model = set(solver.get_model())
                mapping = [next(i for i, var in enumerate(row) if var in model)
                           for row in variables]
                key = [None] * SIZE
                for i, members in enumerate(classes):
                    labels = [a for a in range(SIZE) if mapping[a] == i]
                    for raw, token in zip(labels, members, strict=True):
                        key[raw] = token
                result.update(key=key, key_sha256=sha(bytes(key)), classes=mapping)
                solver.add_clause([-row[mapping[raw]] for raw, row in enumerate(variables)])
            results.append(result)
            print(name, split, result["status"], result["stats"]["conflicts"], flush=True)
            if status is not True:
                break
    return results


def kl(panels, probabilities):
    counts = Counter(x for panel in panels for x in panel)
    n = counts.total()
    return sum((c / n) * math.log((c / n) / p)
               for c, p in zip(sorted(counts.values(), reverse=True), probabilities))


def evaluate(results, fitted, reserve, truth, forbidden, words, rules):
    for result in results:
        if "key" not in result:
            continue
        key = result["key"]
        for split, panels in (("fitted", fitted), ("reserve", reserve)):
            result[split] = {"violations": sum(n for (a, b), n in pairs(panels).items()
                                               if (key[a], key[b]) in forbidden),
                             "canonical_panels": sum(
                                 encode("".join(words[key[x]] for x in p), rules) ==
                                 [key[x] for x in p] for p in panels)}
            if truth is not None:
                result[split]["exact_tokens"] = sum(key[x] == truth[x] for p in panels for x in p)
        assert result["fitted"]["canonical_panels"] == len(fitted)


def main():
    data = json.loads(CORPUS.read_bytes())
    panels = [data["full"][name] for name in data["names"]]
    assert [len(p) for p in panels] == [99, 103, 118, 102, 137, 124, 119, 120, 114]
    grammar = json.loads(GRAMMAR.read_bytes())
    words, rules = grammar["words"], grammar["rules"]
    forbidden, classes = structure(words, rules)
    assert len(forbidden) == 299
    prose = " ".join(re.sub("[^A-Z ]+", " ", PROSE.read_text(encoding="utf-8").upper()).split())
    stream = encode(prose, rules)
    probabilities = sorted(grammar["unigrams"], reverse=True)
    cases = {}
    for cut, offset in ((0, 55_000), (1, 95_000)):
        target = [p[cut:] for p in panels]
        lengths = [len(p) for p in target]
        n = sum(lengths)
        controls = [kl([stream[i*n:(i+1)*n]], probabilities) for i in range(32)]
        assert len(stream) >= max(32*n, offset+n)
        chart = list(range(SIZE))
        random.Random(112600 + cut).shuffle(chart)
        inverse = [chart.index(x) for x in range(SIZE)]
        plant = []
        for length in lengths:
            plant.append([chart[x] for x in stream[offset:offset+length]])
            offset += length
        cases[f"eye-{cut}"] = (target, None, controls)
        cases[f"plant-{cut}"] = (plant, inverse, [])
    results = {}
    for name, (rows, truth, controls) in cases.items():
        fitted, reserve = rows[:7], rows[7:]
        train = solve(fitted, classes, forbidden, truth, name, "train")
        evaluate(train, fitted, reserve, truth, forbidden, words, rules)
        full = solve(rows, classes, forbidden, truth, name, "full")
        evaluate(full, rows, [], truth, forbidden, words, rules)
        results[name] = dict(train=train, full=full, optimal_unigram_kl=kl(rows, probabilities),
                             natural_passages_kl=controls, rows=rows, true_key=truth,
                             true_key_sha256=sha(bytes(truth)) if truth else None)
    output = dict(hashes={p.name: sha(p.read_bytes()) for p in (CORPUS, GRAMMAR, PROSE, Path(__file__))},
                  budget=BUDGET, classes=classes, forbidden_count=len(forbidden),
                  equivalent_keys_per_fit=math.prod(math.factorial(len(c)) for c in classes),
                  cases=results)
    (HERE / "result.json").write_text(json.dumps(output, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
