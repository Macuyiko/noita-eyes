import hashlib
import json
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
Q = 83


def sha(data):
    return hashlib.sha256(data).hexdigest()


def supports(panels, scale, width, first=None, last=None):
    # Independent checker: nested dictionaries and ordinary sets of
    # feasible anchors. No bit rotations or shared trie implementation.
    if first is None:
        first, last = width, Q - width
    root = {}
    for row in panels:
        node = root
        for symbol in row:
            node = node.setdefault(symbol, {})
    read = {}

    def state(label, continuation):
        upcoming = writes(continuation)
        if upcoming == set():
            return set()
        if label not in read:
            read[label] = {(scale * label - p) % Q for p in range(width)}
        if upcoming is None:
            return read[label]
        # Each possible next anchor allows a circular interval of
        # predecessors under the entire allowed stride range.
        return {x for x in read[label] if any(first <= (n - x) % Q <= last for n in upcoming)}

    def writes(node):
        if not node:
            return None
        options = None
        for label, continuation in node.items():
            here = state(label, continuation)
            options = here if options is None else options & here
            if not options:
                break
        return options

    return writes(root)


def replay(panels, case):
    scale, width, init = (case[key] for key in ("scale", "width", "root_state"))
    seen = {}
    count = 0
    for labels, selectors, steps in zip(panels, case["selectors"], case["steps"]):
        assert len(labels) == len(selectors) == len(steps)
        x = init
        prefix = ()
        for c, p, step in zip(labels, selectors, steps):
            prefix += (c,)
            assert 0 <= p < width and (x + p - scale * c) % Q == 0
            assert case["first"] <= step <= case["last"]
            assert seen.setdefault(prefix, (x, p, step)) == (x, p, step)
            x = (x + step) % Q
            count += 1
    return count


def check_chart(job):
    panels, directions, axes, claim = job
    order = sorted(range(Q), key=lambda m: tuple(directions[(m // (25, 5, 1)[axis]) % 5] for axis in axes))
    chart = {c: i for i, c in enumerate(order)}
    transformed = [[chart[c] for c in row] for row in panels]
    prefix = [row[:12] for row in transformed]
    retained = [(a, k) for a in range(1, Q) for k in range(1, 42)
                if supports(prefix, a, k)]
    assert len(retained) == claim[0]
    tested = []
    for a, k in retained:
        root = supports(transformed, a, k)
        if root:
            tested.append([a, k, sum(1 << x for x in root)])
    assert sorted(tested) == sorted(claim[1])
    return 1


def main():
    raw = (ROOT / "data/corpus.json").read_bytes()
    data = json.loads(raw)
    full = [data["full"][name] for name in data["names"]]
    base = (HERE / "result.json").read_bytes()
    receipt = json.loads(base)
    assert receipt["corpus_sha256"] == sha(raw)
    assert receipt["code_sha256"] == sha((HERE / "run.py").read_bytes())
    glyph_raw = (HERE / "glyph_charts.json").read_bytes()
    glyph = json.loads(glyph_raw)
    assert glyph["corpus_sha256"] == sha(raw)
    assert glyph["source_sha256"] == sha((HERE / "glyph_charts.py").read_bytes())
    assert glyph["helper_sha256"] == receipt["code_sha256"]
    assert len(glyph["records"]) == glyph["deduplicated_charts"]
    checks = {}
    for framing, skip in (("ordinary", 0), ("external", 1)):
        panels = [row[skip:] for row in full]
        assert len({tuple(r[:i]) for r in panels for i in range(1, len(r) + 1)}) == receipt["frames"][framing]["prefix_edges"]
        positives = []
        for control in receipt["frames"][framing]["controls"]:
            a, x, k = control["true_key"]
            assert x in supports(control["panels"], a, k)
            positives.append(replay(control["panels"], control["witness"]))
        assert not receipt["frames"][framing]["candidates"]
        # Reconstruct the shortest uniform opening certificate. Every
        # continuation only removes possibilities from this support.
        survivors = [(a, k) for a in range(1, Q) for k in range(1, 42)]
        trace = []
        for length in range(1, 13):
            prefix = [row[:length] for row in panels]
            survivors = [(a, k) for a, k in survivors if supports(prefix, a, k)]
            trace.append(len(survivors))
            if not survivors:
                break
        assert not survivors
        jobs = []
        for idx, (directions, axes, claim) in enumerate(glyph["records"]):
            if idx % 30 != 0 and not claim[framing][0]:
                continue
            jobs.append((panels, directions, axes, claim[framing]))
        with ProcessPoolExecutor(max_workers=8) as pool:
            spot = sum(pool.map(check_chart, jobs, chunksize=3))
        checks[framing] = {"positive_cells": positives, "prefix_trace": trace, "glyph_charts_rechecked": spot}
        print(framing, trace, spot, flush=True)
    audit = {"corpus_sha256": sha(raw), "base_sha256": sha(base), "glyph_sha256": sha(glyph_raw),
             "audit_code_sha256": sha(Path(__file__).read_bytes()), "checks": checks,
             "coordinates": "zero-based, header-inclusive, half-open"}
    (HERE / "audit.json").write_text(json.dumps(audit, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
