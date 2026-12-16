import hashlib
import itertools
import json
from collections import Counter
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PREVIOUS = ROOT / "experiments/pair91_ranked_holes/result.json"


def trie(panels):
    root = {}
    for symbols in panels:
        node = root
        for symbol in symbols:
            node = node.setdefault(symbol, {})
    return root


def add_before(reach, low, high):
    lo, hi = 1 << low, 1 << high
    if reach[high] & lo:
        return None
    if reach[low] & hi:
        return reach
    descendants = reach[high] | hi
    return tuple(m | descendants if i == low or m & lo else m for i, m in enumerate(reach))


def sort_deck(reach, pivot):
    pending = set(range(len(reach))) - {pivot}
    deck = [pivot]
    while pending:
        next_card = min(a for a in pending if not any(reach[b] & 1 << a for b in pending))
        deck.append(next_card)
        pending.remove(next_card)
    return deck


def find_key(panels, pairs, n, observed, cap, known_chart=None, known_pivot=None):
    holes = len(pairs) - observed
    tree = trie(panels)
    total = Counter()
    timings = []
    for pivot in (range(n) if known_pivot is None else [known_pivot]):
        counts = Counter()

        def visit(bounds, reach, incoming):
            while incoming:
                if counts["nodes"] >= cap:
                    return "capped", None
                counts["nodes"] += 1
                selected = None
                for index, (symbol, children, cards) in enumerate(incoming):
                    floor, ceil = bounds[symbol]
                    excluded = cards.index(pivot)
                    choices = []
                    for offset in range(floor, ceil + 1):
                        a, b = pairs[symbol + offset]
                        if excluded in (a, b):
                            continue
                        # The direction is immaterial at leaf nodes.
                        if not children:
                            choices.append((offset, None, None))
                            continue
                        for x, y in ((a, b), (b, a)):
                            if reach[cards[y]] & (1 << cards[x]):
                                continue
                            legal = all(any(x not in pairs[label + skip]
                                            for skip in range(bounds[label][0], bounds[label][1] + 1))
                                        for label in children)
                            if legal:
                                choices.append((offset, x, y))
                    if not choices:
                        counts["dead_frontier"] += 1
                        return "excluded", None
                    if selected is None or len(choices) < len(selected[1]):
                        selected = index, choices
                index, choices = selected
                symbol, children, cards = incoming[index]
                remaining = [*incoming[:index], *incoming[index + 1:]]
                counts["forced" if len(choices) == 1 else "branch"] += 1
                forced = len(choices) == 1
                for skip, x, y in choices:
                    if bounds[symbol] != (skip, skip):
                        next_bounds = tuple(
                            (lo if k < symbol else max(lo, skip), hi if k > symbol else min(hi, skip))
                            for k, (lo, hi) in enumerate(bounds)
                        )
                    else:
                        next_bounds = bounds
                    next_order, next_tasks = reach, remaining
                    if x is not None:
                        next_order = add_before(reach, cards[x], cards[y])
                        assert next_order is not None
                        after = list(cards)
                        after[cards.index(pivot)], after[y], after[x] = cards[y], cards[x], pivot
                        next_tasks = remaining + [(label, node, after) for label, node in children.items()]
                    if forced:
                        bounds, reach, incoming = next_bounds, next_order, next_tasks
                    else:
                        status, result = visit(next_bounds, next_order, next_tasks)
                        if status != "excluded":
                            return status, result
                if not forced:
                    return "excluded", None
            chart = [label + lo for label, (lo, _) in enumerate(bounds)]
            return "fit", {"deck": sort_deck(reach, pivot), "visible": chart,
                           "ordered_pairs": sum(mask.bit_count() for mask in reach)}

        bounds = (
            [(rank - label,) * 2 for label, rank in enumerate(known_chart)]
            if known_chart is not None else [(0, holes)] * observed
        )
        status, witness = visit(tuple(bounds), (0,) * n,
                                [(label, node, list(range(n))) for label, node in tree.items()])
        timings.append({"pivot": pivot, "status": status, **counts})
        total.update(counts)
        if witness is not None:
            return {"status": status, "witness": witness, "pivots": timings, **total}
    return {"status": "capped" if any(p["status"] == "capped" for p in timings) else "excluded",
            "witness": None, "pivots": timings, **total}


def decode(panels, key, pairs):
    result = []
    for panel in panels:
        deck = key["deck"][:]
        inputs = []
        for label in panel:
            i, j = sorted(deck.index(card) for card in pairs[key["visible"][label]])
            if not i:
                return None
            inputs.append([i, j])
            deck[0], deck[i], deck[j] = deck[i], deck[j], deck[0]
        result.append(inputs)
    return result


def main():
    data = (ROOT / "data/corpus.json").read_bytes()
    full = json.loads(data)["full"]
    body = [row[1:] for row in full.values()]
    assert sum(map(len, full.values())) == 1036
    prior = PREVIOUS.read_bytes()
    assert json.loads(prior)["corpus_sha256"] == hashlib.sha256(data).hexdigest()
    tiny = []
    for mode, rows, oracle, _ in json.loads(prior)["tiny"]:
        pairs = list(itertools.combinations(range(5), 2))
        if mode == "colex":
            pairs.sort(key=lambda pair: pair[::-1])
        found = find_key(rows, pairs, 5, 8, 10000)
        assert found["status"] == ("fit" if oracle else "excluded")
        if oracle:
            assert decode(rows, found["witness"], pairs) is not None
        tiny.append([mode, oracle, found])
    controls, target = [], []
    for control in json.loads(prior)["controls"]:
        mode, source = control["mode"], control["source"]
        pairs = list(itertools.combinations(range(14), 2))
        if mode == "colex":
            pairs.sort(key=lambda pair: pair[::-1])
        rows = source["panels"]
        known = find_key(rows[:7], pairs, 14, 83, 30000, known_chart=source["visible"])
        known_exact = known["witness"] and decode(rows, known["witness"], pairs) == source["inputs"]
        print(mode, "known chart", known["status"], known.get("nodes", 0), bool(known_exact), flush=True)
        blind = find_key(rows[:7], pairs, 14, 83, 30000)
        exact = blind["witness"] and decode(rows, blind["witness"], pairs) == source["inputs"]
        if blind["witness"]:
            assert decode(rows[:7], blind["witness"], pairs) is not None
        print(mode, "blind", blind["status"], blind.get("nodes", 0), bool(exact), flush=True)
        controls.append({"mode": mode, "known_chart": known, "known_exact": bool(known_exact),
                         "blind": blind, "blind_exact": bool(exact)})
        if exact:
            tested = find_key(body, pairs, 14, 83, 60000)
            if tested["witness"]:
                assert decode(body, tested["witness"], pairs) is not None
            target.append([mode, tested])
            print(mode, "target", tested["status"], tested.get("nodes", 0), flush=True)
    result = {"corpus_sha256": hashlib.sha256(data).hexdigest(),
              "source_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
              "controls_sha256": hashlib.sha256(prior).hexdigest(),
              "coordinates": "zero-based, header-inclusive, half-open",
              "prior_exposure": True, "tiny": tiny, "controls": controls, "target": target}
    (HERE / "result.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
