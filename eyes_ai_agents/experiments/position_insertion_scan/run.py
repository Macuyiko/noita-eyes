"""Scan constant-position deck insertions with affine ciphertext ranks."""
import hashlib
import json
import random
import subprocess
from collections import Counter
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
CORPUS = ROOT / "data/corpus.json"
PROSE = ROOT / "experiments/english_grimm_source/en_space.txt"
CONTROL = ROOT / "experiments/clock_adjacent_palettes/result.json"
P = 83
IMAGE = "sha256:83981ddbf7a67850fb294a427b309e7dff6259166ac2499073165fa0206c8a06"


def sha(data):
    return hashlib.sha256(data).hexdigest()


def plant(rows, source, start, seed, key):
    rng = random.Random(seed)
    alphabet = sorted(set(source))
    assert len(alphabet) == 27
    homophones = [letter for letter in alphabet for _ in range(2)]
    homophones.extend(c for c, _ in Counter(source[:40_000]).most_common(10) for _ in range(2))
    homophones.extend(c for c, _ in Counter(source[:40_000]).most_common(9))
    rng.shuffle(homophones)
    assert len(homophones) == P
    a, b, k = key
    inv = pow(a, -1, P)
    out = dict(rows=[], inputs=[], plaintext=[], chart=homophones, key=key,
               chart_sha256=sha("".join(homophones).encode()))
    for shape in rows:
        plain = source[start:start+len(shape)]
        start += len(shape)
        deck = list(range(P))
        raw, inputs = [], []
        for c in plain:
            possible = [i for i, code in enumerate(deck)
                        if homophones[code] == c and (not raw or inv*(i-b)%P != raw[-1])]
            r = rng.choice(possible)
            inputs.append(deck[r])
            raw.append(inv*(r-b)%P)
            deck.insert(k, deck.pop(r))
        out["rows"].append(raw)
        out["inputs"].append(inputs)
        out["plaintext"].append(plain)
    return out


def native_base(threads, program):
    return ["docker", "run", "--rm", "-i", f"--cpus={threads}", "-e", f"OMP_NUM_THREADS={threads}",
            "--mount", f"type=bind,source={HERE},target=/out", "-w", "/out",
            "--entrypoint", program, IMAGE]


def mask(rows):
    visited = set()
    unique = []
    for panel in rows:
        flags = []
        for i in range(len(panel)):
            prefix = tuple(panel[:i+1])
            flags.append(int(i > 0 and prefix not in visited))
            visited.add(prefix)
        unique.append(flags)
    return unique


def run_scan(cases, tag):
    names = list(cases)
    lines = [str(len(names))]
    for case in cases.values():
        rows = case["rows"][:7]
        for row, flags in zip(rows, mask(rows), strict=True):
            lines.append(" ".join(map(str, [len(row), *row, *flags])))
    ran = subprocess.run(native_base(8, "/out/scan"), check=True, capture_output=True,
                         text=True, input="\n".join(lines)+"\n")
    (HERE / f"{tag}.log").write_text(ran.stdout, encoding="utf-8")
    for line in ran.stdout.splitlines():
        kind, case, *values = line.split()
        group = cases[names[int(case)]]
        if kind == "count":
            group["settings"], group["top_ties"] = map(int, values)
        else:
            a, b, k, score = map(int, values)
            group.setdefault("shortlist", []).append(dict(key=[a, b, k], score=score))


def decode(rows, key):
    a, b, k = key
    output = []
    for row in rows:
        deck = list(range(P))
        decoded = []
        for val in row:
            code = deck.pop((a*val+b) % P)
            deck.insert(k, code)
            decoded.append(code)
        output.append(decoded)
    return output


def counts(rows, flags):
    return Counter((a, b) for row, include in zip(rows, flags, strict=True)
                   for a, b, flag in zip(row, row[1:], include[1:]) if flag and a != b)


def measure(cases):
    for name, case in cases.items():
        rows = case["rows"]
        marks = mask(rows)
        for entry in case["shortlist"]:
            decoded = decode(rows, entry["key"])
            train = counts(decoded[:7], marks[:7])
            reserve = counts(decoded[7:], marks[7:])
            assert entry["score"] == sum(n*(n-1)//2 for n in train.values())
            entry["reserve_transfer"] = sum(n * train[x] for x, n in reserve.items())
            if "inputs" in case:
                entry["correct_reserve"] = sum(a == b for found, true in zip(decoded[7:], case["inputs"][7:])
                                               for a, b in zip(found, true, strict=True))
        if "inputs" in case:
            t = counts(case["inputs"][:7], marks[:7])
            case["true_score"] = sum(n*(n-1)//2 for n in t.values())
        print(name, case["shortlist"][0], case.get("true_score"), flush=True)


def main():
    corpus = json.loads(CORPUS.read_bytes())
    raw = [corpus["full"][n] for n in corpus["names"]]
    assert sum(map(len, raw)) == 1036
    text = " ".join(PROSE.read_text(encoding="utf-8").upper().split())
    cases = {f"plant-{cut}": plant([r[cut:] for r in raw], text, offset, 113100+cut, key)
             for cut, offset, key in ((0, 81_000, [17, 12, 11]), (1, 123_000, [74, 39, 27]))}
    subprocess.run(native_base(8, "g++") +
                   ["-O3", "-std=c++17", "-fopenmp", "scan.cpp", "-o", "scan"], check=True)
    run_scan(cases, "plant")
    measure(cases)
    gate = all(c["shortlist"][0]["key"] == c["key"] and c["top_ties"] == 1 and
               c["shortlist"][0]["correct_reserve"] == sum(map(len, c["inputs"][7:])) for c in cases.values())
    if gate:
        controls = json.loads(CONTROL.read_bytes())["cases"]
        target = {}
        for cut in (0, 1):
            target[f"eyes-{cut}"] = {"rows": [r[cut:] for r in raw]}
            for seed in (112701, 112702):
                label = f"euler-{cut}-{seed}"
                target[label] = {"rows": controls[label]["rows"]}
        run_scan(target, "target")
        measure(target)
        cases.update(target)
    files = [CORPUS, PROSE, CONTROL, Path(__file__), HERE/"scan.cpp", HERE/"scan", HERE/"plant.log"]
    if gate:
        files.append(HERE/"target.log")
    (HERE / "result.json").write_text(json.dumps(dict(gate=gate, cases=cases,
        hashes={p.name: sha(p.read_bytes()) for p in files}), indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
