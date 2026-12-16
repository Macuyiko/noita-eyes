import hashlib
import itertools
import json
from collections import Counter, defaultdict
from functools import lru_cache
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PRIOR = HERE.parent / "large_eye_orbits" / "result.json"
LOOKUP = HERE.parent / "contextual_selector_budget" / "audit.json"


def sha(data):
    return hashlib.sha256(data).hexdigest()


def components(rows, spans, offsets, trim):
    parent = list(range(249))

    def root(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    for p, a, q, b, n in spans:
        for delta in range(trim, n):
            x = 3*rows[p][a+delta] + (a+delta+offsets[p]) % 3
            y = 3*rows[q][b+delta] + (b+delta+offsets[q]) % 3
            parent[root(x)] = root(y)
    lists = defaultdict(list)
    for i in range(249):
        lists[root(i)].append(i)
    return sorted(lists.values())


def masks_for(parts):
    return [sum(1 << t for t in {j % 3 for j in group}) for group in parts]


def packing(masks):
    counts = Counter(masks)
    result = counts[7]
    for x in (1, 2, 4):
        y = x^7
        use = min(counts[x], counts[y])
        result += use
        counts[x] -= use
        counts[y] -= use
    result += min(counts[x] for x in (1, 2, 4))
    pair_counts = [counts[x] for x in (3, 5, 6)]
    return result + min(sum(pair_counts)//2, sum(pair_counts)-max(pair_counts))


def independent_packing(masks):
    # Exact small inventory search over inclusion-minimal full-phase covers.
    feasible = [(7,), (1, 6), (2, 5), (3, 4), (3, 5), (3, 6), (5, 6), (1, 2, 4)]
    counts = Counter(masks)

    @lru_cache(None)
    def best(n, state):
        if n == len(feasible):
            return 0
        selected = feasible[n]
        top = min(state[i-1] for i in selected)
        return max(a + best(n+1, tuple(q-a*(i+1 in selected) for i,q in enumerate(state)))
                   for a in range(top+1))

    return best(0, tuple(counts[i] for i in range(1, 8)))


def all_pairs_overlap(parts, masks):
    owner = {x: i for i, group in enumerate(parts) for x in group}
    triples = {}
    for eye in range(83):
        ids = sorted({owner[3*eye+t] for t in range(3)})
        if len(ids) == 3 and all(masks[a] & masks[b] for a,b in itertools.combinations(ids, 2)):
            triples[eye] = ids
    return triples


def inequality_core(parts, masks, k):
    triples = all_pairs_overlap(parts, masks)
    width = [sum((m >> r) & 1 for m in masks) for r in range(3)]

    def possible(names):
        @lru_cache(None)
        def attempt(t, groups):
            if t == len(names):
                return True
            ids = sorted({groups[i] for i in triples[names[t]]})
            if len(ids) < 3:
                return attempt(t+1, groups)
            for a,b in itertools.combinations(ids, 2):
                next_groups = tuple(a if c == b else c for c in groups)
                if all(len({g for g, m in zip(next_groups, masks, strict=True) if (m >> r) & 1}) >= k
                       for r in range(3)) and attempt(t+1, next_groups):
                    return True
            return False

        return attempt(0, tuple(range(len(parts))))

    core = list(triples)
    assert not possible(core)
    for e in list(core):
        reduced = [x for x in core if x != e]
        if not possible(reduced):
            core = reduced
    return dict(selectors=k, components_per_phase=width,
                eyes=core, triples=[triples[x] for x in core])


def overlap_repair(parts, masks, k):
    triples = all_pairs_overlap(parts, masks)
    m = [sum((mask >> r) & 1 for mask in masks) for r in range(3)]
    permitted = [a-k for a in m]
    if min(permitted) < 0:
        return None
    candidates = sorted({pair for ids in triples.values() for pair in itertools.combinations(ids, 2)})
    involved = sorted({a for pair in candidates for a in pair})
    idx = {a: i for i,a in enumerate(involved)}
    candidates = [(idx[a], idx[b]) for a,b in candidates]
    targets = [tuple(idx[x] for x in g) for g in triples.values()]
    assigned = [masks[a] for a in involved]
    seen = set()
    best = (-1, ())

    def visit(state, masks, costs):
        nonlocal best
        if state in seen:
            return
        seen.add(state)
        score = sum(len({state[i] for i in t}) < 3 for t in targets)
        if score > best[0]:
            best = (score, state)
        for i,j in sorted({tuple(sorted((state[a], state[b]))) for a,b in candidates}):
            if i == j:
                continue
            overlap = masks[i] & masks[j]
            assert overlap
            next_costs = tuple(v + ((overlap >> r) & 1) for r,v in enumerate(costs))
            if any(a > b for a,b in zip(next_costs, permitted, strict=True)):
                continue
            next_masks = masks[:]
            next_masks[i] |= masks[j]
            visit(tuple(i if q == j else q for q in state), next_masks, next_costs)

    visit(tuple(range(len(involved))), assigned, (0, 0, 0))
    number, witness = best
    return dict(selectors=k, components_per_phase=m, permitted_collisions=permitted,
                all_pairs_overlap=[[a, g] for a,g in triples.items()], states=len(seen),
                max_satisfied=number, third_meaning_lower=len(triples)-number,
                witness=[[a,involved[j]] for a,j in zip(involved, witness, strict=True)])


def literal_lookup_stats(rows, previous):
    table = previous["table"]
    phase = dict(zip(rows, previous["phase"], strict=True))
    live = [set() for _ in range(3)]
    for p, r in rows.items():
        for pos, eye in enumerate(r):
            t = (pos + phase[p]) % 3
            live[t].add(table[eye][t])
    possible = [len({row[i] for row in table}) for i in range(3)]
    return dict(available=possible, seen=list(map(len, live)))


def main():
    raw = (ROOT / "data/corpus.json").read_bytes()
    old = PRIOR.read_bytes()
    receipt = LOOKUP.read_bytes()
    rows = json.loads(raw)["full"]
    assert sum(map(len, rows.values())) == 1036
    prev = json.loads(old)
    assert prev["corpus_sha256"] == sha(raw)
    spans = prev["spans"][:8]
    active = [p for p in rows if any(p in (w[0], w[2]) for w in spans)]
    assert len(active) == 6
    outcomes = []
    for trim in (0, 1):
        records = []
        histogram = Counter()
        for tail in itertools.product(range(3), repeat=len(active)-1):
            phases = (0, *tail)
            offsets = dict(zip(active, phases, strict=True))
            parts = components(rows, spans, offsets, trim)
            masks = masks_for(parts)
            cap = packing(masks)
            slot_bound = max(Counter(i%3 for i in g).most_common(1)[0][1] for g in parts)
            histogram[cap, slot_bound] += 1
            records.append([phases, cap, slot_bound])
        surviving = []
        limits36 = []
        for phases, cap, width in records:
            if cap < 36:
                continue
            parts = components(rows, spans, dict(zip(active, phases, strict=True)), trim)
            masks = masks_for(parts)
            assert independent_packing(masks) == cap
            limits36.append(dict(phases=phases, parts=parts, masks=masks,
                                 core=inequality_core(parts, masks, 36)))
            if cap < 37:
                continue
            overlap = overlap_repair(parts, masks, 37)
            a, b = [next(g for x,g in overlap["all_pairs_overlap"] if x==e) for e in (14,15)]
            assert not set(a) & set(b) and all(masks[c] & 1 for c in a+b)
            surviving.append(dict(phases=phases, phase_width=width, parts=parts, masks=masks,
                                  overlap=overlap, short_certificate_eyes=[14,15]))
        result = dict(trim=trim, records=records, largest_capacity=max(v for _,v,_ in records),
                      smallest_phase_width=min(v for _,_,v in records),
                      phase_choices=len(records), survivors=surviving,
                      limits36=limits36,
                      lookup=literal_lookup_stats(rows, json.loads(receipt)["cases"][trim]["three_phase_witness"]))
        print(trim, result["largest_capacity"], result["smallest_phase_width"], len(surviving),
              [s["overlap"]["third_meaning_lower"] for s in surviving], result["lookup"], flush=True)
        outcomes.append(result)
    out = dict(status="PASS", corpus_sha256=sha(raw), source_sha256=sha(Path(__file__).read_bytes()),
               prior_sha256=sha(old), lookup_sha256=sha(receipt), active_panels=active, spans=spans,
               coordinates="zero-based, header-inclusive, half-open", prior_exposure=True, results=outcomes)
    (HERE / "result.json").write_text(json.dumps(out, separators=(",", ":")), encoding="utf-8")


if __name__ == "__main__":
    main()
