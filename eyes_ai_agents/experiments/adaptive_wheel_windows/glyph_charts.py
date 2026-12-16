import hashlib
import itertools
import json
import runpy
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
BASE = HERE / "run.py"
METHOD = runpy.run_path(str(BASE))
Q = 83


def rank_chart(direction, axes):
    digits = [(n // 25, n // 5 % 5, n % 5) for n in range(Q)]
    order = sorted(range(Q), key=lambda n: tuple(direction[digits[n][axis]] for axis in axes))
    ranks = [0] * Q
    for rank, label in enumerate(order):
        ranks[label] = rank
    return tuple(ranks)


def screen_one(job):
    frames, chart = job
    build = METHOD["build_trie"]
    support = METHOD["support"]
    result = {}
    for framing, panels in frames.items():
        transformed = [[chart[c] for c in panel] for panel in panels]
        prefix = build([panel[:12] for panel in transformed])
        candidates = [(a, width) for width in range(1, 42) for a in range(1, Q)
                      if support(prefix, a, width)[0]]
        survivors = []
        if candidates:
            full = build(transformed)
            for a, width in candidates:
                masks = support(full, a, width)
                if masks[0]:
                    survivors.append([a, width, masks[0]])
        result[framing] = [len(candidates), survivors]
    return result


def main():
    data = (ROOT / "data/corpus.json").read_bytes()
    raw = json.loads(data)
    rows = [raw["full"][name] for name in raw["names"]]
    frames = {"ordinary": rows, "external": [row[1:] for row in rows]}
    charts = {}
    for direction in itertools.permutations(range(5)):
        for axes in itertools.permutations(range(3)):
            chart = rank_chart(direction, axes)
            charts.setdefault(chart, [direction, axes])
    assert tuple(range(Q)) in charts
    with ProcessPoolExecutor(max_workers=8) as pool:
        outcomes = list(pool.map(screen_one, ((frames, chart) for chart in charts), chunksize=3))
    records = [[*chart_spec, outcome] for chart_spec, outcome in zip(charts.values(), outcomes)]
    summary = {framing: [sum(rec[-1][framing][0] for rec in records),
                         sum(len(rec[-1][framing][1]) for rec in records)] for framing in frames}
    receipt = {"corpus_sha256": hashlib.sha256(data).hexdigest(),
               "source_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
               "helper_sha256": hashlib.sha256(BASE.read_bytes()).hexdigest(),
               "coordinates": "zero-based, header-inclusive, half-open",
               "prefix_length": 12, "prior_exposure": True, "deduplicated_charts": len(charts),
               "summary": summary, "records": records}
    (HERE / "glyph_charts.json").write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")
    print(len(charts), summary)


if __name__ == "__main__":
    main()
