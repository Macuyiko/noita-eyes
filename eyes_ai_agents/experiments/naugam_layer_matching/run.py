import hashlib
import itertools
import json
import random
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PARAM = (83, 33, 8, 41)


def bits(value):
    while value:
        low = value & -value
        yield low.bit_length() - 1
        value ^= low


def matching(domains):
    """Retain precisely the edges that can occur in a perfect matching."""
    n = len(domains)
    owner = [-1] * n
    assigned = [0] * n
    seen = 0

    def augment(card):
        nonlocal seen
        free = domains[card] & ~seen
        while free:
            bit = free & -free
            slot = bit.bit_length() - 1
            seen |= bit
            if owner[slot] < 0 or augment(owner[slot]):
                owner[slot] = card
                assigned[card] = slot
                return True
            free &= ~seen
        return False

    occupied = 0
    for card in sorted(range(n), key=lambda i: domains[i].bit_count()):
        available = domains[card] & ~occupied
        if available:
            bit = available & -available
            slot = bit.bit_length() - 1
            owner[slot] = card
            assigned[card] = slot
            occupied |= bit
        else:
            seen = 0
            if not augment(card):
                subset = [card] + sorted(owner[q] for q in bits(seen))
                return None, dict(cards=subset, slots=list(bits(seen)))
            occupied = sum(1 << q for q, c in enumerate(owner) if c >= 0)

    # Vertices are slots. An arc from a matched slot to any alternative slot
    # follows an alternating path. An alternative survives iff it closes a cycle.
    graph = [domains[c] for c in owner]
    full = (1 << n) - 1
    if all(mask == full for mask in graph):
        return domains[:], None
    reach = graph[:]
    for q, mask in enumerate(reach):
        bit = 1 << q
        for p in range(n):
            if reach[p] & bit:
                reach[p] |= mask
    transpose = [0] * n
    for p, mask in enumerate(reach):
        for q in bits(mask):
            transpose[q] |= 1 << p
    return [domains[c] & transpose[assigned[c]] for c in range(n)], None


def transitions(param, first):
    n, d, s, k = param
    k = n if first else k
    full = (1 << n) - 1

    def rotate(mask, offset):
        offset %= n
        return ((mask << offset) | (mask >> (n - offset))) & full

    active = (1 << k) - 1
    passive = rotate(active, d)
    still = sum(1 << q for q in range(n)
                if k > (q < k) + ((q - d) % n < k))

    def forward(mask, emit):
        if emit:
            return rotate(mask & active, d + s)
        return rotate(mask & passive, s - d) | rotate(mask & still, s)

    def backward(mask, emit):
        if emit:
            return rotate(mask, -d - s) & active
        return (rotate(mask, d - s) & passive) | (rotate(mask, -s) & still)

    return forward, backward


def preflight():
    rng = random.Random(921000)
    n = 5
    orders = list(itertools.permutations(range(n)))
    for _ in range(300):
        domains = [rng.randrange(1 << n) for _ in range(n)]
        supported = [set() for _ in range(n)]
        valid = [p for p in orders if all(domains[c] >> q & 1 for c, q in enumerate(p))]
        got, certificate = matching(domains)
        for p in valid:
            for c, q in enumerate(p):
                supported[c].add(q)
        if valid:
            assert got == [sum(1 << q for q in labels) for labels in supported]
        else:
            assert got is None
            union = {q for c in certificate["cards"] for q in bits(domains[c])}
            assert union == set(certificate["slots"]) and len(union) < len(certificate["cards"])
    edges = 0
    for n in [5, 7]:
        for d, s, k in itertools.product(range(1, n), range(n), range(1, n + 1)):
            forward, backward = transitions((n, d, s, k), False)
            for q in range(n):
                observed = [set(), set()]
                for h in range(k):
                    deck = list(range(n))
                    j = (h + d) % n
                    deck[h], deck[j] = deck[j], deck[h]
                    result = deck[-s:] + deck[:-s] if s else deck
                    observed[h == q].add(result.index(q))
                for emit in [False, True]:
                    assert forward(1 << q, emit) == sum(1 << r for r in observed[emit])
                    for r in range(n):
                        assert bool(backward(1 << r, emit) >> q & 1) == (r in observed[emit])
                        edges += 1
    return dict(matchings=300, transition_entries=edges)


def planted(source, param):
    n, d, s, k = param
    result = []
    for row, heads in zip(source["rows"], source["words"], strict=True):
        deck = source["key"][:]
        trace = []
        for t, (c, h) in enumerate(zip(row, heads, strict=True)):
            assert 0 <= h < (n if t == 0 else k) and deck[h] == c
            trace.append([deck.index(card) for card in range(n)])
            j = (h + d) % n
            deck[h], deck[j] = deck[j], deck[h]
            deck = deck[-s:] + deck[:-s]
        trace.append([deck.index(card) for card in range(n)])
        result.append(trace)
    return result


def screen(rows, truth, param):
    n = param[0]
    full = (1 << n) - 1
    dom = [[[full] * n for _ in range(len(row) + 1)] for row in rows]
    steps = [transitions(param, True), transitions(param, False)]
    history = []
    preserved = 0
    begin = time.perf_counter()
    status = "ROUND_CAP"

    def filter_layer(layer, panel, boundary):
        result, cert = matching(layer)
        if cert is not None:
            raise ValueError(dict(panel=panel, boundary=boundary, domains=layer, certificate=cert))
        return result, sum(a.bit_count() - b.bit_count() for a, b in zip(layer, result))

    try:
        for r in range(8):
            count = dict(trajectory=0, common=0, root_matching=0, interior_matching=0,
                         interior_layers_changed=0, root_slots=0)
            for row, layer in zip(rows, dom, strict=True):
                for direction in [0, 1]:
                    for t in (range(len(row)) if direction == 0 else range(len(row)-1, -1, -1)):
                        apply = steps[t != 0][direction]
                        before, after = layer[t + direction], layer[t + 1 - direction]
                        c = row[t]
                        for i in range(n):
                            value = after[i] & apply(before[i], i == c)
                            count["trajectory"] += after[i].bit_count() - value.bit_count()
                            after[i] = value
            common = dom[0][0][:]
            for layers in dom[1:]:
                common = [a & b for a, b in zip(common, layers[0])]
            count["common"] = sum(a.bit_count() - b.bit_count()
                                  for layers in dom for a, b in zip(layers[0], common))
            common, count["root_matching"] = filter_layer(common, None, 0)
            for panel, layers in enumerate(dom):
                layers[0] = common[:]
                for t in range(1, len(layers)):
                    layers[t], edges = filter_layer(layers[t], panel, t)
                    count["interior_matching"] += edges
                    count["interior_layers_changed"] += edges > 0
            if truth is not None:
                for domains, trace in zip(dom, truth, strict=True):
                    for layer, slots in zip(domains, trace, strict=True):
                        assert all(mask >> pos & 1 for mask, pos in zip(layer, slots, strict=True))
                        preserved += n
            count["root_slots"] = sum(mask.bit_count() for mask in common)
            history.append(count)
            if not any(count[key] for key in ["trajectory", "common", "root_matching", "interior_matching"]):
                status = "FIXED_POINT"
                break
            if time.perf_counter() - begin >= 120:
                status = "TIME_GUARD"
                break
        contradiction = None
    except ValueError as failure:
        assert truth is None
        contradiction = failure.args[0]
        status = "CONTRADICTION_UNCERTIFIED"
    return dict(status=status, history=history, preservation_checks=preserved, contradiction=contradiction,
                root=dom[0][0], domains=dom, seconds=time.perf_counter()-begin)


def main():
    result = HERE / "result.json"
    assert not result.exists()
    tiny = preflight()
    source_paths = [ROOT / f"experiments/naugam_frequency_tempering/source{i}.json" for i in range(2)]
    sources = [json.loads(p.read_bytes()) for p in source_paths]
    corpus = ROOT / "data/corpus.json"
    data = json.loads(corpus.read_bytes())
    target = [data["full"][name] for name in data["names"]]
    datasets = [(s["rows"], planted(s, PARAM)) for s in sources] + [(target, None)]
    outcomes = []
    for i, (rows, truth) in enumerate(datasets):
        assert sum(map(len, rows)) == 1036
        record = screen(rows, truth, PARAM)
        outcomes.append(record)
        print(i, record["status"], record["history"], round(record["seconds"], 3), flush=True)
    dependencies = source_paths + [corpus, HERE / "PLAN.md", HERE / "run.py"]
    result.write_text(json.dumps(dict(parameter=PARAM, preflight=tiny, outcomes=outcomes,
        key_hashes=[hashlib.sha256(bytes(s["key"])).hexdigest() for s in sources],
        hashes={p.relative_to(ROOT).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest() for p in dependencies})))


if __name__ == "__main__":
    main()
