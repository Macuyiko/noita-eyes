import gzip
import hashlib
import json
import runpy
import subprocess
from collections import Counter
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PREVIOUS = HERE.parent / "r3_affine_trigger"
IMAGE = "sha256:83981ddbf7a67850fb294a427b309e7dff6259166ac2499073165fa0206c8a06"


def sha(data):
    return hashlib.sha256(data).hexdigest()


def docker(program):
    return ["docker", "run", "--rm", "-i", "--cpus=8", "-e", "OMP_NUM_THREADS=8",
            "--mount", f"type=bind,source={HERE},target=/out", "-w", "/out",
            "--entrypoint", program, IMAGE]


def evaluate(rows, cases):
    text = "\n".join(" ".join(map(str, [len(r), *r])) for r in rows) + "\n"
    text += "".join(" ".join(map(str, case)) + "\n" for case in cases)
    output = subprocess.run(docker("/out/filter"), input=text, text=True, capture_output=True,
                            check=True, timeout=120)
    return [int(v) for v in output.stdout.split()]


def main():
    raw = (ROOT / "data/corpus.json").read_bytes()
    rows = list(json.loads(raw)["full"].values())
    assert sum(map(len, rows)) == 1036
    subprocess.run(docker("g++") + ["-O3", "-std=c++17", "-fopenmp", "filter.cpp", "-o", "filter"],
                   check=True, timeout=90)
    positive = runpy.run_path(str(PREVIOUS / "run.py"))["positive"]
    plants = [positive([len(r) - 1 for r in rows], 109300 + i, s, 82, v, k)
              for i, (s, v, k) in enumerate(((42, 41, 41), (37, 59, 37), (28, 32, 27), (21, 52, 16)))]
    for plant in plants:
        s, _, v, k = plant["key"]
        assert evaluate(plant["rows"], [(s, v, k)]) == [3]
    results = {}
    for frame, table in [("external", [r[1:] for r in rows]), ("ordinary", rows)]:
        for width in (None, 37):
            tag = frame if width is None else f"{frame}{width}"
            payload = (PREVIOUS / f"{tag}.txt.gz").read_bytes()
            cases = []
            for line in gzip.decompress(payload).splitlines():
                s, u, v, k, _, status = map(int, line.split())
                if u == 82 and status == 2:
                    cases.append((s, v, k))
            verdicts = evaluate(table, cases)
            assert len(verdicts) == len(cases)
            results[tag] = dict(parent_sha256=sha(payload),
                                cases=[[*key, status] for key, status in zip(cases, verdicts)])
            print(tag, len(cases), Counter(verdicts), flush=True)
    output = dict(corpus_sha256=sha(raw), coordinates="zero-based, header-inclusive, half-open",
                  prior_exposure=True, plants=plants, results=results,
                  sources={file: sha((HERE / file).read_bytes()) for file in ("run.py", "filter.cpp")})
    (HERE / "result.json").write_text(json.dumps(output, separators=(",", ":")), encoding="utf-8")


if __name__ == "__main__":
    main()
