import hashlib
import itertools
import json
import random
import subprocess
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
N = 83


def sha(data):
    return hashlib.sha256(data).hexdigest()


def physical_order(spec, shift):
    axes = tuple(itertools.permutations((25, 5, 1)))[spec[0]]
    normal_axes = (25, 5, 1)
    digits = []
    for pivot, width in zip(spec[1:], (4, 5, 5), strict=True):
        ranking = tuple(itertools.permutations(range(width)))[pivot]
        digits.append(sorted(range(width), key=ranking.__getitem__))
    ordered = []
    for values in itertools.product(*(digits[normal_axes.index(axis)] for axis in axes)):
        n = sum(step*x for step, x in zip(axes, values, strict=True))
        if n < N:
            ordered.append(n)
    assert sorted(ordered) == list(range(N))
    return ordered[shift:] + ordered[:shift]


def actual(cells, key):
    *spec, stride, against, shift = key
    root = physical_order(spec, shift)
    return literal(cells, root, stride, against)


def literal(cells, root, stride, against, stop=False):
    width = min(stride, 84-stride, against)
    read = []
    for row in cells:
        deck = root[:]
        output = []
        for c in row:
            position = deck.index(c)
            if position >= width:
                if stop:
                    return None
                break
            output.append(position)
            if position == 0:
                deck = [deck[(against-i) % N] for i in range(N)]
            else:
                deck = deck[stride:] + deck[:stride]
            assert c not in deck[:width]
        read.append(output)
    return read


def full_compatibility(rows, key):
    return [len(x) for x in actual(rows, key)] == [len(x) for x in rows]


def direct_chart(rows, spec):
    deck = physical_order(spec, 0)
    rank = {c: p for p, c in enumerate(deck)}
    hits = 0
    keys = []
    for s in range(1, N):
        cap = min(s, 84-s)
        for shift in range(N):
            anchor = shift
            # Enumerate possible first triggers by scalar head lookup, rather
            # than cyclic-mask intersections or compressed equal columns.
            valid, trigger = True, False
            for cells in itertools.zip_longest(*rows, fillvalue=None):
                heads = [(rank[c] - anchor) % N for c in cells if c is not None]
                if any(h >= cap for h in heads):
                    valid = False
                    break
                if 0 in heads:
                    trigger = True
                    break
                anchor = (anchor+s) % N
            if not valid:
                continue
            hits += trigger
            root = deck[shift:] + deck[:shift]
            for v in range(1, N):
                if literal(rows, root, s, v, stop=True) is not None:
                    keys.append([*spec, s, v, shift])
    return hits, sorted(keys)


def native_sample(rows, spec, image):
    data = f"{len(rows)} 0\n"
    data += "".join(" ".join(map(str, [len(r), *r])) + "\n" for r in rows)
    data += " ".join(map(str, spec)) + "\n"
    result = subprocess.run(["docker", "run", "--rm", "-i",
                             "--mount", f"type=bind,source={HERE},target=/out,readonly",
                             "-w", "/out", "--entrypoint", "/out/search", image],
                            input=data, capture_output=True, text=True, check=True, timeout=25)
    output = result.stdout.splitlines()
    _, count, hits, matches, _ = output[-1].split()
    assert int(count) == 1 and int(matches) == len(output) - 1
    return int(hits), [list(map(int, row.split())) for row in output[:-1]]


def main():
    raw = (ROOT / "data/corpus.json").read_bytes()
    ciphertext = list(json.loads(raw)["full"].values())
    assert sum(map(len, ciphertext)) == 1036
    payload = (HERE / "result.json").read_bytes()
    read = json.loads(payload)
    assert read["corpus_sha256"] == sha(raw)
    assert all(sha((HERE / name).read_bytes()) == value for name, value in read["source_sha256"].items())
    physical_keys = []
    for p, r in zip(read["plants"], read["controls"], strict=True):
        assert p["root"] == physical_order(p["key"][:4], p["key"][-1])
        assert actual(p["rows"], p["key"]) == p["inputs"]
        assert p["key"] in r["keys"] and p["key"] in r["reserve_exact"]
        assert all(full_compatibility(p["rows"][:-2], key) for key in r["keys"])
        assert [key for key in r["keys"] if actual(p["rows"][-2:], key) == p["inputs"][-2:]] == r["reserve_exact"]
        distinct = {(tuple(physical_order(k[:4], k[-1])), k[-3], k[-2]) for k in r["keys"]}
        assert distinct == {(tuple(p["root"]), p["key"][-3], p["key"][-2])}
        physical_keys.append(len(distinct))
    seed = read["plants"][0]
    sample_hits, sample_keys = native_sample(seed["rows"][:-2], seed["key"][:4], read["image"])
    assert (sample_hits, sorted(sample_keys)) == direct_chart(seed["rows"][:-2], seed["key"][:4])
    assert seed["key"] in sample_keys
    rng = random.Random(1095)
    specs = [[0, 0, 0, 0], [5, 23, 119, 119]] + [[rng.randrange(n) for n in (6, 24, 120, 120)] for _ in range(6)]
    audits = []
    for tag, frame in (("external", [r[1:] for r in ciphertext]), ("ordinary", ciphertext)):
        for spec in specs:
            kept, keys = native_sample(frame, spec, read["image"])
            assert (kept, sorted(keys)) == direct_chart(frame, spec)
            assert all(full_compatibility(frame, key) for key in keys)
            audits.append(dict(frame=tag, chart=spec, first_triggers=kept, keys=keys))
        assert read["target"][tag]["charts"] == 6*24*120**2
        assert [actual(frame, key) for key in read["target"][tag]["keys"]] == read["target"][tag]["decoded"]
    print("PASS", len(audits), "chart/frame samples, 4 controls", flush=True)
    result = dict(status="PASS", result_sha256=sha(payload), source_sha256=sha(Path(__file__).read_bytes()),
                  sampled_charts=audits, controls=len(read["plants"]), physical_keys=physical_keys)
    (HERE / "audit.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
