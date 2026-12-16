import gzip
import json
import random
import subprocess
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
N = 83
IMAGE = "sha256:83981ddbf7a67850fb294a427b309e7dff6259166ac2499073165fa0206c8a06"


def build():
    subprocess.run(["docker", "run", "--rm",
                    "--mount", f"type=bind,source={HERE},target=/out", "-w", "/out",
                    "--entrypoint", "g++", IMAGE, "-std=c++17", "-O3", "-fopenmp",
                    "scan.cpp", "-o", "scan"], check=True, timeout=90)


def invoke(rows, key=None, width=None):
    args = ["docker", "run", "--rm", "-i", "--cpus=8", "-e", "OMP_NUM_THREADS=8",
            "--mount", f"type=bind,source={HERE},target=/out,readonly", "-w", "/out",
            "--entrypoint", "/out/scan", IMAGE]
    source = f"{1 if key else 2 if width else 0}\n" + "".join(
        " ".join(map(str, [len(r), *r])) + "\n" for r in rows
    )
    if key:
        source += " ".join(map(str, key)) + "\n"
    elif width:
        source += f"{width}\n"
    return subprocess.run(args, input=source, capture_output=True, text=True,
                          check=True, timeout=480).stdout


def positive(lengths, seed, s, u, h, k):
    r = random.Random(seed)
    v = (-h*u) % N
    deck = r.sample(range(N), N)
    inputs = [[r.randrange(k) for _ in range(n)] for n in lengths]
    rows = []
    for sequence in inputs:
        state = list(deck)
        output = []
        for head in sequence:
            output.append(state[head])
            state = [state[(u*j + v) % N] for j in range(N)] if head == 0 else [
                state[(j + s) % N] for j in range(N)]
        rows.append(output)
    return dict(seed=seed, key=(s, u, v, k), deck=deck, inputs=inputs, rows=rows)


def main():
    build()
    raw = (ROOT / "data/corpus.json").read_bytes()
    corpus = json.loads(raw)["full"]
    full = list(corpus.values())
    assert sum(map(len, full)) == 1036
    target = [r[1:] for r in full]
    plants = [positive(list(map(len, target)), 109200 + i, s, u, h, k)
              for i, (s, u, h, k) in enumerate([(37, 2, 48, 37), (41, 82, 41, 41),
                                              (32, 4, 38, 27), (20, 81, 63, 20),
                                              (17, 17, 24, 7), (40, 1, 67, 33)])]
    for plant in plants:
        assert invoke(plant["rows"], plant["key"]).strip() == "2"
    print("Six physical controls retained", flush=True)
    for framing, rows in [("external", target), ("ordinary", full)]:
        for width in (None, 27, 37):
            label = framing if width is None else f"{framing}{width}"
            result = invoke(rows, width=width)
            records = sorted(tuple(map(int, line.split())) for line in result.splitlines())
            assert len(records) == {None: 82**3, 27: 142352, 37: 41492}[width]
            output = HERE / (label + ".txt.gz")
            text = "".join(" ".join(map(str, r)) + "\n" for r in records).encode()
            output.write_bytes(gzip.compress(text, compresslevel=5, mtime=0))
            print(label, len(records), sum(r[-2] for r in records),
                  sum(r[-1] != 0 for r in records), sum(r[-1] == 2 for r in records), flush=True)
    (HERE / "plants.json").write_text(json.dumps(plants, separators=(",", ":")), encoding="utf-8")


if __name__ == "__main__":
    main()
