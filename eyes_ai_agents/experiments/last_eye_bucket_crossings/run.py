import hashlib
import json
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
LAYER = ROOT / "experiments/keyed_digit_buckets/size_orbits.json"
ATLAS = ROOT / "experiments/cluster_isomorph_map/result.json"
CONTROLS = ROOT / "experiments/short_lag_resync_audit/controls.json"


def sha(data):
    return hashlib.sha256(data).hexdigest()


def max_crossings(full, names, bucket, require_deranged, exclude_anchor=False):
    best = {"any": [-1, []], "after_first": [-1, []]}
    for i, left in enumerate(names):
        A = full[left]
        for right in names[i:]:
            B = full[right]
            for shift in range(1 if left == right else 2 - len(A), len(B) - 1):
                if exclude_anchor and (left, right, shift) == ("E4", "W4", 3):
                    continue
                minimum = max(1, 1 - shift)
                maximum = min(len(A), len(B) - shift)
                for start in range(minimum, maximum - 1):
                    f, g = {}, {}
                    crosses = []
                    moved = False
                    stop = min(maximum, start + shift) if left == right else maximum
                    for end in range(start, stop):
                        a, b = A[end], B[end + shift]
                        if (a == b and require_deranged) or f.get(a, b) != b or g.get(b, a) != a:
                            break
                        f[a], g[b] = b, a
                        moved |= a != b
                        if (a in bucket) != (b in bucket):
                            crosses.append([end, end + shift, a, b])
                    else:
                        end = stop
                    if not crosses or not moved:
                        continue
                    length = end - start
                    repeats = length - len(f)
                    row = [left, start, right, start + shift, length, crosses]
                    for name, retained in (("any", crosses), ("after_first", [c for c in crosses if c[0] > start])):
                        if not retained:
                            continue
                        if repeats > best[name][0]:
                            best[name] = [repeats, [row]]
                        elif repeats == best[name][0]:
                            best[name][1].append(row)
    return best


def main():
    data = (ROOT / "data/corpus.json").read_bytes()
    corpus = json.loads(data)
    assert sum(map(len, corpus["full"].values())) == 1036
    layer_raw = LAYER.read_bytes()
    layer = json.loads(layer_raw)
    assert layer["corpus_sha256"] == sha(data)
    bucket = set()
    for trim in map(str, (0, 1)):
        typed = layer["results"][trim][2]
        assert list(map(len, typed["components"])) == [80, 2, 1]
        short = {c for part in typed["components"][1:] for c in part}
        assert not bucket or short == bucket
        bucket = short
    atlas_raw = ATLAS.read_bytes()
    atlas = json.loads(atlas_raw)
    trace_windows = atlas["part_a_pair_matrix"]["actual_all"]["windows_ge4"]
    result = {}
    for mode, deranged in (("deranged", True), ("all_bijections", False)):
        result[mode] = max_crossings(corpus["full"], corpus["names"], bucket, deranged)
        print(mode, [(key, value[0], len(value[1])) for key, value in result[mode].items()], flush=True)
    for best in result["deranged"]["any"][1]:
        p, i, q, j, n, _ = best
        assert any((w["panel_a"], w["start_a"], w["panel_b"], w["start_b"], w["L"]) == (p, i, q, j, n)
                   for w in trace_windows)
    controls_raw = CONTROLS.read_bytes()
    controls = json.loads(controls_raw)
    comparisons = []
    for trial in controls:
        full = trial["full"]
        scored = max_crossings(full, corpus["names"], bucket, True, exclude_anchor=True)
        comparisons.append([scored["any"][0], scored["after_first"][0]])
    receipt = {"corpus_sha256": sha(data), "source_sha256": sha(Path(__file__).read_bytes()),
               "prior_sha256": sha(layer_raw), "atlas_sha256": sha(atlas_raw),
               "controls_sha256": sha(controls_raw), "prior_exposure": True, "bucket": sorted(bucket),
               "coordinates": "zero-based, header-inclusive, half-open", "target": result,
               "control_deranged_scores_excluding_e4_w4_d3": comparisons}
    (HERE / "result.json").write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
