"""Encode physical prose controls and run the exhaustive direction-level scan."""
import hashlib
import json
import random
import re
import subprocess
from itertools import permutations, product
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
CORPUS = ROOT / "data/corpus.json"
PROSE = ROOT / "experiments/english_grimm_source/raw_2591.txt"
IMAGE = "sha256:83981ddbf7a67850fb294a427b309e7dff6259166ac2499073165fa0206c8a06"
LAYOUTS = list(product(permutations(range(3)), (False, True)))
ORDERS = list(permutations(range(6)))
NAMES = list(permutations(range(5), 2))


def sha(data):
    return hashlib.sha256(data).hexdigest()


def digits(x):
    return x // 25, x // 5 % 5, x % 5


def plant(lengths, offset, key):
    layout, collation, direction_of_value = key
    axes, reverse = LAYOUTS[layout]
    rank = {x: i for i, x in enumerate(ORDERS[collation])}
    source = re.sub(r"[^ -~]+", " ", PROSE.read_text(encoding="utf-8-sig"))
    rows, texts, sentinels = [], [], []
    for length in lengths:
        text = source[offset:offset+length]
        assert len(text) == length
        texts.append(text)
        offset += length
        input_digits = [direction_of_value[d] for c in text for d in digits(ord(c)-32)]
        terminated = input_digits + [5]
        ranked = bytes(rank[d] for d in terminated)
        order = sorted(range(len(ranked)), key=lambda t: ranked[t:] + ranked[:t])
        col = [terminated[t-1] for t in order]
        k = col.index(5)
        sentinels.append(k)
        col.pop(k)
        rolled = []
        for start in range(0, len(col), 3):
            chunk = [0, 0, 0]
            for d, axis in enumerate(axes):
                chunk[axis] = col[start+d]
            a, b, c = chunk
            rolled.append(25*a+5*b+c)
        rows.append(rolled[::-1] if reverse else rolled)
    return dict(rows=rows, plaintext=texts, marker_positions=sentinels, key=key,
                key_sha256=sha(json.dumps(key, separators=(",", ":")).encode()))


def scan(cases):
    base = ["docker", "run", "--rm", "-i", "--cpus=4",
            "--mount", f"type=bind,source={HERE},target=/out", "-w", "/out"]
    compile_command = base + ["--entrypoint", "g++", IMAGE, "-O3", "-std=c++17", "scan.cpp", "-o", "scan"]
    subprocess.run(compile_command, check=True)
    lines = [str(len(cases))]
    names = list(cases)
    for name in names:
        for row in cases[name]["rows"]:
            lines.append(" ".join(map(str, [len(row), *row])))
    executable = base + ["--entrypoint", "/out/scan", IMAGE]
    run = subprocess.run(executable, input="\n".join(lines)+"\n", capture_output=True, text=True, check=True)
    (HERE / "native.log").write_text(run.stdout, encoding="utf-8")
    for line in run.stdout.splitlines():
        kind, case, *values = line.split()
        case = cases[names[int(case)]]
        if kind == "counts":
            case["cumulative"] = list(map(int, values))
        else:
            count, layout, order, mask = map(int, values)
            case.setdefault("shared_classes", {}).setdefault(str(count), []).extend(
                [layout, order, hi, second] for bit, (hi, second) in enumerate(NAMES) if mask & (1 << bit))
    for name in names:
        print(name, cases[name]["cumulative"], flush=True)


def main():
    data = json.loads(CORPUS.read_bytes())
    raw = [data["full"][name] for name in data["names"]]
    assert list(map(len, raw)) == [99, 103, 118, 102, 137, 124, 119, 120, 114]
    anchors = {r[0] for r in raw} | {66, 5}
    mutable = sorted(set(range(83)) - anchors)
    renamed = mutable.copy()
    random.Random(112900).shuffle(renamed)
    mapping = dict(zip(mutable, renamed, strict=True))
    null = [[mapping.get(x, x) for x in row] for row in raw]
    assert set(sum(raw, [])) == set(range(83))
    cases = {
        "eyes-0": dict(rows=raw), "eyes-1": dict(rows=[r[1:] for r in raw]),
        "control-0": dict(rows=null), "control-1": dict(rows=[r[1:] for r in null]),
        "plant-0": plant(list(map(len, raw)), 55_000, [2, 513, [3, 1, 0, 4, 2]]),
        "plant-1": plant([len(r)-1 for r in raw], 95_000, [9, 147, [4, 2, 3, 0, 1]]),
    }
    scan(cases)
    out = dict(cases=cases, render_layouts=12, collations=720, naming_classes=20,
               hashes={p.name: sha(p.read_bytes()) for p in
                       (CORPUS, PROSE, Path(__file__), HERE/"scan.cpp", HERE/"scan", HERE/"native.log")})
    (HERE / "result.json").write_text(json.dumps(out, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
