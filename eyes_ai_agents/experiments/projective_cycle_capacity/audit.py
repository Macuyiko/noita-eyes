"""Audit projective cycle shapes, selected embeddings, and exclusion words."""
from collections import Counter
import hashlib
import json
from math import lcm

from run import HERE, ROOT, cycle_type


def read(path):
    return json.loads(path.read_bytes())


def components(edges):
    unused = set(edges) | set(edges.values())
    starts = unused - set(edges.values())
    paths, cycles = [], []
    while unused:
        open_path = bool(starts)
        first = starts.pop() if open_path else min(unused)
        path = []
        while first in unused:
            unused.remove(first)
            path.append(first)
            first = edges.get(first)
        (paths if open_path else cycles).append(path)
    return cycles, paths


def host_action(rep):
    if rep == ["identity"]:
        return dict(enumerate(range(84)))
    trace, determinant = rep
    pairs = [(x, 1) for x in range(83)] + [(1, 0)]
    indices = {pair: i for i, pair in enumerate(pairs)}
    action = {}
    for i, (x, y) in enumerate(pairs):
        u, v = -determinant * y % 83, (x + trace * y) % 83
        j = next(j for j, (a, b) in enumerate(pairs) if (a * v - b * u) % 83 == 0)
        action[indices[x, y]] = j
    return action


def embed(edges, action):
    cycles, paths = components(edges)
    available, _ = components(action)
    placement = {}
    for cycle in cycles:
        j = next((j for j, host in enumerate(available) if len(host) == len(cycle)), None)
        if j is None:
            return False
        placement.update(zip(cycle, available.pop(j)))

    def place(todo, spaces):
        if not todo:
            return {}
        path, *rest = todo
        tried = set()
        for j, space in enumerate(spaces):
            if len(space) < len(path) or len(space) in tried:
                continue
            tried.add(len(space))
            tail = place(rest, spaces[:j] + [space[len(path):]] + spaces[j+1:])
            if tail is not None:
                return dict(zip(path, space)) | tail
        return None

    tail = place(sorted(paths, key=len, reverse=True), available)
    if tail is None:
        return False
    placement.update(tail)
    assert len(set(placement.values())) == len(placement)
    assert all(action[placement[a]] == placement[b] for a, b in edges.items())
    return True


def main():
    result = read(HERE / "result.json")
    source = read(ROOT / "experiments/projective_eye_maps/result.json")
    assert all(hashlib.sha256((ROOT / p).read_bytes()).hexdigest() == h
               for p, h in result["hashes"].items())
    expected = {(1,) * 84, (1, 83)}
    expected.update((1, 1) + (k,) * (82 // k) for k in range(2, 83) if 82 % k == 0)
    expected.update((k,) * (84 // k) for k in range(2, 85) if 84 % k == 0)
    hosts = {tuple(shape): host_action(rep) for shape, rep in result["types"]}
    assert set(hosts) == expected
    for shape, action in hosts.items():
        cycles, paths = components(action)
        assert not paths and tuple(sorted(map(len, cycles))) == shape
    assert not any(embed({0: 1, 1: 0, 2: 3, 3: 4, 4: 2}, h) for h in hosts.values())
    for name, records in result["results"].items():
        maps = [dict(m) for m in source["results"][name]["maps"]]
        for m, allowed in zip(maps, records["allowed"]):
            cycles, paths = components(m)
            assert cycle_type(m) == (tuple(sorted(map(len, cycles))),
                                     tuple(sorted(map(len, paths), reverse=True)))
            assert {s for s, h in hosts.items() if embed(m, h)} == set(map(tuple, allowed))
        for case in records["cases"]:
            if not case["witness"]:
                continue
            depth, word, pairs = case["witness"]
            assert depth == len(word)
            ops = [maps[case["ids"][i // 2]] for i in word]
            ops = [{b: a for a, b in m.items()} if i % 2 else m for i, m in zip(word, ops)]
            replay = {}
            for a in range(83):
                v = a
                for op in ops:
                    v = op.get(v)
                if v is not None:
                    replay[a] = v
            assert replay == dict(pairs)
            assert not any(embed(replay, h) for h in hosts.values())
        print(name, [[lcm(*s) for s in allowed] for allowed in records["allowed"]],
              [(c["ids"], sum(c["counts"].values()), bool(c["witness"])) for c in records["cases"]])


if __name__ == "__main__":
    main()
