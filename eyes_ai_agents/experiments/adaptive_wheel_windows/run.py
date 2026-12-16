import hashlib
import json
import random
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
Q = 83
ALL = (1 << Q) - 1


def build_trie(panels):
    labels, children = [-1], [{}]
    routes = []
    for panel in panels:
        node, route = 0, []
        for label in panel:
            if label not in children[node]:
                children[node][label] = len(labels)
                labels.append(label)
                children.append({})
            node = children[node][label]
            route.append(node)
        routes.append(route)
    return labels, children, routes


def rotate(bits, amount):
    return ((bits >> amount) | (bits << (Q - amount))) & ALL


def dilation(bits, first, last):
    count = last - first + 1
    result = 0
    block = bits
    offset = first
    length = 1
    # Join circular shifts in contiguous blocks of powers of two.
    while count:
        if count & 1:
            result |= rotate(block, offset)
            offset += length
        count >>= 1
        if count:
            block |= rotate(block, length)
            length *= 2
    return result


def support(trie, a, width, first=None, last=None):
    labels, children, _ = trie
    if first is None:
        first, last = width, Q - width
    read = [rotate((1 << width) - 1, (width - 1 - a * label) % Q)
            for label in range(Q)]
    masks = [0] * len(labels)
    for node in range(len(labels) - 1, -1, -1):
        joined = ALL
        for child in children[node].values():
            joined &= masks[child]
            if not joined:
                break
        if node == 0:
            masks[node] = joined
        elif joined == ALL or joined == 0:
            masks[node] = joined & read[labels[node]]
        else:
            masks[node] = dilation(joined, first, last) & read[labels[node]]
    return masks


def replay(trie, chart_scale, width, masks, first, last):
    labels, children, routes = trie
    offsets = [None] * len(labels)
    selectors = [None] * len(labels)
    steps = [None] * len(labels)
    root_state = (masks[0] & -masks[0]).bit_length() - 1
    for child in children[0].values():
        offsets[child] = root_state
    for node in range(1, len(labels)):
        x = offsets[node]
        assert masks[node] & 1 << x
        selector = (chart_scale * labels[node] - x) % Q
        assert selector < width
        selectors[node] = selector
        for step in range(first, last + 1):
            x_new = (x + step) % Q
            if all(masks[child] & 1 << x_new for child in children[node].values()):
                steps[node] = step
                for child in children[node].values():
                    offsets[child] = x_new
                break
        else:
            raise AssertionError("A supported anchor must have a next state")
    return {"root_state": root_state, "width": width, "scale": chart_scale, "first": first, "last": last,
            "selectors": [[selectors[node] for node in route] for route in routes],
            "steps": [[steps[node] for node in route] for route in routes]}


def make_plant(trie, width, seed):
    _, children, routes = trie
    rng = random.Random(seed)
    a = rng.randrange(1, Q)
    inverse = pow(a, -1, Q)
    x = rng.randrange(Q)
    y = rng.randrange(Q)
    all_labels = [-1] * len(children)
    before = {0: (x, y)}
    for node, next_nodes in enumerate(children):
        position, hidden = before[node]
        for child, selector in zip(next_nodes.values(), rng.sample(range(width), len(next_nodes))):
            step = width + (hidden + selector * selector) % (Q - 2 * width + 1)
            all_labels[child] = (inverse * (position + selector)) % Q
            before[child] = ((position + step) % Q, (hidden + selector + 1) % Q)
    return a, x, [[all_labels[node] for node in route] for route in routes]


def scan(trie):
    widths = {}
    witnesses = {}
    for width in range(1, 42):
        found = {}
        for a in range(1, Q):
            masks = support(trie, a, width)
            if masks[0]:
                found[a] = masks[0]
                if width not in witnesses:
                    witnesses[width] = replay(trie, a, width, masks, width, Q - width)
        if found:
            widths[width] = found
    return widths, witnesses


def main():
    data = (ROOT / "data/corpus.json").read_bytes()
    raw = json.loads(data)
    full = [raw["full"][name] for name in raw["names"]]
    assert sum(map(len, full)) == 1036
    rng = random.Random(1076)
    for _ in range(1000):
        state = rng.getrandbits(Q)
        first = rng.randrange(Q)
        last = rng.randrange(first, Q)
        expected = 0
        for s in range(first, last + 1):
            expected |= rotate(state, s)
        assert dilation(state, first, last) == expected

    frames = {}
    for framing, skip in (("ordinary", 0), ("external", 1)):
        panels = [panel[skip:] for panel in full]
        trie = build_trie(panels)
        controls = []
        for width in (27, 37, 41):
            seed = 107600 + skip * 100 + width
            a, x, plant = make_plant(trie, width, seed)
            planted = build_trie(plant)
            assert len(trie[0]) == len(planted[0])
            assert trie[2] == planted[2]
            masks = support(planted, a, width)
            assert masks[0] & 1 << x
            control = replay(planted, a, width, masks, width, Q - width)
            controls.append({"true_key": [a, x, width], "panels": plant,
                             "seed": seed, "witness": control})
        candidates, witnesses = scan(trie)
        print(framing, len(trie[0]) - 1, [(k, len(a)) for k, a in candidates.items()], flush=True)
        frames[framing] = {"prefix_edges": len(trie[0]) - 1, "candidates": candidates,
                           "witnesses": witnesses, "controls": controls}
    receipt = {"corpus_sha256": hashlib.sha256(data).hexdigest(),
               "code_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
               "coordinates": "zero-based, header-inclusive, half-open", "prior_exposure": True,
               "frames": frames}
    (HERE / "result.json").write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
