import hashlib
import json
import random
import subprocess
from collections import Counter
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
IMAGE = "sha256:83981ddbf7a67850fb294a427b309e7dff6259166ac2499073165fa0206c8a06"
N = 83


def sha(data):
    return hashlib.sha256(data).hexdigest()


def cmd(entry):
    return ["docker", "run", "--rm", "-i", "--cpus=8", "-e", "OMP_NUM_THREADS=8",
            "--mount", f"type=bind,source={HERE},target=/out", "-w", "/out",
            "--entrypoint", entry, IMAGE]


def screen(rows, key=None, width=None):
    text = "".join(" ".join(map(str, [len(r), *r])) + "\n" for r in rows)
    text += ("-1\n" + " ".join(map(str, key))) if key is not None else str(width or 0)
    result = subprocess.run(cmd("/out/scan"), input=text, text=True, capture_output=True,
                            check=True, timeout=120)
    return [tuple(map(int, line.split())) for line in result.stdout.splitlines()]


def plant(template, a, s, k, seed):
    rng = random.Random(seed)
    root = rng.sample(range(N), N)
    graph = {}
    for row in template:
        prefix = ()
        for c in row:
            graph.setdefault(prefix, {})[c] = None
            prefix = (*prefix, c)
    for table in graph.values():
        for label, head in zip(table, rng.sample(range(k), len(table)), strict=True):
            table[label] = head
    ct, code = [], []
    for row in template:
        prefix = ()
        h, enc = [], []
        deck = list(root)
        for symbol in row:
            head = graph[prefix][symbol]
            prefix = (*prefix, symbol)
            enc.append(deck[head])
            h.append(head)
            j = (a-head) % N
            deck[head], deck[j] = deck[j], deck[head]
            deck = deck[-s:]+deck[:-s]
        ct.append(enc)
        code.append(h)
    return dict(seed=seed, root=root, key=[a,s,k], rows=ct, selectors=code)


def main():
    raw = (ROOT / "data/corpus.json").read_bytes()
    full = list(json.loads(raw)["full"].values())
    body = [row[1:] for row in full]
    assert sum(map(len, full)) == 1036
    subprocess.run(cmd("g++")+["-O3","-std=c++17","-fopenmp","scan.cpp","-o","scan"],
                   check=True, timeout=90)
    seeds = [(49,31,37),(53,25,37),(65,14,40),(35,43,39),(70,28,8),(44,30,37)]
    plants = [plant(body, a,s,k,110200+i) for i,(a,s,k) in enumerate(seeds)]
    assert all(screen(p["rows"], key=p["key"]) == [(3,)] for p in plants)
    checks = {}
    for frame, rows in (("external",body),("ordinary",full)):
        for width in (None,37):
            title = frame if width is None else f"{frame}{width}"
            checks[title] = screen(rows,width=width)
            print(title,len(checks[title]),Counter(r[-1] for r in checks[title]),flush=True)
    receipt = dict(corpus_sha256=sha(raw), sources={name:sha((HERE/name).read_bytes())
                   for name in ("run.py","scan.cpp")}, prior_exposure=True, plants=plants, tests=checks,
                   coordinates="zero-based, header-inclusive, half-open")
    (HERE/"result.json").write_text(json.dumps(receipt,separators=(",",":")),encoding="utf-8")


if __name__ == "__main__":
    main()
