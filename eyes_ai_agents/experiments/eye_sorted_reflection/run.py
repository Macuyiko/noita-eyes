import hashlib
import itertools
import json
import random
import subprocess
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
N = 83
IMAGE = "sha256:83981ddbf7a67850fb294a427b309e7dff6259166ac2499073165fa0206c8a06"


def sha(data):
    return hashlib.sha256(data).hexdigest()


def docker(program):
    return ["docker", "run", "--rm", "-i", "--cpus=8", "-e", "OMP_NUM_THREADS=8",
            "--mount", f"type=bind,source={HERE},target=/out", "-w", "/out",
            "--entrypoint", program, IMAGE]


def evaluate(rows, family=None):
    data = f"{len(rows)} {int(family is None)}\n"
    data += "".join(" ".join(map(str, [len(r), *r])) + "\n" for r in rows)
    if family is not None:
        data += "".join(" ".join(map(str, g)) + "\n" for g in family)
    res = subprocess.run(docker("/out/search"), input=data, text=True, capture_output=True,
                         check=True, timeout=480)
    lines = res.stdout.splitlines()
    read = lines[-1].split()
    assert read[0] == "TOTAL"
    charts, hits, success, frontier = map(int, read[1:])
    keys = sorted(list(map(int, s.split())) for s in lines[:-1])
    assert success == len(keys) and charts == (2_073_600 if family is None else len(family))
    return dict(charts=charts, first_triggers=hits, keys=keys, trigger_free_frontier=frontier)


def order(spec):
    a, b, c, d = spec
    axes = list(itertools.permutations(range(3)))[a]
    maps = [list(itertools.permutations(range(width)))[i]
            for width, i in ((4, b), (5, c), (5, d))]

    def rank(label):
        digits = (label // 25, label // 5 % 5, label % 5)
        return tuple(maps[i][digits[i]] for i in axes)

    return sorted(range(N), key=rank)


def generate(template, key, seed):
    *spec, s, v, shift = key
    width = min(s, 84 - s, v)
    base = order(spec)
    deck = base[shift:] + base[:shift]
    rng = random.Random(seed)
    edges = {}
    for row in template:
        for t, c in enumerate(row):
            edges.setdefault(tuple(row[:t]), {})[c] = None
    for mapping in edges.values():
        for c, head in zip(mapping, rng.sample(range(width), len(mapping)), strict=True):
            mapping[c] = head
    sequences = [[edges[tuple(row[:i])][c] for i, c in enumerate(row)] for row in template]
    rows = []
    for seq in sequences:
        now = deck[:]
        output = []
        for h in seq:
            output.append(now[h])
            now = [now[(j+s) % N if h else (v-j) % N] for j in range(N)]
        rows.append(output)
    return dict(seed=seed, key=key, root=deck, inputs=sequences, rows=rows)


def decode(rows, key):
    *spec, s, v, shift = key
    width = min(s, 84 - s, v)
    chart = {c: i for i, c in enumerate(order(spec))}
    result = []
    for row in rows:
        seq = []
        b, sign = shift, 1
        for c in row:
            i = (sign*(chart[c] - b)) % N
            if i >= width:
                break
            seq.append(i)
            b = (b + sign*(s if i else v)) % N
            if not i:
                sign = -sign
        result.append(seq)
    return result


def main():
    raw = (ROOT / "data/corpus.json").read_bytes()
    rows = list(json.loads(raw)["full"].values())
    body = [r[1:] for r in rows]
    assert sum(map(len, rows)) == 1036
    subprocess.run(docker("g++") + ["-O3", "-std=c++17", "-fopenmp", "search.cpp", "-o", "search"],
                   check=True, timeout=90)
    keys = [[4, 9, 110, 18, 39, 67, 12], [2, 16, 88, 47, 43, 71, 15],
            [1, 23, 3, 91, 37, 54, 70], [5, 7, 49, 112, 29, 40, 58]]
    plants = [generate(body, key, 109500 + i) for i, key in enumerate(keys)]
    for plant in plants:
        witness = evaluate(plant["rows"][:-2], [plant["key"][:4]])
        assert plant["key"] in witness["keys"], witness
    calibrations = []
    for i, plant in enumerate(plants):
        family = None if i == 0 else [p[:4] for p in keys]
        training = plant["rows"][:-2]
        control = evaluate(training, family)
        assert plant["key"] in control["keys"]
        control["reserve_exact"] = [
            key for key in control["keys"]
            if decode(plant["rows"][-2:], key) == plant["inputs"][-2:]
        ]
        assert plant["key"] in control["reserve_exact"]
        calibrations.append(control)
        print("plant", i, control["charts"], len(control["keys"]), len(control["reserve_exact"]), flush=True)
    actual = {}
    for frame, cells in [("external", body), ("ordinary", rows)]:
        result = evaluate(cells)
        actual[frame] = result
        result["decoded"] = [decode(cells, key) for key in result["keys"]]
        assert all(list(map(len, q)) == list(map(len, cells)) for q in result["decoded"])
        print(frame, result["charts"], result["first_triggers"], len(result["keys"]), flush=True)
    output = dict(corpus_sha256=sha(raw), prior_exposure=True, image=IMAGE,
                  coordinates="zero-based, header-inclusive, half-open",
                  source_sha256={name: sha((HERE / name).read_bytes()) for name in ("run.py", "search.cpp")},
                  plants=plants, controls=calibrations, target=actual)
    (HERE / "result.json").write_text(json.dumps(output, separators=(",", ":")), encoding="utf-8")


if __name__ == "__main__":
    main()
