import hashlib
import itertools
import json
import random
from collections import defaultdict
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def key_search(panels, deck, pair_order, cap):
    nodes = 0

    def visit(offsets, incoming):
        nonlocal nodes
        if nodes == cap:
            return "capped", None
        nodes += 1
        advanced = []
        fronts = defaultdict(set)
        for panel, index, before in incoming:
            state = list(before)
            while index < len(panel):
                eye = panel[index]
                lo, hi = offsets[eye]
                if lo != hi:
                    fronts[eye].add(state[0])
                    break
                a, b = pair_order[eye + lo]
                i, j = sorted((state.index(a), state.index(b)))
                if not i:
                    return "excluded", None
                state[0], state[i], state[j] = state[i], state[j], state[0]
                index += 1
            if index < len(panel):
                advanced.append((panel, index, state))
        if not advanced:
            return "fit", [eye + lo for eye, (lo, _) in enumerate(offsets)]

        possibilities = [
            (eye, [v for v in range(offsets[eye][0], offsets[eye][1] + 1)
                   if pivots.isdisjoint(pair_order[eye + v])])
            for eye, pivots in fronts.items()
        ]
        eye, values = min(possibilities, key=lambda entry: (len(entry[1]), -len(fronts[entry[0]])))
        for skip in values:
            constrained = [
                (lo if key < eye else max(lo, skip), hi if key > eye else min(hi, skip))
                for key, (lo, hi) in enumerate(offsets)
            ]
            status, chart = visit(constrained, advanced)
            if status != "excluded":
                return status, chart
        return "excluded", None

    observed = max(max(panel) for panel in panels) + 1 if len(pair_order) != 91 else 83
    status, chart = visit([(0, len(pair_order) - observed)] * observed,
                          [(panel, 0, deck) for panel in panels])
    return {"status": status, "nodes": nodes, "chart": chart}


def decode(panels, deck, pairs, chart):
    inputs = []
    for panel in panels:
        pos = [deck.index(card) for card in range(len(deck))]
        values = []
        for label in panel:
            a, b = pairs[chart[label]]
            if pos[a] > pos[b]:
                a, b = b, a
            i, j = pos[a], pos[b]
            if i == 0:
                return None
            p = pos.index(0)
            pos[a], pos[b], pos[p] = 0, i, j
            values.append([i, j])
        inputs.append(values)
    return inputs


def main():
    source = (ROOT / "data/corpus.json").read_bytes()
    body = [row[1:] for row in json.loads(source)["full"].values()]
    assert sum(map(len, body)) == 1027
    lex = list(itertools.combinations(range(14), 2))
    colex = sorted(lex, key=lambda pair: pair[::-1])
    deck = list(range(14))
    tiny = []
    small_pairs = list(itertools.combinations(range(5), 2))
    rng = random.Random(107415)
    for _ in range(32):
        rows = [[rng.randrange(8) for _ in range(7)], [7]]
        compatible = {chart for chart in itertools.combinations(range(10), 8)
                      if decode(rows, list(range(5)), small_pairs, chart) is not None}
        result = key_search(rows, list(range(5)), small_pairs, 10000)
        assert result["status"] in ("fit", "excluded")
        assert bool(compatible) == (result["status"] == "fit")
        if compatible:
            assert tuple(result["chart"]) in compatible
        tiny.append([rows, len(compatible)])

    controls, target = {}, {}
    for mode, pairs in [("lex", lex), ("colex", colex)]:
        rank_of = {p: r for r, p in enumerate(pairs)}
        visible = sorted(rng.sample(range(91), 83))
        label_of = {r: label for label, r in enumerate(visible)}
        panels = []
        for size in map(len, body):
            state = deck[:]
            row = []
            for _ in range(size):
                choices = [(i, j, rank_of[tuple(sorted((state[i], state[j])))])
                           for i, j in itertools.combinations(range(1, 14), 2)]
                i, j, rank = rng.choice([choice for choice in choices if choice[2] in label_of])
                state[0], state[i], state[j] = state[i], state[j], state[0]
                row.append(label_of[rank])
            panels.append(row)
        control = key_search(panels[:7], deck, pairs, 1000000)
        exact = control["chart"] == visible
        controls[mode] = {"true_chart": visible, "returned": control, "panels": panels, "exact": exact}
        if exact:
            assert decode(panels[7:], deck, pairs, control["chart"]) is not None
        # This is an exhaustive feasibility search on a fixed-deck family.
        # A completed run can exclude it even beyond key-recovery success.
        cases = []
        for ordered in (deck, deck[::-1]):
            for pivot in range(14):
                root = ordered[pivot:] + ordered[:pivot]
                found = key_search(body, root, pairs, 100000)
                if found["chart"]:
                    assert decode(body, root, pairs, found["chart"]) is not None
                cases.append({"deck": root, **found})
        target[mode] = cases
        print(mode, control["status"], control["nodes"], exact,
              [(row["status"], row["nodes"]) for row in cases][:5], flush=True)
    result = {"corpus_sha256": hashlib.sha256(source).hexdigest(),
              "code_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
              "coordinates": "zero-based, header-inclusive, half-open",
              "prior_exposure": True, "tiny": tiny, "controls": controls, "target": target}
    (HERE / "fixed_deck.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
