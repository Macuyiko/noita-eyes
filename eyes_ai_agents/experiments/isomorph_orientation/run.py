import hashlib
import json
from collections import Counter
from pathlib import Path

import numpy as np
from numba import njit

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


@njit
def maximum(flat, panels, offsets, sizes, backward, distances, alternate):
    n = len(flat)
    f = np.empty(83, np.int16)
    g = np.empty(83, np.int16)
    result = np.zeros((2, 5), np.int32)
    delta = -1 if backward else 1
    for i in range(n):
        p, x = panels[i], offsets[i]
        for j in range(n):
            q, y = panels[j], offsets[j]
            if p > q or (p == q and x >= y):
                continue
            available = min(sizes[p]-x, y+1 if backward else sizes[q]-y)
            if p == q:
                boundary = (y-x+1)//2 if backward else y-x
                available = min(available, boundary)
            if available < min(result[0, 0], result[1, 0]):
                continue
            if not alternate:
                f[:] = -1
                g[:] = -1
            distinct = 0
            nonliteral = False
            deranged = True
            for k in range(available):
                a, b = flat[i+k], flat[j+k*delta]
                if alternate:
                    u, v = distances[0, i+k], distances[1 if backward else 0, j+k*delta]
                    u = u if u <= k else 0
                    v = v if v <= k else 0
                    if u != v:
                        break
                    distinct += int(u == 0)
                else:
                    if f[a] != b or g[b] != a:
                        if f[a] != -1 or g[b] != -1:
                            break
                        f[a] = b
                        g[b] = a
                        distinct += 1
                deranged &= a != b
                nonliteral |= a != b
                score = k+1-distinct
                for mode in range(2):
                    if (mode == 0 and not deranged) or (mode == 1 and not nonliteral):
                        continue
                    if score > result[mode, 0] or (score == result[mode, 0] and k+1 > result[mode, 1]):
                        result[mode] = (score, k+1, i, j, distinct)
    return result


def measure(data):
    names = list(data)
    sizes = np.asarray(list(map(len, data.values())), dtype=np.int32)
    flat = np.asarray([x for a in data.values() for x in a], dtype=np.int32)
    panels = np.asarray([i for i, n in enumerate(sizes) for _ in range(n)], dtype=np.int32)
    offsets = np.asarray([i for n in sizes for i in range(n)], dtype=np.int32)
    distances = np.full((2, len(flat)), len(flat)+1, np.int32)
    for b, order in enumerate((range(len(flat)), range(len(flat)-1, -1, -1))):
        last = {}
        for i in order:
            key = (int(panels[i]), int(flat[i]))
            if key in last:
                distances[b, i] = abs(i-last[key])
            last[key] = i
    output = {}
    for backwards in (False, True):
        res = maximum(flat, panels, offsets, sizes, backwards, distances, False)
        independent = maximum(flat, panels, offsets, sizes, backwards, distances, True)
        assert np.array_equal(res, independent)
        for mode, (score, length, i, j, distinct) in enumerate(res.tolist()):
            p, q = names[panels[i]], names[panels[j]]
            x, y = int(offsets[i]), int(offsets[j])
            item = dict(score=score, length=length, distinct=distinct)
            if length:
                start, end = (y+1-length, y+1) if backwards else (y, y+length)
                a = data[p][x:x+length]
                b = data[q][start:end][::-1 if backwards else 1]
                assert len(a) == len(b) == length
                assert len(set(a)) == len(set(b)) == len(set(zip(a, b))) == distinct
                assert (all if mode == 0 else any)(u != v for u, v in zip(a, b))
                assert p != q or x+length <= start
                item.update(source=(p, x, x+length), destination=(q, start, end),
                            reverse_destination=backwards)
            output[f"{'reverse' if backwards else 'forward'}_{'nonliteral' if mode else 'deranged'}"] = item
    return output


def repeated(rows):
    return Counter({x: n for x, n in Counter(tuple(row[i:i+4]) for row in rows.values()
                                             for i in range(len(row)-3)).items() if n > 1})


def validate(rows, other):
    assert list(rows) == list(other) and repeated(rows) == repeated(other)
    motifs = repeated(rows)
    for p, a in rows.items():
        b = other[p]
        assert Counter(a) == Counter(b)
        assert Counter(zip(a, a[1:])) == Counter(zip(b, b[1:]))
        assert a[:4] == b[:4] and a[-1] == b[-1]
        spans = [(i, i+4) for i in range(len(a)-3) if tuple(a[i:i+4]) in motifs] + [(0, 4)]
        blocks = []
        for s, e in sorted(spans):
            if blocks and s < blocks[-1][1]:
                blocks[-1][1] = max(e, blocks[-1][1])
            else:
                blocks.append([s, e])
        for s, e in blocks:
            block = a[s:e]
            assert sum(b[i:i+len(block)] == block for i in range(len(b)-len(block)+1)) >=                    sum(a[i:i+len(block)] == block for i in range(len(a)-len(block)+1))


def main():
    source = ROOT / "data/corpus.json"
    rows = json.loads(source.read_bytes())["full"]
    assert sum(map(len, rows.values())) == 1036
    calibration = [4, 3, 2, 4, 4, 1, 0, 2, 4, 3, 3, 0, 1, 4]
    direct = [i+20 for i in calibration]
    assert measure({"a": calibration, "b": direct})["forward_deranged"]["length"] == len(direct)
    assert measure({"a": calibration, "b": direct[::-1]})["reverse_deranged"]["length"] == len(direct)
    assert all(v["length"] <= 3 for v in measure({"a": [1, 2, 1, 3, 1, 2] }).values())
    archived = [ROOT / "experiments" / n / "controls.json"
                for n in ("isomorph_context_null", "isomorph_redundancy")]
    controls = []
    seen = set()
    for path in archived:
        for record in json.loads(path.read_bytes()):
            assert record["status"] == "ADMITTED"
            other = record["full"]
            key = json.dumps(other, sort_keys=True)
            assert key not in seen
            seen.add(key)
            validate(rows, other)
            controls.append(dict(seed=record["seed"], **measure(other)))
    assert len(controls) == 32
    actual = measure(rows)
    out = dict(hashes={str(p.relative_to(ROOT)).replace("\\", "/"): sha(p)
                       for p in [source, Path(__file__), HERE / "PLAN.md", *archived]},
               coordinates="zero-based header-inclusive half-open physical bounds",
               actual=actual, controls=controls)
    (HERE / "result.json").write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(actual))
    for k in actual:
        print(k, [c[k]["score"] for c in controls])


if __name__ == "__main__":
    main()
