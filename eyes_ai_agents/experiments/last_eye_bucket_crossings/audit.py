import hashlib
import json
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
LAYERS = ROOT / "experiments/keyed_digit_buckets/size_orbits.json"
ATLAS = ROOT / "experiments/cluster_isomorph_map/result.json"
CONTROLS = ROOT / "experiments/short_lag_resync_audit/controls.json"


def sha(data):
    return hashlib.sha256(data).hexdigest()


def maxima(rows, names, short, proper, exclude=False):
    answer = [-1, -1]
    # For each endpoint use only its longest compatible suffix. If a
    # shorter suffix contains an interior crossing, so does the longest
    # one, and extension cannot lower the number of repeat checks.
    for i, left in enumerate(names):
        A = rows[left]
        for right in names[i:]:
            B = rows[right]
            for d in range(1 if left == right else 2 - len(A), len(B) - 1):
                if exclude and (left, right, d) == ("E4", "W4", 3):
                    continue
                begin = max(1, 1 - d)
                last_a, last_b = {}, {}
                recent_cross = -1
                for t in range(begin, min(len(A), len(B) - d)):
                    a, b = A[t], B[t + d]
                    if proper and a == b:
                        begin = t + 1
                    elif left == right:
                        begin = max(begin, t - d + 1)
                    if a in last_a and B[last_a[a] + d] != b:
                        begin = max(begin, last_a[a] + 1)
                    if b in last_b and A[last_b[b]] != a:
                        begin = max(begin, last_b[b] + 1)
                    last_a[a] = last_b[b] = t
                    if (a in short) != (b in short):
                        recent_cross = t
                    if recent_cross >= begin:
                        repeats = t - begin + 1 - len(set(A[begin:t + 1]))
                        answer[0] = max(answer[0], repeats)
                        if recent_cross > begin:
                            answer[1] = max(answer[1], repeats)
    return answer


def components(edges):
    incident = [set() for _ in range(83)]
    for a, b in edges:
        incident[a].add(b)
        incident[b].add(a)
    remaining = set(range(83))
    blocks = []
    while remaining:
        a = min(remaining)
        group = {a}
        unresolved = [a]
        while unresolved:
            nxt = incident[unresolved.pop()] - group
            group |= nxt
            unresolved.extend(nxt)
        blocks.append(sorted(group))
        remaining -= group
    return sorted(blocks, key=lambda b: (-len(b), b))


def main():
    raw = (ROOT / "data/corpus.json").read_bytes()
    data = json.loads(raw)
    rows, names = data["full"], data["names"]
    evidence_raw = (HERE / "result.json").read_bytes()
    evidence = json.loads(evidence_raw)
    assert evidence["corpus_sha256"] == sha(raw)
    assert evidence["source_sha256"] == sha((HERE / "run.py").read_bytes())
    layer, atlas, ctrl = (path.read_bytes() for path in (LAYERS, ATLAS, CONTROLS))
    assert evidence["prior_sha256"] == sha(layer)
    assert evidence["atlas_sha256"] == sha(atlas)
    assert evidence["controls_sha256"] == sha(ctrl)
    short = set(evidence["bucket"])
    assert short == {1, 2, 35}
    for kind, proper in (("deranged", True), ("all_bijections", False)):
        scored = maxima(rows, names, short, proper)
        assert scored == [evidence["target"][kind][name][0] for name in ("any", "after_first")]
        for why, (repeats, examples) in evidence["target"][kind].items():
            for p, i, q, j, n, recorded in examples:
                pairs = list(zip(rows[p][i:i + n], rows[q][j:j + n], strict=True))
                f = dict(pairs)
                assert n - len(f) == repeats and len(f) == len(set(f.values()))
                assert all(f[a] == b for a, b in pairs)
                crossings = [[i + k, j + k, a, b] for k, (a, b) in enumerate(pairs)
                             if (a in short) != (b in short)]
                assert crossings == recorded
                assert why != "after_first" or any(c[0] > i for c in crossings)
                assert not proper or all(a != b for a, b in pairs)
    direct = maxima(rows, names, short, True, exclude=True)
    assert direct == [5, 3]
    comparisons = [maxima(trial["full"], names, short, True, exclude=True) for trial in json.loads(ctrl)]
    assert comparisons == evidence["control_deranged_scores_excluding_e4_w4_d3"]
    bridge_row, = evidence["target"]["deranged"]["any"][1]
    p, i, q, j, n, edge = bridge_row
    assert (p, i, q, j, n) == ("W1", 60, "E2", 70, 27)
    assert edge == [[60, 70, 1, 15]]
    for trim in (0, 1):
        union = set()
        for a, x, b, y, size in json.loads(layer)["spans"]:
            union.update(zip(rows[a][x + trim:x + size], rows[b][y + trim:y + size]))
        before = components(union)
        assert list(map(len, before)) == [80, 2, 1]
        full = list(zip(rows[p][i:i + n], rows[q][j:j + n]))
        assert list(map(len, components(union | set(full)))) == [82, 1]
        assert list(map(len, components(union | set(full[1:])))) == [80, 2, 1]
    out = {"corpus_sha256": sha(raw), "result_sha256": sha(evidence_raw),
           "code_sha256": sha(Path(__file__).read_bytes()), "max_repeats": direct,
           "controls": [min(v[0] for v in comparisons), max(v[0] for v in comparisons)],
           "control_after_first": [min(v[1] for v in comparisons), max(v[1] for v in comparisons)],
           "bridge": edge, "all_cells_vs_trimmed_dimensions": [[82, 1], [80, 2, 1]],
           "coordinates": "zero-based, header-inclusive, half-open"}
    (HERE / "audit.json").write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")
    print("PASS", out["max_repeats"], out["controls"], out["control_after_first"])


if __name__ == "__main__":
    main()
